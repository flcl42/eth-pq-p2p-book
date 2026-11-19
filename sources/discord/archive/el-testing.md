# #el-testing

Eth R&D Discord, category: Testing. Source: github.com/ethereum/eth-rnd-archive.


### 2020-09-09

**dimitry8570** 18:12
The docs are updating

**dimitry8570** 18:12
http://ethereum-tests.readthedocs.io/


### 2020-09-18

**holiman** 09:12
<@!393119312350543872> see my message in the allcoredevs-channel, I made a gist where I ran all Istannul statetests with `YOLOv2` rules. Got `3646` cases of differing stateroots


### 2020-10-08

**holiman** 07:40
<@!393119312350543872> how are things progressing with the YOLOv2 tests? Are there a lot of test that remain to be rewritten due to 2929? Afaik <@!403707149043105803> has also put some effort into it


### 2020-10-09

**dimitry8570** 08:10
I am reviewing the tests and rewrite some of them to be gas cost independent. 
But there are so many. The test design that rely on gas was a bad idea. With each fork we have to review a lot of tests

**dimitry8570** 08:12
Is yolov2 on access_lists branch ready for master branch?

**holiman** 10:30
Yes, it's ready but not yet merged

**holiman** 11:14
> But there are so many. 
How many?

**dimitry8570** 11:15
I went through 19.
 36 to go 
that are gstate tests

**dimitry8570** 11:15
is there a time limit (deadline) ?

**holiman** 11:30
No deadline no


### 2020-10-13

**davemec6093** 20:04
Can I get someone to review this PR to fix a few graphql test? https://github.com/ethereum/hive/pull/336


### 2020-10-31

**dimitry8570** 16:00
Retesteth release 
https://github.com/ethereum/retesteth/releases/tag/v0.0.9-berlin


### 2020-11-14

**holiman** 19:34
<@!489256758989029405> requested a state-test regarding selfdestructs in relation to EIP-2929. I made one, which tests different variants of hot/cold accounts, and even precompile beneficiaries. Available here: https://gist.github.com/holiman/b505a0c001dc1c0eeaaca705c903d235 . Passes on geth, besu and OE cc <@!403707149043105803> <@!531145505355464708> <@!393119312350543872>

**dimitry8570** 22:55
No source for the bytecode?


### 2020-11-15

**holiman** 10:13
Not lll or so, but the code for the two contracts are here: https://github.com/holiman/goevmlab/blob/selfdestruct_2929/examples/selfdestruct_2929/main.go#L94

**holiman** 10:14
So should be fairly simple to lift over to the common format

**dimitry8570** 10:32
Ah so its like a smart fuzzed test. Ok

**holiman** 10:55
It's not actually fuzzed, I just used the same framework

**holiman** 10:56
It's programmatically put together using goevmlab

**dimitry8570** 22:15
<@!211091239112671234> 
https://github.com/ethereum/tests/pull/756

**dimitry8570** 22:15
ori would also cover more around selfdestruct and eip2929


### 2020-12-02

**adria0** 09:44
<@!393119312350543872>,I'm updating the tests for OpenEthereum, what EIPs are included in the current ``develop` branch?

**dimitry8570** 14:16
https://github.com/ethereum/tests/issues/763


### 2020-12-15

**0xraino** 15:21
<@!543900561460822016> <@!211091239112671234> , I've been thinking about the testing for EIP-2930

**0xraino** 15:22
Will a new json field need to be added to the transactions in the reference tests?

**0xraino** 15:23
Is there any behavior of 2930 that couldn't be covered by the reference tests (besides the wire representation of the transactions)?

**holiman** 15:34
Yes, and no, I think

**dimitry8570** 15:40
New field will be required for the tests. But the field is optional so its backwards compatible

**dimitry8570** 15:50
And t8ntool would need a support


### 2020-12-18

**tkstanczak** 12:14
hi guys

**tkstanczak** 12:14
the new test -> stBadOpcode.invalidAddr

**tkstanczak** 12:15
what does it test?

**tkstanczak** 12:15
"comment" : "Ori Pomerantz qbzzt1@gmail.com",

**tkstanczak** 12:15
that is the comment here

**tkstanczak** 12:15
can shoot an email there but maybe you know?

**tkstanczak** 12:16
<@!393119312350543872>

**dimitry8570** 12:17
Its here

**dimitry8570** 12:18
When an opcode receives an address > 2^160, what happens

**dimitry8570** 12:18
https://github.com/ethereum/tests/pull/766/files

**dimitry8570** 12:19
Also for more comments follow the link to Filler.json file

**dimitry8570** 12:19
It has more comments and source code of contracts

**dimitry8570** 12:21
https://cdn.discordapp.com/attachments/472354926748762113/782690150261194792/Screenshot_20201129-202118.png

**dimitry8570** 12:22
Basically this checks that mod 2**160 rule is implemented

**tkstanczak** 12:40
thank you

**tkstanczak** 12:41
I think it is only a problem because it does some SSTOREs that are incorrect with us in Berlin now, will fix

**tkstanczak** 12:50
yup, got them all green thanks

**tkstanczak** 15:39
Nethermind - all develop branch tests passing

**tkstanczak** 15:39
eip2929 works fine

**dimitry8570** 15:51
If possible nethermind can become a test generator

https://github.com/ethereum/retesteth/wiki/Transition-Tool

**tkstanczak** 16:06
this would be great, I will

**tkstanczak** 16:06
plan it for Jan maybe

**tkstanczak** 16:08
shall it not be called t9ntool?

**tkstanczak** 16:08
ah, transition, not transaction

**dimitry8570** 16:09
Check up geth `evm t8n` is the latest version

**dimitry8570** 16:10
And we updated the docs

**dimitry8570** 16:10
https://ethereum-tests.readthedocs.io/en/latest/

**tkstanczak** 16:17
amazing work

**tkstanczak** 16:17
adding to an issue

**tkstanczak** 16:17
which clients can generate now?

**tkstanczak** 16:17
Geth and BeSu?

**dimitry8570** 16:25
Yes

**tkstanczak** 20:30
is YOLOv3 up now?

**tkstanczak** 20:30
can we connect to it?

**dimitry8570** 20:31
<@211091239112671234>

**dimitry8570** 20:31
The recent tests are generated with yolov2

**tkstanczak** 20:35
Is YOLOv2 network up?

**holiman** 21:57
Looks pretty down from here

**dimitry8570** 22:07
For those lazy devs out there we launched a web retesteth tool: 
http://retesteth.ethdevops.io/web

you could run individual tests and vm trace it using retesteth + geth / besu

**_shemnon** 23:03
Is there any unencumbered documentation for the t8n file format?

**dimitry8570** 23:56
https://github.com/holiman/go-ethereum/tree/state_t8n_tool/cmd/evm/testdata


### 2020-12-19

**_shemnon** 03:28
By unencumberd I'm referring to copyleft.  Docs in a GPL repo are too close to the line.


### 2021-01-20

**0xraino** 21:44
retesteth needs to support generating the state transition tests with this field yes?

**0xraino** 21:45
When might you be able to add that?

**dimitry8570** 21:47
The tests generated  by geth. So as soon as t8ntool support eip state calculation given this transaction  fields, I add this to the generator and we write some tests

**_shemnon** 23:13
So is retesteth deprecated if only t8ntool can generate the tests?

**_shemnon** 23:14
Again,  is there any unencumbered (non-copyleft) documentaiton of the t8ntool formats?  Like an EIP?


### 2021-01-21

**dimitry8570** 08:06
Retesteth doesn't  generate the state. An evm implementation  required.  That's the point we came up to 3 years ago. So that any client can be used to generate the tests.

Retesteth is like hive in this matter

**dimitry8570** 08:07
I am not quite  understand  what kind of documentation you want? <@211091239112671234> is there more documentation  on t8ntool? 

If you need more documentation  on t8ntool we can write

**holiman** 08:18
No

**holiman** 08:19
I don't get the problem with the doc license

**holiman** 09:11
Would it be better if I submit the CLI spec as an EIP?

**holiman** 09:11
The problem with EIP is that it's more difficult to evolve the spec, going forward

**madeof_tin7509** 10:12
We could add it to the Eth-1.0 specs repo

**madeof_tin7509** 10:13
Seems like it could fit there under the right license?

**madeof_tin7509** 10:15
https://github.com/ethereum/eth1.0-specs

**madeof_tin7509** 10:15
We could make a folder for it and give it a home.

**_shemnon** 15:30
Either an EIP or not part of a GPL licensed code repo.  Not just the CLI but documentation for the file formats too.

**holiman** 15:33
Ok, maybe the specs repo then. I'll try to get it written, however, I have some work ahead of me first to get it to accept acl-transactions

**_shemnon** 15:35
Also, a cross-client standard being homed in one clients repo isn't a good look.

**_shemnon** 15:35
ehtereum/tests would also be a good home.

**holiman** 17:25
Yes tests might be best

**holiman** 22:30
I still haven't written a good spec, but what I have done, is update the PR (https://github.com/ethereum/go-ethereum/pull/21502) . Specifically, the `evm t8n` tool. cc <@!393119312350543872> example usage is here: https://github.com/lightclient/go-ethereum/tree/impl-eip-2718/cmd/evm/testdata/8 . 

The two new features added are 1) that it supports ACL-transactions, and 2) that it supports signing, so that it can use `secretKey` to sign a tx (it requires v,r,s to be all zero in that case).

**holiman** 22:31
So now it would be possible to generate official reference tests with access lists


### 2021-01-23

**holiman** 19:15
<@!403707149043105803> I started writing the spec. Still quite a lot to write, but here's a start: https://gist.github.com/holiman/5a1e7578bf19115d076de3dcd5b3562c


### 2021-01-28

**lmat1** 12:46
Would it be possible to develop a ERC-20 token that "resets" after a while? What would happen if a ERC-20 token cleared out all ownership and changed some parameters (like its name) without "changing" its address? I assume the usual tools don't rely on ERC-20 token balances and other properties staying constant, but that they check the properties on the block-chain when needed?

**lmat1** 12:47
(short-term caching aside!)

**sky.cactus** 12:52
You'll get a better answer at https://discord.gg/hSxj4w7a most likely.

**sky.cactus** 12:52
Short answer though is that you'll probably break a whole lot of stuff (like Uniswap).

**lmat1** 13:58
<@!301186049323958275> Thanks for the pointer! I'll take up the conversation there.

**lmat1** 18:43
That's actually why I joined this discord server. That one seems more pertinent!


### 2021-02-01

**adria0** 09:55
Anybody knows which URL/credentials can be used to report to https://yolov3.ethdevops.io/ ?

**mariusvanderwijden** 09:57
<@!211091239112671234>

**holiman** 10:03
<@!531145505355464708> password `yolov3`, url `yolov3.ethdevops.io`

**adria0** 10:04
cool, thanks

**adria0** 10:40
via `wss://` isn't it?

**holiman** 10:41
yes


### 2021-02-26

**dimitry8570** 19:13
Release: https://github.com/ethereum/tests/releases/tag/7.0.2


### 2021-03-03

**lightclient** 00:06
I'm working on removing the 2315 tests and adding a check for berlin to make sure they are considered invalid, it seems like `stBadOpcodes` is the right place to do it, but it appears it wasn't updated updated for Berlin in the first place?

**lightclient** 05:51
cross posting here (2315 tests removed): https://discord.com/channels/595666850260713488/745077610685661265/816547588357881899


### 2021-03-05

**madeof_tin7509** 15:02
<@!393119312350543872> <-- Someone else you can ping <@!543900561460822016>

**madeof_tin7509** 15:03
We can make sure it gets merged and tests run by Monday hopefully.

**dimitry8570** 15:03
The 2315 removal is confirmed?

**madeof_tin7509** 15:03
Yes

**madeof_tin7509** 15:03
Just happened on the ACD call

**dimitry8570** 15:03
Please make it a series if small PRs

**madeof_tin7509** 15:04
Do you have a link to the PR <@!543900561460822016>

**lightclient** 15:04
<@!393119312350543872> I started the PR here: https://github.com/ethereum/tests/pull/793

**lightclient** 15:05
should i split that PR into multiple PRs?

**_shemnon** 15:16
How can it be split smaller?  (a) update the invalid opcode tests, 2 files (b) remove all but 1 subroutine test, 10 deletes, 1 change (c) refill, ~23 files (12 in blockchain, 11 in general state tests)

**dimitry8570** 16:44
first I remove all the tests dedicated to this particular EIP 
https://github.com/ethereum/tests/pull/797

**sky.cactus** 16:47
I think those were retained on purpose since we want to ensure that the EIP is correctly disabled.

**sky.cactus** 16:47
That is, keep the tests but change the expected behavior.  The tests should fail with 2315 enabled, and pass with 2315 disabled.

**dimitry8570** 16:51
it is enough to have a check on that opcode is invalid.

**dimitry8570** 16:52
the fillers we can keep as an open PR in case the EIP will be enabled


### 2021-03-07

**dimitry8570** 21:29
Berlin tests: https://github.com/ethereum/tests/releases/tag/8.0.0


### 2021-03-08

**draganrakita** 08:07
Hi, can somebody check if this nonce in post state is okay, when test is run i am getting `1000000000000`: https://github.com/ethereum/tests/blob/3f25e873a442700d0024168c54a45f6a9d2dec6e/BlockchainTests/GeneralStateTests/stBugs/extcodehashEmpty.json#L164
Test is related to ExtcodehashEmpty.json

**draganrakita** 09:10
Other v8.0.0 tests are okay

**dimitry8570** 22:02
Its not. This test is bug


### 2021-03-09

**holiman** 08:16
Besu finished it's hive-run, and fails the `eip2315NotRemoved_d0g0v0_Berlin`. However, turns out it was running on `besu/v21.1.1-dev-1a7b5019/linux-x86_64/oracle_openjdk-java-11`, so it was built just before the removal commit was  made.

**dimitry8570** 17:45
Test regeneration and fix update: 
https://github.com/ethereum/tests/releases/tag/8.0.1

All state tests now have an rlp `txbytes` field. So no need to parse transaction arrays and do the signing.


### 2021-03-10

**dimitry8570** 20:32
Retesteth release:
https://github.com/ethereum/retesteth/releases/tag/v0.1.0-accesslist


### 2021-03-12

**dimitry8570** 11:09
[attachment: Screenshot_20210312-120833_Chrome.jpg]


### 2021-03-15

**0xraino** 18:59
<@!393119312350543872> fyi, <@!211091239112671234> and I were talking about potentially adding tests that test the presence/absence of precompiles in the first *n* addresses.

**dimitry8570** 19:16
You mean a single test just to see if its enabled/disabled?

**holiman** 19:18
Just a single test or a group of tests that does a 21k-call to the addresses 0x00 to 0xFF, basically. That _ought_ to cover it. The precompiles will fail (too low gas), the non-precompiles will not fail.

**dimitry8570** 19:19
Ok


### 2021-03-25

**0xraino** 15:43
Is there a field that should be added to the summary line for the state tests when the txbytes don't match?


### 2021-03-27

**dimitry8570** 14:49
Don't match with what?

**dimitry8570** 21:17
If you are talking about transaction vectors, this check is being done on test generation. I check that transaction from vector and txdatabytes are the same transaction. But the txbytes is the one that is being executed so no need to parse the vector anymore.

**dimitry8570** 22:34
https://github.com/ethereum/tests/releases/tag/8.0.2


### 2021-04-10

**dimitry8570** 13:29
Found some consensus bugs 
https://github.com/ethereum/tests/releases/tag/8.0.3


### 2021-04-12

**dimitry8570** 11:59
[attachment: Screenshot_20210412-135727_Chrome.jpg]


### 2021-04-14

**dimitry8570** 22:22
There is a little more coverage to the eip 2929
https://github.com/ethereum/tests/pull/824


### 2021-04-16

**pscott1337** 07:28
Hi!
Trying to find some examples of RLP-encoded EIP2930 transactions. Does anyone have that ? Or even better, test vectors ? 😄


### 2021-04-17

**dimitry8570** 22:53
https://github.com/ethereum/tests/tree/develop/GeneralStateTests/stEIP2930


### 2021-04-26

**dimitry8570** 23:01
https://github.com/ethereum/tests/releases/tag/8.0.4


### 2021-04-28

**lightclient** 22:06
<@!393119312350543872> this branch should support eip1559 t8n, let me know if you have any issues https://github.com/quilt/go-ethereum/tree/eip1559

**lightclient** 22:08
the new fields supported are:
```
env.currentGasTarget
env.currentBaseFee
tx.tip
tx.maxPriorityFeePerGas (alias for tx.tip)
tx.feeCap
tx.maxFeePerGas (alias for tx.feeCap)
```

**lightclient** 22:08
cc: <@!211091239112671234>

**lightclient** 22:10
some sample testdata here: https://github.com/quilt/go-ethereum/tree/eip1559/cmd/evm/testdata/9


### 2021-04-30

**dimitry8570** 17:35
ok I got totally confused now. what is what 
from EIP 
```
        "maxFeePerGas" : "0x4d2",
        "maxInclusionFeePerGas" : "0x1e240"
```
what is feeCap / maxFeePerGas  / tip / maxPriorityFeePerGas

**lightclient** 17:45
```
feeCap = maxFeePerGas
tip = maxInclusionFeePerGas = maxPriorityFeePerGas
```

**lightclient** 17:45
`maxInclusionFeePerGas` was the old name in the spec, but has been replaced with `maxPriorityFeePerGas`

**lightclient** 17:46
i added support for `maxPriorityFeePerGas` and `maxFeePerGas` since there are what is defined in the spec

**dimitry8570** 17:47
ok. hows tr hash is calculated ?

**lightclient** 17:47
tr hash?

**dimitry8570** 17:49
transaction1559 hash

**dimitry8570** 17:50
this is the next error I get

**lightclient** 17:50
signing hash for it or just the tx hash?

**dimitry8570** 17:50
m_hash is hash of  "02 + tr.rlp"

**dimitry8570** 17:51
tr.rlp is 9+3 (fields + vrs)

**dimitry8570** 17:51
//// rlp([chainId, nonce, maxInclusionFeePerGas, maxFeePerGas, gasLimit, to, value, data, access_list, signatureYParity,
    // signatureR, signatureS])

**dimitry8570** 17:52
vrs  are  sign (secret, hash ( 02 + rlp (9 fields)))

**lightclient** 17:54
hmm this looks correct - i need to hop off for a moment but will look more closely soon

**dimitry8570** 17:55
I used same principle as access list transaction

**lightclient** 17:56
what error are you seeing?

**dimitry8570** 17:56
t8ntool hash is different to one that I calculate

**dimitry8570** 17:58
ah wait

**dimitry8570** 17:58
```
 "receipts": [],
 "rejected": [
  0
 ]

```

**dimitry8570** 17:58
receipts are empty. t8ntool didn't return the receipt for transaction.

**lightclient** 18:44
how are you calling t8n and with what input? the sample testdata is generating receipts for me: https://github.com/quilt/go-ethereum/tree/eip1559/cmd/evm/testdata/9

**dimitry8570** 19:01
perhaps its signature

**dimitry8570** 19:01
[attachment: message.txt]

**dimitry8570** 19:02
and the account recovered is different

**dimitry8570** 19:02
ah. or the env parameters are insane

**dimitry8570** 19:06
no it is still empty

**dimitry8570** 19:08
here
[attachment: message.txt]

**dimitry8570** 19:09
and it is not rejected.

**dimitry8570** 19:09
there must be a warning response to why it is rejected/not executed

**lightclient** 19:18
<@!393119312350543872> ah i see the issue, `baseFeePerGas` should be `currentBaseFee`

**lightclient** 19:19
the `rejected` is an array of tx idxs rejected, so tx 0 was rejected

**dimitry8570** 19:32
The field is renamed on the fly

**dimitry8570** 19:32
I should change the names to your standards though

**dimitry8570** 19:33
Any error message?

**lightclient** 19:44
i ran the input you provided and am calculating a different sender than `0xa94f5374fce5edbc8e2a8697c15331677e6ebf0b`

**lightclient** 19:45
so there must be discrepency on the signing hash

**dimitry8570** 19:54
So I thought

**dimitry8570** 20:00
this is the data I signing 
```
hash(0x02f88401800285012a05f200833d090094095e7baea6a6c7c4c2dfeb977efac326af552d87830186a000f85bf85994095e7baea6a6c7c4c2dfeb977efac326af552d87f842a00000000000000000000000000000000000000000000000000000000000000000a00000000000000000000000000000000000000000000000000000000000000001)

result into: 
0
0x5cbd172231fc0735e0fb994dd5b1a4939170a260b36f0427a8a80866b063b948
0x7c230f7f578dd61785c93361b9871c0706ebfa6d06e3f4491dc9558c5202ed36
```

**lightclient** 20:23
that has access list, where the input above doesn't right?

**dimitry8570** 20:23
you right. I overrided it

**dimitry8570** 20:24
accesslist is a requirement for eip1559 tr

**lightclient** 20:26
could you share the tx payload that gave you the serialization above so i can compare?

**dimitry8570** 20:29
the issue was that I didn't provide access list into txn  t8ntool input

**dimitry8570** 20:30
now it is fine

**lightclient** 20:30
oh i see, great

**lightclient** 20:30
tag me if you have any other issues


### 2021-05-01

**dimitry8570** 12:31
<@!543900561460822016>  check the env section reading 
works : 
```
    "currentCoinbase" : "0x2adc25665018aa1fe0e6bc666dac8fc2697ff9ba",
    "currentDifficulty" : "0x020000",
    "currentNumber" : "0x01",
    "currentTimestamp" : "0x03e8",
    "previousHash" : "0xad706a99947f26bbe0e12e7d22b7cc2794e29ccfa9270e24a0345032d5df298c",
    "currentGasTarget" : "0x1000000000",
    "baseFeePerGas" : "0x3b9aca00",
    "blockHashes" : {
        "0" : "0xad706a99947f26bbe0e12e7d22b7cc2794e29ccfa9270e24a0345032d5df298c"
    }
```
does not work: 
```
    "currentCoinbase" : "0x2adc25665018aa1fe0e6bc666dac8fc2697ff9ba",
    "currentDifficulty" : "0x020000",
    "currentNumber" : "0x01",
    "currentTimestamp" : "0x03e8",
    "previousHash" : "0xad706a99947f26bbe0e12e7d22b7cc2794e29ccfa9270e24a0345032d5df298c",
    "currentGasTarget" : "0x1000000000",
    "currentBaseFee" : "0x3b9aca00",
    "blockHashes" : {
        "0" : "0xad706a99947f26bbe0e12e7d22b7cc2794e29ccfa9270e24a0345032d5df298c"
    }
```

**dimitry8570** 12:52
log
[attachment: message.txt]

**dimitry8570** 12:54
I see the issue is that with currentBaseFee it does not work. 
but if I don't provide this fields at all it still works.  (just the gasTarget alone and some random field instead of currentBaseFee )

**dimitry8570** 12:54
there should be an error if I put some field that is not expected.

**dimitry8570** 13:23
here is the gtest format I am making

**dimitry8570** 13:23
https://github.com/ethereum/tests/pull/826/files

**lightclient** 14:54
<@393119312350543872> baseFeePerGas  should be currentBaseFee

**dimitry8570** 17:39
Then it doesn't work again

**dimitry8570** 17:40
Transaction rejected

**dimitry8570** 17:41
But if I change to wrong name baseFee or add any wrong field, it works. So the tr hash is probably correct

**lightclient** 19:33
hmm i'm not sure, if run the above with `baseFeePerGas` it fails - but if i run with `currentBaseFee` it succeeds

**lightclient** 19:36
<@!393119312350543872> what fork flag are you running under? so far only `state.fork=aleut` supports 1559 txs, i can `london` now if that is how you're running it

**dimitry8570** 19:49
Ah. State fork is yolov3

**dimitry8570** 19:50
If I set gasTarget only is it an alias to gasLimit?

**lightclient** 19:52
correct

**dimitry8570** 20:38
ERROR(3): Failed constructing chain configuration: unsupported fork "aleut"

**lightclient** 21:12
<@!393119312350543872> are you running t8ntool from this branch? https://github.com/quilt/go-ethereum/tree/eip1559

**dimitry8570** 21:25
Yes

**lightclient** 21:26
oh sorry, needed to be capitalized `Aleut`

**dimitry8570** 21:54
looks like this.  generation using your branch 
https://github.com/ethereum/tests/pull/826/files

**dimitry8570** 21:56
next need to figure out rpc formats for new structures with besu for blockchain test generation. (to check how parameters in header change from block to block and which changes are considered to be invalid)

**dimitry8570** 21:57
also the eip1559 change is mandatory?  meaning no legacy block can be accepted after and no legacy transaction either ?

**lightclient** 22:01
no legacy blocks after eip1559, but yes legacy txs

**lightclient** 22:01
legacy txs are interpreted as 1559 txs where priorityFee == maxFee == gasPrice


### 2021-05-02

**dimitry8570** 16:49
Then in t8ntool If env header has the new fields it should treat  legacy txs as 1559

**lightclient** 17:18
i believe it does


### 2021-05-03

**dimitry8570** 21:19
Is it the feeCap or tip?  Why so many aliases

**lightclient** 21:25
I don’t think the new fields for the rpc endpoints have been defined yet, so I added the names as in the EIP to be compatible with others

**dimitry8570** 21:43
I just generated 1559 test with geth t8ntool

https://github.com/ethereum/tests/pull/826

**dimitry8570** 21:44
So the baseFee is strictly cal ulated according to the formula in eip?

**lightclient** 21:57
yes it is


### 2021-05-04

**dimitry8570** 14:17
t8tool accept 1559 transaction on fork berlin

**dimitry8570** 14:18
https://justpaste.it/9pqgt

**dimitry8570** 15:53
when a transition happening at block X 
what are the gasTarget and baseFee of the first ever eip1559 block ?

**dimitry8570** 15:53
<@!543900561460822016>

**lightclient** 15:58
gasTarget = 12500000, baseFee = 1000000000

**timbeiko** 16:00
Is that right? Are we hardcoding a specific gas target vs. taking whatever the last pre-fork block used?

**lightclient** 16:01
sorry, you're right on that

**dimitry8570** 18:03
should I reject myself eip1559 transactions that comes on top of legacy env ?  
i think it is t8ntool that should reject eip1559 transactions in case env does not have baseFee gasTarget

**lightclient** 20:00
<@393119312350543872> I think you’d want to be able to create legacy blocks with 1559 txs to make sure clients properly implement the fork?

**dimitry8570** 20:18
Yes that I do. Ideally the client works with RPC so I don't have to do light client work. But doing it like this means I don't test geth directly

**dimitry8570** 20:20
By what rule does t8ntool calculate eip1559 transactions with a legacy header if there is no baseFee?


### 2021-05-05

**dimitry8570** 19:15
<@543900561460822016>

**lightclient** 19:16
i believe it rejects the txs?

**dimitry8570** 19:29
No

**dimitry8570** 19:30
Here this is supposed to be invalid

**dimitry8570** 19:30
https://github.com/ethereum/tests/pull/826/files#diff-55c801e327c7b178cfeb79e761b04c476c226fe70c1154bdd25a14a745515a13R79

**dimitry8570** 19:31
But it gets mined even with a legacy header

**lightclient** 19:31
ah, yes you're right

**lightclient** 19:32
the correct behaviour is to reject?


### 2021-05-06

**oripomerantz** 00:52
<@!543900561460822016> , `geth` seems to have a bug where if there are multiple transactions that add up to more than `gasTarget` it fails.

This works:
```
  - blockHeader:
      gasTarget: 0x157c0
    transactions:
    - data: ''
      accessList: []
      gasLimit: 0x10000
      tip: 0x00
      feeCap: 2000
      nonce: auto
      secretKey: 41f6e321b31e72173f8ff2e292359e1862f24fba42fe6f97efaf641980eff298
      to: 0x1111111111111111111111111111111111111111
      value: 0x0
    - data: ''
      accessList: []
      gasLimit: 0x57c0
      tip: 0x00
      feeCap: 2000
      nonce: auto
      secretKey: 41f6e321b31e72173f8ff2e292359e1862f24fba42fe6f97efaf641980eff298
      to: 0x1111111111111111111111111111111111111111
      value: 0x0
```

(0x111...111 has the code 0xFE so it spends all the gas it is given)

However, if I add one to the gas limit the second transaction doesn't get mined.
```
  - blockHeader:
      gasTarget: 0x157c0
    transactions:
    - data: ''
      accessList: []
      gasLimit: 0x10000
      tip: 0x00
      feeCap: 2000
      nonce: auto
      secretKey: 41f6e321b31e72173f8ff2e292359e1862f24fba42fe6f97efaf641980eff298
      to: 0x1111111111111111111111111111111111111111
      value: 0x0
    - data: ''
      accessList: []
      gasLimit: 0x57c1
      tip: 0x00
      feeCap: 2000
      nonce: auto
      secretKey: 41f6e321b31e72173f8ff2e292359e1862f24fba42fe6f97efaf641980eff298
      to: 0x1111111111111111111111111111111111111111
      value: 0x0
```

I use this version of geth `git clone --depth 1 -b eip1559 https://github.com/quilt/go-ethereum.git /geth`

**lightclient** 00:55
looking into this now

**lightclient** 00:55
do you have the full env portion of the test?

**dimitry8570** 09:24
Ori show the trace response from the tool

**oripomerantz** 11:34
Trace of a success
[attachment: trace.success]

**oripomerantz** 11:34
Trace of a fail (transaction gasLimit higher by one)
[attachment: trace.fail]

**dimitry8570** 20:47
Can you name it with .txt extension? Wont open from phone

**lightclient** 20:57
didn't get a chance to finish looking into this last night, but will in the next couple hours

**oripomerantz** 21:53
Sorry I didn't do this from the beginning
[attachment: trace.fail.txt]

**oripomerantz** 21:54
[attachment: trace.success.txt]

**dimitry8570** 22:00
Yes. Tr is rejected.

**dimitry8570** 22:00
There is also a vmtrace error. Did smth change in vmtrace format with eip1559 branch?

**dimitry8570** 22:01
It says json is missing key 'pc'

**lightclient** 22:30
<@!439556036647714817> updated t8n, your issue should be resolved now

**lightclient** 22:31
i haven't modified anything related to the tracer

**oripomerantz** 23:27
Thank you. Same branch, right?

**lightclient** 23:37
Yes same branch


### 2021-05-07

**oripomerantz** 00:12
Thank you. I'll probably have a suite of tests that do almost everything EIP 1559 tomorrow.

**oripomerantz** 01:28
I think that I found another bug. From what I understand from the EIP,  the restriction is that the gas actually used needs to be no more than twice `gasTarget`. 

Here is the relevant part of EIP 1*559 (irrelevant code replaced with ...):

```
ELASTICITY_MULTIPLIER = 2
...
    def validate_block(self, block: Block) -> None:
                ...
        # check if the block used too much gas
        assert block.gas_used <= block.gas_target * ELASTICITY_MULTIPLIER, 
                          'invalid block: too much gas used'
                ...
        # execute transactions and do gas accounting
        cumulative_transaction_gas_used = 0
        for unnormalized_transaction in transactions:
                        ...
            gas_used = self.execute_transaction(transaction, effective_gas_price)
                        ...
            cumulative_transaction_gas_used += gas_used
        # check if the block spent too much gas transactions
        assert cumulative_trans*action_gas_used == block.gas_used, 'invalid block: gas_used 
                            does not equal total gas used in all transactions'
```

However, if the `gasLimit` of a transaction is more than the remaining gas the transaction fails even though it wouldn't actually use that much. It this trace we have two blocks that are nearly identical. Each block contains two transactions that call 0x22..222. That contract spends 6 gas, for a total transaction cost of 21006 gas. `gasTarget` is 100k.

In the both blocks the gas limit of the first transaction is 200k, and there's no problem. In the first block the gas limit for the second transaction is 200k-21006 = 178994. This second transaction is also not a problem. But in the second block the gas limit for the second transaction is one more, 178995. Even though this transaction only costs 21006 gas, which is well within the remaining block size, it is rejected.
[attachment: trace.txt]

**oripomerantz** 01:28
[attachment: test_yml.txt]

**lightclient** 01:42
looking into this

**lightclient** 01:54
<@!439556036647714817> I'm not sure that is allowed. IUC, you want to allow a tx in a block whose gaslimit is greater than the gas limit left in the block, but it doesn't use the whole limit and stays within the block bound. Here is how geth handles this as of Berlin: https://github.com/ethereum/go-ethereum/blob/cc606be74c6f1f05b0b0a6226a400e734b9aac31/core/state_transition.go#L187

**lightclient** 01:55
it appears return `gas limit reached` error even before 1559 changes

**dimitry8570** 09:01
Yes we have tests about this in pre berlin

**dimitry8570** 09:50
Is this now the most updated implementation?

**dimitry8570** 09:50
https://github.com/ethereum/go-ethereum/pull/22837

**dimitry8570** 11:09
hm. why the transaction gets rejected?
[attachment: message.txt]

**dimitry8570** 11:11
/home/wins/.retesteth/default/start.sh --input.alloc /tmp/afab4dfe-ab19-472a-b6e8-d61eb9ccf967/alloc.json --input.txs /tmp/afab4dfe-ab19-472a-b6e8-d61eb9ccf967/txs.json --input.env /tmp/afab4dfe-ab19-472a-b6e8-d61eb9ccf967/env.json --state.fork Aleut --output.basedir /tmp/afab4dfe-ab19-472a-b6e8-d61eb9ccf967 --output.result out.json --output.alloc outAlloc.json --state.reward 2000000000000000000

**dimitry8570** 11:12
from holiman branch

**jochembrouwer** 11:59
Does this deploy a contract starting with 0xEF?

**jochembrouwer** 12:00
Should not reject on Aleut though

**dimitry8570** 12:04
No its a simple contract

**oripomerantz** 15:01
Tests about what? gasLimit vs. gasUsed?

**lightclient** 15:07
Yes, please follow changes on that branch now. Ty

**dimitry8570** 15:11
About transactions with total gas limit > block gas limit, but actual gasUsed < block gas limit

**dimitry8570** 15:12
It is still rejected on initial block check which verifies that totalGasLimit of transactions < header gasLimit as we don't know how actually transaction would work

**oripomerantz** 17:46
You're right. I didn't think that's the way it should work, but it's clearly specified in the yellow paper (https://ethereum.github.io/yellowpaper/paper.pdf, p. 8:
[attachment: unknown.png]

**jochembrouwer** 18:24
This won't be a problem anymore with the recent changes to EIP1559. Now the gasLimit of the block is not changed to gasTarget, it instead stays the gasLimit and we calculate gasTarget from there. So in other words it clear in this case that txs with a gas limit higher than block gas limit are invalid.

**dimitry8570** 23:37
now need to rework back the jsons


### 2021-05-08

**dimitry8570** 13:29
why it gets rejected?
[attachment: message.txt]

**dimitry8570** 13:53
ah I see. t8ntool with verbosity 3 gives the info log

**dimitry8570** 13:53
lookd like its quite expensive transaction

**dimitry8570** 17:58
ok next issue: 
why geth accept transactions whos gasLImit is higher then header gasLimit ?
[attachment: message.txt]

**oripomerantz** 18:02
Here's the trace
[attachment: problemTrace.txt]

**oripomerantz** 18:02
And the filler that created it.
[attachment: problemFiller.yml]

**jochembrouwer** 18:09
Depends on the EIP1559 spec but previously you could spend twice the gasLimit in a block, so txs could get mined if their gas limit is twice the block gas limit. But in new spec this is not possible

**dimitry8570** 18:15
Looks like the spec implementation outdated in holimans branch

**jochembrouwer** 18:16
The spec got updated yesterday 🙂

**jochembrouwer** 18:17
I think for now wait until geth signals they have updated :)


### 2021-05-09

**sky.cactus** 01:36
Eh, I'm a fan of tests breaking ASAP after the spec is upgraded.  The longer we wait to update tests to conform to the new spec, the more likely something will get missed/forgotten.

**sky.cactus** 01:36
If you don't like failing tests, fix your code to match spec.  😄

**dimitry8570** 11:16
<@211091239112671234>

**holiman** 11:38
Will look into it

**holiman** 20:15
<@!439556036647714817> <@!393119312350543872> I think it's fixed. I copied the files into `testdata/10`, and ran it. Results are in the readme here: https://github.com/holiman/go-ethereum/tree/1559_squashed/cmd/evm/testdata/10 . LMK if it matches your expectations (don't hesitate to file comments on the PR)

**holiman** 20:17
(now it rejects the last transaction, which it didn't previously)

**holiman** 20:18
Also, would be good to "somehow" lift these tests into the general tests, see https://github.com/ethereum/EIPs/pull/3560#issuecomment-835862318 and the comment further down, where I posted some testcases for `gasLimit` and how it may vary from one block to the next.

**oripomerantz** 23:44
Thank you, it works. I updated the pull request with both gasUsed > gasLimit tests and the sample cases from the geth code.


### 2021-05-11

**dimitry8570** 23:22
https://github.com/ethereum/EIPs/blob/master/EIPS/eip-1559.md

Perhaps then  need to rename maxFeePerGas and maxPriorityFeePerGas  to smth more readable?

**timbeiko** 23:27
<@393119312350543872> we are having conversations about that, see <#745077610685661265> but I’m not sure there is appetite to change it in the spec + clients right now


### 2021-05-18

**dimitry8570** 14:33
https://github.com/ethereum/tests/releases/tag/8.0.5


### 2021-05-28

**yperbasis** 08:33
<@!393119312350543872> 
BlockchainTests/TransitionTests/bcBerlinToLondon/BerlinToLondonTransition.json doesn't look right to me. Block #4 has gasLimit=3141592, while block #5 has gasLimit=12500000. But per EIP-1559 at the transition block `parent_gas_limit = self.parent(block).gas_limit * ELASTICITY_MULTIPLIER` , i.e. 3141592*2 = 6283184, which leads to failure of  `assert block.gas_limit < parent_gas_limit + parent_gas_limit // 1024`.

**dimitry8570** 12:48
The test was based on outdated EIP

**dimitry8570** 12:49
Im preparing all tests update now. All Berlin env headers would get a basefee of 10 and all tests we have will be a legacy transaction on 1559 header while on London

**oripomerantz** 13:08
The EIP got updated. I'll update the test to correspond.

**oripomerantz** 13:20
<@!583892532644151312> , what client did you use to get the failure? Is there a version of geth that already checks gasLimit based on the changed EIP?

**oripomerantz** 13:34
The problem isn't in the filler (which doesn't specify the gasLimit for that block), only in the filled version. So all we need to do is regenerate and it will be fine. However, that requires geth with the change. However, I do specify it in the other transition test, `initialVals`, so I'll fix that.

**yperbasis** 13:34
I used our client Silkworm (https://github.com/torquem-ch/silkworm), which is a new C++ client under development.

**oripomerantz** 13:36
How does it get controlled by retesteth? Does it use t8ntool or RPC?

**yperbasis** 13:50
It's doesn't play with retesteth yet, it uses a custom consensus test runner.

**oripomerantz** 14:29
Then I'll wait to fix this until geth gets updated. In the meanwhile you can manually change the JSON file. Sorry I don't have a great solution.

**yperbasis** 14:31
that's fine, no worries


### 2021-05-30

**dimitry8570** 00:28
https://github.com/ethereum/tests/releases/tag/9.0.0

**yperbasis** 09:49
<@!393119312350543872> <@!439556036647714817> About BerlinToLondonTransition in 9.0.0. Why is gasLimit=6283185 invalid at block 5? It's well within the 1/1024 delta from 2*3141592=6283184.

**dimitry8570** 09:55
Ah wait. I was checking that it strictly x2

**yperbasis** 09:56
According to eip-1559 is can be within 1/1024 of parent_gas_limit

**dimitry8570** 11:25
yes. I look at it now. and its quite a mess now. Oris tests failing

**dimitry8570** 11:26
but parentGasLimit is actually  multiplied too parent_gas_limit = self.parent(block).gas_limit * ELASTICITY_MULTIPLIER

**dimitry8570** 11:26
so it is withing 1/1024 of multiplied parent gasLimit


### 2021-05-31

**holiman** 11:00
<@!393119312350543872> <@!439556036647714817> did you guys by any chance already add statetests with the new failure checks? https://github.com/ethereum/EIPs/pull/3594

Essentially, stateTests that contain one transaction each, which are like these:

```
[tx with transaction.max_fee_per_gas  < transaction.max_priority_fee_per_gas, so e.g. max_fee_per_gas=2gwei and max_priority_fee_per_gas=1gwei]
[tx where sender.balance < gasLimit * transaction.max_fee_per_gas. The test should have sender.balance > gasLimit * effective_gasprice]
```
The txs should be rejected with the new rules.

**dimitry8570** 11:10
To check the first 2 we have to adjust our tools. Right now we assume only 2××256-1 as the maximum value. Fo other then that need to develop invalid block construction with over 256 values.

**dimitry8570** 11:11
Rules 3,4 checks are in progress

**oripomerantz** 18:50
Is there a reason to do them as state tests rather than blockchain tests? IIRC state test transactions aren't supposed to fail.

**holiman** 19:14
Since the txs are invalid, they can't be included in a block

**holiman** 19:14
The first two rules doesn't need checking really, if the last two are checked

**holiman** 19:46
What do you mean 'supposed to'? The txs can fail, thus the stateroot doesn't change when applying it, that's fine.

**holiman** 19:47
Those checks can only be done as state-tests, cannot be done as blockchain tests

**oripomerantz** 20:14
Test written in https://github.com/ethereum/tests/pull/862, see https://github.com/ethereum/tests/edit/new-transaction-rules/src/BlockchainTestsFiller/ValidBlocks/bcEIP1559/transFailFiller.yml?pr=%2Fethereum%2Ftests%2Fpull%2F862

**oripomerantz** 20:17
The `retesteth` tool knows how to handle a blockchain test with failed transactions. You just put `invalid: 1` as one of the transaction parameters.

State tests, OTOH, always fail when the transaction in them fail.

**holiman** 20:58
A blockchain cannot contain an invalid block. An invalid block becomes invalid for many reasons, so how do you 'correctly' compute the stateroot on an invalid block? You can only do that if you know exactly what error you want to find, and exactly how that erroneous case works. 

A statetest doesn't have to fail, if the stateroot is correct. Rejected tx is fine

**holiman** 21:00
It's not a failed transaction: it's _invalid_ transactions

**oripomerantz** 21:02
You're right on the terminology, but a transaction with `MaxPriorityFeePerGas > MaxFeePerGas`, for example, is invalid.

**oripomerantz** 21:02
Invalid attempted transactions do not end up in the block, so they don't invalidate it.


### 2021-06-01

**holiman** 05:17
Right. But the resulting block is empty. So the blockchain test is moot.

**holiman** 07:02
Trying to update to the most recent tests now, for geth. Q: `GeneralStateTests/VMTests/vmArithmeticTest/add.json`has a london section. What is the `baseFee` for the block? Is it the initial basefee?

**holiman** 07:34
Now I'm trying e.g. `GeneralStateTests/stExtCodeHash/codeCopyZero.json`. WIth basefee of `0x10`, which I've seen in the retesteth code, I get
```
            state_test.go:100: post state root mismatch: got a7a08073c2056a211a5ccaccd85b9fad63ae25285552b68b2bb2135fbc29b051, want 7cac3ec110fe9591560520cfb18e4c82409b3326be4d48d58058600d0917584e
```

**holiman** 07:40
Ok, the `baseFee`, when not specified, seems to be `0xa`.

**holiman** 09:54
Which is exactly what happened here: https://github.com/ethereum/tests/blob/develop/BlockchainTests/ValidBlocks/bcEIP1559/transFail.json

**oripomerantz** 11:54
In a blockchain test usually blocks have multiple transactions, only some of which are invalid. So there is still a block with transactions.

<@!393119312350543872> , why do we sometimes get "notinit" in the filled JSON? I assume it's a problem with the filler, but do you know why and how to avoid it?

**dimitry8570** 12:00
Yes its an error during test filling. The message is not descriptive again after update

**dimitry8570** 12:01
The default basefee for legacy state tests env section is 0x0a it is stated in release note

**dimitry8570** 12:30
invalid: 1  in test filler means the transaction is checked to be rejected during the test filling. but it does not end up in the result test. 

what martin means here is an invalid RLP calculated on a tool that accept such transaction 
or a ttTransaction test that are not supported

**dimitry8570** 12:33
we can extend the state test to ask the client: 

"Do you reject this tr rlp on this inputs (pre,env) ? " 

the qestion is how can we run it on hive ?

**holiman** 12:40
We don't. We can't. Statetests are the only ones that can catch this.

**holiman** 12:41
No extension needed

**dimitry8570** 12:42
hm we need an extension. state test format assume the transaction is intrinsicly valid

**dimitry8570** 12:45
smth like a field: 
"make sure this is invalid transaction" 
or poststate hash 0

**dimitry8570** 12:54
fixed

**dimitry8570** 13:04
what we can do possibly is in blockchain test format 
when after client has `genesis -> import block 1 -> import block2 ` for example 
we can print all the list of transactions for block3 
and then hive can call send_raw transaction and make sure it is rejected if it is invalid 
eth_sendRawTransaction  should report an invalid transaction rlp right?

**dimitry8570** 13:07
it is the same as saying
`look here we have the pre state of block2  and this transaction t2 on this state is supposed to fail after t1`

**holiman** 13:07
I'm not so sure about that. I'll make one such statetest myself to see how geth behaves with it

**holiman** 13:09
I see it more like, "prestate is X, now (try to) apply tx A, and post-state should (still) be X (becaues the tx could not be applied)" -- if we do it as a statetest

**dimitry8570** 13:09
the thing is in blockchain tests there are already scenarious with invalid transactions. I want to use them too

**dimitry8570** 13:10
and validity of transaction changes depending on previous transactions and blockheader

**dimitry8570** 13:10
when filling a test I check this

**dimitry8570** 13:10
but in filled test there is no information about invalid transactions

**dimitry8570** 13:11
(the t8ntool says "rejected: "index")

**holiman** 13:35
Here's a statetest which rejects the tx but passes in geth (after I added some support for the new fields) : https://gist.github.com/holiman/3980a3e2cf140379cfddaa514221b204

**holiman** 13:36
<@&836981603216654336> <@&595684226221735986> can you also try that test^ -- does it work on your codebases?

**holiman** 13:37
Right. But then you're back at executing the tests via the fillers. And you can only do that on clients which have implemented retesteth support. So the result of the filling, the actual blockchain test artefact, is _not_ an actual test any longer, just a strange empty marker

**holiman** 13:38
So, once again, we _need_ statetests, because they can cover things that blockchain tests cannot. I don't know how many times we need to have this discussion...

**dimitry8570** 13:38
eth_ methods are not supported  on hive?

**holiman** 13:39
Hive can do a lot of things. The consensus-test-runner, which is based on importing rlp blocks, does not have any capability to do that

**dimitry8570** 13:39
there is no difference in state tests to blockchain tests from my point of view. I make state tests the same way I do blockchain tests thats why

**dimitry8570** 13:40
so if we need a custom state test runner then I see no reason why a custom test runner cant do transaction verification in blockchain test as well

**holiman** 13:40
Right, well, if you only use the "blockchainy" aspects of statetests, then you have chosen to ignore the extra dimension of expressability which is inherently only present in statetests, and missing in blockchain tests

**holiman** 13:41
We client devs can use statetests to exchange testcases that define how a client should react, on a given prestate, when applying a given transaction. It's a very well-compartmentalized testcase which has cross-client support, and a long historic usage. All clients have it, and we use it as the basis for fuzzing. It's nothing new

**holiman** 13:42
You may call it a custom test-runner, fair, but it's already supported by _all_ clients natively

**dimitry8570** 13:42
we kind of missing the invalid transaction check on those clients that don't do the filling of blockchain tests.

**dimitry8570** 13:43
I can at least export those fields in blockchain test to let other clients know that there was a transaction rejection check in this block.

**holiman** 13:45
cc <@&652918665943056397> ^

**dimitry8570** 13:46
also want to discuss is it ok to remove transaction from state test  or we need it for human read ?

**holiman** 14:03
I don't understand the question. Remove transaction? That only leaves a prestate and a poststate???

**dimitry8570** 14:04
yes. because there is rawBytes field in the post state

**dimitry8570** 14:04
and it is already signed

**dimitry8570** 14:04
and no need to construct vector and calculate indexes

**holiman** 14:04
Why is it in the poststate??

**dimitry8570** 14:05
```
        "post" : {
            "Berlin" : [
                {
                    "indexes" : {
                        "data" : 0,
                        "gas" : 0,
                        "value" : 0
                    },
                    "hash" : "0x92575ea202220f5f34292941b2ed9d6821c29f221d3ea417682b872d18094c55",
                    "txbytes" : "0x01f8f901800a83061a8094095e7baea6a6c7c4c2dfeb977efac326af552d87830186a000f893f85994095e7baea6a6c7c4c2dfeb977efac326af552d87f842a00000000000000000000000000000000000000000000000000000000000000000a00000000000000000000000000000000000000000000000000000000000000001f794195e7baea6a6c7c4c2dfeb977efac326af552d87e1a0000000000000000000000000000000000000000000000000000000000000000080a011c97e0bb8a356fe4f49b37863d059c6fe8cd3214a6ac06a8387a2f6f0b75f60a0212368a1097da30806edfd13d9c35662e1baee939235eb25de867980bd0eda26",
                    "logs" : "0x1dcc4de8dec75d7aab85b567b6ccd41ad312451b948a7413f0a142fd40d49347"
                },
````

**holiman** 14:05
Ah, I see

**dimitry8570** 14:05
but I assume it might break many executors.

**dimitry8570** 14:06
it kind of handy if devs are only using the filled test they can human read the rlp content

**dimitry8570** 14:06
but again the indexes

**holiman** 14:10
I think we should keep the transaction.

**holiman** 14:10
Geth just looks at the key and converts it to an address, it doesn't actually sign a full transaction and derive the sender

**holiman** 14:10
So theoretically it would be super simple to just have an arbitrary sender which we don't have the key for

**dimitry8570** 14:11
ok. I think now too. to keep it is better. it is not so heavy

**dimitry8570** 14:12
like this in blockchain test 
```
        "blocks" : [
            {
                "chainname" : "default",
                "blocknumber" : "1",
                "uncleHeaders" : [
                ],
                "blockHeader" : {
                    ///header info
                },
                "transactions" : [
                ],
                "sequence" : [
                    {
                        "rawBytes" : "0xf901fb803282c3508080b901ae60056013565b6101918061001d6000396000f35b3360008190555056006001600060e060020a6000350480630a874df61461003a57806341c0e1b514610058578063a02b161e14610066578063dbbdf0831461007757005b610045600435610149565b80600160a060020a031660005260206000f35b610060610161565b60006000f35b6100716004356100d4565b60006000f35b61008560043560243561008b565b60006000f35b600054600160a060020a031632600160a060020a031614156100ac576100b1565b6100d0565b8060018360005260205260406000208190555081600060005260206000a15b5050565b600054600160a060020a031633600160a060020a031614158015610118575033600160a060020a0316600182600052602052604060002054600160a060020a031614155b61012157610126565b610146565b600060018260005260205260406000208190555080600060005260206000a15b50565b60006001826000526020526040600020549050919050565b600054600160a060020a031633600160a060020a0316146101815761018f565b600054600160a060020a0316ff5b561ba04d2aeb53154952b3a3d4718d8a11476c1165f8b53fad1c16e7c27d2a0df29298a0695d3859403ff7ae34072e8f48f29d603aef37fff7d01e55f32de724c9492239",
                        "valid" : "false"
                    }
                ],
                "rlp" : "//rlpinfo"
            },
```

**dimitry8570** 14:12
I can add a new field sequence  with the transaction rawBytes that are being executed on pre state in this block

**dimitry8570** 14:13
look that transactions section is empty as the transaction is expected to fail

**dimitry8570** 14:13
so the block rlp is empty (does not have the transaction)  but manual test runner can still check that it would reject such and rlp from the sequence

**dimitry8570** 14:14
also easier to extract transaction rlps from the block

**dimitry8570** 14:14
downside - more space

**dimitry8570** 14:14
I plan to move LegacyTest folder in a separate repo as it is 300 mb

**dimitry8570** 14:15
and in StateTests we can add in post state a field that says that transaction rawBytes exec on a preState is expected to be rejected

**dimitry8570** 14:15
such as postHash remains of a preState

**holiman** 14:16
Why not just set the poststate to the poststate? Why do you think it needs any change?

**holiman** 14:16
My testcase above shows that it's already working fine

**dimitry8570** 14:17
I think is worth indicating explicitly that a transaction is  expected to be rejected. (the parse is optional)

**holiman** 14:17
> (the parse is optional)
Yeah, then sure, if we can consider it metadata and ignore it


### 2021-06-02

**yperbasis** 07:33
<@!393119312350543872> I'm still experiencing the same https://github.com/ethereum/tests/issues/865 as <@!211091239112671234> in Silkworm even with the latests tests.

**yperbasis** 07:34
And another problem: https://github.com/ethereum/tests/issues/869

**dimitry8570** 08:09
Are you sure the tests on latest develop?

**yperbasis** 08:10
yes, I'm sure

**dimitry8570** 08:14
Whats your commit?

**dimitry8570** 08:16
Ah I see. St eiip2930 is not refilled

**dimitry8570** 08:16
I should add sanity check for london rules

**dimitry8570** 08:17
What about gasLimit errors?

**yperbasis** 08:36
c34cab0b8279671a337c9cd2938f41269b1adc89

**yperbasis** 08:36
let me double check the gasLimit errors

**holiman** 08:45
Geth seems to be having some issues still: 
```
--- FAIL: TestBlockchain (1.07s)
    --- FAIL: TestBlockchain/InvalidBlocks/bcUncleHeaderValidity/gasLimitTooLowExactBound.json (0.05s)
        --- FAIL: TestBlockchain/InvalidBlocks/bcUncleHeaderValidity/gasLimitTooLowExactBound.json/gasLimitTooLowExactBound_London (0.01s)
            block_test.go:51: test without snapshotter failed: block #3 insertion into chain failed: invalid gas limit: have 3141588, want 3144658 +-= 3069
            block_test.go:54: test with snapshotter failed: block #3 insertion into chain failed: invalid gas limit: have 3141588, want 3144658 +-= 3069
    --- FAIL: TestBlockchain/InvalidBlocks/bcEIP1559/gasLimit20m.json (0.01s)
        block_test.go:51: test without snapshotter failed: block #2 insertion into chain failed: invalid gas limit: have 19980469, want 20000000 +-= 19530
        block_test.go:54: test with snapshotter failed: block #2 insertion into chain failed: invalid gas limit: have 19980469, want 20000000 +-= 19530
    --- FAIL: TestBlockchain/InvalidBlocks/bcEIP1559/badBlocks.json (0.01s)
        block_test.go:51: test without snapshotter failed: block #2 insertion into chain failed: invalid gas limit: have 1072693248, want 1073741824 +-= 1048575
        block_test.go:54: test with snapshotter failed: block #2 insertion into chain failed: invalid gas limit: have 1072693248, want 1073741824 +-= 1048575
    --- FAIL: TestBlockchain/InvalidBlocks/bcEIP1559/gasLimit40m.json (0.01s)
        block_test.go:51: test without snapshotter failed: block #2 insertion into chain failed: invalid gas limit: have 39960938, want 40000000 +-= 39061
        block_test.go:54: test with snapshotter failed: block #2 insertion into chain failed: invalid gas limit: have 39960938, want 40000000 +-= 39061
```
The `BerlinToLondonTransition` seems fixed though
Investigating...

**holiman** 08:45
Github seems partially down, hence why I posted here instead of on the ticket

**holiman** 08:46
I think the lower bound is miscalculated by retesteth, it has an off-by-one

**holiman** 08:47
The `block #2 insertion into chain failed: invalid gas limit: have 19980469, want 20000000 +-= 19530` -- so retesteth thinks `19980469` is ok, geth thinks `19980470` is the lowest allowed

**holiman** 08:48
```
>>> 20000000-20000000//1024
19980469
```

**holiman** 08:48
From EIP
```
assert block.gas_limit > parent_gas_limit - parent_gas_limit // 1024, 'invalid block: gas limit decreased too much'
```

**holiman** 08:48
So `block.gas_limit` must be greater than `19980469`

**holiman** 08:49
This logic was changed, as part of https://github.com/ethereum/EIPs/pull/3566

**sunce86.** 10:02
These tests fail on OpenEthereum also.

**dimitry8570** 14:18
Ideally retesteth should not think. The chain logic must be provided by a generating client. 

We have besu but it is slow on support (

**holiman** 14:55
I'm happy to write a block sealer utility program. Need to know the requirements

**dimitry8570** 15:50
that still wont be the actual client implementation

**dimitry8570** 17:47
so basically the gasLimit delta formula check is the same as it was before ?  ---?  <@!211091239112671234>

**dimitry8570** 18:27
this tests are supposed to fail so far: (in BlockchainTests)
```
info: (bcBerlinToLondon/BerlinToLondonTransition_BerlinToLondonAt5, fork: BerlinToLondonAt5, block: 9)
info: (bcEIP1559/badBlocks_London, fork: London, block: 5)
info: (bcEIP1559/gasLimit20m_London, fork: London, block: 2)
info: (bcEIP1559/gasLimit40m_London, fork: London, block: 2)
info: (bcUncleHeaderValidity/gasLimitTooLowExactBound_London, fork: London, block: 2)
```

**dimitry8570** 18:28
now I have expect exception for failing transactions. I can write even better tests with invalid transaction verification.


### 2021-06-03

**holiman** 07:20
Yes, that was the idea with the change, basically

**holiman** 07:22
I meant based on geth, like `evm t8n` which is "statetransition", we could have `evm blockprogression` or something to seal blocks according to certain rules. Given a parent header, etc, spits out the next header

**dimitry8570** 08:59
And chain reorganization?

**dimitry8570** 09:00
If it would use the logic from clients core that what I intended to have in the first place.

If you would need to re implement the whole logic yourself from scratch then no need

**holiman** 12:26
I don't see what chain reorg has to do with anything? Block progressions is: "Given parent `P`, give me a child `C` which has these fields `[ timestamp, stateroot, txRoot ...]`"

**holiman** 12:27
So if you want to manufacture a reorg,then you do "child1 = BlockProgression(P, ..); child2 = BlockProgression(P, ...); child3 = BlockProgression( child1, ...), ... " and build up the chain blocks you want

**holiman** 12:28
But yes, I mean the core logic of doing that is fairly small, and once you've implemented it in retesteth it shouldn't change a lot


### 2021-06-05

**dimitry8570** 22:21
https://github.com/ethereum/tests/releases/tag/9.0.1


### 2021-06-07

**yperbasis** 08:01
<@!393119312350543872> Works fine for Silkworm, thanks a lot!

**mariusvanderwijden** 10:05
<@!393119312350543872> I want to change the prestate of  a couple of state tests. Is there a script/utility to automatically create the poststates of existing test after you modified the prestate?

**dimitry8570** 10:18
https://github.com/ethereum/retesteth/

**holiman** 17:00
Been fuzzing geth vs <@&836981603216654336> and <@&652918665943056397> . It seems that when basefee is not specified, in london, besu and nethermind assumes a baseFee of `0`. However, when I implemented support for the london statetests, I found that those statetests assume a basefee of `0x10` in genesis, so `0x0a` for the first block. Hence that's what geth uses. So -- how can besu and nethermind pass the statetests if that is not implemented?

**suburbandad_** 17:07
if an initial basefee is not specified and 1559 forkblock is 0, besu assumes 1000000000L.  Is there a different case you are referring to where besu is assuming 0 ?

**suburbandad_** 17:09
we can change the default base fee value, I don't think there is any particular reason for it to be 1 gwei

**timbeiko** 17:13
Doesn't the EIP specify this?
> INITIAL_BASE_FEE = 1000000000

**holiman** 17:25
See here: https://gist.github.com/holiman/13045f0576256a69a6e594f8bb65700c . The `gasPrice` is `1`, so it must be that you're using `0`. And when I set geth to use `0`, I get the same root

**holiman** 17:25
So it's not about a particular forkBlock -- it's simply a statetest on `london` fork.

**holiman** 17:26
And the statetest _should_ IMO explicitly state the basefee, since it's an important part of the context, but ISTR that the ethereum/tests do not all contain a specific `baseFee`.

**holiman** 17:28
https://github.com/ethereum/tests/releases/tag/9.0.0: 

> Treat legacy blockheader as 1559 with baseFee 10 on London

**suburbandad_** 17:35
are you running the state tests against besu with retesteth? or hive?  or?

All of the London state tests, when run via retesteth against besu are specifying baseFee via test_setChainParams rpc - presumably due to the default you linked

**suburbandad_** 17:38
I haven't looked at hive for reference testing yet, but I did just see this comment from lightclient regarding it:
https://github.com/ethereum/eth1.0-specs/issues/208#issuecomment-855921337

**dimitry8570** 17:43
That's due to formula not allowing base fee to drop below 7.
Could update all tests to have baseFee explicitly written in env section, but then on legacy network ignore it

**holiman** 17:43
I'm using the `evmtool` that I get from `/gradlew --parallel ethereum:evmtool:installDist`

**dimitry8570** 17:43
Also is basefee < 7 illigal?

**holiman** 17:44
I'm not sure if it's illegal -- it doesn't explicitly say so. It cannot ever go below 7 though, and it could not ever go up again from that

**holiman** 17:44
Theoretically, a basefee of `0` should be "legal", but it would be stuck at `0` forever

**dimitry8570** 17:53
So to stay safe  I put number 10. As it looks like it might get illegal  if basefee < 10 just like contracts sending transactions

**holiman** 18:03
yeah 10 was a sane choice, I have nothing against that, really (but it would be even nicer if it was explicitly stated in the env)

**dimitry8570** 18:16
That would require all test files update

**suburbandad_** 18:32
I can confirm, the besu evmtool has no treatment for initial basefee at all.  This is an oversight.  Is there consensus that we should default basefee to some value (0x10 or 1gwei or x) when the base fee is otherwise unspecified?

**holiman** 19:04
Well, it should behave like whatever your normal statetest executor does (do you have one?)


### 2021-06-08

**sky.cactus** 00:29
We fixed the problem where it would get stuck below 7 I believe.  You are correct it can't cross below 7, but just as a side effect, not as an intended function.

**sky.cactus** 00:30
I'm a fan of testing behavior below 7, just for thoroughness and ensuring consensus, even though it isn't reachable in production.

**sky.cactus** 00:30
e.g., set to 0, make sure it walks up from there.

**marekm3498** 08:14
We hardcoded the base Fee for state tests, but I think it will be worth reading it from the env section like <@!393119312350543872> wrote.

**holiman** 08:22
But then I guess you only hardcoded it in one state-test path, not the other? Because when I run them through nethtest, it uses `0`


### 2021-06-09

**mariusvanderwijden** 12:05
QQ about test generation. I'm working on updating the tests to not use a sender with code anymore.
After modifying the sender code I run the `--filltests` command. The tests however still fails and the post hashes in the filled tests do not update.
Is there a command to automatically update the post roots or do I need to manually compute it somehow?

**mariusvanderwijden** 12:08
That's my diff for example 
```diff
diff --git a/src/GeneralStateTestsFiller/stReturnDataTest/returndatacopy_after_failing_callcodeFiller.json b/src/GeneralStateTestsFiller/stReturnDataTest/returndatacopy_after_failing_callcodeFiller.json
index 8b83a0e7a0..b6b65f7beb 100644
--- a/src/GeneralStateTestsFiller/stReturnDataTest/returndatacopy_after_failing_callcodeFiller.json
+++ b/src/GeneralStateTestsFiller/stReturnDataTest/returndatacopy_after_failing_callcodeFiller.json
@@ -17,18 +17,25 @@
             },
             "0x1000000000000000000000000000000000000001": {
                 "balance" : "0x00",
-                "code": "{  (CALLCODE 0 0xa94f5374fce5edbc8e2a8697c15331677e6ebf0b 0 0 0 0 0) (RETURNDATACOPY 0x0 0x0 32) (SSTORE 0 (MLOAD 0))}",
+                "code": "{  (CALLCODE 0 0x1000000000000000000000000000000000000002 0 0 0 0 0) (RETURNDATACOPY 0x0 0x0 32) (SSTORE 0 (MLOAD 0))}",
                 "nonce" : "0x00",
                 "storage" : {
                     "0x00" : "0xffffffffffff"
                 }
             },
-            "0xa94f5374fce5edbc8e2a8697c15331677e6ebf0b" : {
+            "0x1000000000000000000000000000000000000002" : {
                 "balance" : "0x6400000000",
                 "code" : ":raw 0xfd",
                 "nonce" : "0x00",
                 "storage" : {
                 }
+            },
+            "0xa94f5374fce5edbc8e2a8697c15331677e6ebf0b" : {
+                "balance" : "0x6400000000",
+                "code" : "",
+                "nonce" : "0x00",
+                "storage" : {
+                }
             }
         },
         "expect": [
```

**marekm3498** 12:28
Could/should we add TxType to test cases? For example here: https://github.com/ethereum/tests/blob/eip1559-state-test/GeneralStateTests/stEIP1559/lowFeeCap.json#L54


### 2021-06-10

**holiman** 09:41
<@&836981603216654336> ptal: https://gist.github.com/holiman/2f1f328906ffbafcb332d6184cf4b2e2

**holiman** 09:56
Yeah besu doesn't take `currentBaseFee`, but just uses `0` regardless

**holiman** 09:58
Nethermind acccepts `currentBaseFee` on state tests (as geth does too)

**matkt0** 10:16
We created a PR to manage the currentBaseFee https://github.com/hyperledger/besu/pull/2399. It will be asap on master


### 2021-06-12

**dimitry8570** 20:33
https://github.com/ethereum/tests/releases/tag/9.0.2


### 2021-06-14

**holiman** 06:49
> Rename baseFee to baseFeePerGas

Why? Was there any discussion preceding this? It seems blatantly wrong to me

**sky.cactus** 06:50
I agree that we haven't discussed it or included it in previous renamings, though I *do* like `baseFeePerGas` better (because I like being explicit and including units in variable names to avoid confusion to future developers).

**sky.cactus** 06:51
However, since we *haven't* discussed it previously we should either have that discussion or stick with the current name being used everywhere I think.

**holiman** 06:52
Actually, I withdraw my complaint, because the eip does say `base_fee_per_gas` in the block description. I thought it didn't

**sky.cactus** 06:52
Oh, huh.  I must be mis-remembering.

**dimitry8570** 07:07
The rename is because of the spec https://github.com/ethereum/eth1.0-specs/blob/master/json-rpc/spec.json#L1489-L1492

**dimitry8570** 07:09
Besu works through json rpc

**holiman** 12:02
How about statetests, they have `currentBaseFee` -- is that also changed to `currentBaseFeePerGas`? <@!393119312350543872>

**dimitry8570** 12:03
No. Since that is a state test format it is not changed

**holiman** 12:04
Ok

**timbeiko** 15:06
FWIW, we agreed to use `baseFeePerGas` in JSON RPC, as well as the other terms from the EIP. I'm not sure how tests and JSON RPC interact though 😅

**dimitry8570** 23:23
There is retesteth  + rpc that runs tests using standard rpc and a couple test_ methods


### 2021-06-19

**signalone** 10:50
Morning - First time caller here. I've been using Eth for years. Are there projects running at the moment around how best to test Eth1 & 2? I maybe able to get get involved and help. If anybody can point me to material that would be great. I'm involved in advanced distributed simulation testing.

**mariusvanderwijden** 11:56
<@!797048357176475667> Check out Hive (https://github.com/ethereum/hive) it runs a set of synchronization tests between different eth1 clients

**signalone** 11:57
Thank you!


### 2021-06-22

**dimitry8570** 07:39
https://hivetests.ethdevops.io/

**dimitry8570** 07:40
And here the eth1 protocol tests we have
https://ethereum-tests.readthedocs.io/en/latest/


### 2021-07-02

**dimitry8570** 10:47
https://github.com/ethereum/tests/releases/tag/9.0.3


### 2021-07-13

**robocopsgonemad3303** 19:14
i'm running hive locally against a snapshot build of besu, and i'd like to attach  a remote debugger to it. Can anyone point a dev who doesn't know go to where I could tell hive to publish the exposed ports defined in the client Dockerfile?


### 2021-07-17

**holiman** 09:13
Perhaps it's best to file a ticket on the hive repo


### 2021-07-27

**dimitry8570** 09:13
https://github.com/ethereum/tests/releases/tag/9.0.4


### 2021-08-06

**dimitry8570** 14:17
https://github.com/ethereum/retesteth/releases/tag/v0.1.2-london


### 2021-08-22

**dimitry8570** 21:46
https://github.com/ethereum/tests/releases/tag/9.0.5


### 2021-09-01

**dimitry8570** 18:20
Introduce new ttTransaction tests. Any comments?
https://github.com/ethereum/tests/pull/936/files


### 2021-09-03

**allenhan2231** 10:09
how to get the number of nodes in P2P network.

**norswap** 14:45
the diff is taking too long to generate on github for me

**dimitry8570** 15:24
Sorry I overwrote that commit

**dimitry8570** 15:30
Fixed

**norswap** 15:59
the exception expectations are nice 👍


### 2021-09-07

**robetorobatox186** 22:55
Hello, I wanted to know what tests etherium performs to the code, for example, check that the transactions function, simulate faulty nodes to verify the fault tolerance of the network, perform the tests on the blockchains that connect, if you can advise me with that


### 2021-09-08

**mariusvanderwijden** 06:18
Pretty much all of that. We have sync test which check that one node can sync from another, transaction tests that execute different transactions/smart contracts, devp2p tests that test the networking layer. These tests are executed on each new version of the different clients, see https://github.com/ethereum/hive Additionally each client team writes their own tests for their own implementation

**robetorobatox186** 14:24
and a blockchain that is connected to etherium (example polygon) has access to them?

**mariusvanderwijden** 14:48
Polygon is not part of hive testing.

**robetorobatox186** 14:49
i.e. polygon must have its own tests

**m0_ox** 18:08
<@!393119312350543872> I wanted to touch base on a test case that would possibly be good to add (or one that we may be missing 🤔) that came up recently for `py-evm`. Any chance you can ping me when you're available?

**dimitry8570** 18:59
Oris guides would be a good start

**dimitry8570** 18:59
http://ethereum-tests.readthedocs.io/

**m0_ox** 19:25
great thank you

**john_89** 19:39
I posted a question in the education room. I do not know if that is a proper room. Too many of them here.

**m0_ox** 19:43
Seems like the test case I was inquiring about was already created as an issue 👍


### 2021-09-15

**dimitry8570** 18:51
https://github.com/ethereum/retesteth/releases/tag/v0.2.0-memory

**dimitry8570** 19:35
https://github.com/ethereum/tests/releases/tag/v10.0


### 2021-10-05

**vitruvius3233** 03:57
hi - does anyone have Rinkeby ETH they could send? Would appreciate it!

0xcfb3d2d0125013410D14ED2A58657134fEd62B1c

**sabnock** 04:13
Isn't it possible to just do the tweet thing to get rinkeby eth?

**sabnock** 04:15
I believe it's this? https://faucet.rinkeby.io

**okaytanvir** 05:55
Hi I'm Taseen, I am new to blockchain and i've been trying out ethers and web3 library lately. Both provides function to sign transactions but don't if I am doing something wrong, I ALWAYS END UP GETTING AN ERROR. Can anyone help me getting the hold of signers and how to sign a transaction with using account's private key? I am really noob at it and any suggestions are welcome :"""D

**caseygardiner** 06:03
Unfortunately, this discord server is not for support questions. Feel free to join the Ethereum.org discord and ask your questions there. https://discord.com/invite/CetY6Y4

**sabnock** 08:38
<@!520549592442601492> Ethereum Stack Exchange is also a good place to ask those questions.

**vitruvius3233** 16:45
I tried it - it didn't work unfortunately. I couldn't find any other faucets. And I need Rinkeby specifically. It's a little bit ironic that finding testnet ETH is harder than mainnet ETH lol

**sabnock** 16:49
In any case, the Ethereum.org or CryptoDevs servers are probably more appropriate for your issue.


### 2021-10-14

**Deleted User** 09:14
Hey everyone, I'm trying to setup a node on ropsten to test some mining (so I can't use any of the other testnets), but I seem to be on the wrong chain so I can't really confirm any of my tests
My node's height : `11'219'041`
Etherscan's ropsten height : `11'226'546`
Does anyone have any node I could connect to in order to be on the correct chain ? 
Also, here's how I start my node
```bash
docker run \
    ...
    -d ethereum/client-go:v1.10.9 \
    --ropsten \
    --syncmode=full \
    --port $P2P_PORT \
    --nousb \
    --allow-insecure-unlock \
    --http \
    --http.addr 0.0.0.0 \
    --http.port $RPC_PORT \
    --maxpeers 256 \
    --cache 2048 \
    --mine \
    --miner.threads 0 \
    --miner.etherbase 0x0c91BD44EA7877Af95eE905342B9B88F4FFF961c \
    --miner.recommit "5s" \
    --miner.extradata "ropsten" \
```


### 2021-10-23

**dimitry8570** 14:12
https://github.com/ethereum/tests/releases/tag/v10.1


### 2021-10-28

**antazoey** 14:34
Does anyone know how I can observe the `genesis.json` file that gets used when doing `geth --dev`?

**mariusvanderwijden** 15:05
Geth doesn't use a genesis file when running `--dev`, we will create a new, different, genesis on every execution

**antazoey** 15:16
What happens when you use a genesis file with `geth --dev`? Do things get wonky then?

**antazoey** 15:18
I was thinking that if I want to use a genesis file, I need to some how mimic the other attributes of that genesis that geth dev does otherwise... Also, I don't need to use get `geth --dev` but then I would need to do the same thing manually, deleting and recreating the blockchain every time


### 2021-10-29

**lightclient** 19:05
Is there a reason `evm t8n` doesn't return a block hash?

**lightclient** 19:05
cc <@!211091239112671234>

**lightclient** 19:07
Since hive relies on the blockchain test format which specifies an expected `head` block, a test generator would need to be able to interpret the output from hive and calculate a hash?

**holiman** 20:53
Well, it's not a block builder tool, it's meant to help with state transition. That said, I guess it could output a header hash... But it'd have to know the uncles too, so it's not for free


### 2021-10-30

**lightclient** 04:02
I guess it feels a little awkward to me that `t8n` is able to do almost everything for test filling, but then the test filling application needs to be able to interpret it's result, construct a header and calculate it's hash to fill a test. What are your thoughts? Maybe that is how it should be?


### 2021-11-01

**antazoey** 14:04
`admin.nodeInfo` basically was what I needed...... I just didn't know it existed.


### 2021-11-05

**muddlebee** 03:49
https://github.com/ethereum/hive/issues/484

**muddlebee** 03:50
https://hivetests.ethdevops.io/ is down  👀  anyone looking into this?


### 2021-11-18

**dimitry8570** 11:47
https://github.com/ethereum/tests/releases/tag/v10.2


### 2021-11-27

**dimitry8570** 19:04
https://github.com/ethereum/retesteth/releases/tag/v0.2.1-difficulty


### 2021-11-29

**derekdatanexus** 14:06
Looking forward to helping on this 😎👍


### 2021-11-30

**chfast** 17:12
In state tests, is there a way to specify expected "output"? The bytes EVM returns.


### 2021-12-02

**chrishobcroft** 15:53
Hi folks, testing geth + teku as part of <#753271902520213625>TheMerge, nice to see you all 🙂

**chrishobcroft** 17:04
So, I'm enjoying running devnet-2.

I'm managing to be able to get transactions included via MetaMask when only running the EL, without running the CL. I understand that this is because the EL "optimistically syncs forward (without setting head)" and that "in the future [I] would need a CL client".

Which brings me to the question: is there a risk that some people who currently run e.g. geth, for their application, may believe that they are "merge-ready", when in fact they aren't? How can we make it easy for people to validate their "merge-readiness"?

**timbeiko** 19:23
<@!365524730628931598> it's a bit confusing, but there is a <#910910348922589184> channel under "Merge" as well where most if this discussion is taking place 🙂


### 2021-12-08

**chfast** 09:23
<@!393119312350543872> I'm using retesteth to generate custom set of state tests? Is there a way not to be fixed to predefined dir structure? `stExample`, `stAttackTest`, etc?

**dimitry8570** 14:16
https://ethereum-tests.readthedocs.io/en/latest/retesteth-ref.html?highlight=testfile#setting-the-test-suite-and-test

**dimitry8570** 14:16
There is an option --testfile

**dimitry8570** 15:25
But thats only 1 file

**dimitry8570** 15:26
Since we use boost, the test folders are hardcoded

**chfast** 18:05
So `-t GeneralStateTests -- --filltests --testfile mytestFiller.yml`?

**chfast** 18:22
Ok, I have found an example so I will try to use it. Single file is fine because I'm using Makefile for it anyway.


### 2021-12-09

**dimitry8570** 08:55
Yes

**chfast** 09:18
For reference, I used it like this and it works: https://github.com/ipsilon/evm-benchmarks/blob/main/Makefile#L50

**chfast** 09:18
The repo has EVM benchmarsk in State Transition Test format

**dimitry8570** 10:05
Please ping me if you find any bugs


### 2021-12-11

**dreezy1010** 12:49
Does anyone know where can i get Rinkeyby ETH?


### 2021-12-13

**chfast** 13:32
This is a feature I really need: https://github.com/ethereum/tests/issues/998. Would be nice to get any response.

**lightclient** 16:46
<@!425274498732916736> I think the issue with having this in `t8n` is that `output` is only a concept at the tx level while `t8n` operates at the block level

**lightclient** 16:49
We could possibly add it to the tx receipt though as an extra value?


### 2021-12-15

**chfast** 13:35
I'm not sure about `t8n` tools capabilities and design, but State Transition tests are designed around a single transaction which modifies predefined State. The transaction output is not recorded by blokchain and manifest nowhere in the state (even tx receipt discards it) so this is not very "pure". But on the other hand in the State Transition tests we record some other transaction-specific information like error code or even revert message (which technically is the tx output recorded only in case of "revert" error code).

**chfast** 14:03
I did some research on `t8n` in geth and it would be difficult to add output to tx receipts...

**lightclient** 15:06
What did you find that would make it difficult? I was looking yesterday and it seemed you could make another type `ReceiptWithOutput` in the `t8n` tool and serialize that?

**lightclient** 15:10
As far as I understand it, the state transition tests are deprecated and just simplified formats for single block blockchain tests

**chfast** 15:34
Mostly this. The tool is using API that outputs `Receipt` which does not have the output and is consensus-critical type. So modifying or replacing it may be a stretch.

**chfast** 15:35
For me these are the only consensus tests I will be ever able to consume.

**lightclient** 15:35
But you can create a wrapper type in `t8n` and just accumulate them together with the receipts, no?

**chfast** 15:39
The full store is that I have internal format for EVM benchmarks where expected output was specified to check if you are actually benchmarking a "correct" EVM. Then I converted the benchmarks to State Transition format where output is missing. So to keep status quo for evmone it would be nice to include output in the State Transition files. But this is not critical as I plan to implement State Transition test runner for evmone.

**chfast** 15:39
So this is just "nice to have".

**lightclient** 15:42
I can try to make a PR that adds output to the receipt, that would allow retesteth to expose it. Would that solve your current issue?

**chfast** 15:43
Sure. But don't spend too much time on it.

**chfast** 15:44
I can live without it


### 2021-12-18

**dimitry8570** 19:35
<@425274498732916736> 
T8n tool can have output for the transactions. 
But output per transaction we will not be able to check when running tests on hive I think.


### 2022-01-09

**dimitry8570** 12:46
https://github.com/ethereum/tests/releases/tag/v10.3

**laura.palmer** 14:48
https://faucet.rinkeby.io/


### 2022-02-02

**Deleted User** 07:58
<@&595685821026271242>


### 2022-02-24

**swinecoder** 01:30
Would anyone be able to explain the following error for unit testing? I am trying to assert on a reverted transaction due to an error resonse 
but I get and RPC error for some reason, I am using hardhat with ethers.js

//contract snippet
```
require(preSaleIsActive, "presale must be active to mint nft");
```

//test case
```
  it("Should not allow minting before presale", async function () {
    await contract.flipPreSale();
    await expectRevert(contract.mintNFTPreSale("1", { value: price }), "Shoul");
  });
```

//error
```
     Error: Invalid JSON RPC response: ""
      at Object.InvalidResponse (node_modules\@openzeppelin\test-helpers\node_modules\web3-core-helpers\lib\errors.js:43:16)
      at XMLHttpRequest.request.onreadystatechange (node_modules\@openzeppelin\test-helpers\node_modules\web3-providers-http\lib\index.js:95:32)
      at XMLHttpRequestEventTarget.dispatchEvent (node_modules\xhr2-cookies\xml-http-request-event-target.ts:44:13)
      at XMLHttpRequest._setReadyState (node_modules\xhr2-cookies\xml-http-request.ts:219:8)
```

**abcoathup** 01:37
This server is for ETH R&D.  You could try asking in CryptoDevs discord: https://discord.gg/5W5tVb3


### 2022-03-08

**adria0** 12:58
Hey <@!393119312350543872>, I'm checking the tests, and I cannot see how do you encode the function call signatures, for instance here https://github.com/ethereum/tests/blob/0e8d25bb613cab7f9e99430f970e1e6cbffdbf1a/src/GeneralStateTestsFiller/VMTests/vmArithmeticTest/addFiller.yml#L103 you define the `- :label add_1_neg1    :abi f(uint) 4`  but when the test is generated in  https://github.com/ethereum/tests/blob/0e8d25bb613cab7f9e99430f970e1e6cbffdbf1a/GeneralStateTests/VMTests/vmArithmeticTest/add.json#L244 I see that the function signature is `693c6139` , but if I try to encode with remix it says that is `"b3de648b": "f(uint256)"`.

Any tricky thing here?

**dimitry8570** 13:07
Uint vs uint256?

**adria0** 13:54
AFAIK `uint` is just an alias of `uint256` , so `:abi f(uint) 4`  should be transformed into `:abi f(uint256) 4`


### 2022-03-10

**dimitry8570** 22:42
Does solidity doc says anything about that. The encoding seems to work properly in the tests


### 2022-03-23

**chfast** 08:13
In state tests, is coinbase balance increased due to transaction processing?

**chfast** 09:23
The transactions in state tests have "gas price" only. Does it mean they work like legacy transactions if EIP-1559 is considered?

**chfast** 09:25
It is not documented how `BLOCKHASH` works in state tests. Do I remember we should use some pre-defined sequence of hashes?

**mariusvanderwijden** 09:43
Blockhash returns keccak(blocknumber) for -256-current blocknumber to currentbn, 0 otherwise afair


### 2022-03-28

**chfast** 16:58
I'm really confused by `"accessLists"` Why is this an array of arrays? Does this top-level array should match the `"data"` array?

**hanniabu** 20:17
Anyone know of a working faucet for rinkby and ropsten? Or if you have a surplus I would appreciate the donation 0xcB96662fe6D1923D1EaFA4C96788Dac04BC75eaf

**hanniabu** 20:23
Thanks Tim!

**hanniabu** 20:43
Hmm, I've never seen this happen before. I received Ropsten ETH, MetaMask showed a balance, and now it's not there. Etherscan shows 0 balance and no transactions.
<https://ropsten.etherscan.io/address/0xcb96662fe6d1923d1eafa4c96788dac04bc75eaf>
[attachment: Screen_Shot_2022-03-28_at_4.41.41_PM.png]

**hanniabu** 20:43
Thoughts?

**hanniabu** 20:49
Maybe there was a re-org? Did the chain rug me? 😅

**hanniabu** 20:51
Looks like an etherscan issue, I have it again 😂

**timbeiko** 21:08
I think this might have been re-orged, yes, as my txn is now pending again

**timbeiko** 21:09
Re-submitted with a different gas price, and I think it's included in the canonical chain now <@!373406915696394242>


### 2022-03-29

**yperbasis** 11:00
accessLists is an array of arrays because you can specify multiple accounts, and for each account you can specify multiple storage. Thus 2D. See https://eips.ethereum.org/EIPS/eip-2930#specification

**chfast** 11:03
That's clear, but there is one additional top-level array of these.

**chfast** 11:09
It is also unclear if access list should be ignored or used before London.


### 2022-03-31

**chfast** 10:18
<@!393119312350543872>?

**dimitry8570** 10:35
[attachment: Screenshot_20220331-123756_Chrome.jpg]

**dimitry8570** 10:35
Here is how accessList is defined

**dimitry8570** 10:36
You can use it on any fork. The transaction must be rejected by the generation client if its not of a supported type on that fork

**chfast** 10:37
I.e. a tx with access list should be rejected in Berlin? (access list added in London)

**dimitry8570** 10:47
Eip1559 tr added in london. Should be rejected in berlin

**dimitry8570** 10:47
Access list tr should work in berlin

**chfast** 11:38
This is confusing. In state tests there is no "eip1559 tr" because they are already decoded. Looks like a tr with access list work in Berlin.

**dimitry8570** 11:39
Eip1559 tr that has miner tip, and basefee

**dimitry8570** 11:40
[attachment: Screenshot_20220331-134332_Chrome.jpg]

**chfast** 11:42
Ok, I see. So a tx with `"maxFeePerGas"` should be rejected in Berlin but a tx with `"accessLists"` should be processed in Berlin although both features were introduced after Berlin.

**dimitry8570** 11:43
Yes. Access list only was ibtroduced in Berlin

**dimitry8570** 11:43
Type 0x1

**chfast** 11:44
It makes sense now 🙂 sorry

**chfast** 11:44
Should a tx with `"accessLists"` be also rejected before Berlin?

**dimitry8570** 11:44
Yes

**chfast** 13:36
<@!393119312350543872> How is chainId defined in state tests?

**dimitry8570** 13:39
No. It's defined in client generating the tests config

**dimitry8570** 13:40
(On develop branch)

**chfast** 13:42
So it is always 1?

**dimitry8570** 20:48
Yes


### 2022-04-08

**marcuswentz** 18:08
How are new test directories used in a suite? ​I compiled the test in a new folder "stMathAndTransfer" in suite "GeneralStateTests".
However, I keep getting "Error: 'GeneralStateTests/stMathAndTransfer' suite not found!"
I moved the test to another existing folder (stExample and stAttackTest) and that runs with no errors.
I ran the entire 'GeneralStateTests' suite and it says that the new folder is unused. If I delete the output folder for "stExample" then run a test from src it will generate the output folder and JSON file as well.


### 2022-04-10

**dimitry8570** 11:39
The state suites folders are hardcoded, I am adding a cmd option to run tests from a custom folder.


### 2022-04-18

**childheart_** 18:25
<@373406915696394242>https://rinkeby.etherscan.io/tx/0xa83e8cdd3951cecbb7fa030e3dc8b85d24061989e3a8d8583411b71a9cae35f3  I give rinkeby, I hope it can help you

**hanniabu** 18:27
Huge help, thank you! I actually don't need *that* much, so I'll send some back to be shared with others

**childheart_** 18:28
I am very confused about Goerli, it is very difficult to obtain, I hope some gentlemen can help me 0x9983Ed84a37FAe6C31039684F6Dd0D56eAbB0344

**childheart_** 18:29
RopstenWhat do you need, I think I might be able to help you a little bit

**hanniabu** 18:29
I don't have much but I can spare some

**hanniabu** 18:30
Ropsten I'm more than good on now

**childheart_** 18:31
ok sir

**hanniabu** 18:32
both in transit

**hanniabu** 18:32
12 rinkby and 2 goerli coming your way

**childheart_** 18:32
thanks

**hanniabu** 18:33
no no, thank you, rinkby has become very difficult to come by


### 2022-04-24

**chfast** 13:52
The state tests seems to have very little of older revisions (before Istanbul). Are older tests available anywhere?

**dimitry8570** 21:39
Its moved to https://github.com/ethereum/legacytests

**dimitry8570** 21:40
As a submodule. So not to download each time if you need the recent develop repo


### 2022-04-25

**patz3r.me** 01:56
Something up with Görli?
[attachment: unknown.png]

**chfast** 09:56
thanks. to be clear, they are not going to be ever updated? I wander if I should also build tool for loading these.

**dimitry8570** 09:59
The idea is yes not to update those. Why you build a tool to load those?

**chfast** 10:01
I build a tool to execute "main" state tests. But it looks the coverage for older hard forks may be lacking. We will see when I'm finished.

**dimitry8570** 11:38
if you make t8n tool style tool, I would be able to generate tests using your vm with retesteth

**dimitry8570** 11:39
https://ethereum-tests.readthedocs.io/en/latest/t8ntool-ref.html

**dimitry8570** 11:39
the RPC also works 
https://ethereum-tests.readthedocs.io/en/latest/rpc-ref.html

**dimitry8570** 11:43
Also using this approach + retesteth relieve you of parsing the tests.


### 2022-04-26

**0xdozer** 17:37
can anyone spare some rinkeby eth to 0xa3F3b47372193Eb033730F5B9a359E600DaB2A68?  appreciate it!


### 2022-04-29

**chfast** 13:47
Did you intend to remove state tests using `BLOCKHASH`? Because there is exactly single test using it: `stRandom.randomStatetest101`.


### 2022-04-30

**chfast** 17:49
How is the "logs" hash computed?

> log hash of the transaction logs

**mariusvanderwijden** 17:55
>         LogsHash:    rlpHash(statedb.Logs()),

**mariusvanderwijden** 17:56
https://github.com/ethereum/go-ethereum/blob/master/cmd/evm/internal/t8ntool/execution.go#L262

**chfast** 20:01
Do you have a pointer how to rlp-serialize a log?

**dimitry8570** 21:34
This field is used only in geth.

**dimitry8570** 21:34
See geth codebase. But it is not required to generate/pass the test

**dimitry8570** 21:36
Yes. It shouldn't be there since blockhash in state test is ambiguous. This one must've stayed because it's in bytecode


### 2022-05-04

**childheart_** 20:57
<@870102610101829642>your address is wrong

**0xdozer** 23:20
hm?  can also do this one 0x465143803436c21C29dB6f1b50F4e9CCd89d0d47


### 2022-05-09

**fab_10** 13:13
anyone knows what's happening on Goerli? it seems that no blocks have been produced in the last 40mins


### 2022-05-17

**dimitry8570** 20:29
@everyone 
We have evm state tests regenerated using PoS rules:

https://github.com/ethereum/tests/pull/1030

Need to double check everything.


### 2022-05-18

**dimitry8570** 08:52
https://github.com/ethereum/tests/releases/tag/v10.4


### 2022-05-19

**timbeiko** 17:29
<@756205719841144965> let me DM you

**pengineering** 17:46
Thank you!


### 2022-05-30

**yperbasis** 10:58
A question about `ttEIP1559/maxPriorityFeePerGass32BytesValue.json`. Transactions themselves don't carry base fee, so what `base_fee` value should we use in tests?

**yperbasis** 10:59
INITIAL_BASE_FEE = 1000000000 from EIP-1559?

**dimitry8570** 11:09
That's unit tests for transaction structure

**yperbasis** 11:10
Yes, and it expects 1559PriorityFeeGreaterThanBaseFee

**yperbasis** 11:10
exception

**dimitry8570** 11:10
You just check the field is within allowed interval

**dimitry8570** 11:14
There value is 2××256

**dimitry8570** 11:18
Its out of range

**dimitry8570** 11:19
The exception name as geth returns, your client can have different exception depending on the check order, but usually should be the same type of exception


### 2022-06-02

**cheerful_piglet_95568** 16:52
Hi team, Does the below status means that the node is fully synced or that it stopped syncing due to some issue?

geth attach http://127.0.0.1:8545/
Welcome to the Geth JavaScript console!

instance: Geth/v1.10.18-stable-de23cf91/linux-amd64/go1.16.8
at block: 0 (Thu Jan 01 1970 00:00:00 GMT+0000 (UTC))
 modules: debug:1.0 eth:1.0 net:1.0 rpc:1.0 web3:1.0

To exit, press ctrl-d or type exit
eth.syncing
false

**cheerful_piglet_95568** 18:15
Upon starting the geth client for ropsten, I see the below messages and then a constant WARN messages for chain not synced beyond EIP. It doesnt look like it is syncing. Any help in addressing this is appreciated.

WARN [06-02|14:51:13.246] Served eth_chainId                       conn=172.19.0.4:48648 reqid=1 duration="17.104µs" err="chain not synced beyond EIP-155 replay-protection fork block
INFO [06-02|14:51:11.799] Persisted the clean trie cache           path=/data/goethereum/geth/triecache elapsed=19.259ms
INFO [06-02|14:51:11.780] Regenerated local transaction journal    transactions=0 accounts=0
INFO [06-02|14:50:48.923] Writing clean trie cache to disk         path=/data/goethereum/geth/triecache threads=1
[attachment: unknown.png]


### 2022-06-08

**kevin.k1502** 16:37
Periodically seeing this error in post-merge beacon chain client.  Lighthouse - Geth.
[attachment: Screenshot_from_2022-06-08_09-34-47.png]


### 2022-06-09

**dimitry8570** 20:00
blockchain transition tests for Merge, check that it is correct 
https://github.com/ethereum/tests/pull/1019


### 2022-06-12

**0xblacktemplar** 09:39
hey everyone, whats the best way to get 32 Sep in the Sepolia testnet to be ready for testing the upcoming merge? The faucets I know only hand out small amounts, is the only way mining myself?

**jgm** 09:45
Sepolia is a permissioned network, you won't be able to run a validator on it.  You should run a validator on prater instead for testing the merge.

**0xblacktemplar** 09:52
ok thank you for the info 🙂


### 2022-06-19

**dimitry8570** 21:31
https://github.com/ethereum/tests/pull/1043


### 2022-06-25

**kaykay0403** 06:27
Any idea what happens to the node running parity open ethereum client during gray glacier ?

**mariusvanderwijden** 18:14
It will fork off and stay on a chain that will not progress


### 2022-06-30

**chfast** 00:21
Where am I suppose to get the lllc compiler?

**lightclient** 06:49
I think here? https://github.com/winsvega/solidity

**chfast** 12:48
uff, I had to patch boost to build this

**chfast** 12:48
I created a test with `retesteth --clients t8ntool` but then the `evm statetest` does not pass the test. https://github.com/ethereum/tests/pull/1051


### 2022-07-06

**samwilsn** 14:17
I'm trying to use the Retesteth WEB interface to get a trace for a test, but I'm getting an error:

http://retesteth.ethdevops.io/web/index.php?gtests=stReturnDataTest&singletest=modexp_modsize0_returndatasize&clients=t8ntool&snetwork=Berlin&vmtrace=vmtrace&verbosity=none&trd=&trg=&trv=

```
Error: DebugVMTrace parse error: VMLogRecord parse error: Error in DataObject: 
 key: '' type: 'object'
 assert: count(_key) _key=error (DataObject::atKey)
{
    "pc" : 0,
    "op" : 54,
    "gas" : "0x3b9a7640",
    "gasCost" : "0x2",
    "memSize" : 0,
    "stack" : [
    ],
    "depth" : 1,
    "refund" : 0,
    "opName" : "CALLDATASIZE"
}
```

Halp?


### 2022-07-09

**dimitry8570** 16:53
Fixed

**dimitry8570** 16:54
Plese mention me in this channel

**dimitry8570** 17:33
You can build docker version

**dimitry8570** 17:35
Ah. Now geth does not report error field.


### 2022-07-13

**dimitry8570** 13:17
https://github.com/ethereum/tests/releases/tag/v11


### 2022-07-14

**hmijail** 07:37
Hi. My team is writing a verified EVM, we can compile it to various languages, and we'd like to test it as any other mainnet client EVM. We thought that the best way to do it would be reusing existing infrastructure: compiling to Go and plugging into Geth's evm runner to run the reference tests, or compiling to Java and plugging into Besu's evmtool, etc.
I've been looking at the reference tests and retesteth, and at how they are used by both clients, and I'm trying to make sense of the panorama. 
Is it accurate to say that retesteth and its RPC are deprecated, and that t8ntool is the way forward for EVM-level testing? I guess this would rather mean going with Geth...

**hmijail** 07:57
Also: while developing our EVM we'll want to see how our results differ from the tests' expected storage, etc, so we can debug more easily; maybe we'll write some additional tests too. But the `expect` fields are present only in the fillers for the reference tests, not in the filled tests; so it looks like we'll have to write a filler, then fill it with a client, then run the test against our EVM. Is that right? Or am I missing some easier option to run the filler directly?

**hmijail** 12:07
Of course, there's also the possibility of ignoring existing clients and infrastructure and just deal with the .json files directly... but that doesn't feel very constructive?

**daniellehrner** 12:13
Lately we have mainly worked with the Hive test harness: https://github.com/ethereum/hive

It contains the reference tests as well (in Hive its called consensus simulator): https://github.com/ethereum/hive/tree/master/simulators/ethereum/consensus

All the Hive test are run regularly and the results can be seen here: https://hivetests.ethdevops.io/

**hmijail** 12:13
<@393119312350543872> I see you addressed very similar questions in this GitHub issue, though that was 18 months ago; and that you have some familiarity with Geth and Besu. Would you have some opinion/recommendation on how to go about testing our EVM?
https://github.com/ethereumjs/ethereumjs-monorepo/issues/954#issuecomment-734423381

**hmijail** 12:17
But Hive runs at the client level, right? If I only have a half-implemented EVM, it's too high level for me

**daniellehrner** 12:19
Yes, you are correct. I thought you wanted to replace the EVM in the different clients. But testing directly against an EVM is not possible with it.

**hmijail** 12:20
at some future point, maybe. But first we need to implement, and test while implementing.

**zsharifian5619** 13:52
I need run #test-beacon (beacon) on some node in my lab and have the view off them or #simulate-beacon-network in as a PC simulator. Of course, I saw the previous messages, but is it possible to give more precise guidance?🙏

**dimitry8570** 14:33
We have transition tool protocol. It is when you export at least some of the evm so we can run tests against it

**dimitry8570** 14:35
Transition tool takes transactions, environment variables (current block number/difficulty/ etc), state1  and then execute transactions to produce state2. This is enough to run the tests. I even implemented blockchain logic, so you don't have to export it

**dimitry8570** 14:38
You do not need expect section to run the test. Your evm must end up in the same post state hash, if not you need to compare vm traces to investigate the issue, using filler as a clue.

Also all the tests are present in blockchain form with post state exported


### 2022-07-15

**hmijail** 00:04
Aha, I only looked at the GeneralStateTests until now because that's what Besu's evmtool supports. The problem with that was that our EVM doesn't implement the tries, so we can't use the post state hash. 
I see now the post state in the BlockchainTests, that's great.

**dimitry8570** 08:45
Besu also supports retesteth via rpc

**hmijail** 09:23
yes, but to use the RPC we would need to be well integrated with Besu before starting to test the EVM itself. Too complicated.

**hmijail** 12:39
Is there a more up-to-date retesteth Docker image? The website has 0.2.0 but looks like there should be a 0.2.2 or something.
Asking because I'm following the "Retesteth in a Docker Container" tutorial, and it fails to run the stExample. It starts with
`WARNING: Test was filled with newer version of retesteth! (test: `22` vs retesteth: `20`) This might cause failures, please update retesteth! `
and then 
`Error: Unexpected field 'solidity' in config: Info _info`

**hmijail** 13:40
I tried rebuilding the Docker image myself, and it fails in a strange way...
`retesteth/CMakeFiles/retesteth.dir/build.make:134: recipe for target 'retesteth/CMakeFiles/retesteth.dir/TestHelper.cpp.o' failed
c++: internal compiler error: Killed (program cc1plus)
Please submit a full bug report,
with preprocessed source if appropriate.
See <file:///usr/share/doc/gcc-7/README.Bugs> for instructions.
make[2]: *** [retesteth/CMakeFiles/retesteth.dir/TestHelper.cpp.o] Error 4
make[2]: *** Waiting for unfinished jobs....`

**hmijail** 14:04
For now I checked out the tests commit tagged 10.2, and that runs as the tutorial expects.


### 2022-07-16

**dimitry8570** 17:12
Check releases. 2.1 docker available

**dimitry8570** 17:13
Also here is the docker nightly build

http://retesteth.ethdevops.io/dretesteth.tar

**dimitry8570** 17:13
This is from develop branch

**dimitry8570** 17:14
Its almost release, looks like I will have to drop macOS support as it doesn't compile boost


### 2022-07-17

**hmijail** 08:21
It still fails in tests tagged 10.3. I'll try the nightly build.

**hmijail** 08:22
does it help if I take a look and try to fix anything, or is docker & Linux the future?

**dimitry8570** 08:22
I use older boost version I guess I could just update it and hope it wont break anything

**dimitry8570** 08:23
That version doesn't compile on mac

**hmijail** 08:24
aha, ok

**dimitry8570** 08:27
```
[5/8] Performing configure step for 'Boost' FAILED: Boost-prefix/src/Boost-stamp/Boost-configure cd /Users/distiller/.hunter/_Base/c4cfcc0/7e32051/77f6818/Build/Boost/Source && /usr/local/Cellar/cmake/3.20.5/bin/cmake -E echo "Dummy patch command" && . /Users/distiller/.hunter/_Base/Download/Hunter/0.23.44/c4cfcc0/Unpacked/scripts/clear-all.sh && ./bootstrap.sh && /usr/local/Cellar/cmake/3.20.5/bin/cmake -E touch /Users/distiller/.hunter/_Base/c4cfcc0/7e32051/77f6818/Build/Boost/Build/Boost-prefix/src/Boost-stamp/Boost-configure Dummy patch command Building Boost.Build engine with toolset darwin... Failed to build Boost.Build build engine Consult 'bootstrap.log' for more details ninja: build stopped: subcommand failed. 
```

**dimitry8570** 08:27
You use mac?

**hmijail** 22:42
yes, and have experience with C, but not with C++

**hmijail** 22:50
if you tell me how you got to that point I can try


### 2022-07-18

**hmijail** 05:19
With the nightly build of the docker image, when running the GeneralStateTests/stExample with the latest tests commit I get about 30 warnings like 
`WARN [07-18|05:06:15.833] rejected tx                              index=0 hash=fb1842..3a08a4 error="transaction type not supported"`. 
But ends with "no errors detected".

**hmijail** 06:49
what is the recommended combination of docker image version + tests version at any given point? So that I have the most current version of both such that all tests are known to pass cleanly

**dimitry8570** 08:47
The recommended combination is latest retesteth develop, latest test develop.

But it is not stable. Check retesteth.ethdevops.io for the green builds

**dimitry8570** 08:48
This warnings are expected some tests check that transaction of certain type is rejected before the eip activation

**dimitry8570** 08:48
The message comes from geth


### 2022-07-19

**hmijail** 04:54
<@393119312350543872> and regarding the tests themselves: is there any policy or strategy to create them? Do they give any guarantee of coverage, any kind of "certification"? 
Or is it accurate to say that the only way to be sure that an EVM is correct is to run it on Mainnet?

**dimitry8570** 06:14
Well it is about confidence interval of the tests coverage. Each time someone report a new case that broke something,  we cover more.

Actually the tests cover more situations that happen on main net. The guarantee here is that if you run them all, then you are in consensus with geth (generation  client)

Research here would be nice:
- run code coverage analysis (see how well the code paths in evm logic are covered on different clients when running all the tests)
- detect redundant tests


### 2022-07-20

**hmijail** 22:47
Taking note of that, thank you!


### 2022-07-22

**hmijail** 06:31
<@393119312350543872>  is t8ntool a tool/protocol/mode that needs to be run through retesteth? Or is it a real CLI tool that can be used by itself?
I mean: is this a a real command line, as seen in retesteth.ethdevops.io? `t8ntool -t BlockchainTests -- --all -j2 --filltests`

**hmijail** 06:34
Another subject: given that GeneralStateTests is included inside of BlockchainTests, why run GeneralStateTests separately?

**hmijail** 06:37
... and what is BCGeneralStateTests in retesteth.ethdevops.io? There's no folder with that name in the tests repo

**hmijail** 06:43
nor UnitTests

**hmijail** 15:24
Something (disk? fs in memory?) runs out of space ... should I just make the image bigger or is there something wrong?
`$ ./dretesteth.sh -t GeneralStateTests -- --testpath ~/tests   --vmtraceraw --poststate --fullstate --all
...
ERROR(11): failed writing output: write /dev/shm/ff5db0fe-3caa-4c11-a2f8-2b82d1e4dc87/outAlloc.json: no space left on device`

**dimitry8570** 15:59
Yes its a real tool that can be used for other dev purposes as well. Such as transaction execution and debug. 

No, retesteth cmd interface is different to t8ntool, it manages test generation and execution.  T8ntool just takes files with data and output result

If other clients implement t8ntool, retesteth can be used to generate tests using their evm

**dimitry8570** 16:00
Its 2 different formats. BC means blockchain. That is used by hive to run in blackbox for all the clients that does not support tests.

State test format is simplier and used by custom test runner tools by all the teams.

**dimitry8570** 16:02
To run tests faster retesteth attempt to create intermediate communication files (inputs for t8ntool) on memory drive. Check that you have reserved some space for shm


### 2022-07-23

**hmijail** 01:46
Is t8ntool in the Docker image? I can't find it there, only the config/t8ntool dir

**hmijail** 01:48
But why run both? Isn't this running the same tests in 2 (slightly different?) ways?

**hmijail** 01:52
By the way, FYI, for our EVM project we are finding more useful the BlockchainTests files because they contain details like storage and are easier to understand. The GeneralStateTests require state hashes which we don't implement.

**hmijail** 02:30
What is the recommended configuration for running the tests with the Docker image? My Podman installation (alternative to Docker) creates by default a 1 CPU, 2 GB RAM machine

**dimitry8570** 07:37
2 gb ram is not enough

**dimitry8570** 07:38
T8ntool is geth interface. It runs with

`evm t8n `  

Yes it is in docker. You can make your evm to support the same interface and I make a config to run with retesteth

**dimitry8570** 07:39
Devs insisted on keeping the state test format, as its convenient for them

**hmijail** 07:50
So how do I run `t8ntool -t BlockchainTests -- --all -j2 --filltests` with the Docker image?

**hmijail** 07:51
OK, but if I run the BCGeneralStateTests, there is no advantage in running the GeneralStateTests, right? (nor viceversa)

**dimitry8570** 07:51
No, it must be exactly the same. I verify the hashes when filling

**dimitry8570** 07:53
Here are the manuals
https://ethereum-tests.readthedocs.io/en/latest/retesteth-ref.html

**dimitry8570** 07:54
Or you want to run geth evm t8n directly? Then you need to manually prepare input text files with env, transactions, state and run it with geth

**hmijail** 07:55
yes, I read that, but there are no examples to run `t8ntool`. Only retesteth. 
Sorry for all the questions, I'm just trying to understand everything.

**dimitry8570** 07:55
Retesteth by default execute tests using geth t8ntool

**dimitry8570** 07:56
http://tinyurl.com/2ctak8yn

**dimitry8570** 07:56
Here is the test diagram

**hmijail** 07:58
I mean... I know how to run `evm t8n` and `retesteth`. But there is no executable for `t8ntool`, right?

**dimitry8570** 07:58
evm t8n   is t8ntool

**dimitry8570** 07:59
What is it you're trying to do?

**hmijail** 08:00
ok, so t8ntool is whatever you call from config/t8ntool/start.sh

**dimitry8570** 08:01
Yes. By default the config is t8ntool. But in folder config/default

**dimitry8570** 08:03
If you just investigate how it all function we can have  a call

**hmijail** 08:04
I was trying to replicate the same results that are shown in http://retesteth.ethdevops.io/ . For geth-t8ntool it shows a command line like `t8ntool -t BlockchainTests -- ...`, so that's what I was trying to do

**dimitry8570** 08:04
--config t8ntool

**dimitry8570** 08:04
After --

**dimitry8570** 08:04
But it is already the results for geth

**dimitry8570** 08:05
The info on page is shrinked to fit, it is not the actual command

**hmijail** 08:05
aha, that's what explains everything 🙂

**hmijail** 08:06
Another thing:  the tests in BlockchainTestFiller/ValidBlocks/ are generated by scripts in src/Templates/BadOpcode. That is confusing, because there is an existing but unrelated set of tests also named BadOpcode. Probably the scripts folder should be renamed to src/Templates/ValidBlocks?

**dimitry8570** 08:12
Thats Oris thing. The template scripts generate fillers in src/BlockchainTests/ValidBlocks/bcBadOpcode (or similar path)

**dimitry8570** 08:13
Yes its weird, we now have fillers for the fillers

**dimitry8570** 08:13
<@439556036647714817>

**hmijail** 08:14
I see GeneralStateTests/stBadOpcode, but those seem to be unrelated to the scripts and ValidBlocks

**dimitry8570** 08:18
Which test in blockchain is generated by trmplate script you say?

**hmijail** 08:20
src/Templates/BadOpcode/createOpcodeTest.sh creates fillers in BlockchainTestsFiller/ValidBlocks/bcStateTests/

**hmijail** 08:21
(if you want I can make a GitHub issue with this)

**dimitry8570** 08:21
Ah, here this ones

**dimitry8570** 08:21
https://github.com/ethereum/tests/blob/develop/src/Templates/BadOpcode/createOpcodeTest.sh

**hmijail** 08:21
yes

**dimitry8570** 08:21
What's the issue?

**hmijail** 08:22
it's confusing that the BadOpcode templates do not create BadOpcode tests 🙂

**hmijail** 08:22
they create something else

**dimitry8570** 08:22
Yes, we took a moment to find it

**hmijail** 08:23
(I don't really mind, I just thought it might help if I report it)

**dimitry8570** 08:41
Do you have more questions?

**hmijail** 08:56
not for now... I am now increasing the shm to try to get the vmtraces


### 2022-07-29

**killari.** 10:57
when reading <https://github.com/ethereum/consensus-specs> these links are broken:
<https://eth.wiki/en/concepts/proof-of-stake-faqs> <https://eth.wiki/sharding/Sharding-FAQs>

can these be found somewhere?


### 2022-07-30

**dimitry8570** 08:54
https://github.com/ethereum/retesteth/releases/tag/v0.2.2-merge

**dimitry8570** 08:54
<@892053833121923094>


### 2022-08-18

**dimitry8570** 07:59
https://www.youtube.com/watch?v=x8qSF2_saxc


### 2022-08-25

**chfast** 13:18
I'd like to extend state tests for SSTORE: net gas metering scenarios for legacy hardforks (e.g. Frontier). Some cases are not currently covered. Unless you think I should ditch the idea, should I send to to legacy or main tests repo?


### 2022-08-26

**chfast** 11:40
<@393119312350543872>

**dimitry8570** 12:45
Why only legacy forks?


### 2022-08-27

**dimitry8570** 09:06
https://github.com/ethereum/tests/releases/tag/v11.1


### 2022-08-28

**chfast** 16:50
The "non-legacy" forks are fully covered already. I mean e.g. SSTORE test case 0 → X → 0.

**chfast** 16:50
I mostly would need to enable some existing tests for some legacy forks like Frontier.

**dimitry8570** 16:59
It can be generated if you make expect section for those forks in new tests. Then you can PR a new test file in legacy tests. 

The format might changed a little.


### 2022-08-30

**chfast** 06:47
Does retesteth work with legacy tests? It seems to be confused by then dir structure there and cannot find the fillers.

**dimitry8570** 08:59
Yes. It works, but filling is blocked

**dimitry8570** 09:01
https://github.com/ethereum/legacytests/tree/master/src/LegacyTests/Constantinople

**dimitry8570** 09:01
Fillers are here

**dimitry8570** 09:01
You can add new test by filling it normally and then copying to legacy tests repo


### 2022-09-06

**edson.eth** 05:13
I'm getting this error on Geth: 
Fatal: Failed to register the Ethereum service: failed to retrieve genesis from ancient EOF


### 2022-09-13

**m0_ox** 16:16
Hey all. Not sure what is meant by "yellow `stateRoot`" here: https://ethereum-tests.readthedocs.io/en/latest/blockchain-tutorial.html#tests-using-the-blockchain-random-value nor what to do in these new test cases.

Trying to run these against a `py-evm` merge branch and all genesis + single block tests pass but genesis + multi-block tests fail because the `stateRoot` mismatch leads to differing block hashes + conflicts with expected `parentHash` of the next block.

**dimitry8570** 19:23
That is for test generation. When you use opcode random/difficulty and store its return value in the state it affects the state root. Now if you want a particular difficulty or random value overwritten for the test purposes, retesteth doesn't  know the state root, so you have to overwrite the stateroot too, the correct value will be returned by the client when filling the test

**dimitry8570** 19:24
That stateRoot value you put to overwrite section

**dimitry8570** 19:25
When running the test none of this is needed. You must match the block stateroot

**dimitry8570** 19:25
Check that you implemented random opcode correctly.

**m0_ox** 21:31
Ah, ok thanks for the clarification that it's on test generation 👍🏽

**m0_ox** 23:53
random opcode was correct, this was a harder to find blip but knowing it wasn't expected in the test itself definitely helped move past it so thanks again 🙏🏽


### 2022-09-14

**dimitry8570** 08:10
What was the issue? There is also vmtrace you can compare

**dimitry8570** 08:11
http://retesteth.ethdevops.io/web/index.php?gtests=stExample&singletest=accessListExample&clients=t8ntool&snetwork=London&vmtrace=none&verbosity=none&trd=&trg=&trv=

**dimitry8570** 08:11
Here you can get geths vmtrace online

**m0_ox** 18:14
It ended up being specific to [`py-evm` EIP-161 implementation] unnecessarily touching an account in some cases.


### 2022-09-27

**yuppie.eth** 16:14
hello, are there any frameworks for CI workflows that test metamask interacting with websites?


### 2022-09-28

**abcoathup** 10:22
This server is for protocol R&D.  For dapp testing try asking in CryptoDevs discord: https://discord.gg/5W5tVb3


### 2022-09-30

**dimitry8570** 21:06
Introduced new client to the stats: ethereumjs 
http://retesteth.ethdevops.io/


### 2022-10-09

**lightclient** 17:12
https://github.com/lightclient/testing-tools

**lightclient** 17:12
cc <@892053833121923094>

**marioevz** 18:54
<@&595685821026271242>

**dimitry8570** 18:57
Cool now we can resume the random tests generation

**dimitry8570** 18:58
Ethereumjs implemented t8n tool

**dimitry8570** 20:22
Also you can run or troubleshoot the crafted tests with retesteth.ethdevops.io/web 

On besu, geth, ethereumjs


### 2022-10-12

**dimitry8570** 18:22
<@892053833121923094> 
Lodestar typescript client want to be integrated into hive consensus testing

**philngo** 18:22
Hey <@892053833121923094> , just met with <@393119312350543872> at Devcon. Would love to get in touch with you about Lodestar + consensus hive tests

**marioevz** 19:00
Hi we have this open pr on lodestar https://github.com/ethereum/hive/pull/577, which is I think hitting this issue here https://github.com/ChainSafe/lodestar/issues/4243, we could discuss if there’s anything we could do to help to debug this 👍


### 2022-10-16

**displaystyle** 05:13
Hello everyone, I need 32 Goerli ETH, it takes a long time to ask for a faucet ? 

0x8475c6b593D4d88704090F1C548Db046b8E4392e

**dimitry8570** 17:01
Check out https://www.bloxstaking.com/download


### 2022-11-21

**dimitry8570** 16:17
https://github.com/ethereum/tests/releases/tag/v11.2


### 2022-12-13

**marioevz** 16:48
Hi all, we have our first release for the execution-spec-tests (python fillers) here:
https://github.com/ethereum/execution-spec-tests/releases/tag/v0.1.0

It contains tests for all Shanghai EIPs and Withdrawals, except for EOF.

`fixtures.tar.gz` contains tests in the BlockchainTests JSON format that can be consumed by the execution clients, and have been tested only with geth at the moment.

EOF tests will come in a subsequent release.


### 2022-12-29

**chfast** 10:03
What does it mean if `--input.txs` for t8tool has no transactions? (`0xc0`)?


### 2022-12-30

**chfast** 13:38
<@393119312350543872> when new `retesteth` release?

**dimitry8570** 14:54
I think to make with Shanghai all tests regeneration

**dimitry8570** 14:55
Many new feautures added so it jumps to 0.3

**dimitry8570** 14:56
Empty rlp list,  empty block generation

**chfast** 15:08
But I'm doing state tests.

**chfast** 15:09
Yeah, but we can't produce Shanghai tests because there is no release.

**chfast** 15:10
Can you send it as JSON? geth supports JSON. I don't want to write RLP decoder.

**dimitry8570** 15:37
The genesis state root hash is asked in state tests too. 0 transactions

**dimitry8570** 15:40
Yes you can. Merge+ is supported. Shanghai is also supported. The protocol changes are so dynamic the stable release is impossible.

**dimitry8570** 15:41
Txs for t8n tool? Yes
Rlp is better since it allows to test transaction decoding

**chfast** 15:42
What do you mean by "yes"? retesteth sends it by RLP. Is there a way to change it?

**dimitry8570** 15:42
You're  working on alethone t8n?

**chfast** 15:43
yes

**dimitry8570** 15:45
Well I kept it in mind but it is disabled

https://github.com/ethereum/retesteth/blob/develop/retesteth/session/ToolBackend/BlockMining.cpp

**dimitry8570** 15:45
Line 122

**chfast** 15:48
BTW, what is Cryptopp used for?

**dimitry8570** 15:49
Transaction signing

**dimitry8570** 15:50
You want I add a config for that?

**chfast** 15:51
Where would that config option go? I'd just use JSON.

**dimitry8570** 15:52
Client config file

**chfast** 16:01
Yes, I think it should help.

**dimitry8570** 16:05
pushed 
```
"transactionsAsJson" : true  
```
support in config file

**dimitry8570** 16:11
Shanghai forkname enables withdrawalsRoot  and withdrawals body support

**dimitry8570** 17:14
Does it work?

**chfast** 17:21
I did not check yet.

**chfast** 17:21
Why do you need transaction signing? Isn't secp256k1 library used for it?

**dimitry8570** 17:28
Hm. It comes as a dep in libdevcrypto.
Let's see maybe I can chop it

**dimitry8570** 18:10
yeap looks fine. no need in cryptopp


### 2022-12-31

**chfast** 17:06
Have you done it? Because I wanted to attack it.

**dimitry8570** 17:08
Yes, I chopped it off.

**dimitry8570** 17:09
Yes please, I need professional reviews


### 2023-01-02

**chfast** 11:07
I don't understand. I can send a PR that removes cryptopp, but you have disabled it already in a WIP branch.

**dimitry8570** 11:28
Yes.

**dimitry8570** 11:28
I mean if you ever would want to review some other parts of my code, you wellcome

**chfast** 22:53
I'm not sure what's going on with the retesteth right now.

**chfast** 22:53
```
ERROR(3): failed constructing chain configuration: unsupported fork "Merge"
```

**chfast** 22:54
and it also tries to compile yul with lll:
```
WARNING: Error compiling lll code: :yul
{
```


### 2023-01-03

**dimitry8570** 17:18
the first one.
new geth version  support `Merge` forkname
old geth version support `Merged` forkname 
edit in `.retesteth/default/genesis/Merge.json`

**dimitry8570** 17:19
the last one check that :yul is mapped to yul.sh script defined in config file of your client. the test filling just worked ok on vps

**dimitry8570** 17:20
```
#!/bin/sh
solc=$(which solc)
if [ -z $solc ]; then
   >&2 echo "yul.sh \"Yul compilation error: 'solc' not found!\""
   echo "0x"
else
    out=$(solc --assemble $1 2>&1)
    a=$(echo "$out" | grep "Binary representation:" -A 1 | tail -n1)
    case "$out" in
    *Error*) >&2 echo "yul.sh \"Yul compilation error: \"\n$out";;
    *       )  echo 0x$a;;
    esac
fi
```

**dimitry8570** 17:21
this is the latest version of yul.sh


### 2023-01-04

**yperbasis** 12:16
<@393119312350543872> `MergeToShanghaiAt5` doesn't look right since transition to Shanghai is based on the timestamp rather than the block number.

**dimitry8570** 12:20
Yes, was it still under discussion? I went ahead and put at5, but can as well assume timestamp of block 5

**yperbasis** 12:24
I think it's settled that, starting from Shanghai, forks will be based on time rather than block number. To support the new network in Erigon we need it to be based on a fixed timestamp, similar to how `ArrowGlacierToMergeAtDiffC0000` has a fixed TTD.

**yperbasis** 12:25
timestamp of block 5 doesn't work for us

**dimitry8570** 12:38
Ok, I change it to timestamp then

**chfast** 14:10
should I change all of it even if using unmodified configs?

**dimitry8570** 16:05
Latest configs have it by default. But if you didn't update maybe it is outdated

**yperbasis** 18:02
<@393119312350543872> There's an issue with baseFeePerGas in BlockchainTests/EIPTests/bc4895-withdrawals : https://github.com/ethereum/tests/issues/1133

**dimitry8570** 18:43
Yes I got this too. I did an override to get the confirmation from you. This is the basefee reported by geth t8n in Shanghai mode on withdrawals branch

**dimitry8570** 19:01
if :<compiler> is not defined it should throw an error. did you specify :yul in your code? if not it tries to compile it as lll

**dimitry8570** 20:28
https://github.com/ethereum/tests/pull/1134

**dimitry8570** 20:28
is it ok?


### 2023-01-05

**yperbasis** 08:52
It looks fine, but the problem again is that block 6 has wrong `baseFeePerGas`

**yperbasis** 09:03
<@&688090867927482525> can you please take a look? baseFee is wrong in tests filled with geth.

**yperbasis** 09:04
https://github.com/ethereum/tests/issues/1133

**dimitry8570** 09:58
No let me check first if it's an issue on my side

**dimitry8570** 10:23
ok, found it, pushed a fix

**dimitry8570** 10:25
sorry for that, working with the kids...

**yperbasis** 10:37
No problem, I've recently become a father as well, so I feel you 🙂


### 2023-01-09

**chfast** 17:37
retesteth is sending me this env.json. Not sure what this is suppose to be.
```
{
  "blockHashes": {
    "0": "0x8059f7c8723742118bf0cc2fb04f5c02f735d94d24fe5ea88fbf11e6708bba36"
  },
  "currentCoinbase": "0x2adc25665018aa1fe0e6bc666dac8fc2697ff9ba",
  "currentGasLimit": "0xff112233445566",
  "currentNumber": "0x01",
  "currentTimestamp": "0x03e8",
  "parentDifficulty": "0x020000",
  "parentTimestamp": "0x00",
  "parentUncleHash": "0x1dcc4de8dec75d7aab85b567b6ccd41ad312451b948a7413f0a142fd40d49347",
  "previousHash": "0x8059f7c8723742118bf0cc2fb04f5c02f735d94d24fe5ea88fbf11e6708bba36"
```

**chfast** 17:54
I.e. it sets `parentDifficulty` but expects `currentDifficulty` in the result.


### 2023-01-10

**chfast** 19:35
I have this issue using the latest develop of retesteth: https://github.com/ethereum/retesteth/issues/196


### 2023-01-11

**chfast** 10:05
This is actually geth `evm t8n` error. https://github.com/ethereum/go-ethereum/tree/master/cmd/evm/testdata/11

**chfast** 10:05
How is this suppose to work?


### 2023-01-12

**dimitry8570** 23:26
It asks you to calculate the basefee. Old version of geth doesn't support it and expects currentBaseFee in env.json

**dimitry8570** 23:32
You can ask retesteth to calculate basefee if tool doesn't support it using flag in config

"calculateBasefee" : true,

**dimitry8570** 23:40
But there must be parentBaseFee in the env

**dimitry8570** 23:43
Which version of geth you use?


### 2023-01-14

**leruaa** 21:16
Hello, where can I find what is the Goerli Paris block?


### 2023-01-15

**ralexstokes** 16:20
the goerli TTD was `10,079,000`, you can binary search the chain to find the block

**g11tech** 16:21
you can find it in ethereumjs! 😆  here you go: https://github.com/ethereumjs/ethereumjs-monorepo/blob/master/packages/common/src/chains/goerli.json#L75


### 2023-01-17

**yperbasis** 10:06
<@393119312350543872> Can you please refill withdrawals tests after <@360491619402776577> & <@543900561460822016> have switched geth to use gwei instead of wei as the amount unit (https://github.com/ethereum/EIPs/pull/6325, https://github.com/MariusVanDerWijden/go-ethereum/tree/wei-to-gwei)

**dimitry8570** 10:19
Yes. Although some eips branches (tests) that were generated for Shanghai using different geth versions would need to be rebased on this change as well

**dimitry8570** 16:17
here 
https://github.com/ethereum/tests/pull/1147

Marius branch has to support other eips to refill stEOF with this rules


### 2023-01-18

**chfast** 13:56
<@393119312350543872> <@360491619402776577> <@543900561460822016> I'm trying to implement t8n in evmone. The expected `receipts` array must contain a transaction hash. Can a receipt be mapped to a transaction by index instead?

**dimitry8570** 14:02
it also contains a "transactionIndex" 
```
 "receipts": [
  {
   "type": "0x1",
   "root": "0x",
   "status": "0x1",
   "cumulativeGasUsed": "0xc93c",
   "logsBloom": "0x00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000",
   "logs": null,
   "transactionHash": "0xb7a343072cc709a17dcb9305f435af6812f4d76002729b48d9c4028aa0e3924b",
   "contractAddress": "0x0000000000000000000000000000000000000000",
   "gasUsed": "0xc93c",
   "blockHash": "0x0000000000000000000000000000000000000000000000000000000000000000",
   "transactionIndex": "0x0"
  }
 ],
```

**chfast** 14:20
Yes, it contains the `"transactionIndex"` and is an array after all. But retesteth requires `"transactionHash"` which I don't have.

**dimitry8570** 15:27
Yes to check that transaction with a given hash was accepted

**dimitry8570** 15:31
Can give it as an input too so you can verify if you build tx hash correctly or just copy it to output

**dimitry8570** 15:31
In case when it is not inputed as RLP

**chfast** 16:15
So an invalid tx will not have a reciept? If you can provide a tx hash in the txs JSON file this will be helpful.

**dimitry8570** 16:18
An invalid tx goes into rejected array

```
rejected": [
  {
   "index": 0,
   "error": "intrinsic gas too low: have 1000, want 21000"
  }
 ],
```

**dimitry8570** 16:26
Pushed transaction hash export into txs.json file

**chfast** 18:52
<@393119312350543872> Have you seen my PR?

**dimitry8570** 19:05
I see now. I was considering to keep it in case I would need to sign messages with the private key

**chfast** 19:21
libsecp256k1 is for signing and I believe it is still there.


### 2023-01-19

**dimitry8570** 10:20
Thanks!


### 2023-01-23

**yperbasis** 13:33
<@393119312350543872> can you please switch stEIP3855 tests from Merge+3855 to Shanghai?

**dimitry8570** 13:35
Not a good idea since any future change in Shanghai will require test update

**dimitry8570** 13:35
Like it already happened with weitogwei update

**yperbasis** 13:39
Shanghai is pretty much frozen now.

**dimitry8570** 16:03
https://github.com/ethereum/tests/pull/1152


### 2023-01-24

**dimitry8570** 10:20
Not the final Shanghai test pack, but we have a lot of new tests for a package.
EIPTests folder is not mandatory to pass and can contain tests out of specs

https://github.com/ethereum/tests/releases/tag/v11.3

**yperbasis** 13:37
I'm getting `genesis block hash doesn't match test: computed=151934ad9b65, test=18db39e19931` in `TestBlockchain/ValidBlocks/bcExample/shanghaiExample.json`

**dimitry8570** 13:39
Can be related because of a wrong withdrawals root in genesis header

**yperbasis** 13:41
Yeah, withdrawalsRoot should probably be 0x56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421 rather than 0x1dcc4de8dec75d7aab85b567b6ccd41ad312451b948a7413f0a142fd40d49347


### 2023-01-27

**dimitry8570** 13:52
https://github.com/ethereum/tests/pull/1155


### 2023-01-29

**suburbandad_** 19:16
<@892053833121923094> the 0.2.1 release of the execution-spec-test fixtures seems to have two filled withdrawals tests without withdrawals in their candidate block rlp::
- withdrawals_use_value_in_contract
- withdrawals_balance_within_block

When I re-fill the tests using `evm` from the go-ethereum withdrawals-timestamp branch, all of the withdrawals tests fill correctly.  Would you check and (possibly) re-release ?  I am trying to work the execution spec test into the besu ci pipeline and was hoping to use versioned fixtures.

**mariusvanderwijden** 20:01
I'll check and re-release tomorrow

**mariusvanderwijden** 20:04
Thanks for noticing!


### 2023-01-30

**spencer_tb** 17:57
~~This should be fixed in the current main branch via this PR https://github.com/ethereum/execution-spec-tests/pull/37 if you need a quick fix~~

Here is the re-release: https://github.com/ethereum/execution-spec-tests/releases/tag/v0.2.2


### 2023-02-07

**dimitry8570** 14:32
Here more verbose EOF tests from ORI using new test format specificly to test eof code
https://github.com/ethereum/tests/pull/1159

**dimitry8570** 14:33
check out the Filler.yml  file. and feedback on the generated test format.


### 2023-02-08

**_shemnon** 14:39
Is all the assembly code hand generated or is there a piece of software that did that?  It's awesome.

**oripomerantz** 21:20
Thank you *blush*. I wrote an EOF generator (https://github.com/ethereum/tests/blob/f570053a1fed33a30aa0d528969725ac38333384/src/Templates/EOF1/EOF1-generator.js), but I prefer to hand write using the new EOF test format because that produces clearer tests when properly commented.


### 2023-02-16

**draganrakita** 14:10
Just to note that `EOF` tests are still marked for `Shanghai` and probably need to be moved to `Cancun`: https://github.com/ethereum/tests/tree/aa6d8cfc5d5b4a1658d7fcb1a8fad44bf00336c1/BlockchainTests/GeneralStateTests/EIPTests/stEOF


### 2023-02-18

**samwilsn** 17:33
<@&595685821026271242> ^


### 2023-02-21

**hugo_delacruz** 16:56
<@393119312350543872> about this comment: https://github.com/ethereum/tests/pull/1163#issuecomment-1437011406 , currently we are testing deploying EOF code (valid/invalid) by testing deploying it using CreateTransaction, or CREATE/CREATE2 opcode within a contract. Could this be removed, and only create one single test file using the format you mention in order to only validate the code?, or your suggestion is that besides the existing tests to create a new one only for validation?

**dimitry8570** 18:00
The test suite EOFTests validate the code by running a create transaction. If contract is deployed its states for valid. Using that format you can focus on eof validity and not state tests pre/post validation


### 2023-02-22

**marioevz** 17:10
Hi all, there is a new release of the python execution-spec-tests, which includes minor changes like improvements to the fixture format to better match what is produced by retesteth, and the removal of a test that did not properly follow the spec (Withdrawal overflow):
https://github.com/ethereum/execution-spec-tests/releases/tag/v0.2.3


### 2023-02-24

**hugo_delacruz** 18:24
Is there any special flag to fill that kind of tests?

I'm getting this error:

```
Error: StateTestFiller convertion error: Unexpected field 'data' in config: StateTestInFiller validInvalid
"validInvalid" : {
    "_info" : {
        "comment" : "Test various examples to see if they are valid or invalid.\nImplements\n# >@f1\nEOF1V0001  code with branches having the same stack height\n# <@f1\n"
    },
    "data" : [
        ":label valid :raw 0x\n  # EOF Initcode\n  EF001  # Magic and Version ( 1 )\n  010004 # Types length ( 4 )\n  020001 # Total code sections ( 1 )\n    000c # Code section  0 , 12  bytes\n  030048 # Data section length ( 36 )\n      00 # Terminator (end of header)\n         #
```

I'm using the same `geth` and `retesteth` commits as the indicated in the already filled tests: https://github.com/ethereum/tests/blob/aa6d8cfc5d5b4a1658d7fcb1a8fad44bf00336c1/EOFTests/efExample/validInvalid.json#L5-L6

cc <@439556036647714817>

**dimitry8570** 18:35
Hm. Which is cmd line?
It must be -t EOFTests

**hugo_delacruz** 18:45
the filler has to be in the EOFTest directory?

**dimitry8570** 18:46
Yes

**dimitry8570** 18:47
EOFTests

**hugo_delacruz** 18:53
Ok, now I'm getting a different error: Seems like retesteth is sending the flag `--output.errorlog` to `evm t8n`, but this flag is not expected by the t8n tool:

```
flag provided but not defined: -output.errorlog
/home/hugo/.retesteth/default/start.sh --state.fork Shanghai --state.reward -1 --input.alloc /dev/shm/0e6f9ea2-ebdb-41e7-9901-2649ea75702b/alloc.json --input.txs /dev/shm/0e6f9ea2-ebdb-41e7-9901-2649ea75702b/txs.rlp --input.env /dev/shm/0e6f9ea2-ebdb-41e7-9901-2649ea75702b/env.json --output.basedir /dev/shm/0e6f9ea2-ebdb-41e7-9901-2649ea75702b --output.result out.json --output.alloc outAlloc.json --output.errorlog /dev/shm/0e6f9ea2-ebdb-41e7-9901-2649ea75702b/error.json
Err:

Response test_setChainParams: The command '/home/hugo/.retesteth/default/start.sh --state.fork Shanghai --state.reward -1 --input.alloc /dev/shm/0e6f9ea2-ebdb-41e7-9901-2649ea75702b/alloc.json --input.txs /dev/shm/0e6f9ea2-ebdb-41e7-9901-2649ea75702b/txs.rlp --input.env /dev/shm/0e6f9ea2-ebdb-41e7-9901-2649ea75702b/env.json --output.basedir /dev/shm/0e6f9ea2-ebdb-41e7-9901-2649ea75702b --output.result out.json --output.alloc outAlloc.json --output.errorlog /dev/shm/0e6f9ea2-ebdb-41e7-9901-2649ea75702b/error.json' exited with 256 code.
Finishing retesteth run
*** Total Tests Run: 0
```

Using this command: `retesteth -t EOFTests -- --testpath /home/hugo/workspace/tests/ --filltests --verbosity 6`


### 2023-02-25

**dimitry8570** 08:46
If you didn't alter configs. Redeploy it by deleting ~/.retesteth 

t8n doesn't support --output.errorlog, so need to update starter script in config dir


### 2023-03-08

**spencer_tb** 18:07
**New release for execution-spec-tests 🛠️ :** 
Mostly changes to the test filler `tf` (which fills the test fixtures), and a slight change in the fixture format. 
https://github.com/ethereum/execution-spec-tests/releases/tag/v0.2.4

**dimitry8570** 22:17
the support for .py fillers is coming

**dimitry8570** 22:17
not a release. but here all test vectors refilled with Shanghai rules. no big changes just some gasPrice 
https://github.com/ethereum/tests  from develop branch


### 2023-03-10

**ajsutton** 00:44
Is there a reason the `ethereum/rpc` simulator tests aren't showing up on https://hivetests.ethdevops.io ? (Or am I just blind....)

**lightclient** 00:46
started running them on https://hivetests2.ethdevops.io/

**ajsutton** 00:55
Update README for people like me who are just too dumb to look at both places: https://github.com/ethereum/hive/pull/740 😄


### 2023-03-15

**dimitry8570** 12:15
https://github.com/ethereum/tests/releases/tag/v12


### 2023-03-16

**m0_ox** 17:05
Which EIP from Shanghai affects this store being different than the previous forks? https://github.com/ethereum/tests/pull/1164/commits/3ada6ee25f6263153d78a9a680a802c00815e9ec#diff-d0df24089a3b34de4ee7705ccb10b690809b82112a07ad8da33d8230ab4dc4d3R43

**dimitry8570** 17:11
```
"//comment" : "CREATE price changed in Shanghai",
                            "//comment" : "Due to eip-3860 (https://eips.ethereum.org/EIPS/eip-3860) pay extra 2 gas for each 32 bytes of initcode",
```
sorry feel free to put this comment into the test filler

**m0_ox** 17:14
No worries, I'll take a peek. Thanks 👍🏽


### 2023-03-20

**dimitry8570** 12:36
https://github.com/ethereum/retesteth/releases/tag/v0.3.0-shanghai


### 2023-03-23

**_shemnon** 00:25
Just now finally looking at the EOF tests in the current reference tests, and they don't match my expectation for what is considered valid and what is invalid.  For example, all of validInvalidFilter is all valid, because each code stream is legacy.  This is because they all have a legacy initcode loader and it appears what they are testing is if the contract deployes from a contract create transaction.  I expected a test where we were doing no EVM execution and were just checking if it's valid, like Transaction tests.  

I think the issue is that the tests are trying to be filled by t8n when instead I think we need a new `code-validate` sub command (like b11r) focused just on bytecode validation.  The fuzzing that <@211091239112671234> set up over christmas is an appropriate interface in my opinion.

**dimitry8570** 10:17
My concern here would be that we would end up having too many tools. The power of t8n is that it can act as a test protocol so once implemented, any client can run/generate any tests we have.

the EOF tests can be generated using only Cancun rules and above. (via create transaction) and the generated file look like. 
```
code    0x....
valid  yes/no
rules  Cancun/etc...
```
rules are needed in case EOF format changes

**_shemnon** 14:31
But what T8n is testing is not what needs to be tested.  T8n tests transactions, and what needs to be tested is validity.  Just the same as TransactionTests: without executing it is this transaction valid?

**_shemnon** 14:33
And if we are using t8n then the output is missing all the critical environmental information that would be needed is also not in the filler.

**_shemnon** 14:34
What was asked for in these EOF tests was just validity.  T8n is not a protocol that can test that.

**_shemnon** 14:36
As code `0x386000600039600d3803600df3ef0001010004020001000303000400000000013050000bad` is valid, but `EOFTests/efExample/validInvalid.json`/`validInvalid_1` calls it invalid because the _excecution_ fails.  We don't want to test execution with this data set, we only want to check validity.

**dimitry8570** 14:54
then we would need `t10n`  having unittests independent on other aspects of the system is good, just that really wanted to save one more tool here

**_shemnon** 15:05
All the clients have code to run this, as part of the prior fuzzing runs.  I think we just need to nail down the CLI interface.


### 2023-03-24

**jochembrouwer** 03:32
Hi all, I think the v12 version of the test suite is incorrect. At EthereumJS we now have failing tests on e.g. Chainstart/Frontier, for instance state test `HighGasPrice`. Any other clients experiencing this as well?

**jochembrouwer** 04:10
On these tests, there are invalid txs provided, so the state root of the chain should not change. However, in the tests, it does change. (And only on chainstart/homestead/tangerine whistle, from spurious dragon all is fine)

**jochembrouwer** 13:00
Ok, looks like something in the state runner has changed

**dimitry8570** 13:34
in state tests we calculated coinbase touch when it was run on besu as blockchain test.

**dimitry8570** 13:34
so no tx happens, block is empty, reward is 0, but coinbase get touched with reward 0, thus an empty account is created in the state

**_shemnon** 14:29
Would that be this (fixed) bug? - https://github.com/hyperledger/besu/issues/5124

**dimitry8570** 15:14
no. that one is about state.reward=-1  is disabling coinbase reward and touch. so just state hash calculation

**dimitry8570** 15:15
in all other cases. there is mining reward calculated. so coinbase is touched

**dimitry8570** 15:15
state.reward is mining reward amount, when it is 0, on <=EIP150 will create empty account for coinbase


### 2023-03-30

**dimitry8570** 14:24
Retesteth new docker release (support besu,geth,nimbus,evmone,pyspecs,ethereumjs): 
https://github.com/ethereum/retesteth/blob/develop/README.md


### 2023-04-06

**m0_ox** 15:58
For `ethereum/tests`, test `validInvalid_32` for EOF... I'm getting an unmatched validation related to: 

> the total size of the container must be 13 + 2*num_code_sections + types_size + code_size[0] + ... + code_size[num_code_sections-1] + data_size

**m0_ox** 15:58
where the `data_size` is off by 1 (`header.data_size == b'\x00\x04'` but `len(body.data_section) == 3`)

**m0_ox** 15:59
if I don't validate against that, everything else is good... just trying to get a sanity check

**dimitry8570** 17:58
<@439556036647714817>

**oripomerantz** 18:21
I need to look it up. I'll try to do it this weekend.

**m0_ox** 18:37
Sounds good. Thanks Ori!


### 2023-04-11

**chfast** 16:00
Have you tested withdrawals with 0 amount?

**dimitry8570** 16:22
https://github.com/ethereum/tests/blob/develop/BlockchainTests/InvalidBlocks/bc4895-withdrawals/amountIs0.json

**marioevz** 16:24
Also here: https://github.com/ethereum/execution-spec-tests/blob/6363b17fb61efcb2fd4df08092d2d3e96588449d/fillers/withdrawals/withdrawals.py#L593

**chfast** 17:36
This is confusing. The spec says amount cannot be 0. Are such withdrawals invalid?

**marioevz** 17:55
I think the "nonzero" description is because of the assumption that the beacon chain can never deliver a zero value, but it doesn't specifically say that a zero value should be rejected

**peter.davies** 18:51
EELS currently accepts zero value withdrawals as valid.

**dimitry8570** 19:18
Yes, t8n also calculate the poststate of withdrawal 0

**chfast** 19:57
https://eips.ethereum.org/EIPS/eip-4895#system-level-operation-withdrawal

**chfast** 19:58
> a nonzero amount of ether given in Gwei (1e9 wei) as a uint64 value.

**chfast** 19:59
Even if we assume the amount can be 0 it is under-specified how this is handled. E.g. does it touch the target account?


### 2023-04-12

**dimitry8570** 08:43
https://github.com/ethereum/tests/blob/develop/BlockchainTests/InvalidBlocks/bc4895-withdrawals/amountIs0TouchAccount.json

In this test it touch. Whats the hive results on this test? <@892053833121923094>

**marioevz** 16:17
In pytests, it's a bit different because we seem to touch the account on pre-alloc, but we should get the same result as t8n does

**dimitry8570** 16:31
In a blockchain scenario touch supposed to happen on finalization

**marioevz** 17:08
The state root is unchanged from genesis to the block with the zero amount withdrawals, withdrawing a zero amount to both pre-existing and inexistent accounts.

Also, t8n does not return the zero-amount-withdrawn account if the account did not previously exist.

I ran this in hive and confirmed this is the behavior of all clients (geth, nethermind, erigon, besu, ethereum-js)

**dimitry8570** 17:10
Empty account in the pre state gets cleaned by t8n

**dimitry8570** 17:11
With withdrawals touch


### 2023-04-13

**dimitry8570** 18:17
https://github.com/ethereum/tests/releases/tag/v12.1


### 2023-04-27

**chfast** 14:18
Can you make a ethereum/tests release we can can track updated EOF tests?

**dimitry8570** 14:19
yes. little changes so far. you can just fetch on develop?

**dimitry8570** 19:52
here you go 
https://github.com/ethereum/tests/releases/tag/v12.2

**chfast** 20:05
Thanks. This summaries "EOF v1.0" milestone so is handy for us.


### 2023-04-30

**spencer_tb** 22:17
**New release for execution-spec-tests 🛠️ : **Additional changes to the test filler and our first set of 4844 fixtures!
https://github.com/ethereum/execution-spec-tests/releases/tag/v0.2.5


### 2023-05-03

**jwasinger** 17:42
hey <@755913785620824175> how are you filling those 4844 tests?  I am trying to add tests for eip-6780 configured w/ cancun and cannot get them to fill (or even detect the fillers): https://github.com/ethereum/execution-spec-tests/pull/122

I have configured my setup to fill using Geth at the current master branch revision (maybe that's my problem here).

**marioevz** 17:45
Hey, since cancun is still an upcoming fork, flag `--latest-fork Cancun` is needed to force the filler to look for cancun tests

**marioevz** 17:45
This should also unlock the `ShanghaiToCancunAtTime15k` fork

**jwasinger** 17:48
do you have this working with geth as the backing client?

**marioevz** 17:48
yes but only for the github.com/mdehoog/go-ethereum@eip-4844 branch, that one has all the t8n changes for cancun already

**marioevz** 17:53
Sorry the flag is: `--latest-fork Cancun`
with capital C

**spencer_tb** 18:46
Yeah exactly this! I will add it to the release notes - sorry for any confusion


### 2023-05-10

**mariusvanderwijden** 13:42
<@553610810652622860> This is the paper I was talking about: https://arxiv.org/pdf/2111.00221.pdf

**zahary.** 13:43
thanks, will check it out


### 2023-05-19

**draganrakita** 19:26
I got a report that the `ecmul_1-2_2_21000_128_d0g0v0_Merge` test didn't add coinbase account fee in `postState` and it remained the same as `preState` state. Can somebody recheck if this is correct?
coinbase from here:
https://github.com/ethereum/tests/blob/05dfbe429bfb9801c8ec814310dd1c7d1304dc81/BlockchainTests/GeneralStateTests/stZeroKnowledge2/ecmul_1-2_2_21000_128.json#L1091
Pre state coinbase balance:
https://github.com/ethereum/tests/blob/05dfbe429bfb9801c8ec814310dd1c7d1304dc81/BlockchainTests/GeneralStateTests/stZeroKnowledge2/ecmul_1-2_2_21000_128.json#L1369
Post state coinbase balance:
https://github.com/ethereum/tests/blob/05dfbe429bfb9801c8ec814310dd1c7d1304dc81/BlockchainTests/GeneralStateTests/stZeroKnowledge2/ecmul_1-2_2_21000_128.json#L1227


### 2023-05-24

**dimitry8570** 20:02
Merge has no mining reward

**dimitry8570** 20:03
And legacy tx has no priority fee


### 2023-05-25

**draganrakita** 13:31
I missed the obvious thing, gas price and base fee are same and cancel each other. Thank you!

**aiv768** 14:50
<@393119312350543872> Hi. I had a difficulty to run `hive` locally . I tried to run `./test.sh` and got a following error `./test.sh: line 32: ./hive: No such file or directory`                         Tried to run `./hive --sim ethereum/sync --client go-ethereum `, got
`zsh: no such file or directory: ./hive.`   Can you advice please how I can run it locally to investigate how ti works internally?

**marioevz** 14:51
You need to compile hive first: `go build -v .`


### 2023-06-08

**aiv768** 14:55
Hi. 1.Are Hive Simulators hard coded scenarios or are those providing some higher level abstraction that could be scripted to produce quickly variants of scenarios?

**aiv768** 14:57
2. Does Hive perform non-functional test (e.g., synchronization speed, transaction throughput, ...) or is it focusing on functional tests?

**aiv768** 15:00
3. is Hive using internal APIs in clients or is it restricting itself to public APIs and focus on client inter-operability?

**dimitry8570** 15:06
<@892053833121923094>

**marioevz** 15:10
It really depends on the simulator, all simulators are implemented in golang, but some of them import vectors from outside sources (e.g. https://github.com/ethereum/hive/tree/master/simulators/ethereum/consensus, or https://github.com/ethereum/hive/tree/master/simulators/ethereum/rpc-compat) and others do the hard-coded approach (e.g. https://github.com/ethereum/hive/tree/master/simulators/ethereum/engine)

**mariusvanderwijden** 15:11
You can also write simulators in different languages

**marioevz** 15:11
No performance testing so far in any of the simulators, most of them do functional testing yes

**marioevz** 15:13
All is public APIs, clients are configured via `HIVE_` parameters, but the way these are handled can be seen in the bash configuration scripts in each client: https://github.com/ethereum/hive/tree/master/clients

**aiv768** 16:00
Thanks, <@892053833121923094>


### 2023-06-23

**chfast** 14:08
I'm trying to test `TSTORE` but the tests at ethereum/tests target the Merge HF.

**chfast** 16:15
Also probably opcodes are wrong. <@383836935480803339>

**sendmoodz** 18:07
<@501144180207255554>

**sendmoodz** 18:07
the opcodes were changed

**sendmoodz** 18:08
idk if tests were updated or which clients have updated their code

**dimitry8570** 18:54
Need to update.

**dimitry8570** 18:58
Pawel you can try --filltests if evmone supports this eip. If there are no expect section errors evmone passes the test

**chfast** 19:03
It doesn't. I actually want to implement it.

**dimitry8570** 20:05
You can pretend you support the eip with requested fork and in filltests command see what post state is expected by test

**dimitry8570** 20:06
But what was the change in opcodes?

**dimitry8570** 20:29
It doesn't use lllc. It use yul hack. So the change is easy just edit the opcode numbers in the test and run filltest command. 

I can update it this weekend I hope.


### 2023-06-24

**dimitry8570** 21:12
<@425274498732916736> the latest version of geth  runs eip1153 tests no errors

**dimitry8570** 21:16
<@211091239112671234>  I need geth branch that updated 1153 spec to use new opcode addresses 
```
b3 -> 5c 
b4 -> 5d
```


### 2023-06-25

**chfast** 09:19
<@383836935480803339> Can someone from your side handle this?

**mariusvanderwijden** 09:20
I can do it tomorrow


### 2023-06-26

**chfast** 13:22
You make it too easy 🙂 I just want full TTD experience this time (without writing tests obviously).

**mariusvanderwijden** 13:39
https://github.com/ethereum/go-ethereum/pull/27613

**chfast** 13:47
Can you also check when TSTORE is enabled?

**mariusvanderwijden** 13:50
Wdym? you can enable it via the ExtraEIPs, just add 1153

**mariusvanderwijden** 13:51
```
// GetChainConfig takes a fork definition and returns a chain config.
// The fork definition can be
// - a plain forkname, e.g. `Byzantium`,
// - a fork basename, and a list of EIPs to enable; e.g. `Byzantium+1884+1283`.
```

**chfast** 13:51
ok, fine

**chfast** 18:04
Actually, I realized this is not enough because we also need to update bytecodes in tests.

**marioevz** 23:21
Please review: https://github.com/ethereum/hive/pull/795

This PR removes merge transition tests from hive, to make runs faster, and prune code of tests that are no longer necessary.

Let me know if there are any objections or this should be delayed 🙂


### 2023-06-27

**_shemnon** 05:19
Here's updated tstore tests - https://github.com/shemnon/ethereum-tests/pull/4

I'd push it to ethereum/tests but I know how dmitry is about tests created from uncommitted artifacts

One notable tweak- tests 16 and 17 need a constant adjusted or a tstore field adjusted.  Newer versions of YUL generate PUSH0, so the extraOpcodesGas either needs to go down by one or we need to tstore into not-zero.

Everything elses is vanilla, except for the info blocks.
In the PR I also changed the network to Cancun, and you will see other gas deltas because of PUSH0.

At least the fillers can be used directly.

**chfast** 06:38
what artifacts are missing?

**_shemnon** 14:44
Its the info blocks that won't have "correct" hashes for the besu binary and retesteth binary, as they are built off of uncommitted branches.  But those are not used in tests and are for auditability.

**dimitry8570** 15:30
<@425274498732916736> https://github.com/ethereum/tests/pull/1237

**_shemnon** 16:43
I see you refilled with solidity 0.8.17, which doesn't generate `PUSH0`.  How will `PUSH0` figure into future re-fillings where source is provided and complied?  Will the `solc` target be set to London/Paris/Merge?  Or perhaps the lowest labeled fork in the post section?

**marioevz** 17:27
Release v1.0.0 of Execution Spec Tests: Pytest + Cancun Devnet 7 Fixtures: https://github.com/ethereum/execution-spec-tests/releases/tag/v1.0.0


### 2023-06-28

**dimitry8570** 09:06
push0 is generated in push0 tests

**chfast** 09:08
He means that on latest yul it will use push0 for 0 constants. So this at least changes bytecode and gas costs

**dimitry8570** 09:10
for now all tests kept compatible with one solc version. as we update the solc generator tests are updated too.

**dimitry8570** 09:10
does updated tstore tests work for you?

**chfast** 09:11
I have not tried them yet.

**dimitry8570** 09:12
I get different genesis state root in latest pyspecs when I run them from my test runner

**marioevz** 14:33
Is it a specific test or all of them?

**dimitry8570** 14:33
all of them

**dimitry8570** 14:33
I pushed a fix to pyspecs


### 2023-06-29

**chfast** 15:45
I pass most of them. This is expected because I omitted some logic related to transient storage cleanup.

**chfast** 18:38
All passed by evmone (I missed static call check).


### 2023-07-12

**jwasinger** 12:25
hey <@892053833121923094> (and anyone else who is familiar with `execution-spec-tests`), is there a way to attempt to fill a single test case?

there are some failing selfdestruct test cases for geth and I'm trying to figure out what is going on.

**dimitry8570** 14:35
Try this
```
fill -v tests/eips/eip4844/test_excess_data_gas.py::test_invalid_static_excess_data_gas --until Cancun
```

**dimitry8570** 14:36
Also check help

**dimitry8570** 14:37
[attachment: image.png]

**dimitry8570** 14:38
I try to support pyspecs with retesteth interface also, but it keep on updating so rapidly, scripts need update

**jwasinger** 15:00
I got it working (using https://github.com/ethereum/execution-spec-tests/pull/122) with `-k` flag.

**marioevz** 15:04
Thanks for checking these, I did not fully check the expected outcome on these failing tests yesterday so it might be possible that the tests are incorrect, there is however a very similar test that is passing and the only difference is that the failing test is sending the funds to self


### 2023-07-13

**jochembrouwer** 09:15
Hi <@393119312350543872> , it seems like the EIP 1153 tests have not yet been re-filled for the opcode change 0xB3 -> 0x5C, 0xB4 -> 0x5D 🙂

**dimitry8570** 09:20
It were. The pr is open. It should fail because it conflicts with blob tx precompile

**dimitry8570** 10:01
https://github.com/ethereum/tests/pull/1237

**jochembrouwer** 10:10
Ah ok, thanks 😄

**__flcl** 11:15
<@393119312350543872> <@892053833121923094> is there a plan to add fixtures generated by Execution Spec Tests to some repo?

**marioevz** 13:13
Hey, at the moment we do have the generated fixtures in the releases section, they are compressed in a tarball every time we release, but do you mean like uncompressed in a separate repo?

**__flcl** 13:40
Yep, exactly. This turned out to be very convenient, for example we have https://github.com/ethereum/tests as a submodule and it's easy to use and update.

**dimitry8570** 15:20
It is already. I just pushed pyspec tests a week ago

**dimitry8570** 15:21
But cuncun test need to integrate new t8ns with pyspecs in order to fill it.

I double check py tests fillability and add it to the tests repo for versioning

**dimitry8570** 16:12
pushed a fix ready to merge


### 2023-07-14

**__flcl** 09:40
Thanks! Let us check. cc: <@331060449988706304>


### 2023-07-20

**chfast** 12:03
<@892053833121923094> is there a way to dump files to t8n from execution-spec-tests/fill?

**marioevz** 14:07
I don´t think we have anything like this yet, but we can implement it to help debugging all the transition tools.

Normally I place breakpoints on the call the call to t8n and verify the information using that, but it's not optimal.

I'll open an issue to track this but feel free to drop in and describe if you have any other ideas that would help debugging

**chfast** 14:49
A full command for a failing t8n invocations would be great, but not a priority

**_shemnon** 15:33
When developing the besu t8n server such dumps were invaluable.  Locally I added print statements right after the call to execute.  Currently that would be around line 129 in state_test.py.  There are so many ways a test can fail after that point I just always added them.  Perhaps we gate that with a `--debug` flag in the fill command instead?

**chfast** 15:40
<@892053833121923094> the first t8n call has empty transaction list?

**marioevz** 15:41
Yes that is correct, the reason being that it uses t8n to calculate the state root of the starting alloc, also should not add any rewards to the coinbase

**chfast** 15:43
Classic

**marioevz** 15:50
Let me see if I can open up a quick PR just to make this possible

**marioevz** 15:53
Btw <@425274498732916736> evmone mcopy tests will start failing with this PR: https://github.com/ethereum/execution-spec-tests/pull/217
Because the python filler will now check the returned header fields from t8n instead of trusting blindly, and evmone using Cancun fork does not seem to return 4844 header fields

**chfast** 16:01
No problem, the more checks the better. But I'm also working on 4844 right now

**marioevz** 16:03
Awesome, thanks! 🙂

**chfast** 17:04
Why is t8n getting this? `ShanghaiToCancunAtTime15k`.

**marioevz** 17:06
It's the transition fork to Cancun, basically it means that blocks with `timestamp < 15_000` are shanghai, and then on `timestamp >= 15_000` Cancun should be activated

**marioevz** 17:06
It's used to test the start values of `excessDataGas`

**chfast** 17:09
Ok, but `t8n` processes one block at a time so you can first invoke it with Shanghai and then with Cancun.

**marioevz** 17:14
That is true, I don't quite remember at the moment if there was another reason why we could not do this, this is the way retesteth does too.
Hey <@393119312350543872>  , do you remember why do we need the transition forks instead of doing separate calls with each of the appropriate fork names ?

**dimitry8570** 17:18
Retesteth doesn't do this. I opened an issue in pyspecs about this fork.

The forkname is present in tests for the test generation/execution tools. 

But when I generate I do the blockchain logic check manually since we agreed t8n doesn't do blockchain logic other than finalization

**dimitry8570** 17:19
There was also an issue in geth t8n to remove this names from help.

**marioevz** 17:30
Yes, I guess we could remove this too from pyspecs, let me finish the debug info dump PR and will see if this can be done simply

**dimitry8570** 17:56
The name remains in the test so that other runners could see which transition is happening in the blockchain test

**chfast** 19:26
I have one more question: it looks like we need to control block-level values when processing the array of transactions. In particular, data_gas_used not to exceed block's data gas limit. I don't think we had this for legacy gas limit before (at least evmone does not check this). What do you exactly expect from this?

**marioevz** 19:31
I think that ideally t8n should not care about this, and simply execute the transactions in full, the failure is expected in the client but that's when we execute the full blockchain test

**marioevz** 19:33
The reason being that if we specifically want to test block failure due to not enough data gas, everything else should be ok, including state root, subtraction of fees of txs, etc, just to properly isolate that specific check

**marioevz** 19:35
Ah, but it seems like we do expect an error on the last tx in the tests' current form: https://github.com/ethereum/execution-spec-tests/blob/e67c6c9ce3ec97768a357a8a8e6fd9696db6a893/tests/cancun/eip4844_blobs/test_blob_txs.py#L269C28-L269C28

I think this is incorrect from our side.

**chfast** 20:13
I implemented this and it passes these tests now.

**chfast** 20:14
But this is rather a question what the array of transactions actually represent...

**chfast** 20:15
Anyway, current evmone status: only 2 failures remain.
```
FAILED tests/cancun/eip4844_blobs/test_blob_txs.py::test_invalid_tx_max_fee_per_data_gas[fork=Cancun-insufficient_max_fee_per_data_gas] - Exception: tx expected to fail succeeded: pos=0, nonce=0
FAILED tests/cancun/eip4844_blobs/test_blob_txs.py::test_blob_tx_attribute_value_opcode[fork=Cancun-tx_gas=500000-tx_value=0-opcode=CALLVALUE] - Exception: tx unexpectedly failed: insufficient funds for gas * price + value **
```

**_shemnon** 20:21
Yea, limiting max blobs is a block issue not a transaction issue (except maybe for too many blocks in a single transaction).  So should `b11r`  be enforcing that?

**marioevz** 21:08
I think it should even get past b11r because we want a seemingly valid block to be delivered, e.g. in hive, via the engine api, so we properly test rejection by the client


### 2023-07-21

**dimitry8570** 06:04
I think its the matter of this question

https://github.com/ethereum/execution-spec-tests/issues/209

**chfast** 09:52
It is still unclear to me what t8n processing of the array of transactions mean.
1. They are not independent because the state is preserved between transaction executions.
2. This is not block of transactions validation because after rejecting a transaction the processing continues.
3. This is close to block building because you reject some transactions but continue processing more. However, the block gas limit is not checked.

**chfast** 09:56
Also, considering the current 4844 tests, it seems at least some t8n implementations control block-level params like `MAX_DATA_GAS_PER_BLOCK`. I guess they also control block gas limit.

**chfast** 10:20
BTW, how is `"currentExcessDataGas"` calculated? Does it depends on t8n?

**chfast** 13:06
What exactly fields are missing?

**dimitry8570** 14:01
The initial test protocol idea was:

- Start with given genesis
- Accept incoming transactions (to the pool)
Here invalid transactions get rejected.
- Seal the block with accepted transactions

**dimitry8570** 14:03
Thats why t8n is expected to calculate  gasLimit, difficulty, baseFee, extraDataGas

**chfast** 14:55
This is doable on my side. Would be nice to have some conformance tests for t8n implementations though 🙂

**marioevz** 14:59
From Shanghai onwards is missing withdrawalsRoot, and from Cancun is missing the dataGasUsed, and ExcessDataGas

**_shemnon** 14:59
Something like this? https://github.com/hyperledger/besu/tree/main/ethereum/evmtool/src/test/resources/org/hyperledger/besu/evmtool/t8n
Every time I had a bug in the Besu t8n I captured a representative t8n run.

**chfast** 15:01
I will check. I though about using execution-spec-tests for it. E.g. `./check-t8n evmone-t8n`.

**peter.davies** 15:01
There are some tests in https://github.com/ethereum/go-ethereum/tree/master/cmd/evm/testdata. They don't count as proper conformance tests though.


### 2023-07-22

**dimitry8570** 12:54
https://github.com/ethereum/tests/issues/1165

**dimitry8570** 12:55
http://retesteth.ethdevops.io/

**dimitry8570** 12:59
This kind of t8n compliance with tests

**chfast** 18:25
Is any team testing via retesteth actually?

**dimitry8570** 19:12
Teams use internal test runners. retesteth use t8n to generate the tests, but it can also run it because it's basically the same process.
(State transition) 

Hive is the best test tool we have because it feeds tests like a chain sync. But it takes too much time


### 2023-07-25

**gumb00** 17:52
Are there any tests yet for EIP-6780 SELFDESTRUCT only in same transaction ?

**marioevz** 17:57
Check out this PR please: https://github.com/ethereum/execution-spec-tests/pull/122

You can fill using 
```
fill --until=Cancun --evm-bin=/path/to/evm/t8n ./tests/cancun/eip6780_selfdestruct/test_selfdestruct.py
```

**gumb00** 17:57
ah found this https://github.com/ethereum/execution-spec-tests/pull/122

**gumb00** 17:57
yeah thanks!

**marioevz** 19:29
Made some fixes which should now contain all the correct expected outcomes! Please fetch and retry 🙂


### 2023-07-26

**dimitry8570** 09:21
<@275684146658148352> also check SUC007 and SUC00 tags in tests

**marioevz** 19:47
Hey <@403707149043105803> 👋  Is there a Besu branch that we could use to fill 4788 + 4844 tests?
I think geth is currently giving issues to <@755913785620824175> to fill the tests, and 4788 affects the state root on every post-cancun block, so we need an implementation that has both for devnet-8

**_shemnon** 19:47
I haven't seen any 4788 PRs yet.  4844 just landed this afternoon on main.

**marioevz** 19:49
I see, we have some tests now but they are all incorrect if we don't have a filler that supports both EIPs (4788 + any other actually)

**_shemnon** 19:52
execution-spec-tests?  Which branch?

**marioevz** 19:53
Yes, this one: https://github.com/ethereum/execution-spec-tests/pull/223

**_shemnon** 19:57
Can you pull in main?  Main has Besu's t8n support

**spencer_tb** 19:59
On it 😄


### 2023-07-29

**marioevz** 00:15
Is anybody having issues with the storage for the 4788 precompile being deleted because it's considered an empty account by EIP-158 standards?

**_shemnon** 20:47
From the yellow paper:
> An account is empty when it has no code, zero nonce
> and zero balance:
> (14) EMPTY(σ, a) ≡ σ[a]c = KEC(())∧σ[a]n = 0∧σ[a]b = 0
> Even callable precompiled contracts can have an empty
> account state. This is because their account states do not
> usually contain the code describing its behavior.
So 0xb being empty should have zero impact on the precompile being callable.  I always thought it was only old builds of parity that had that issue.

**ralexstokes** 20:47
<@892053833121923094> from what i have been told, you need to send 1 wei to the contract before anyone touches it on your test chain (to get around this behavior)

**_shemnon** 20:47
But it should gains storage so it should not be empty either on first use.

**ralexstokes** 20:49
this should be fine on mainnet bc there is already ETH there, but something to keep in mind for testnets (sepolia, goerli)

**marioevz** 21:03
Geth seems to be deleting the account's storage after the block execution. During execution, the precompile only works ok for the current block, but if you query the storage e.g. Using "eth_getStorage", it's always empty.

**marioevz** 21:05
Would it be an option to exempt this address from deletion? It could be a problem for example for the ephemeral testnets, and any devnet must have this in the Genesis before the fork (1 Wei at the precompile address)

**marioevz** 21:06
For this and all stateful precompiles on future forks

**_shemnon** 21:23
hmm... per the spec it should be deleted even with storage if nonce and balance are zero... so a balance of one gwei solves that

**_shemnon** 21:24
Or we could add empty storage to the empty account rule.


### 2023-07-30

**yperbasis** 11:39
We should definitely clarify it as it's a consensus issue (storage feeds into EL block's state root). My view is that the empty account rule should be extended to require empty storage, meaning that the storage of address 0xb is not deleted at the end of the block. cc <@&688090867927482525> <@&652918665943056397> <@&836981603216654336>

**peter.davies** 11:58
All empty accounts were deleted before the merge. If we change anything, we should just declare that merged networks cannot have empty accounts. They are a historical and test suite only artifact at this point.

**yperbasis** 12:00
If we don't change the empty rule, the behaviour of EIP-4788 is different depending on whether address 0xb has any ether or not (both are valid cases), which is a bug to my mind.

**dimitry8570** 12:58
I tried to include latest cancun, but there are too many spec changes. We have accumulated enough updates for a release. 

https://github.com/ethereum/tests/releases/tag/v12.3

**dimitry8570** 13:02
I vote for still coding the case of empty account in state just in case (even if it not supposed to happen in the state)
If any bug happen and an empty account appear in the state in the future, the eips will have a handle. Thats why i vote to keep tests with this issues.

**holiman** 16:27
Ha, funky!

**holiman** 16:31
I would be interested in knowing: can we retroactively add storage-empty as a condition for emptiness? 

The only difference I can think of are contracts which store data in ctor, but does not return any code. However, they have non-empty nonce since a long way back.

**holiman** 16:32
With the current definition of things, geth is Correct, imo. Def not desired though

**holiman** 16:44
I would prefer a general rule rather than one more special-case-precompile rule. And even more preferrable: something which works retroactively

**peter.davies** 20:06
Prior to Homestead, running out of gas during contract creation results in an empty account (rather than no effect)  in some circumstances. This created quite a few empty accounts with storage.

**holiman** 20:24
Sounds strange. Running OOG should revert the storage-changes. Or do you mean insufficient gas to deploy the final bytecode, but successful ctor execution?

**peter.davies** 20:26
Yes, running out of gas during final bytecode deployment was a weird edgecase in Frontier.

**peter.davies** 20:28
I bulk deleted every remaining empty account in https://etherscan.io/tx/0xf955834bfa097458a9cf6b719705a443d32e7f43f20b9b0294098c205b4bcc3d . Most of them were from Frontier OOG issues.


### 2023-07-31

**_shemnon** 01:39
I don't think any of those deleted.  All had nonce=1 which leaves a zero length code account, not an empty account.

**holiman** 07:40
Only since EIP-158 (https://eips.ethereum.org/EIPS/eip-158) are contracts created with nonce=1

**holiman** 07:44
I guess what I'm saying is, that if indeed those 'empty' accounts that <@243183686562873344> is referring to _had_ nonzero-nonce, then they were either not created in frontier, _or_ they also created something else (during ctor execution, thus bumping the nonce).

**holiman** 07:45
Might be a case of etherscan being wrong, too (?)

**holiman** 07:47
But it does look like that tx was basically a no-op
[attachment: Screenshot_2023-07-31_at_09-46-29_Ethereum_Transaction_Hash_Txhash_Details_Etherscan.png]

**holiman** 07:54
I looked into one of them (https://etherscan.io/address/0xfcde1c261eb257e14491b4e7cb1949a7623c00c5) . Indeed, it was created _before_ eip-158 (`2_675_000`) , at block `226_164`, using `CREATE`. Etherscan marks it as if it were created with `nonce=1`, which does not make sense to me.

I suspect Etherscan is wrong

**yperbasis** 08:24
But such accounts are not a problem if we extend the empty rule to require empty storage. Currently such accounts (with zero balance, nonce, code, but non-empty storage) are formally considered empty, but that's OK because EIP-161 tolerates existence of previously created empty accounts. With the proposed change in the empty rule such accounts will be formally non-empty.

**yperbasis** 08:28
And we can send a transaction before Cancun to touch and delete them if we want to clean them up.

**holiman** 08:44
Right, it's not a problem, but it also means we can't make it a retroactive rule. So possible alternatives that it 'work' are
- At `cancun` blocknumber, add 'storage must be empty' as precondition for `emptiness`.
- When updating the storage for the precompile, set `nonce=1` iff `nonce==0`. 
- At `cancun` blocknumber, set`nonce=1 iff nonce==0` for the precompile. 
- At `cancun` blocknumber, set`nonce=1 iff nonce==0` for all accounts < `0xff`.

**holiman** 08:46
That's what <@243183686562873344> already did, IIUC

**yperbasis** 08:47
Yes, I agree that it should be an explicit change introduced in Cancun (perhaps as part of EIP-4788).

**yperbasis** 10:08
Could you please rename dataGas to blobGas in fields like `dataGasUsed`, `excessDataGas`, `maxFeePerDataGas` (e.g. in EIPTests/BlockchainTests/bcEIP4844-blobtransactions/blockWithAllTransactionTypes.json)

**dimitry8570** 10:10
Yes thats in the progress. I have geth t8n crashing on blob txs.

**_shemnon** 13:34
I like the precompile setting the nonce solution the most.  It puts the change entirely within the precompile logic.

**holiman** 13:38
Me too. Although, from a pure _implementation_ perspective, 2 and 3 are identical and a client can implement either as they see fit, but the definition on `2` is perhaps the most self-contained. The differences that could occur in obscure / test-specific wonky scenarios might impact the implementation though

**_shemnon** 15:07
A transition state migration would have similar test-specific changes, from my perspective.

**peter.davies** 16:14
We could do "At Cancun blocknumber disable all clearing of empty accounts"? That would get rid of massive number of wonky edge cases in the test suite. Might cause problems if clients have implemented "don't create new empty accounts" by creating them and letting them get cleared.

**chfast** 16:36
We added some kind of precompiles support to evmone (including `evmone-t8n`). https://github.com/ethereum/evmone#precompiles

**holiman** 16:47
I have nothing against that in theory, but in practice it seems a pretty large feature-change that affects quite a lot of things, and it might be better suited to it's own EIP instead of being a sidecar of 4788. My 2c is that I'd rather do something smaller

**holiman** 17:34
I tested the 'minimal' approach in the geth PR: https://github.com/ethereum/go-ethereum/pull/27289/commits/2ce4c013b6c28b6ee9bee36e11de38e2a7b7536b . (I'm not trying to force that solution, just wanted to test it out and make it available for test generation. I'm open to using whatever fix we decide on)

**rjected** 17:58
Is there any plan to eventually remove hive tests that depend on live merge transition logic?

**marioevz** 18:13
We added 1 Wei to the precompile address on all tests just for devnet 8, and to wait for consensus on which solution to use in the long term

**marioevz** 18:13
We started removing them here: https://github.com/ethereum/hive/pull/795
At least for the engine API tests

**rjected** 18:16
awesome - not sure how I missed this, thanks!

**marioevz** 19:14
We can use this as well to fill tests if everyone agrees for devnet 8 I'm up for either 🙌

**lightclient** 20:59
would you be interested in championing such an eip?

**lightclient** 21:02
ultimately this only affects tests and new networks though, correct?


### 2023-08-01

**yperbasis** 07:57
Looks like a good option (set beaconroot precompile non-zero nonce). I agree that changing the empty rule is a more involved option that will require substantial code changes and testing.

**chfast** 11:03
So this is another precompile?

**yperbasis** 11:08
Yes, EIP-4788 introduces another precompile

**holiman** 13:50
A stateful precompile. Evmone will love it 🧌

**chfast** 17:23
Just deploy the real bytecode!

**ralexstokes** 20:00
PRs welcome 🙂 although it is a bit late in the game to be changing the EIP

**draganrakita** 20:53
What is reasoning behind stateful precompile, why dont we use same mechanism that we have for     
`BLOCKHASH` for `BEACONROOT`?

**draganrakita** 20:57
I cant find anything about it inside EIP, there is section about reusing of `BLOCKHASH` but there is nothing about having different opcode for `BEACONROOT`

**draganrakita** 21:01
I mean this is different way from something that we already had, and in EIP it is not expressed why is it made in that but just how to do it, should contain that part imo

**draganrakita** 21:02
I am not agains stateful precompiles, I am neutral, but this part is missing for me

**draganrakita** 21:07
<@539495253418180618> ping, as i see i didn't hit reply 🙂

**lightclient** 21:18
generally ppl want to get rid of the notion of clients having data they need to store persistently outside of the state - this EIP uses the model from EIP-2935 with some updates

**draganrakita** 21:28
Who are the people who is going to benefit of it, this is maybe first question and it is probably the answer. And second part is until we remove BLOCKHASH this is half solution (if we want to move to that direction)

**draganrakita** 21:30
This opens up in my mind a lot more question how to fully solve it, should be put values of both BLOCKHASH and BEACONROOT to stateful precompile, or maybe full blocks so any values can be read?

**lightclient** 21:31
well the block hash values are embedded in beacon roots so probably unlikely to duplicate the functionality

**draganrakita** 21:32
wdym by this, as beacon root can be used as a proof of block hash?

**lightclient** 21:33
yes you can make a proof about a block hash into a beacon root

**draganrakita** 21:33
But coudn't you do the same with blockhash, as beaconroot will be part of the block?

**lightclient** 21:33
no blockhash is the EL block hash

**draganrakita** 21:34
i know but arent block expanded with previous beaconroot? (Maybe i misread)

**lightclient** 21:34
ah that is true!

**draganrakita** 21:35
yeah it needs to be inside, so that it can be shared for example over p2p

**lightclient** 21:36
what do you mean?

**lightclient** 21:36
also you would only have access to the previous _previous_ beacon root if you use blockhash

**draganrakita** 21:36
for any sync when you get block over p2p you somehow need to know beaconroot, so it needs to be embedded inside block.

**draganrakita** 21:37
That is true, but can be have present beaconroot for block that is still not voted on? (We can't for BLOCKHASH)

**lightclient** 21:38
you need this to full sync, yes

**lightclient** 21:39
not sure if i understand the question?

**draganrakita** 21:39
not just full sync, but if you start to lag you probably need to fetch blocks from p2p and you would need beaconhash

**lightclient** 21:40
you would be getting the beacon root from your CL at that point

**draganrakita** 21:40
For BLOCKHASH you dont have hash for current block but just for past blocks, obvious reason is while executing transaction you dont have block hash, i dont know if this behaviour is similar for CL

**lightclient** 21:41
same behavior for the CL - you don't know the root of the current beacon block until the EL block is constructed

**draganrakita** 21:44
We are diverging now, beaconroot is going to be places inside header so it is not problem.

**draganrakita** 21:45
My point is you would have just previous beaconroot not previous of previous beaconroot.

**draganrakita** 21:46
But if you make proof in history then you will have previous of previous, i get now that part.

**draganrakita** 21:47
So to the main point, why is it needed as stateful precompile and who needs it

**lightclient** 21:54
So you can't really have just one beacon root at a time in EVM bc then it makes txs very brittle - you need to be included immediately so that the proof doesn't become stale. That means we need to store some number of beacon roots so we have some flexibility. We have a mechanism for this, it's how blockhash works. We could've reused that, but seems like most ppl think this design was a mistake and we should include it in state. That is ultimately how we got to a stateful precompile. Simple way to it is to store every beacon root into state keyed on timestamp. It didn't seem nice to add something with unbounded storage requirements, so a ring buffer was added.

**draganrakita** 21:57
"other the most ppl think it should be included in state" is not a discussion, answer to who and why  should be somewhere in EIP

**draganrakita** 21:59
I get that, but this was same reasoning that  `EIP-2315 simple subroutines` had, that we removed from Berlin, and we got that answer only when we asked who is going to use this and why

**lightclient** 22:01
> Roots of the beacon chain blocks are cryptographic accumulators that allow proofs of arbitrary consensus state. Exposing these roots inside the EVM allows for trust-minimized access to the consensus layer. This functionality supports a wide variety of use cases that improve trust assumptions of staking pools, restaking constructions, smart contract bridges, MEV mitigations and more.
the motivation section explains who plans to use it

**lightclient** 22:02
also i think rollups intend to use it so they don't need to store their own commitments to data posted on chain

**lightclient** 22:02
it's an improvement to block hash because it allows log size proofs to any historical block whereas today, outside the bound of 256 recent hashes it requires linear sized proofs

**draganrakita** 22:03
Isn't that reasoning for including BEACONROOT, not about stateful precompile?

**draganrakita** 22:04
We could always increment that number, i doesn't need to be 256.

**lightclient** 22:06
here is a good comment from alex on why a stateful precompile is preferred: https://ethereum-magicians.org/t/eip-4788-beacon-root-in-evm/8281/17?u=matt

**draganrakita** 22:10
This is great comment!

**draganrakita** 22:18
In essence it would allow you to with beaconroot of block N-1 to make direct proof to beaconroot of N-100 (for example),

**draganrakita** 22:19
You could still do that with headers, but you would need to include all header data from N-1,N-2...N-100.


### 2023-08-02

**holiman** 04:47
I am also curious about this. If this was done, the only thing the system would have to do is invoke it in each block, before processing txs, to store the root. Why was this path not chosen?

**holiman** 05:55
Relevant precursor: https://eips.ethereum.org/EIPS/eip-210

**ralexstokes** 15:01
i'm open to just enshrining bytecode and i also dont have the bandwidth to make that update before we would want to be in a position to have the EIP final in clients

**ralexstokes** 15:02
if someone wants to make a pass at it, they are welcome to

we would likely want to engage a process of formal verification/auditing of any bytecode we deploy and it is not clear to me if we can move quickly enough on this front to ship this EIP without delaying Cancun

**ralexstokes** 15:03
yeah, i only skimmed your back and forth here w/ lightclient but a big reason is to support a stateless client paradigm

**dimitry8570** 17:09
refilled tests with new Cancun names
https://github.com/ethereum/tests/pull/1224

**holiman** 17:33
It's a pretty tiny contract. I'll take a stab at it

**ralexstokes** 17:40
awesome! even if we don't have bytecode by tomorrow, let's discuss on ACDE tomorrow

**holiman** 19:32
I don't normally write solidity, so am a bit rusty. Here's a first draft, which does compile, and as far as I can tell does what it should: https://gist.github.com/holiman/83500097c6497336950817e869082c18 . 
The contract can be made both smaller and simpler if we have a separate `function` to retrieve values, e.g. callers can invoke`get(uint) returns hash`, but that does not match with the current pseudocode in the eip, hence why I had to mess about with calldata assembly.

**ralexstokes** 22:44
looks great! thanks for doing this 🙂 will chat about best way forward on call tomorrow


### 2023-08-03

**holiman** 07:56
I updated the solidity-flavoured version a bit. I don't know if it's possible to do 'naked' sstore/sload like that without using assembly, perhaps a solidity expert like <@425279588009246720> can take a peek to clean up any mistakes I made?

**chfast** 08:25
Looks nice, thanks <@211091239112671234> <@539495253418180618>. I considered writing everything in yul or huff (or both because we should get instruction perfect bytecode in the end). But you have done most of the work already 🙂

**draganrakita** 10:36
I don t normally write solidity so am a

**.fjl** 13:27
A little question about this, why would any bytecode even need to be enshrined? With the beaconroot contract deployed as a totally standard contract, the 'protocol spec' part of this EIP would just be 'make a call to this address every block' right?

**chfast** 13:43
I think by "enshrined" it was meant just what you said: this contract will be called by "system" every block.

**chfast** 13:46
System Contract Call Operation™

**holiman** 14:04
Yep: that, (and optionally auto-add it to the access-list, just like precompiles. This makes sense since it becomes loaded each block)

**holiman** 18:59
Are you on the ball btw? As in, can I ignore that contract a couple of days? I just want _somebody_ to be still working on it, so we can make a decision (and have a good enough contract) on the dencun call on monday.

**chfast** 19:02
I can't promise this unfortunately, because have some personal issues to handle these days.

**holiman** 19:13
Ah, ok no worries!

**rjected** 20:40
So I have had a question with this flavor of `rpc-compat` hive tests for a while - the "invalid" tests like this one:
https://github.com/ethereum/execution-apis/blob/main/tests/eth_getStorage/get-storage-invalid-key.io

Is there a place where this error message is defined or standardized? It doesn't seem at all critical to return the exact same error message, but hive just checks the diff of the text returned by the client. I implemented something in our fork of hive, which just checks that the response is an error, ignoring the message. Is this worth a PR? Or is there another take on error conformance that I'm not seeing?

**rjected** 20:41
the PR would be similar to this, without the `reth` client check:
https://github.com/paradigmxyz/hive/commit/aa7f74f684761578c4bf009ddf174c71a124b3a3

**lightclient** 22:55
I gave it a shot: https://github.com/lightclient/4788asm/blob/main/src/main.etk

**lightclient** 22:55
assembled it is 100 bytes


### 2023-08-04

**holiman** 06:06
In a


### 2023-08-07

**marioevz** 17:18
Hey, is this the one we will be going with for devnet 8? is that ok for all ?

**jochembrouwer** 18:10
Yes for me it is fine 😄

**jochembrouwer** 18:10
But I do recall on the call <@211091239112671234> <@543900561460822016> mentioned to give it 24h more or so since they wanted to update the comments?

**holiman** 18:11
Yeah I'd give it a bit more time

**marioevz** 18:12
Sounds good, I'll just start the changes on the tests but we won't release anything until consensus 👍

**jochembrouwer** 18:24
Hi <@892053833121923094> do you maybe have the fixtures for the Cancun pyspec tests? (I tried building these fixtures myself from `execution-spec-tests` but I get errors there, probably because the reference implementation does not support Cancun yet? I get e.g.

`Exception: failed to evaluate: ERROR(3): failed constructing chain configuration: unsupported fork "Cancun"`)

**marioevz** 18:35
Hey yes, we have a pre-release that we made some days ago and should contain the latest fixtures (before the 4788 bytecode changes):
https://github.com/ethereum/execution-spec-tests/releases/tag/v1.0.1

**jochembrouwer** 18:35
Oh right, sorry, should have checked the releases 😅 Thanks 😄

**marioevz** 18:36
no problem 🙂


### 2023-08-08

**jochembrouwer** 14:12
Hi <@892053833121923094>  <@755913785620824175> , the updated fixtures.tar.gz of 1.0.1 are likely wrong, see: https://github.com/ethereum/execution-spec-tests/pull/245 (comments)

**spencer_tb** 14:31
Thanks for the find - on it now! This was me sorry

Fixed 😄


### 2023-08-10

**marioevz** 14:42
Hey all 👋  we are practically ready with the test changes for EIP 4788 v2, but we have not merged anything yet, so just wanted to bring this up to see how everybody feels about merging this in the following days to the hive repo to have tests running on https://hivecancun.ethdevops.io/ (EVM blockchain tests too)
<@211091239112671234>  <@543900561460822016> <@508125616940515329>  <@583892532644151312> <@758579010027782144> <@827653956955406406>

**holiman** 14:43
Go for it! 🚀

**marioevz** 14:47
Here are the links to the test changes btw:
Issue with change list: https://github.com/ethereum/hive/issues/818
Hive Engine Suite: https://github.com/ethereum/hive/pull/820
EVM Tests: https://github.com/ethereum/execution-spec-tests/pull/246

**jochembrouwer** 14:47
I think currently all looks fine, but for devnet8 we likely want: https://github.com/ethereum/EIPs/pull/7456 so we might want to get that PR on EIPs merged first, then update tests?

**jochembrouwer** 14:48
I think a quote was (not sure who said this), first all clients should pass the (hive?) tests and then we can deploy devnet-8. Since it is likely (?) we get this bytecode in we might want to change this. Since this will especially change gas costs of callers of this precompile (since this now invokes EVM code)
Anyways: I am absolutely go with a (pre?)release of these tests 🙂

**marekm3498** 14:49
Let's go! 🙂 cc: <@1011612262743679036>

**marioevz** 14:54
Yes exactly, what I could see changing from the current EIP PR is the bytecode and therefore the address, but both of these things are super easy to update on the tests once we settle on a bytecode and address on later weeks, but I think it would be beneficial to have tests as is for now

**jochembrouwer** 14:55
All right then disregard my comment. Let's launch the tests 😄 🚀

**jochembrouwer** 14:55
It is certainly benificial to have the tests 😄

**marioevz** 14:57
Awesome 😄 we'll work on updating this and probably we will have the updates merged today, potentially a pre-release of the fixtures on the python EVM tests

**jochembrouwer** 14:59
Ok absolutely great 😄 Awesome! 🥳

**holiman** 15:07
Lifting this up a level, re 4788:

Oh one final q we didn't discuss yet: should the 'blessing' include adding the contract to accesslist, like we do for the precompiles?

**holiman** 15:07
Right now it is not subsidized. In original eip, it implicitly was, due to being a precompile.

**lightclient** 15:11
seems pretty reasonable to add the address to access list

**lightclient** 15:11
it is touched every block!

**holiman** 15:12
Yeah (but not every tx)

**holiman** 15:12
I can accept either. But I want it to be specified

**jochembrouwer** 15:13
I would like it to get into warm adresses such that we do not get https://eips.ethereum.org/EIPS/eip-3651 in the future 🙂

**lightclient** 15:13
btw i did add it to the PR yesterday: https://github.com/ethereum/EIPs/pull/7456/commits/72edbeece275114cbe34b7ee9df1da4ff0303c75

**holiman** 15:14
Ah my bad, missed it. I thought I subscribed to it, guess I wasn't

**holiman** 15:15
Geth pr needs update

**lightclient** 15:21
hmm after looking at the code to add to access list i think i am actually slightly against now

**lightclient** 15:24
originally i was in favor thinking it was more similar to 3651, but actually isn't, like martin said, it isn't touched each tx like coinbase is

**lightclient** 15:25
so we treat it more like a precompile - but naively adding it to the list of precompiled addresses causes issues with vm calls because we usually check if the call destination is a precompile and intercept it before creating an actual EVM frame (which we do want in the case of 4788 contract)

**lightclient** 15:25
so we'd have to add the 4788 address in some different way, check if cancun, etc

**parithosh** 15:25
4788-testing-tooling changes

**jochembrouwer** 15:29
It is accessed, right (?) because before every tx-processing the "system-tx" will write storage to the contract?

**lightclient** 15:29
no it is only once per block before tx processing begins

**jochembrouwer** 15:30
Ah ok right, coinbase accessed every tx and this one not

**jochembrouwer** 15:32
I think we should add this to the EIP nevertheless. Solidity will end up to `STATICCALL` this address anyways. We should mark it warm

**lightclient** 15:33
what is the argument for marking it warm though? it isn't touched each tx and it is a normal contract (not precompile)

**jochembrouwer** 15:35
Ok fair enough. I wanted to raise some semi-political points here regarding warm adresses but those do not hold for other adresses as well. (Such as: why are warm adresses not kept-warm across txs?)

**jochembrouwer** 15:36
So indeed: the "system tx" touches the adress but any other tx in the block is (currently) not able to observe this

**holiman** 15:47
I agree with this. I slightly favour _not_ adding it

**lightclient** 15:48
i'll leave this discussion open until tomorrow and then remove it from the warm list if no one else argues strongly for it

**jochembrouwer** 15:49
After a thought I think that it should not be added to warm 👍

**holiman** 15:52
The only reason to add it would be to make the new eip version "on par" with the first version. Which is not a technical reason. So yeah, let's not


### 2023-08-14

**jwasinger** 16:08
With pytest, is there a way to match against a specific test case and combination of parameters?  I'm guessing this involves formatting the value of `-k` correctly, but I can't figure out how.

**jwasinger** 16:08
I want to run a single failing test-case/parameter combination

**samwilsn** 16:08
I think so, and it uses square brackets. I can't remember more specifically than that 😅

**jwasinger** 16:09
ah.  I tried messing around with the square brackets but haven't found the magic syntax to get it working.

**jwasinger** 16:10
good to know that's the right direction though

**jwasinger** 16:26
it will print out lines like this:
```
FAILED tests/cancun/eip6780_selfdestruct/test_selfdestruct.py::test_selfdestruct_pre_existing[fork=Shanghai-eip_enabled=True-pre_existing-selfdestruct_contract_initial_balance=100000-multiple_calls_multiple_sendall_recipients_including_self_different_order] - ...
```

And I try:
```
>  ./venv/bin/fill -k 'test_selfdestruct_pre_existing[Shanghai-True-pre_existing-100000-multiple_calls_multiple_sendall_recipients_including_self_different_order]'
```

But it doesn't match anything .

**marioevz** 16:31
I always leave it out to vscode to deduce the command line for me 😂

**marioevz** 16:32
But this is an example of what it comes up for a single test case:
```
pytest ./tests/cancun/eip5656_mcopy/test_mcopy.py::test_mcopy_on_empty_memory[fork=Cancun-empty_memory-length=0-src=0-dest=0]
```

**marioevz** 16:33
So `<test file path>::<test function name>[<test parameters>]`

**jwasinger** 16:34
`zsh: no matches found: ./tests/cancun/eip5656_mcopy/test_mcopy.py::test_mcopy_on_empty_memory[fork=Cancun-empty_memory-length=0-src=0-dest=0]`

**jwasinger** 16:35
trying with bash

**jwasinger** 16:35
different error:  this time from pytest: `ERROR: file or directory not found: ./tests/cancun/eip5656_mcopy/test_mcopy.py::test_mcopy_on_empty_memory[fork=Cancun-empty_memory-length=0-src=0-dest=0]`

**jwasinger** 16:37
oh that's because the specific command is something that's not the `main` branch

**jwasinger** 16:37
no... I'm not on the main branch..

**marioevz** 16:37
I'm on main yes 👍

**marioevz** 16:38
This is the full command:
```
fill --until=Cancun './tests/cancun/eip5656_mcopy/test_mcopy.py::test_mcopy_on_empty_memory[fork=Cancun-empty_memory-length=0-src=0-dest=0]'
```

**marioevz** 16:38
If you're not in the root `execution-spec-tests` folder, the path might need to be changed but it should work

**jwasinger** 16:43
yup it works (and passes now that I am on the `main` branch 🙂 ). thanks

**marioevz** 16:45
If you're using vscode, I highly recommend setting up the `.vscode/settings.recommended.json`, it lists out the tests in the testing tab nicely and you can just pick any single one and run it very easily:
[attachment: image.png]


### 2023-08-17

**gumb00** 09:16
I'm trying to run the tests from https://github.com/ethereum/execution-spec-tests/pull/205 and getting
```
tests/prague/eof1/tests_execution_function.py:342
  tests/prague/eof1/tests_execution_function.py:342: PytestCollectionWarning: yield tests were removed in pytest 4.0 - test_eof_functions_contract_call_succeed will be ignored
    def test_eof_functions_contract_call_succeed(_):
```
what does this mean, I have too new pytest?

**gumb00** 10:05
uhm maybe these tests actually pass and it's just a warning, but pytest summary in the end doesn't say so

**spencer_tb** 10:31
uhm maybe these tests actually pass and

**dimitry8570** 19:45
Just merged over 800 pyspec cancun tests 
https://github.com/ethereum/tests/pull/1282


### 2023-08-21

**jwasinger** 13:37
I want to add comments to some yul code I am writing for a test case using execution-spec-tests.  What's the proper way to write a `//` in the python format string

**jwasinger** 13:37
?

**jwasinger** 13:37
have tried escaping them (`\/\/`) but that doesn't work

**spencer_tb** 15:58
I usually use  `//`  for example within the yul snippet of this testcase: https://github.com/ethereum/execution-spec-tests/blob/main/tests/homestead/yul/test_yul_example.py#L29-L38

**spencer_tb** 15:59
And for f-strings this example might help using `Template`: https://github.com/ethereum/execution-spec-tests/pull/54/files#diff-6e7069ab173e2db0e414caf88ab7e0191a4cd5def3ae76cf7a3bc24d59569e44R218-R242


### 2023-08-22

**chfast** 18:03
It seems since `London` retesteth has started sending `"blockHashes"` to t8n. What is the status of `BLOCKHASH` support in state tests?


### 2023-08-23

**chfast** 13:53
Does `execution-spec-tests` have any TSTORE tests?

**_shemnon** 14:22
Doesn't look like it.  reference test cover a lot of ground - https://github.com/ethereum/tests/tree/develop/EIPTests/StateTests/stEIP1153-transientStorage and https://github.com/ethereum/tests/tree/develop/EIPTests/BlockchainTests/bcEIP1153-transientStorage

**chfast** 14:24
I have these covered. I was looking for moar... https://github.com/ethereum/execution-spec-tests/pull/230

**_shemnon** 14:24
Blockchain tests for tstore are one of the examples where blockchain tests add value that statetest cannot.  They test that tstore is cleared between transactions of the same account.


### 2023-08-26

**dimitry8570** 16:00
But its generated by t8n, which will not preserve the tstore information from the previous call. So the tests must be run in a different way than t8n tool runner. 

Which the best is hive slow chain syncing each test as a blockchain


### 2023-08-28

**jwasinger** 14:37
ah okay.  so normal `//` actually works in f-strings.  I think I was conflating an error from something else as being caused by "mal-formatted" comments.

**jwasinger** 14:38
another question:  how do you recommend running the CI for `execution-spec-tests` locally?  I have tried running `tox` standalone as well as using https://github.com/nektos/act to run the entire workflow locally but I'm getting errors from both of these.

**spencer_tb** 15:06
running tox in `execution-spec-tests`


### 2023-09-04

**jwasinger** 13:32
hey I'm getting a new error when I try to fill tests after rebasing my branch of execution-spec-tests over latest `main`:

```
> ./venv/bin/fill tests/cancun/eip6780_selfdestruct/ --fork=Cancun --evm-bin=$(which evm)

  File "/Users/jwasinger/projects/execution-spec-tests/venv/lib/python3.10/site-packages/_pytest/assertion/rewrite.py", line 178, in exec_module
    exec(co, module.__dict__)
  File "/Users/jwasinger/projects/execution-spec-tests/src/ethereum_test_tools/common/types.py", line 28, in <module>
    from trie import HexaryTrie
ImportError: Error importing plugin "pytest_plugins.test_filler.test_filler": No module named 'trie'
```

**spencer_tb** 16:51
A fresh install should hopefully do the trick:
```
source ./venv/bin/activate
pip install -e .[docs,lint,test] --force-reinstall
``` 
or even `pip install trie` but the former would be better

We added `trie` as a dependency very recently: https://github.com/ethereum/execution-spec-tests/commit/1d1a777cb265ae8cadc7b198eb9563f92aac7034#diff-fa602a8a75dc9dcc92261bac5f533c2a85e34fcceaff63b3a3a81d9acde2fc52R34


### 2023-09-05

**jwasinger** 07:37
👍 thanks

**jwasinger** 07:42
one other issue:  it appears filling cancun tests is failing.  I have a draft PR I am working on to get them working https://github.com/ethereum/execution-spec-tests/pull/287

**jwasinger** 08:38
ah, <@755913785620824175> cleared this up for me.  tests are being filled with a patch of `t8n` atm: https://github.com/marioevz/go-ethereum/tree/cancun-t8n


### 2023-09-15

**draganrakita** 11:22
Small question about `ethereum/tests`, why is test `blobhashListBounds7Filler.yml` marked to have exception `TR_BLOBLIST_OVERSIZE`?
here: https://github.com/ethereum/tests/blob/ccb8a77534be6dd43d7dc42d928b84516ff47e5f/src/EIPTestsFiller/StateTests/stEIP4844-blobtransactions/blobhashListBounds7Filler.yml#L24

**draganrakita** 11:37
hm all eip4844 tests that have `expectException` have a different state root from what we are getting.

**draganrakita** 11:37
* `"emptyBlobhashList.json" // '>=Cancun': TR_EMPTYBLOB`
* `"wrongBlobhashVersion.json"  // '>=Cancun': TR_BLOBVERSION_INVALID`
* `"createBlobhashTx.json" // '>=Cancun': TR_BLOBCREATE`
* `"blobhashListBounds7.json" // ">=Cancun": "TR_BLOBLIST_OVERSIZE"`

**draganrakita** 11:38
`blobhashListBounds7` and `blobhashListBounds6` are very similar but I am not sure why `Bound7` is marked as  `TR_BLOBLIST_OVERSIZE`


### 2023-09-18

**dimitry8570** 17:30
Max number of blobhashes in tx is violated

**dimitry8570** 17:30
Check that you reject tx with invalid blob rules

**dimitry8570** 17:30
https://github.com/ethereum/tests/issues/1293


### 2023-09-19

**dimitry8570** 08:12
https://github.com/ethereum/tests/releases/tag/v12.4

**_shemnon** 18:18
When will general state tests and blobkchain tests be filled for Cancun?  V13.x?

**dimitry8570** 19:31
Yes. Once the specs are frozen and implemented so not to refill it many times.


### 2023-09-20

**chfast** 10:20
Are there any tests for EIP-6780 in ethereum/tests?


### 2023-09-27

**macfarla** 03:33
Hive test Q - is there doc or example on how to use Dockerfile.local ? Wanting to change the base docker image for besu but not sure how to verify changes to Dockerfile.local https://github.com/ethereum/hive/pull/889

**parithosh** 08:25
not a hive dev, but assuming you can mod the `configs/cancun.yaml` client definition to point to `Dockerfile: local` instead of `Dockerfile: git`. (https://github.com/ethereum/hive/blob/057bebf3b86da35cbdfe9bd8b2cefd651c25c2a4/configs/cancun.yaml#L3)

then running hive and using the cli commands to just test besu should use the dockerfile.local you have modified.

**spencer_tb** 13:29
I think we need to update the documentation: https://github.com/ethereum/hive/blob/master/docs/commandline.md#client-build-parameters

But yeah exactly what pari mentioned, create a `config.yaml` and point it to the Dockerfile you are building with, calling the config file when running with hive: `./hive ... -client-file config.yaml ...`

To point to  `Dockerfile.local`  we can use the following in `config.yaml`:
```
- client: besu
  dockerfile: local
  build_args:
      local_path: besu_local
```

Just make sure to copy the client base repo within `./clients/besu/` and refer to it in the config within `local_path`, e.g the names here match `besu_local`:
```
cp -r besu/ ../hive/clients/besu/besu_local
```


### 2023-09-28

**macfarla** 01:16
thanks, the bit I was missing was copying the client base repo...

**dimitry8570** 12:23
Yes in Pyspecs


### 2023-10-23

**.fjl** 08:45
Anyone from team <@&836981603216654336> here to help out with a hive question?

**.fjl** 08:45
I'm updating the older sync tests to work with a post-merge chain

**.fjl** 08:45
and running into difficulties with besu because it still checks the PoW on imported headers

**.fjl** 08:46
when sync is triggered by the engine API, there should be no need to check it because all block hashes are known

**.fjl** 08:47
So I'm hoping there is some kind of internal flag to disable these checks

**gtrintinalia** 09:34
Hey <@194432762315407360> maybe try --skip-pow-validation-enabled

**.fjl** 15:28
<@761154847432769577> it didn't work, unfortunately

**robocopsgonemad** 18:45
would you mind sending the genesis config and startup params you are using?


### 2023-10-26

**robocopsgonemad** 15:42
question on the t8n tests in retesteth: did we change the key in the env.json from `beaconRoot` to `parentBeaconBlockRoot` and if so where is the place upstream that standardizes on it? it's an easy fix, I just want to make sure it's not gonna break other env.jsons

**robocopsgonemad** 15:43
https://github.com/hyperledger/besu/issues/6092

**robocopsgonemad** 15:43
probably for <@393119312350543872>

**marioevz** 15:45
I think this one is my fault, I remember changing it to match geth, but it also made sense to me back then because this is the name used in the EIP (it uses `parent_beacon_block_root`)

**dimitry8570** 15:49
Yes it was changed around 2 months ago to match geth t8n, pyspec and eip

**robocopsgonemad** 16:05
interesting, where should I be looking for an upstream commit that made that change, i didn't see it in retesteth

**danceratopz** 16:17
It might only be visible in the fixtures, not in retesteth itself. Here's thee commit that effects test fixtures generated by execution-spec-tests:
https://github.com/ethereum/execution-spec-tests/commit/9191b956f23f0974b96bcfbaee42787d7e4c2b07

**robocopsgonemad** 16:19
ok, then I'm not gonna feel bad about not having any test coverage on this

**danceratopz** 16:19
Hopefully, these days, we'd add that to the breaking changes in our fixture release notes here:
https://github.com/ethereum/execution-spec-tests/releases


### 2023-11-11

**jordydutch** 21:39
Is it possible to get some Sepolia ETH from someone please 😅  I already used the Faucet


### 2023-11-12

**yaxir137** 20:33
hope this is the right channel for the question

**yaxir137** 20:33
how i can broadcast a enode address to another physical machine on the same network, in geth

`"enode://d542cd9b172b59612d67b02ea2ac3f1f4a4e6e4b8e2760a35ba4806151a7@127.0.0.1:31303?discport=0"`

take for example, this as my enode address
as you can see, it is tied to localhost and port 31303
how then, can this enode be discovered by geth running on another machine ( albeit on the same Local network )


### 2023-11-13

**parithosh** 08:48
I would use geths static peer feature or follow this : https://geth.ethereum.org/docs/fundamentals/peer-to-peer


### 2023-11-15

**yaxir137** 00:03
thanks!

**yaxir137** 00:04
does this work on private testnet ?

(please tag me if you decide to answer)

**mariusvanderwijden** 06:29
yes

**yaxir137** 12:53
thanks for confirming - i have one final question,

if on Node A, i am running a full fledged PoS network (with geth + lighthouse + validator clients ) 

on Node B, i just run geth (without lighthouse or validators, yet) JUSt to check connectivity with the other geth (on Node A) - will the geth on Node B connect to the one on Node A ?

**mariusvanderwijden** 12:57
yes it will, you can use debug.vmodule("p2p=5") to increase the log level of the peering to figure out why your nodes are not connecting to each other

**yaxir137** 12:57
thank you!

**yaxir137** 13:10
[attachment: Screenshot_2023-11-15_at_14.01.43.png]
[attachment: Screenshot_2023-11-15_at_14.10.15.png]

**yaxir137** 13:10
i get these logs

**yaxir137** 13:11
i can also show you my enode address, i am not sure why or how the tcp port is not supplied

**yaxir137** 14:43
can anyone help ?


### 2023-11-16

**yaxir137** 01:05
<@360491619402776577> please help


### 2023-11-25

**xrchz** 20:14
can anyone advise on where to find and how to interpret some evm tests, that I want to use to validate a new formal model of the evm?

**xrchz** 20:15
the json test files in github.com/ethereum/tests seem to vary quite a lot in their format and I can't find a complete spec


### 2023-11-26

**dimitry8570** 15:19
VmTests were integrated in state tests. Basically if you look at BlockchainTests/GeneralStateTests  its pre, 1 tx and post state. You don't even need to calculate blockheader fields 

And the rest of blockchain tests have multiple blocks with multiple txs are more complicated to test vm

**xrchz** 16:03
what is the format of the state?

**xrchz** 16:03
https://discord.com/channels/595666850260713488/706868829900505180/1178365136973606962


### 2023-11-27

**dimitry8570** 07:15
You don't need to implement state hashing necessarily to test the vm logic.

You can just compare that the list of accounts produced on your side is same as in test's post. Then you can bother with hashing and merkle trees once you pass the tests.

**phucthai** 11:39
Can anyone advise me on what change we need to make in go-ethereum to create a shadow fork?

**mariusvanderwijden** 11:41
There are no changes needed in geth for a shadow fork. You can run stock geth on shadowforks

**phucthai** 11:42
It's quite straightforward before the merge (in PoW). But after the merge, how can we change the validator sets for the shadow fork?

**mariusvanderwijden** 11:44
<@199561711278227457> probably has the answer to that

**phucthai** 11:46
thank you

**parithosh** 13:28
I'm writing something up today as a decent number of people have asked for an updated doc. I'll share it in a bit 🙂

**phucthai** 14:39
cool! thank you

**chfast** 16:47
<@892053833121923094> <@755913785620824175> is Dan here?

**marioevz** 16:47
Yes 😄 <@547171287831805972>

**chfast** 16:50
<@547171287831805972> <@892053833121923094> We talked during devconnect that we need state tests for Cancun. But we make the progress to the point all Cancun EIPs are implemented + `ShanghaiToCancunAt15k` and we can execute all fixtures (v1.0.6, develop) as they are. So you can de-priority this task.

**marioevz** 16:51
Amazing! We still want to have this format ready to increase coverage as there are some blockchain tests that do not cover the new tx type, so I hope we can have it implemented in the next few weeks

**chfast** 16:54
We can test both if you have these 🙂

**chfast** 16:55
Is it safe to skip https://github.com/ethereum/tests/tree/develop/BlockchainTests/Pyspecs ? I assume they should be the same tests as in `fixtures.tar.gz`.

**spencer_tb** 16:56
Safe to skip! Exactly 👌

**parithosh** 17:48
first version: https://notes.ethereum.org/@parithosh/shadowfork-tutorial


### 2023-11-28

**phucthai** 06:15
I have another question regarding the shadow fork. Do we use a different network ID to prevent sending blocks of the shadow fork to other nodes? Or do we just let the nodes reject those blocks after verification?

**parithosh** 09:39
depends what you want to do, we keep the same ID because we want to stay peered to the canonical network. That way we still get txs via gossip. The main chain will just reject everything because its produced by invalid validators on the canonical chain.


### 2023-11-30

**xrchz** 21:43
there's no accounts in the post, it's just a hash

**xrchz** 21:43
e.g. I'm looking at <https://github.com/ethereum/tests/blob/develop/GeneralStateTests/stAttackTest/CrashingTransaction.json>


### 2023-12-01

**dimitry8570** 05:44
In its blockchain version. BlockchainTests/GeneralStateTests

**phucthai** 08:40
I am trying to launch a shadow fork but the shadow fork nodes drop connections with other nodes as the received "invalid" blocks. Can we change the config to avoid this? Or we need to change the code?

**parithosh** 08:44
They stay peered for some duration, the exact duration depends on the clients themselves. But after a point, its inevitable that they unpeer. In the end you do have an invalid chain when compared to the canonical network and the canonical network should not get spammed by your txs/blocks.

**phucthai** 08:48
Then how can we use the transactions in the canonical network for the shadow fork?

**parithosh** 08:50
as long as you stay peered, usually in our tests its like < 3 days, you'll continue importing txs. Once you unpeer, no more txs. Shadowforks are short term tests to check a certain fork/behaviour. They aren't meant to be long term things. You could use tools like this one if you want to extend the lifespan: https://github.com/ethpandaops/mempool-bridge

**phucthai** 08:51
cool, thank you


### 2023-12-05

**racytech** 15:35
In the `BlockchainTests/InvalidBlocks` some blocks are valid and some of them are not correct? The purpose of it is to test how software will react to different scenarios?


### 2023-12-11

**spencer_tb** 10:37
Within `ethereum/execution-spec-tests` we have some invalid blockchain tests that will start with valid blocks - maybe setting up a specific scenario - where the final block in the tests is invalid

**spencer_tb** 10:40
As I understand the question is referring to the tests within `ethereum/tests` - my assumption would be the same if there are multiple blocks within a tests, i.e valid block/s where the last is invalid, but if there is only one block in the test then it should be invalid

**racytech** 12:53
Thanks! I was referring to `BlockchainTests/InvalidBlocks/ bcEIP1559/baseFee.json` case  `baseFee_London`. Seems like there are 4 total blocks and 3d one is invalid if I get it right

**dimitry8570** 19:59
There some blocks expect an exception when you try tonimport it. Not just the last one.

**dimitry8570** 20:00
Valid blocks build scenario.
Then invalid ones come to check exceptions
Then again more valid blocks can continue changing the chain and so on


### 2023-12-12

**chfast** 15:04
<@547171287831805972> <@755913785620824175> We actually added a feature to export some of the evmone unit tests in state test format. Not everything is good yet but including them later in the execution-spec-tests releases?

**danceratopz** 16:09
Hey <@425274498732916736>, very nice! Thanks for sharing, it would certainly make sense to make them available to other teams. I'll discuss with the team, but I think we could readily add an evmone build to our fixture release CI flow and generate them there (perhaps from a known, tagged version of evmone?). Added to: https://github.com/ethereum/execution-spec-tests/issues/360

I'd suggest making the fixture names more verbose so that developers can locate the original unit test source more easily. And prefixing them with  `evmone`. In the next execution-spec-tests release, fixture names will correspond to the test file, function and parameters that generated the fixture, so it it can be located more easily, for example:
```
tests/berlin/eip2930_access_list/test_acl.py::test_access_list[fork_Berlin-blockchain_test]
```
I.e., `source_file::function_name[test_parameters]`

Just copying in the process here for others to follow along (please comment if I missed something):
```bash
export EVMONE_EXPORT_TESTS=exported_tests
build/bin/evmone-unittests --gtest_filter=state_transition.\*
ls exported_tests/state_transition/
# -> 
# block  create  eof  selfdestruct  trace  transient_storage  tx
```

**chfast** 19:13
Yes, this is how it can be done. However, there are number of thing we can provide on our side.
1. We can create a fixture package on evmone's releases. So your part would be to download it and repackage.
2. We can also provide some docker images so you can generate with docker instead of building evmone.


### 2023-12-13

**yaxir137** 15:26
Hi all

**yaxir137** 15:26
geth registers the peer but does not import blocks ?
[attachment: image.png]

**yaxir137** 15:26
please help!

**empir.ether** 19:27
Why?

**yaxir137** 21:53
that is exactly my question, can you help me ?

**yaxir137** 21:53
i published a more detailed question here; https://ethereum.stackexchange.com/questions/158283/geth-and-lighthouse-peers-are-added-but-none-of-them-are-downloading-importin

**yaxir137** 21:53
please check and help me


### 2023-12-14

**chfast** 07:57
Is there any tool to extract a Mainnet transaction/block as a blockchain test?

**danceratopz** 07:59
Not yet, but we'd love to have one:
https://github.com/ethereum/execution-spec-tests/issues/323


### 2023-12-15

**dimitry8570** 10:11
In order to do that you will have to get pre state of that block

**chfast** 11:53
Sure. But nodes have this information

**dimitry8570** 11:54
I mean full state, it can be too big. Is there a way to extract only that part of the state that was used by a particular block?

**chfast** 12:10
Yes. You need the transaction witness

**_shemnon** 16:36
state-tests don't have any fields for trie witnesses, correct?  If you don't care about matching the exact state root all of the reads can be pulled out and the trie building can be used to create state assertions.

**_shemnon** 16:36
But with verkle we will want to get witness data.  A block witness is practically a self-contained state-test already if witness data is loaded in.


### 2023-12-18

**chfast** 11:27
No, I want exactly the same transaction execution result. But while you are re-executing a transaction in a full node you can note the values in the state the execution accesses and later add these in the test pre state.

**chfast** 11:28
<@393119312350543872> <@892053833121923094> Where should I report potentially missing test cases?

**dimitry8570** 11:31
Test repo issues


### 2023-12-19

**racytech** 20:20
Was it made intentional that invalid block #3 followed by valid block #3, so one invalid has the same block number as valid? https://github.com/ethereum/tests/blob/develop/BlockchainTests/InvalidBlocks/bcEIP1559/baseFee.json#L757-L900


### 2023-12-26

**dimitry8570** 20:38
Yes. It is expected to make the valid chain off block stream. That way building 1 valid chain can test many invalid blocks scenarios on top of it


### 2023-12-29

**.fjl** 11:02
Hi guys, this is just to let you know we have *finally* updated the eth & snap protocol tests for the merge.

**.fjl** 11:02
In fact, <@543900561460822016> has extended the eth tests to cover some Cancun-related scenarios as well.

**.fjl** 11:03
However, we are having trouble getting clients to accept the test chain.

**.fjl** 11:04
At the moment, only Geth and Nethermind seem to be able to load the chain correctly

**.fjl** 11:05
Please check https://hivetests.ethdevops.io/#suite=eth with the latest run to find the issue

**.fjl** 11:48
BTW, the snap protocol tests use the same chain as eth, and have much better error reporting now. So if we can make the chain load with e.g. besu, it will be a step on the way toward passing snap tests too.


### 2024-01-26

**marioevz** 16:45
Execution spec tests new release ✨  https://github.com/ethereum/execution-spec-tests/releases/tag/v2.0.0

There are breaking changes included, so please take a look at the release notes!

**chfast** 20:49
`ShanghaiToCancunAtTime15k` is not valid revision for a StateTest.

**marioevz** 21:11
Thanks for checking the tests and bringing this up! It's an easy fix and can be avoided completely in the future by throwing an exception if a state test attempts to use a transition fork, I'll open up a PR with the fix asap 👍

**chfast** 21:18
I reported the issue. I think you should resolve the concrete fork name at test generation using the block number.

**chfast** 21:20
How are you generating a `StateTest` when the test definition has multiple transactions/blocks?

**marioevz** 21:40
It doesn't allow multiple transactions or blocks, it's just that it allows for any fork, and possibly when converting the tests from blockchain tests we left some test with the transition fork


### 2024-01-29

**gumb00** 15:30
Can we please merge an update to EOF tests? https://github.com/ethereum/tests/pull/1319

**spencer_tb** 15:35
This is fixed here 🐛 :  https://github.com/ethereum/execution-spec-tests/releases/tag/v2.1.0

**chfast** 22:13
Thanks. No more issues from evmone side. https://github.com/ethereum/evmone/pull/799


### 2024-02-01

**_shemnon** 15:40
No immediate action, but it looks like we need to think about how to add code chunking to reference tests.  For both legacy and EOF we need tests that verify, from a transaction and prestate, the code chunks used in a verkle execution. And similarly verify from a set of code chunks that clients can execute properly.


### 2024-02-05

**closer__** 11:55
could smb merge this PR in hive? 
https://github.com/ethereum/hive/pull/985

**.fjl** 12:01
It's merged

**closer__** 14:23
are there any plans to deprecate clique in hive?


### 2024-02-09

**.fjl** 12:11
I am working on it

**.fjl** 12:12
The only remaining use is in the interactive rpc tests

**ryanleeschneider** 20:54
While I don’t think this affect the hive tests I did notice recently that the current Suave testnets are Clique: https://github.com/flashbots/suave-specs/blob/main/specs/rigil/README.md

**ryanleeschneider** 20:55
More just an FYI/TIL.


### 2024-02-14

**dimitry8570** 14:08
https://github.com/ethereum/tests/releases/tag/v13.1


### 2024-03-13

**dimitry8570** 14:05
https://github.com/ethereum/tests/releases/tag/v13.2


### 2024-03-26

**chfast** 20:22
The Cancun blockchain tests look to be completely broken.

**chfast** 20:23
```
evm blocktest ~/Projects/ethereum/tests/BlockchainTests/ValidBlocks/bcExample/basefeeExample.json
INFO [03-26|21:23:01.038] Persisted trie from memory database      nodes=3 size=401.00B time="5.898µs" gcnodes=0 gcsize=0.00B gctime=0s livenodes=0 livesize=0.00B
test basefeeExample_Cancun: genesis block hash doesn't match test: computed=88f10c947876, test=3f820e969b47
```

**dimitry8570** 20:25
Check from latest develop

**jochembrouwer** 20:25
Yes Dimitiry has fixed this

**chfast** 20:25
The genesis hash is wrong. evmone reports the same.

**jochembrouwer** 20:26
EthereumJS had it as well 🙂

**dimitry8570** 20:27
There was an issue with beacon root logic being activated on genesis. Which is unclear from eip should it work on genesis or not. So I disabled it because genesis seems rather static.

**chfast** 20:28
ok, just I cannot track all discord channels and GH issues + PRs. So I'm only tracking latest releases. And v13.2 is two weeks long.

**dimitry8570** 20:28
Should make a hot fix then

**jochembrouwer** 20:29
Yeah I just checked I actually had a discussion with Dimitry on the EthereumJS dicord about this

**chfast** 20:32
We can make a quick CI or I can check manually next time.

**dimitry8570** 20:45
My fault, I made a release too quick

**_shemnon** 21:58
Will there be a 13.3 to address this?

**jochembrouwer** 22:06
If someone wants to test without waiting for a release, EthereumJS failed 13.2 but passes on https://github.com/ethereum/tests/pull/1357


### 2024-03-27

**dimitry8570** 06:24
Yes. The fix is already there

**chfast** 08:23
I'm using this commit: https://github.com/ethereum/evmone/commit/879d00cac6cca07d9c3bc7af9d92a508332d773b#diff-21b1fe66043572c76c549a4fc5f186e9a69c330b186fc91116b9b70a4d047902R467-R468


### 2024-04-04

**draganrakita** 11:25
<@393119312350543872> we talked in EOF call to merge EOF verification related test (this PR: https://github.com/ethereum/tests/pull/1339), those does not have fillers but are very useful for testing. It would be easier to iterate for us when they are merged.

**dimitry8570** 12:04
If it doesn't have fillers I can't track its updates and can't ask other eof tools to regenerate or track how they execute it.

Does eof planned to be included into next HF?

**draganrakita** 12:21
Yeah, EOF is very probably going in Prague.

**draganrakita** 12:22
We could have at least two evm impls check (manually) if new changes are okay, but we need a place where those changes are going to converge. Idea is to find the way in future to convert those to standard test, but in meantime merging them in this form would be helpful.

**dimitry8570** 12:45
Do you want python scripts support for this type of tests? So that you can use scripting to design the bytecode ?

**draganrakita** 14:00
It is better question for <@907931206081990666>, <@275684146658148352>, would assume these are low priority rn and endgoal would be to use statetest for it (It seems possible to trigger them with TXCREATE)

**dimitry8570** 14:04
Thats how I initially was doing that. But we went with t9n tool that covers some few cases that TXCREATE can't.  If you can use state test format for it, you can use python scripts already.

**dimitry8570** 15:41
What is your current approach to generate eof code?

**pdobacz** 17:29
`evmone` has a basic DSL which supports formatting of (some) opcodes and outputs formatted eof containers, random example from `evmone`'s tests to give an idea:
```
deploy_container = eof_bytecode(bytecode(OP_DATALOADN) + "0040" + ret_top(), 2).data(deploy_data, deploy_data_size);
init_container = eof_bytecode(returncontract(0, 0, 32), 2).container(deploy_container);
eof_bytecode(sstore(0, eofcreate().container(0).input(0, 0).salt(Salt)) + sstore(1, 1) + OP_STOP, 4).container(init_container);
```

**dimitry8570** 17:39
I think we can make it much user friendlier in python scripts.

**dimitry8570** 17:40
And most importantly the scripts will hold the source and the logic, not a bytecode so the tests will be editable


### 2024-04-11

**chfast** 20:00
Are there any tests already for Prague in execution-spec-tests?

**danceratopz** 20:10
Hi Pawel, not yet, <@892053833121923094> started working on EIP-2537 (BLS12-381 Precompiles Tests), but it's still a WIP, https://github.com/ethereum/execution-spec-tests/pull/499. 

You can check which tests are available in main here (currently empty 🙃 ) https://ethereum.github.io/execution-spec-tests/main/tests/prague/ - of course you're always welcome to check directly with us!

Was there something particular you were looking for tests for?

**chfast** 20:15
Yes, we want to migrate EOF execution tests. I want to start with some examples to get familiar with the infra and get feedback from you.


### 2024-04-12

**chfast** 10:08
Can you run `fill` in parallel?

**marioevz** 15:26
Yes, just use `fill -n auto`

**chfast** 15:30
70s, still slow 🙂

**marioevz** 16:21
Yes I think one of the bottlenecks is having to spawn a process for each call to t8n, eels team has a prototype which makes t8n a server, and it’s even faster than geth for filling


### 2024-04-13

**chfast** 05:38
When do you have the next testing call?


### 2024-04-14

**danceratopz** 09:25
We'd love a speed up, too, but typically for local test development you're only interested in filling a few tests. 

Is that the case?

If so, you can select a subset of tests by either:
1. Providing a path the test directory/module of interest to `fill`.
2. Use `fill -k` with a search pattern to select tests of interest.

For example:
```console
fill 
tests/prague/eip663_dupn_swapn_exchange
```
or 
```
fill -k eip663
```

**danceratopz** 09:28
Seems the fortnightly testing call was paused following Dencun deployment? Looks like we should revive it now. 

But we'd be happy to have more dedicated eof call, as required.

**chfast** 14:38
Sorry, I wasn't serious. This works good.

**chfast** 14:39
So maybe you can join the next EOF call on Wed?

**marioevz** 21:38
I can join too, I think the main topic should be course of action, we have a lot of code that it’s already in place to generate tests, but it needs to be updated to match the latest spec


### 2024-04-16

**chfast** 08:11
We can port the EOF builder from C++ to Python. Are you interested or you will have something like this soon?

**danceratopz** 08:22
Where does the existing EOF builder live, can you link it plz?

**chfast** 08:24
https://github.com/ethereum/evmone/blob/24a3214c291002e4a9848c72bb975a1805178d4c/test/utils/bytecode.hpp#L96


### 2024-04-19

**chfast** 07:27
What does the "deselected" test mean? An I doing something wrong?

**chfast** 07:27
```
fill --evm-bin=~/Projects/ethereum/evmone/build/release/bin/evmone-t8n tests/prague/eip663_dupn_swapn_exchange --until=Prague -v
================================================================================================================== test session starts ==================================================================================================================
platform linux -- Python 3.11.6, pytest-7.3.2, pluggy-1.2.0 -- /home/chfast/Projects/ethereum/execution-spec-tests/venv/bin/python
Executing tests for: Frontier, Homestead, Byzantium, Constantinople, ConstantinopleFix, Istanbul, Berlin, London, Paris, Shanghai, Cancun, Prague
evmone-t8n 0.12.0-dev+commit.2f05dc89, solc version 0.8.21-develop.2023.7.19+commit.d9974bed.Linux.gpp
cachedir: .pytest_cache
rootdir: /home/chfast/Projects/ethereum/execution-spec-tests
configfile: pytest.ini
plugins: xdist-3.3.1, cov-4.1.0
collected 3 items / 1 deselected / 2 selected

tests/prague/eip663_dupn_swapn_exchange/test_dupn.py::test_dupn_example[fork_Prague-blockchain_test] PASSED                                                                                                                                        [1/3]
tests/prague/eip663_dupn_swapn_exchange/test_dupn.py::test_dupn_example[fork_Prague-blockchain_test_hive] PASSED                                                                                                                                   [2/3]
tests/prague/eip663_dupn_swapn_exchange/test_dupn.py::test_dupn_example[fork_Prague-state_test] PASSED                                                                                                                                             [3/3]

============================================================================================================ 3 passed, 1 deselected in 0.07s ============================================================================================================
```

**chfast** 08:02
Also something is wrong with printing storage exception

```
>                   raise Storage.KeyValueMismatch(address=address, key=key, want=self[key], got=0)
E                   ethereum_test_tools.common.types.Storage.KeyValueMismatch: <exception str() failed>
```

**_shemnon** 17:42
The current head has some old EOF features, here's a PR to fix - https://github.com/ethereum/execution-spec-tests/pull/517

**_shemnon** 17:43
There were some nuances around non-returning sections and what is and is not allowed that was missed.  Fodder for future negative tests


### 2024-04-22

**dimitry8570** 09:42
does all clients agree with this tests? 

https://github.com/ethereum/tests/pull/1367

**dimitry8570** 09:45
deselected means the test was filter out. for example you are filling with `-m state_tests`, so blockchain tests are deselected.


### 2024-04-23

**chfast** 14:23
This is great. evmone is now failing only single test: `tests/prague/eip3540_eof_v1/test_execution_function.py::test_eof_functions_contract_call_fail[fork_Prague-blockchain_test-overflow_recursive_callf_sstore]`.

**_shemnon** 14:24
Sounds like an off by one, not sure whose though 🙂

**chfast** 14:29
I'm not sure right now, but also don't have time do check it right now. Just wanted to report the big improvement.

**bchain99** 16:56
Hi folks, I want to load test test an EVM rollup. I am currently using https://github.com/ethpandaops/goomy-blob to run some EOA transfer load but would love a more specific workload. curious to know how EL teams are load testing their EL clients!


### 2024-04-24

**chfast** 12:48
Should I try to fix these python linter issues? https://github.com/ethereum/execution-spec-tests/pull/502

**chfast** 16:19
### Test coverage

I'm updating CI for evmone to report coverage from ethereum/tests and execution-spec-tests with distinct "tags" (called "flags" on codecov).

This will be running automatically. You can get the version of execution-spec-tests used in the `circle.yml`.

E.g. 
- execution-spec-tests: https://app.codecov.io/gh/ethereum/evmone/pull/875/tree/lib/evmone?flags%5B0%5D=execution-spec-tests
- ethereum/tests: https://app.codecov.io/gh/ethereum/evmone/pull/875/tree/lib/evmone?flags%5B0%5D=ethereum-tests


### 2024-04-25

**dimitry8570** 09:57
Yes no problem, you just can add the word to a whitelist

**dimitry8570** 09:59
Pawel, dose evmone fail the ethereum/tests including legacy because there are tests that still create contract if the dest has non empty storage

**chfast** 12:27
I hacked this one.

**chfast** 12:27
So it passes the tests...

**chfast** 12:29
Actually, the `master` evmone has it properly supported. In new API I need to make a workaround for tests...

**dimitry8570** 13:20
So instead of workaround please report an issue, so I fix the tests so everyone is on the same page running the tests


### 2024-04-26

**chfast** 07:34
Does the CI fill the tests? If yes, what EVM it uses?

**chfast** 07:58
Is https://eips.ethereum.org/EIPS/eip-7610 accepted?

**chfast** 08:28
This is already reported: https://github.com/ethereum/tests/issues/1368

**dimitry8570** 08:30
ok.

**chfast** 15:12
Can we have a separate folder for eof in execution-spec-tests?

**_shemnon** 15:14
I'm diving into the `eofparse` parts of execution test spec, looking for ways to wire in Besu's and Geth's tools of choice.  Would the testing team prefer 
- A stand-alone `eof-parse-tool` like `transition-tool` that auto detects from `--evm-bin` 
- Have the exiting client specific transition tools either return an `EOFParse` instance through a new method
- Or should `verify_fixture` be plumbed through to support the tests? with the clients making appropriate chagnes to the CLI including possibly launchign a different tool?

**marioevz** 15:27
Do you mean like its own separate fork? So instead of `prague` -> `eof-fork` ?

**chfast** 15:34
rather `prague/eof`

**chfast** 15:36
Your convention is to group tests by eip, but we have ~10 EIPs for EOF and also it is not always possible to have a test that affects only single EIP.

**marioevz** 15:38
Could you expand on number 2? I don't quite understand how would that look

**marioevz** 15:40
So something like `prague/eof/eip3540_eof_v1` + `prague/eof/eip663_dupn`, and so on?

**marioevz** 15:40
sounds good to me, because otherwise the prague folder would become too crowded

**chfast** 15:52
yes. <@403707149043105803> <@275684146658148352> <@425343240212971521> ok?

**chfast** 16:06
> Tests: Included the type and version of evm t8n tool used to locally execute test cases: e.g., ref with commit hash or geth 1.13.1-stable-3f40e65.

How to exactly do this?

**marioevz** 16:12
This is unnecessary since it's automatically added to the fixtures, we need to remove that checkmark

**_shemnon** 16:37
It will make it clearer what the EOF and non EOF tests are.


### 2024-04-29

**danceratopz** 12:23
Thanks for raising this! It's not you, definitely a bug. I made an issue for it for now. No need to check the details, but for every module you collect, you'll have one additional incorrectly reported "deselected test":
https://github.com/ethereum/execution-spec-tests/issues/533

**danceratopz** 12:28
Hey, did you get an answer anywhere to this? Sounds like a good discussion point for the rollcall (https://github.com/ethereum/pm/issues/1025) ?

**bchain99** 14:40
hey! i m using goomy-blobs currently but i haven't found any synthetic workloads on which we can test an L2 or so


### 2024-04-30

**danceratopz** 08:49
L2 blob load testing


### 2024-05-06

**dimitry8570** 08:42
https://github.com/ethereum/tests/releases/tag/v13.3


### 2024-05-07

**chfast** 07:37
I think it should be possible to take a "standard trace" of a transaction and convert it into a state test. Anyone has it or wants to collaborate?


### 2024-05-09

**dimitry8570** 11:18
have you tried the pyspec script that extracts transaction and makes a state test out of it ?
gentest


### 2024-05-15

**chfast** 13:47
Can you help me with `eof.Container()` in execution-spec-tests?

How to set the section type? I can see there is `auto_code_inputs_outputs` but no idea how this is activated.

**chfast** 13:52
Ok, I've found it : `Section.Code(Op.STOP, code_outputs=NON_RETURNING_SECTION)`.

**chfast** 15:54
What does `fix(fw)` mean?


### 2024-05-16

**spencer_tb** 10:38
*fix(framework) - just tags we use in the repo for commits/PRs etc


### 2024-05-18

**dimitry8570** 21:19
<@425274498732916736> https://github.com/ethereum/execution-spec-tests/pull/550

Check the example tests in that folder

**dimitry8570** 21:20
Please ping me by name in discord. It has too many channels now.


### 2024-05-20

**chfast** 09:02
In general, are EOF execution tests enabled in Cancun too?

**chfast** 09:09
I left a comment. It is not great to add a lot of tests to "example" array. Also, <@275684146658148352> has started listing validation tests in the EOF tracker file. We should resolve the duplication so we can move along in parallel

**dimitry8570** 09:24
The array was Mario's requirement

**dimitry8570** 09:25
It's  not exmaple example category, it is ori tests from example folder


### 2024-05-21

**chfast** 08:26
it doesn't help very much if everything is named "example". <@275684146658148352> is there a way to merge your tracker update?

**dimitry8570** 08:43
Where is the tracker?

**chfast** 10:32
https://github.com/ethereum/execution-spec-tests/blob/main/tests/prague/eip7692_eof_v1/tracker.md

**chfast** 10:33
https://github.com/ethereum/execution-spec-tests/pull/559


### 2024-05-22

**chfast** 08:39
<@393119312350543872> <@892053833121923094> can we somehow unlock EOF tests submissions? We will cross 10+ PRs soon and this becomes big blocker.

**dimitry8570** 09:03
Oh, I wait for some of my PRs for 2 months now

**chfast** 09:39
How is this my problem?

**dimitry8570** 10:50
what should I put in the tracker file? the files converted from ethereum/tests ?

**chfast** 13:33
Test cases converted

**marioevz** 14:16
I'll work on this today, sorry for the delay 🙌


### 2024-05-24

**chfast** 10:47
<@547171287831805972> Do you think we can try to apply version to EOF EIPs?

**pdobacz** 13:25
I wanted to do that for 7620, turned out that particular EIP was Draft. I think we can give it a spin (and move all EIPs to Review while we're at it)

**pdobacz** 13:26
Also, I think there's still some pending design questions in the versioning EIP (like do we do PATCH or not). I don't want us to jump the gun. But as soon as design settles, we should version


### 2024-05-27

**danceratopz** 06:15
Yes, we could try it out on the client and testing side, but I don't think we can enforce it with metadata from ethereum/EIPs yet? I'm afk for the next few hours but am able to discuss later.


### 2024-05-28

**danceratopz** 12:32
EIP Versioning for EOF Tests & Spec


### 2024-06-03

**pdobacz** 08:44
Can I have this small fix to retesteth reviewed (https://github.com/ethereum/retesteth/pull/226), please? It's just adding 3 missing lines to the error msgs config for evmone.


### 2024-06-04

**chfast** 07:06
Are you interested in execution-spec-tests for prehistoric forks?


### 2024-06-05

**danceratopz** 08:25
<@393119312350543872> could you please have a look?

**dimitry8570** 08:51
we rework all exception names in pyspecs mode
https://github.com/ethereum/tests/pull/1380
but this will also count for legacy tests

**chfast** 14:52
I'm seeing this now:

```
tests/prague/eip7692_eof_v1/eip6206_jumpf/test_jumpf_execution.py::test_jumpf_too_large[fork_CancunEIP7692-eof_test] PASSED                                                                                                                      [13/28]
tests/prague/eip7692_eof_v1/eip6206_jumpf/test_jumpf_execution.py::test_jumpf_too_large[fork_CancunEIP7692-state_test] SKIPPED (State tests can't be generated for invalid EOF code yet.)                                                        [14/28]
tests/prague/eip7692_eof_v1/eip6206_jumpf/test_jumpf_execution.py::test_jumpf_too_large[fork_CancunEIP7692-blockchain_test] SKIPPED (State tests can't be generated for invalid EOF code yet.)                                                   [15/28]
tests/prague/eip7692_eof_v1/eip6206_jumpf/test_jumpf_execution.py::test_jumpf_too_large[fork_CancunEIP7692-blockchain_test_hive] SKIPPED (State tests can't be generated for invalid EOF code yet.)                                              [16/28]

```

Do you expect this ever be possible?

**chfast** 16:04
<@892053833121923094> qq about test coding: I'm in `class EOFTest(BaseTest)`. Is there a way to get the test "id"?

**marioevz** 16:05
not at the moment, but definitely can be added, you would like to pass it to the evmon-eofparse ?

**chfast** 16:10
No, I'm looking for duplicated EOF tests 🙂 Any other way to find out where `self.data` comes from?

**marioevz** 16:11
Try this branch: https://github.com/ethereum/execution-spec-tests/tree/add-request-id-to-test-tag

And self.tag in EOFTest will have the test name id

**chfast** 16:39
Can you emit a warning in a test?

**marioevz** 16:45
Yes:
```python
import warnings
...
warnings.warn("Something is not right")
```


### 2024-06-06

**chfast** 10:39
<@275684146658148352> <@403707149043105803> What do you think about https://github.com/ethereum/execution-spec-tests/pull/599 ?

**gumb00** 12:51
I think it's fine

in evmone utilities we have 0th section type non-configurable (so no way to construct invalid type), and other sections require explicit type declaration (so no default)

**_shemnon** 13:40
That would be awesome.  The only time we wouldn't set it to non-returning is for second and subsequent code sections, which is the exception.

**chfast** 13:43
comment/approve then 🙂

**chfast** 19:25
<@892053833121923094> what version of evmone are you using in CI?

**marioevz** 20:03
It pulls from master and builds before filling

**marioevz** 20:05
It’s approved and merged, and also did the modifications for the rest of the tests, also verified that the tests were not affected (can be done with the `hasher ./fixtures` command)


### 2024-06-11

**chfast** 07:59
<@892053833121923094> <@547171287831805972> can you make new EOF tests release?

**danceratopz** 08:15
The fixtures are still being generated in CI/CD, they should be attached here when it's finished:
https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692%40v1.0.2

**danceratopz** 08:20
<@425274498732916736> CI/CD failed 😢 Will check out asap when I'm back online. Perhaps <@755913785620824175> can have a look, if he's available?

**chfast** 08:22
This is not urgent

**spencer_tb** 08:55
Added a fix. PR just needs a merge!

**danceratopz** 10:44
Here you go (thanks <@755913785620824175>!)
https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692%40v1.0.3

**chfast** 10:56
Thanks, all tests passed on out CI

**marioevz** 14:57
Just FYI, all EOF-only releases are marked as pre-releases, so the `latest` release won't point to it, in order to not break the CI of other clients

**chfast** 14:58
We use explicit tags


### 2024-06-12

**chfast** 14:37
What's going on with ethereum/tests? <@393119312350543872> has changes some many files that my checkout takes minutes.

**dimitry8570** 14:41
All tests from ConstantinopleFix to Cancun moved to LegacyTests/Cancun
(Snapshot)
All develop tests are re generated only for Cancun revision.
Develop exception names are converted to pyspec notation


### 2024-06-20

**pdobacz** 11:03
Hi! Anyone knows what is the issue with CI for `execution-spec-tests`? https://github.com/ethereum/execution-spec-tests/commits/main/ It started failing after merge of my PR, but the error seems unrelated, and also the CI passed on the PR itself.

**marioevz** 13:15
One library import started failing but we have a PR now: https://github.com/ethereum/execution-spec-tests/pull/637

**__flcl** 14:10
<@393119312350543872> hello! BlockchainTests/Pyspecs were removed months ago, are those ones where duplicates of some tests or like that?

**dimitry8570** 14:33
Now all pyspecs are in GeneralStateTestsFiller/Pyspecs

Because it fills into state tests and into blockchain tests.

However there are also tests in pyspecs that fill only into blockchain format, so you shouldn't ignore `BlockchainTests/GeneralStateTests/Pyspecs`

**dimitry8570** 14:35
Maybe it should be a separate folder for more clarity

**marekm3498** 15:28
Hello 🙂

Do we have any fixtures for devnet-1?

**marioevz** 15:29
Not yet 🙌  we are working on it, but we'll post here once we do

**__flcl** 21:42
Thanks!

**marioevz** 22:24
New EIP-7692 execution-spec-tests release: https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692%40v1.0.4


### 2024-06-21

**draganrakita** 10:26
What does EIP-7702 do with storage that got changed in authorized account? Is assumption to drop it?

**parithosh** 11:15
is this the spec test version we should target for the pectra-devnet-1?

**draganrakita** 11:23
Those are EOF tests

**daniellehrner** 11:28
No, all the OP codes are supposed to work the same as with normal contracts. This includes `SSTORE` and `SELFDESTRUCT`: https://github.com/ethereum/EIPs/blob/master/EIPS/eip-7702.md#lack-of-instruction-prohibition

**parithosh** 11:45
I'm not familliar enough with the exec-spec tests yet, but if eof is on top of pectra - wouldn't both tests be in the same release?

**draganrakita** 12:00
That is okay, but what about state clear?

**draganrakita** 12:03
Different suits/folders and there is no overlap. So these tests touch only EOF part even if other prague EIPs are enabled.

**daniellehrner** 12:07
AFAIK there is no state clear. If during the tx we write to the storage of the EOA account, we persist it. So EOAs can have non-empty storage after 7702

**draganrakita** 12:11
Oh, this is not the greatest solution

**marioevz** 14:09
That’s correct, at the moment they are on top of Cancun but might change when clients decide to do so and we have an EVM tool that can fill them 👍


### 2024-06-23

**jochembrouwer** 19:42
Hey all, some small questions regarding 7702. 

I am currently implementing the latest spec and am aware of the many open PRs in the EIP repo. https://github.com/ethereum/EIPs/blob/62419ca3f45375db00b04a368ea37c0bfb05386a/EIPS/eip-7702.md

1. ~~What are the semantics if the nonce array has more than one nonce? Is this allowed?~~ is in the EIP, it is invalid
2. I think the authorization list needs some extra validation, i.e. the address is 20 bytes, and the other values in the authorization list cannot exceed the max integer (otherwise this allows for arbitrary large nonces for instance)
3. Why is the `address` which we add not added to the warm addresses? We need to read the code from this account, so it should be warm
4. The gas costs do not charge to make `address` warm. Also, is the current 2500 `PER_CONTRACT_CODE_BASE_COST` does this also cover reading the `authority` address to make it warm?
5. EIP-1559 is not in the required EIPs

**samwilsn** 19:55
(3) it probably should be

**jochembrouwer** 21:38
Ah and another question, what about flipping signatures? I.e. do we want this check? `Invalid Signature: s-values greater than secp256k1n/2 are considered invalid`


### 2024-06-24

**draganrakita** 11:53
2) Should definitely be stated as those values get deserialised into some types and this can be a consensus error if someone uses `U256` and others  `u64`, usage of u64 would make tx invalid.

**jochembrouwer** 18:44
Side note: we should get a definition meta-EIP somewhere for these variables. Are `U64`s for instance bounded by numbers 0 - 2^64-1, but encoded as being stripped with zeros? And `Byte8`s to always have 8 bytes? (So could have leading zeros?)

**draganrakita** 18:55
It is more about limiting max numbers or incorrect values. Max number example would be nonce that should be u64, and incorrect values would be Address that is 20bytes.

**draganrakita** 18:56
There was EIP that talks about sane values inside Ethereum (can't find it rn). And there is EIP for limiting nonce max value: https://github.com/ethereum/EIPs/blob/master/EIPS/eip-3338.md

**jochembrouwer** 19:10
Yes this is a good point - but note, if you encode the number 1 as `0x01` or `0x0001` then this will change the tx hash 🙂 So it should be well defined 🙂

**rjected** 19:17
yes, i think so, i don't see a reason to reintroduce signature malleability

**rjected** 19:18
when encoded in rlp, the numbers can't have leading zeros, so I think that's covered here

**rjected** 19:20
I tihnk it would be valuable to have a spec with actual types though

**rjected** 19:20
with encoding routines / tests

**rjected** 19:20
well, I guess this is EELS

**rjected** 19:21
But having common / precise _types_ to refer to in EIPs would be nice

**samwilsn** 19:22
My (rather basic) understanding is that RLP just has two types: bytes and sequences.

**rjected** 19:22
well yeah

**rjected** 19:23
but in practice, for example, the fields of a 2718 tx are typed

**rjected** 19:23
according to rlp or otherwise

**samwilsn** 19:23
For sure, I'm getting a link 😅

**samwilsn** 19:25
https://github.com/ethereum/execution-specs/blob/656e3d2494d96e21298edb506a048103aa110ea2/src/ethereum/rlp.py#L64-L98

For the general RLP encode algorithm, and this one for integers specifically:

https://github.com/ethereum/execution-specs/blob/656e3d2494d96e21298edb506a048103aa110ea2/src/ethereum/base_types.py#L290-L297

**jochembrouwer** 19:25
RLP can encode 0x01 and 0x0001

**samwilsn** 19:26
Integers are encoded as big endian byte sequences with leading zeros omitted.

**jochembrouwer** 19:26
Ah ok I guess in our JS version we only support bytes and lists so you have to manually convert them / remove the leading 0s

**rjected** 19:27
When reading the 7702 spec, I had the thought that the optional nonce could be defined as `Option<u64>` or something, and encoding defined as "use a list, guarantee length 0 or 1"

**rjected** 19:28
maybe interesting if the optional pattern is used again

**rjected** 19:28
maybe useless if not

**jochembrouwer** 19:28
This is how I interpreted it too, but it would be nice to specifically note that it should either be the empty list, or the list with 1 element, and that it should always be present. (so `nonce` field is always present in spec)

**jochembrouwer** 19:33
BTW also side note, not sure if someone has realized this, but you can use CREATE(2) to bump the EOA account nonce, thus in order to invalidate any sig when signed with a `[nonce]` (I guess this is a nice feature)

**jochembrouwer** 19:39
Ah ok and just realized, you can now also bypass the create txn which costs 32000 base fee by now using a 7702 tx which copies code to an EOA account which just CALLDATALOADs the data and then performs CREATE 🤔 Also an interesting pattern

**jochembrouwer** 19:40
So it would now cost calldata + 21000 + 2500, so this is a decrease of 11000 - 2500 for a CREATE txn cost 🤔 EDIT: nvm, CREATE gas cost is 32k by default

**chfast** 20:10
This is true, but there are additional rules how to convert other types to bytes

**jochembrouwer** 21:23
Ok I have another question. What if we have an EOA with balance 0, nonce 0, no storage, no code, and now we do a 7702 tx which stores something in storage in this account via SSTORE. Then, I am rather sure that by EIP-161, we should destroy this account since it is empty. Is this correct?

**jochembrouwer** 21:25
If the nonce/balance is nonzero then it will not be deleted

**jochembrouwer** 22:17
~~Oh huh, wait, did 158 get updated? It used to be zero nonce, zero code, zero balance then it was considered empty, but now it also should have empty storage? I am rather sure when I once edited it EthereumJS started failing state tests 😅~~

EDIT nvm I should read 161, not 158

**jochembrouwer** 22:35
I just tested this scenario in EthJS by:

(1) setup sender account C with enough funds
(2) setup code account B with code PUSH1 PUSH1 SSTORE STOP `600160015500`
(3) sign auth msg from account A to put code in account A from account B
(4) send tx from C -> A with auth list to set A code to B

If I change the tx to send value, then the storage does not get deleted. If I send 0 value, the account gets deleted.

**jochembrouwer** 22:39
https://github.com/ethereumjs/ethereumjs-monorepo/blob/09108c5b27554af9126a0b3174a7f333c2e9b3b3/packages/vm/test/api/EIPs/eip-7702.spec.ts Can be found here


### 2024-06-25

**jochembrouwer** 01:54
CC <@892053833121923094> for this situation ^

**marioevz** 23:09
Execution-Spec-Tests devnet-1@v1.0.0 release: https://github.com/ethereum/execution-spec-tests/releases/tag/devnet-1%40v1.0.0


### 2024-06-26

**jochembrouwer** 09:06
For these tests: https://github.com/ipsilon/execution-spec-tests/releases/tag/eip7692%40v1.0.4%2Bipsilon_bf37249b

**jochembrouwer** 09:07
What should I run befhore-afterhand? I just want to run EOF but it seems I have to run a lot of stuff elsewhere also

**jochembrouwer** 09:08
I am currently trying blockchain tests, what EIPS do I need to activate? 😊

**smartprogrammer** 11:25
<@892053833121923094> i am sure you are already on top of this, but wanted to note for EIP-7702 the importance of fuzzing the new tx type and the athorization list rlp data to make sure all clients deal with it the same way

**pdobacz** 11:45
This has been published as an auxiliary release mostly intended to push `evmone` breaking changes in parallel with EEST breaking changes and appease the CIs. Not sure if this is what you're looking for. Maybe try the official EOF prerelease first: https://github.com/ethereum/execution-spec-tests/releases/ , i.e. [this is the newest one](https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692%40v1.0.4)

Not sure what you mean by run a lot of stuff. To run these tests your client must have tooling which consumes the state/blockchain/eof tests JSON formats.

> I am currently trying blockchain tests, what EIPS do I need to activate? 😊
All EOF EIPs on top of Cancun should do (maybe on top of Prague as well, not sure, I'm working on top of Cancun with `evmone`)

**marioevz** 14:09
As of right now, all eip7692 releases are on top of cancun, so only Cancun+EOF

**marioevz** 14:10
We don't have fuzzing yet, but will definitely keep it in mind, also we have https://github.com/MariusVanDerWijden/tx-fuzz by <@360491619402776577> , I think this could be a great place to enhance fuzzing of this new tx type

**marioevz** 14:11
<@226589605816696832> just to be clear, you are refering more about fuzzing the tx-type rlp format to see how each client behaves?

**smartprogrammer** 14:16
Yes sir

**jochembrouwer** 14:19
Just to check, the fixtures, I run this with fork Prague - right?

**jochembrouwer** 14:20
So this is Cancun + EOF (and nothing else?)

**marioevz** 14:21
`devnet-1@v1.0.0` run with Prague without EOF, `eip7692@v1.0.4` run with Cancun with EOF

**jochembrouwer** 14:21
Ok let me check if I am running the right fixtures 🙂

**jochembrouwer** 14:22
https://github.com/ipsilon/execution-spec-tests/releases/tag/eip7692%40v1.0.4%2Bipsilon_bf37249b I am running these, is this Cancun + EOF?

**jochembrouwer** 14:22
Or is this the wrong source?

**marioevz** 14:24
Following up on the <#1252403393461489704> channel 🙂


### 2024-06-27

**marekm3498** 12:27
Thank you Mario, tests are passing in Nethermind! 🙂

**_shemnon** 21:04
I want to make sure I have things straight.  EIP-4788 (beacon root) _requires_ that the beacon root contract be deployed for the block processor to handle it.  However EIP-2935 the contract does not need to exist for the block hash to be stored in storage.  (a) am I wrong (b) if I'm right, is it too late to align 2935 with 4788?

**_shemnon** 21:07
4788 - 
> At the start of processing any execution block where block.timestamp >= FORK_TIMESTAMP (i.e. before processing any transactions), call BEACON_ROOTS_ADDRESS as SYSTEM_ADDRESS
2935 - 
> At the start of processing any block where block.timestamp >= FORK_TIMESTAMP (ie. before processing any transactions), update the state directly in the following way:
> 
> `def process_block_hash_history(block: Block, state: State):
>     if block.timestamp >= FORK_TIMESTAMP:
>         state.insert_slot(HISTORY_STORAGE_ADDRESS, (block.number-1) % HISTORY_SERVE_WINDOW , block.parent.hash)
> `
> 
> Alternatively clients can also choose to do a system update via a system call to the contract set mechanism defined in the following sections.
( not conditional on calling a contract, call is an alternative means)


### 2024-06-28

**spencer_tb** 07:49
New EEST `devnet-1@v1.1.0` release: https://github.com/ethereum/execution-spec-tests/releases/tag/devnet-1%40v1.1.0

Adds the initial 7702 tests on top of the previous release.

**chfast** 10:16
EEST now requires rust. Isn't this a bit too much?

**spencer_tb** 10:39
Why does it require rust?

**chfast** 10:56
I think via `consensus-specs` dependency

**ak4222** 22:05
What is your guys perspective when including 7702 tx and the correctness of single authority tuples, when including in tx pool and block production?

**ak4222** 22:09
A 7702 tx is still valid despite having a tuple with bad chain id or nonce or even authority with code, but what is your view on filtering for these things before block execution (pool and production)


### 2024-07-01

**jochembrouwer** 06:23
Hey all, good morning 🙂 Any stance from the EIP-7702 authors on the EIP-161 situation? 🤔

**dimitry8570** 09:13
https://github.com/ethereum/tests/releases/tag/v14.0

**chfast** 15:17
Are you interested in contribution some basic EVM tests to EEST?

**chfast** 15:18
E.g. for `MUL` or stack underflow for each opcode?

**marioevz** 15:25
Yes by all means that would be great 😄
We actually have a `ethereum/tests` -> `eest` porting procedure, where you add the tests that you ported in a PR to a file, and our CI will automatically run a coverage diff as an extra to guarantee that the tests at least have the same or better coverage. That plus a proper review can give us the guarantee that the test files in `ethereum/tests` can be considered legacy. <@393119312350543872> can comment a bit more on this process

**chfast** 15:27
We tried it for EOF migration and it said "coverage lost". I think we should try with something simpler first because there are no "successful" migrations yet.

**marioevz** 15:29
Definitely, I think a failure on this CI item should not block a PR from merging, but it would be nice to add it to the test porting file just to keep track of this

**dimitry8570** 15:33
I am trying to get eip1153 pr as an example now for a long time

**dimitry8570** 15:34
It also generates the html report. Yes the script in test mode, but with state tests its pretty reliable.

**dimitry8570** 15:36
Also you can trigger coverage re run any moment by touching the .py files and lines in .txt file.

**dimitry8570** 15:38
<@425274498732916736> in your pr it wasn't able to detect the coverage as filling of .py files failed with errors

https://github.com/ethereum/execution-spec-tests/actions/runs/9740081520/job/26876488104?pr=647

**dimitry8570** 15:39
[attachment: Screenshot_20240701_173914_Chrome.jpg]

**dimitry8570** 16:00
Also the tests are filling pre eof fork for some reason as well. The tool ignores fork but pyspec os filling it allover again

**chfast** 16:26
Is this a complain?

**dimitry8570** 16:29
This is to answer why there is still not a successful migration yet. That pr was a demo of the script since 2 months or so.

**dimitry8570** 16:38
The process review change review change is slow indeed especially given the test convertion is not a priority.

**dimitry8570** 18:52
<@425274498732916736>  the latest version of evmone fails to generate test_returncontract.py  eof tests
the old one is fine
so I would not neglect coverage script. we can detect this issues

**chfast** 19:03
It's only because the test is outdated. And it takes a lot of time to get it updated.

**dimitry8570** 19:07
ah so it is not ready yet ?
why then you say the coverage script didn't work

**chfast** 21:32
I'm not saying it doesn't work, but the output is unreadable (if it fails it is hard to tell what's wrong).

**chfast** 21:33
e.g. 

> docker: Error response from daemon: toomanyrequests: You have reached your pull rate limit. You may increase the limit by authenticating and upgrading: https://www.docker.com/increase-rate-limit.

**dimitry8570** 21:46
This is new. Docker hub blocked us. <@892053833121923094> perhaps downloading images from ethdevops was a better idea?

**dimitry8570** 21:48
Yes there are rooms for improvement. Now on real use cases we see


### 2024-07-02

**parithosh** 07:02
Are you guys pulling images via an account? If not, you'll be rate limited for too many pulls depending on how many times you pull

**dimitry8570** 08:05
No, we need to set up the account

**barnabasbusa** 08:16
even if you create a free account, you can use that to double up your rate limits

**chfast** 19:35
<@393119312350543872> In the CI run https://github.com/ethereum/execution-spec-tests/actions/runs/9766625090?pr=647 the summary says there is lost coverage (LCB) but if you download the artifact with the html report there is no LCB.

**chfast** 19:35
Secondly, you don't need retesteth to run these tests...

**dimitry8570** 23:55
You right, retesteth fails to run it, must use only native coverage for eof tests as you introduced breaking changes.


### 2024-07-03

**ak4222** 10:56
I get an RLP error decoding all the test headers from the eip7702 tests, but the rest seems fine. Anything special about the header?

**dimitry8570** 11:02
Where ?

**ak4222** 12:46
All these are failing for me with the same decoding header error.
[attachment: image.png]

**dimitry8570** 14:21
This looks like pyspecs prague test. It is not in ethereum/tests where did you find it?

**marioevz** 14:22
Should be from this release: https://github.com/ethereum/execution-spec-tests/releases/tag/devnet-1%40v1.1.0

**marioevz** 14:23
It includes the 7702 fixtures

**dimitry8570** 14:23
Prague tests are in development and indeed will require changes but at this point it might be invalid as the eips are changing

**marioevz** 14:24
Please use https://github.com/ethereum/execution-spec-tests/releases/tag/devnet-1%40v1.1.0

**marioevz** 14:25
let me know if you get the same issue

**ak4222** 14:29
Those are the ones i am having issues with, but only for 7702 fixtures.

**marioevz** 15:07
Okay thanks for highlighting this, I need to take a look, do you have any more info on the failures?

**marioevz** 16:34
Looking at the header fields, they seem to match with the rest of the tests, but in the block body, eip7702 test have transactions with a new transaction type, could this be causing the decoding issue for you?


### 2024-07-04

**dimitry8570** 09:54
<@425274498732916736> 
I run the script on return eof tests pr. no lines lost
https://github.com/ethereum/execution-spec-tests/actions/runs/9791822853/job/27036389365?pr=669

**chfast** 09:57
Cool. Where are the artifacts?

**dimitry8570** 10:04
do you have access to the download link ?

**dimitry8570** 10:05
https://github.com/ethereum/execution-spec-tests/actions/runs/9791822853/artifacts/1667380008

**dimitry8570** 10:05
its in a summary page

**chfast** 11:30
thanks. I have issue with this UI.

**jochembrouwer** 16:30
Could someone post a receipt of a 7702-related test? For instance `tests/prague/eip7702_eoa_code_tx/test_eoa_code_txs.py::test_address_from_set_code[fork_Prague-blockchain_test]`

We somehow encode the receipts wrong. Our raw data looks correct, and the tx type (4) is also correct, but we still get a wrong receiptTrie. Test was taken from https://github.com/ethereum/execution-spec-tests/releases/tag/devnet-1%40v1.1.0

**jochembrouwer** 16:48
Hey all, I tried running the state tests instead (so I dont have to check the receipt) however, those contain no EIP-7702 txs (they dont have a type field in them, but they do have empty access lists). That does not seem correct to me?

**chfast** 17:12
We decided to export evmone's internal tests as JSON in a format matching EEST releases. This is the best effort so use it on your own risk but we may fix some mistakes if reported. https://output.circle-artifacts.com/output/job/81751de6-1061-4a12-a101-6294d4a41a3a/artifacts/0/package/evmone-tests.tar.gz


### 2024-07-05

**_shemnon** 00:34
We decided to export evmone's internal

**shifuda** 17:12
I'm having the same problem. Was trying the test for `tests/prague/eip7702_eoa_code_tx/test_eoa_code_txs.py::test_set_code_to_self_caller[fork_Prague-blockchain_test-value_0-op_CALL]`

```
receipt hash in test: f723c36ec09a10497d1d1769666aaa5ce321d79e63d55a1fef6c8ef874334996
receipt hash I'm getting: 3dd5c781f3d492f5016cc939df7c112859fbd713bc14edc40e8eae5b18147f33

headerNum=1, 3e5c7398d295bb851eda52b62405963b0a8d483b61de8a6ce63e5cb7c3aeb4ab"}
```

The receipt seems to be okay: `{status: 1, gasUsed: 90084, bloom: 0x000..., logs: nil}`

**lightclient** 17:19
> The receipt seems to be okay
are you able to confirm it is prefixed with `0x04` type byte?

**shifuda** 17:44
> The receipt seems to be okay

**marioevz** 21:01
New release for the Prague Devnet-1 Tests, contains a fix for the receipt hash calculation in the evm tool used to execute the tests.
https://github.com/ethereum/execution-spec-tests/releases/tag/devnet-1%40v1.1.1


### 2024-07-10

**draganrakita** 18:10
Is it planned to add a `AuthorizationList` field in statetests for eip7702, similar to `AccessList` that we have?

**marioevz** 18:31
Yes it was fixed in this commit: https://github.com/ethereum/execution-spec-tests/commit/498cc993361bafad545b7688ae6057170f10d706

We just haven't released yet, let me make one

**draganrakita** 18:32
Awesome, thank you!

**marioevz** 19:02
We've been thinking about a new test fixture type to verify payload building, it could include the following things:
- pre-alloc
- optional blocks sent to the client before the payload building request
- list of txs to send to the client (e.g. through `eth_sendRawTransaction`)

Then we send the `engine_forkchoiceUpdated` with the payload request, and for verification of the outcome we have two options:

Option A:
- fixture contains all valid combinations of sorted transaction lists for valid payloads built
- if the produced block's transaction list matches any of the lists included in the fixture, test passes, regardless of any other properties of the block

Option B:
- fixture contains all valid blocks that can possibly outcome from the execution client, which normally should be the same as the transaction combinations
- test needs to specify more stuff (such as the suggested fee recipient, prev-randao, etc.), but we could potentially catch more issues

We could run these tests with hive and/or each team could implement a test consumer in their clients to make tests execute faster.

We haven't started implementing this, but it seems feasible, so we'd like to hear from client devs if you think we could hit a road-block when testing your specific implementation

**marioevz** 20:49
New release for the Prague Devnet-1 Tests, contains authorization lists for each type-4 transaction in blockchain tests, plus more EIP-7702 tests: https://github.com/ethereum/execution-spec-tests/releases/tag/devnet-1%40v1.2.0

**draganrakita** 21:13
Can we get something similar for state tests?

**marioevz** 21:41
Sure, let me work on this


### 2024-07-11

**draganrakita** 20:43
I am trying to run simple eip7702 tests but it fails and I can't figure out what is wrong, Would appreciate some help.

Test authorises one account and executed ADDRESS opcode. And I am getting wrong state hash.
More info here: https://gist.github.com/rakita/7b134b3b3e08d1e9ab33acbbffdd58fc

**marioevz** 21:13
Let me take a look

**marioevz** 21:19
This is geth's output:
```
{
    "0x0000000000000000000000000000000000001000": {
        "code": "0x3060015500",
        "balance": "0x0",
        "nonce": "0x1"
    },
    "0x8a0a19589531694250d570040a0c4b74576919b8": {
        "balance": "0x3635c9adc5de9b20fd",
        "nonce": "0x1"
    },
    "0xa94f5374fce5edbc8e2a8697c15331677e6ebf0b": {
        "storage": {
            "0x0000000000000000000000000000000000000000000000000000000000000001": "0x000000000000000000000000a94f5374fce5edbc8e2a8697c15331677e6ebf0b"
        },
        "balance": "0x1"
    }
}
```
Looks identical

**marioevz** 21:21
Here's the receipt:
```
{
            "type": "0x4",
            "root": "0x",
            "status": "0x1",
            "cumulativeGasUsed": "0xb225",
            "logsBloom": "0x00...00",
            "logs": null,
            "transactionHash": "0x5d2f348120f99674b0f12d53267171c8e25059ebdd414bed05a482a91ac6ea68",
            "contractAddress": "0x0000000000000000000000000000000000000000",
            "gasUsed": "0xb225",
            "effectiveGasPrice": null,
            "blockHash": "0x0000000000000000000000000000000000000000000000000000000000000000",
            "transactionIndex": "0x0"
        }
```

**draganrakita** 21:26
It is identical, than maybe it is something related to how state hash is calculated.

**marioevz** 21:26
Yes last time something like this happen, that was the issue, something perhaps related to having no-code and non-zero storage?

**draganrakita** 21:27
I dont have hash here, will post it later

**draganrakita** 21:27
Can be, i will double check it, this output should be the one that is fully included


### 2024-07-12

**draganrakita** 14:45
Still not getting it. Tried few alternatives where auth bytecode stays but still getting from hash:
```
State root with storage, bytecode reverted (auth cleanup):
{ got: 0xedb5e3179134e8afe269cdb8eee00f8227f359d367b21e17a88606fafcfd69e2, on expected 0xebf80fe37d75bd3607172e20bdf4beb322e0453b48045fd7a2b15dbd6a29b6ec }

Stat root without storage, bytecode reverted (auth cleanup):
{ got: 0x70cb58568299d4e3ad7a78d04311dd380587cad0adbaafb4bd1bf07dbcee1265, expected: 0xebf80fe37d75bd3607172e20bdf4beb322e0453b48045fd7a2b15dbd6a29b6ec }Ï

state root without auth cleanup (Bytecode stays at 0xa94f537..) storage present.
StateRootMismatch { got: 0x9e4df484f93e2c5eb8ed5e1f4ce1a076073a031ef4d5493b351e71b214dae139, expected: 0xebf80fe37d75bd3607172e20bdf4beb322e0453b48045fd7a2b15dbd6a29b6ec }
```

**draganrakita** 14:48
Hey, are you matching the state root from tests? Trying to run same tests but can't get expected state root

**jochembrouwer** 15:01
Yes, I think we match the state tests from the latest release

**jochembrouwer** 15:01
Let me check 🙂

**jochembrouwer** 15:02
I think you might apply other EIPs on top of the state test

**marioevz** 15:04
But this one is not applying any modifications to the history contract I think

**jochembrouwer** 15:04
Nvm, we fail some 7702 tests

**jochembrouwer** 15:04
Let me check if we fail all

**jochembrouwer** 15:04
I don't think I ran the 1.0.6 release yet

**marioevz** 15:05
Try this one: https://github.com/ethereum/execution-spec-tests/releases/tag/devnet-1%40v1.2.0
This is the latest one

**jochembrouwer** 15:05
Sorry, I meant that one 🙂

**jochembrouwer** 15:05
I can confirm we fail all 7702 tests

**jochembrouwer** 15:05
(state tests)

**marioevz** 15:05
blockchain tests are passing?

**jochembrouwer** 15:06
Just a sec, let me check 🙂 We fail all state tests in the 7702 state tests dir

**jochembrouwer** 15:09
We fail EIP4788 and EIP7702 tests there

**jochembrouwer** 15:09
On it 🙂

**jochembrouwer** 15:09
Wait, 4788 👀

**marioevz** 15:10
geth is failing state_tests too, blockchain tests are passing,

**jochembrouwer** 15:11
We fail specifically the prague tests in the cancun dir of 4788

**jochembrouwer** 15:11
And 7702 tests in the Cancun dir

Ah but wait 👀 I now see the error it throws

**jochembrouwer** 15:12
Heh we have 7702 not enabled 😅

**jochembrouwer** 15:12
And we have the old AUTHCALL / AUTH enabled

**jochembrouwer** 15:14
Ok can now confirm we pass 7702 tests in blockchain but not in state

**marioevz** 15:22
Ok I got geth to pass them now, it was because it was not reading the json field at all (authorizationList)

**marioevz** 15:32
<@543900561460822016> created a PR for this: https://github.com/lightclient/go-ethereum/pull/65 🙌

**marioevz** 15:34
The state tests now require processing of the `authorizationList` field, so perhaps this is the reason ethjs is failing state tests but not the blockchain tests.
This is how a type-4 tx looks like in the state tests now:
```json
"transaction": {
            "nonce": "0x00",
            "maxPriorityFeePerGas": "0x00",
            "maxFeePerGas": "0x07",
            "gasLimit": [
                "0x989680"
            ],
            "to": "0xa94f5374fce5edbc8e2a8697c15331677e6ebf0b",
            "value": [
                "0x00"
            ],
            "data": [
                "0x"
            ],
            "accessLists": [
                []
            ],
            "authorizationList": [
                {
                    "chainId": "0x01",
                    "address": "0x0000000000000000000000000000000000001000",
                    "nonce": [
                        "0x00"
                    ],
                    "v": "0x01",
                    "r": "0x8171c0ded912d4f458b8115618c18f3f430f414919c73b4daa693c47fd325414",
                    "s": "0x787741e1621bcb9cb58ece039ad73f41d9422aa259ed53c2b0bd30dc7ff09be7",
                    "signer": "0xa94f5374fce5edbc8e2a8697c15331677e6ebf0b"
                }
            ],
            "sender": "0x8a0a19589531694250d570040a0c4b74576919b8",
            "secretKey": "0x9e7645d0cfd9c3a04eb7a9db59a4eb7d359f2e75c9164a9d6b9a7d54e1b6a36f"
        },
```

**marioevz** 15:35
`"signer"` is just for information/debug purposes though.

**draganrakita** 15:43
Awesome!

**draganrakita** 15:43
Does this mean that state root was incorect?

**jochembrouwer** 15:46
Good point, will inspect! I am meanwhile figuring out why we fail 4788 tests 😦

**marioevz** 15:47
They seem to be ok by geth, we were outputting the correct thing in execution-spec-tests, but when executing the test it was not fully reading it back, but the test fixture seems to be ok

**draganrakita** 16:04
Do you have a state root that you are outputing in state tests?

**jochembrouwer** 16:06
I will check in a moment if we pass the state tests if we load the authority field 🙂 In blockchain tests we read from the files' RLP, so the encoding there should not matter (it should just RLP decode the txs) in state tests however we load from the JSON

**jochembrouwer** 16:06
We likely have a different field name for thoese authorityLists

**jochembrouwer** 16:07
I am currently debugging why we fail 4788 tests, it does not make much sense but I have found a way to pass the tests 🙂

**jochembrouwer** 16:16
Hey all, found why we found 4788 tests. They have nothing to do with 4788 (ok, well partially) they have to do with EIP 7002 and EIP 7251. We perform a call from the system address `0xff..fe`, but we also **update the nonce** of the system address 😅

**jochembrouwer** 16:19
We now pass all Prague tests 🙂

**jochembrouwer** 16:19
(on blockchain)

**jochembrouwer** 16:26
Oh what version of the EIP is 7702 based?

**jochembrouwer** 16:26
This one got merged 4 days ago https://github.com/ethereum/EIPs/pull/8677

**marioevz** 16:27
I thought that was going into devnet-2?

**jochembrouwer** 16:27
Oh wait, sorry, I see the test releases have permalinks to the EIPs 🙂 That's great

**jochembrouwer** 16:27
It's not in 👀 Could have been since the tests are from 2 days ago

**jochembrouwer** 16:28
BTW it seems that we indeed do not support 7702 txs in our state test runner so that likely is what causes our errors

**jochembrouwer** 16:40
We still fail the state tests 😦

**jochembrouwer** 16:41
Do you have an example of a test which uses this type 4 tx? It seems like we either don't instantiate them, or we fail them all

**jochembrouwer** 16:41
We fail tests in the tests folders `./prague/eip7702_eoa_code_txs` (all of them)

**marioevz** 16:42
I'm about to release, I just realized this is necessary and didn't push the button yesterday 😓

**marioevz** 16:43
https://github.com/ethereum/execution-spec-tests/releases/tag/devnet-1%40v1.3.0

**marioevz** 16:43
<@429719902363058177> <@508125616940515329> please give this one a try 🙏

**jochembrouwer** 16:44
Oh no wait, we pass
`tests/prague/eip7702_eoa_code_tx/test_eoa_code_txs.py::test_set_code_to_account_deployed_in_same_tx[fork_Prague-state_test-create_op_CREATE2]`
`eoa_code_txs/set_code_to_account_deployed_in_same_tx.json test: tests/prague/eip7702_eoa_code_tx/test_eoa_code_txs.py::test_set_code_to_account_deployed_in_same_tx[fork_Prague-state_test-create_op_CREATE]`

**jochembrouwer** 16:44
Ah will do 😄

**jochembrouwer** 16:44
Love new releases 😄

**jochembrouwer** 16:46
We still fail the same state tests it seems

**jochembrouwer** 16:48
Oh wait nvm I am running on the old fixtures

**jochembrouwer** 16:48
Now I get a different error 👍

**jochembrouwer** 16:49
Ok the encoding in the test uses the `v/r/s` signature scheme, I thought swe wapped this for `yParity/r/s` ?

**marioevz** 16:56
Which example are you looking at? I see `"v": "0x01"` or `"v": "0x00"` in all authorization tuples

**jochembrouwer** 17:02
I thought this was a  general comment, the EIP itself talks also about yParity and I think since 1559 we have swapped `v` for `yParity`

**jochembrouwer** 17:02
But I am currently renaming these vars, we pass all but 4 7702 tests now 🙂

**marioevz** 17:03
Yeah, to be honest I don't remember paying attention to this detail in the EIP, it was automatic for me since it has been the default for so long 😛

**jochembrouwer** 17:04
Yes it's not a problem I just convered it, we might also be too strict on our JSON loads for txs 🙂

**jochembrouwer** 17:04
We now pass all state tests 😄

**jochembrouwer** 17:07
And also all blockchain tests 😄


### 2024-07-16

**draganrakita** 12:02
I figured out the problem. Thank you for support! Bug was that beneficiary gets touched (created) even if gas price is zero and we are not transfering any value. (This was related with state clear that I tried to debug with)

**draganrakita** 12:06
One of tests that i would to see is authorization on fully empty account that gets its storage changed, all account in tests have at least some balanse. This tests how state clear with a eip7702

**jochembrouwer** 12:09
Yes! Great test! I think by EIP161 the account should still get cleared even if we write storage to it - right?

**jochembrouwer** 12:09
(if it has no balance and zero nonce)

**draganrakita** 12:11
That is what i want to figure out. And clearing would be my assumed behaviour here

**jochembrouwer** 12:12
We have simulated this in an internal test in EthJS, the account should get cleared 🙂

**jochembrouwer** 12:12
Let me find the test

**draganrakita** 12:12
Question is does that storage get saved or not?

**jochembrouwer** 12:12
Nope, the storage gets wiped

**draganrakita** 12:12
Would assume same

**jochembrouwer** 12:13
The problem is that with EIP 7702 it is now possible (which was not possible before (except before Homestead I think)) to create accounts which are empty by EIP 161, but have storage

**jochembrouwer** 12:13
EIP 161 defines accounts as "empty" if they have 0 balance, 0 nonce, and no code (but the storage does not matter)

**jochembrouwer** 12:14
https://github.com/ethereumjs/ethereumjs-monorepo/blob/4c5d788cf9e25759bf3c650fb9a77b87fd4677a9/packages/vm/test/api/EIPs/eip-7702.spec.ts#L265

**jochembrouwer** 12:14
Here is the test 🙂

**jochembrouwer** 12:14
I have raised this concern on the EIP some times, but I think in the "new" version of the EIP this is not a problem anymore (or there was a proposed EIP which actually expands EIP 161 to also mark accounts with storage as non-empty)

**jochembrouwer** 12:15
Ah, this one was proposed https://github.com/ethereum/pm/issues/1080#issuecomment-2204191782

**draganrakita** 12:15
Ty for heads up, will check this

**jochembrouwer** 12:18
Hmm I can't seem to find any proposed changes to 7702 which would mitigate this problem, and the EIP 161 deactivation also seems to be withdrawn. I was at the ACD call but I don't remember why it was withdrawn 😅

**jochembrouwer** 12:21
Nvm, found it

**jochembrouwer** 12:21
<@429719902363058177> in the "new" version of 7702 (devnet-2), we have this line:

`6. Increase the nonce of authority by one.`

**jochembrouwer** 12:21
So, the account you write storage to will never have zero nonce 🙂

**draganrakita** 12:29
That solves it, good solution

**marioevz** 14:25
This is because a current issue with geth where the authorization does not work if the balance of the authorizing account is zero, but this will be changed to the default of zero:
https://github.com/ethereum/execution-spec-tests/blob/32f2ebf89075db51c54237c518ed99e784ceee03/tests/prague/eip7702_eoa_code_tx/test_eoa_code_txs.py#L38

**lightclient** 17:58
fyi i just fixed this ^

but since we'll be changing 7702 a bit in devnet-2, i don't think we need to focus much on testing the current impl

**jochembrouwer** 19:32
Yes good point 🙂

**jochembrouwer** 19:33
However, these kind of "bugs" might get triggered on devnet-1, and the case of the empty account now getting storage is not really an edge case I think

**lightclient** 19:48
PSA: don’t send 7702 txs in devnet 1 😇

**jochembrouwer** 20:16
> In case a delegation designator points to another designator, creating a potential chain or loop of designators, clients must retrieve only the first code and then stop following the designator chain.

How would this work? Would it try to execute `0xEF0100` ?

**jochembrouwer** 20:17
(in case of CALL)

**_shemnon** 22:46
That's why we can never allocate `0xEF`, it's now a defacto "something is wrong" op code.

**jochembrouwer** 23:02
Yes 🙂 But in the context of the change of 7702, I at this moment do not completely understand what *should* happen in case of multiple designators


### 2024-07-17

**lightclient** 01:03
it would attempt to execute `0xef0100` which would throw immediately due to undefined instruction `ef`

**_shemnon** 01:44
Worth calling out in the spec although a strong argument can be made it derives from the specification.

**jochembrouwer** 07:46
How up-to-date is this testing coverage tracker in execution-spec-tests? https://github.com/ethereum/execution-spec-tests/blob/main/tests/prague/eip7692_eof_v1/tracker.md


### 2024-07-22

**chfast** 13:15
Only one test for 2935 is 32MB in size

**spencer_tb** 13:34
Yeah I think this needs updated!

**marioevz** 13:39
It's the 8196-block test in order to test the history contract buffer, it also takes 30-minutes to fill :/

**marioevz** 14:57
Hi all, we are preparing a new release for EEST and it contains four breaking changes regarding the fixtures:
- Cancun is now the latest deployed fork, and the development fork is now Prague (https://github.com/ethereum/execution-spec-tests/pull/489).
- Stable fixtures artifact fixtures.tar.gz has been renamed to fixtures_stable.tar.gz (https://github.com/ethereum/execution-spec-tests/pull/573)
- The "Blockchain Test Hive" fixture format has been renamed to "Blockchain Test Engine" and updated to more closely resemble the engine_newPayload format in the execution-apis specification (https://github.com/ethereum/execution-apis/blob/main/src/engine/prague.md#request) and now contains a single "params" field instead of multiple fields for each parameter (https://github.com/ethereum/execution-spec-tests/pull/687).
- Output folder for blockchain engine (hive) fixtures has been renamed from "blockchain_tests_hive" to "blockchain_tests_engine" (https://github.com/ethereum/execution-spec-tests/pull/687).

**marioevz** 14:58
We will be releasing later today!

**chfast** 16:14
Is there are documentation for the blockchain test format?

**marioevz** 16:18
Yes, but it's outdated, need to update it for this release

**jochembrouwer** 16:19
Where is this documentation? Would like to read it actually 😅

**jochembrouwer** 16:19
(even if its outdated)

**chfast** 16:19
I need to implement some missing pieces so outdated may be ok too.

**marioevz** 16:20
Preview of the next version: https://ethereum.github.io/execution-spec-tests/v3.0.0/

Check `Consuming Tests` section

**draganrakita** 21:48
I have failed test that i think is incorrect. But would like a second oppinion.

Statetest and output from geth is here: https://gist.github.com/rakita/69ec4ee97920ab88ca1550baebe4bcf5
beneficiary balance is 30,000,000 ((price-base_fee)\*gas_limit) it consumes all of gas.

Test transaction is EOF create with invalid EOF format, when it fails validation, it consumes all gas but in spec it says: `If EOF header parsing or full container validation fails, transaction is considered valid and failing. Gas for initcode execution is not consumed, only intrinsic creation transaction costs are charged.`

**marioevz** 22:32
Is this the result on top of Cancun or Prague?

**jochembrouwer** 22:35
If it's on top of Cancun, EthJS passes all EOF  tests also the new ones (1.0.7)

**jochembrouwer** 22:35
Have not tested EOF + Prague though

**marioevz** 22:36
I see 55,782 gas being used in both cases, not the full 10,000,000 if it was the case of the full gas limit of the tx being consumed

**draganrakita** 22:52
I pinged wrong msg. Updated gist with fixture info:
```
timestamp = 2024-07-19T21:21:31.600594
build = eip7692-prague
ref = refs/tags/eip7692-prague@v1.0.7
commit = fdeacb52a58e29e5a0e82cf27b44d235ab14eaa9
```
It is Prague from here: https://discord.com/channels/595666850260713488/1252403393461489704/1263972339406606377

**draganrakita** 23:06
Scratch this, I had older geth version and problem is something different, i didn't update nonce if EOF verification fails.

**draganrakita** 23:10
Okay passing all tests rn.


### 2024-07-23

**marioevz** 13:45
Amazing! 🚀

**marioevz** 23:44
New EEST release v3.0.0: https://github.com/ethereum/execution-spec-tests/releases/tag/v3.0.0


### 2024-07-29

**_shemnon** 15:18
Has python 3.10 support been dropped for EEST?  (not a problem, just curious why PR#708 broke my env, and 3.10->3.12 fixed it)

**marioevz** 15:25
It might have been #712? because that one modified the `setup.cfg`, but in that case, what might have fixed your env is just the reinstall (`pip install -e .`), not the python upgrade I think, because we still run the CI for 3.10 and is passing

**_shemnon** 15:26
Yes, had my terminal backwards.  #708 works #712 breaks.  May have been the re-install to 3.12.

**_shemnon** 15:29
re-install also did the trick.


### 2024-08-10

**.fjl** 08:49
Quick question, what is the deal with the ' consume' feature? I checked and it looks like it's the next version of the pyspec simulator?

**.fjl** 09:57
The pyspec tests are broken on hive since the latest tests release because the format changed. I guess we just have to wait until testing team is ready to migrate over to 'consume' running in hive.

**spencer_tb** 17:23
Yeah this is correct! But specifically the `consume engine` runner

**spencer_tb** 17:25
Consume is still a fairly new feature within EEST so we haven't fully announced it, as it needs a bit more testing and some documentation written. <@547171287831805972> came up with the idea during devconnect last year using <@892053833121923094>'s python hive library. It allows us to easily update a test case, and then re-fill & execute against a fully instantiated client in one command - using hive dev mode as a back-end.

Within EEST we now have a set of 3 `consume` runners:
- `consume direct`: wraps around client fixture execution binaries. Currently only for geth's `evm blocktest/statetest`.
- `consume rlp`: uses hive as a back-end, equivalent to the `./hive consensus` simulator.  Executing blocks via rlp.
- `consume engine`: also uses hive as a back-end, equivalent to the `./hive pyspec` simulator. Executing blocks as engine new payloads via the engine api.

Ultimately its going to lead to faster fixture updates from our side and give client teams an alternative way to run the fixtures.

**spencer_tb** 17:28
I can prioritise updating this on Monday, we indeed did change the fixture format that we are using for pyspec. We'd like to get the hive prague page back up and running next week too!

**.fjl** 17:40
That sounds great!

**.fjl** 17:41
Neat idea to use hive as test filler / backend.


### 2024-08-20

**chfast** 09:33
How long are you executing the `blockchain_tests/prague/eip2935_historical_block_hashes_from_state/block_hashes/block_hashes_history.json` test? For me it takes a long time, and most of the time is spent in MPT hashing. I have very simplistic MPT implementation just for tests. I wonder if MPT optimization is worth the effort.

<@403707149043105803> <@360491619402776577> ?

**danceratopz** 09:38
Mario looked at this during the interop and, if I remember correctly, most of the time is due to calling the external binary so many times (once per block) in each test. I think the first optimization we should consider is to implement the t8n binaries as daemons/servers that the framework can post requests to, see:
https://github.com/ethereum/execution-spec-tests/pull/548

This will be the case when using EELS/ethereum/execution-specs is used to fill tests.

**chfast** 09:42
I'm not asking about filling the test, just consuming the JSON. There is nothing specific to the system contract just the test has a lot of blocks with relatively big state so there is a lot of hashing to get state root hash of all of it.

**danceratopz** 09:43
Ah sorry!

**nordbjerg** 14:47
checking here, if someone wanted to write a t8n tool for eels, should we just model it after `evm t8n`? i.e. same cli interface, input and output?

**jochembrouwer** 14:48
Hey, EthJS has just started implementing t8n as well, and yes, that is the case 🙂

**nordbjerg** 14:48
great! 🫡

**lightclient** 14:50
cc <@689161464829050960>

**danceratopz** 14:50
Hey, there is already an EELS t8n tool:
https://github.com/ethereum/execution-specs/tree/fcd12750edd4443a91f138728689a1d0a503a7c1/src/ethereum_spec_tools/evm_tools/t8n

**nordbjerg** 14:52
sorry, I meant adding a tool compatible with the ones here: https://github.com/ethereum/execution-spec-tests/blob/main/.github/configs/evm.yaml

**jochembrouwer** 14:54
Let me point you to some helpers which greatly helped me:

Install `execution-spec-tests`: https://github.com/ethereum/execution-spec-tests?tab=readme-ov-file#quick-start

(Up to step 2)

Now in order to actually use it for your t8n, you need to add a wrapper here: https://github.com/ethereum/execution-spec-tests/blob/main/src/evm_transition_tool/evmone.py (this one points to evmone)

The t8n should output a `-v` version and this should output the regex on the `detect_binary_pattern`

You can now use EELS, to help with debugging: (ensure you are in the venv which you get after installing up to step 2)

For debug:
`fill --fork Shanghai tests/eip3855_push0 --evm-bin=<POINT TO RETH BINARY> --evm-dump-dir=/home/jochem/t8nlogs`

This will dump all the relevant files into the `--evm-dump-dir` here you can inspect the inputs to the t8n, and outputs (if you generated those). This runs the PUSH0 tests so rather "simple" tests. If you omit the `--evm-bin` you will instead run Geth, so you can inspect the inputs/outputs there as well 🙂

**nordbjerg** 14:55
tysm for the pointers!!

**danceratopz** 14:56
https://ethereum.github.io/execution-spec-tests/main/getting_started/debugging_t8n_tools/

**jochembrouwer** 14:56
If you want to check if your output is the same as Geth, then run above command on both Geth (so without --evm-bin) and you (so with --evm-bin). You can then use `hasher -f ./fixtures` this will output hash of the flattened relevant output files of the `./fixtures` dir (this is the output of the EELS after processing your output of t8n). This should match, if this does not match you either have wrong values or missing fields 🙂

**jochembrouwer** 14:58
If you need any more pointers let me know, I started implementing t8ntool for EELS support like 3 days ago 🙂

**samwilsn** 15:00
Isn't that wrapper already written: https://github.com/ethereum/execution-spec-tests/blob/main/src/evm_transition_tool/execution_specs.py ?

**samwilsn** 15:00
I must admit, I'm not sure what this file specifies 😅

**nordbjerg** 15:01
seems to be used in `build-evm-action` which is used in `build-fixtures`:  https://github.com/ethereum/execution-spec-tests/blob/632d151ea8a71d09a3a0acbdb85d97fa18c8456b/.github/actions/build-fixtures/action.yaml#L22-L25

**nordbjerg** 15:02
so i'd assume for generating fixtures for `ethereum/tests`?

**samwilsn** 15:03
And you're sure you aren't looking for `ethereum-spec-evm t8n`? Eg:

```
ethereum-spec-evm t8n --help
usage: ethereum-spec-evm t8n [-h] [--input.alloc INPUT_ALLOC] [--input.env INPUT_ENV] [--input.txs INPUT_TXS] [--output.alloc OUTPUT_ALLOC] [--output.basedir OUTPUT_BASEDIR] [--output.body OUTPUT_BODY]
                             [--output.result OUTPUT_RESULT] [--state.chainid STATE_CHAINID] [--state.fork STATE_FORK] [--state.reward STATE_REWARD] [--trace] [--trace.memory] [--trace.nomemory]
                             [--trace.noreturndata] [--trace.nostack] [--trace.returndata]

options:
  -h, --help            show this help message and exit
  --input.alloc INPUT_ALLOC
  --input.env INPUT_ENV
  --input.txs INPUT_TXS
  --output.alloc OUTPUT_ALLOC
  --output.basedir OUTPUT_BASEDIR
  --output.body OUTPUT_BODY
  --output.result OUTPUT_RESULT
  --state.chainid STATE_CHAINID
  --state.fork STATE_FORK
  --state.reward STATE_REWARD
  --trace
  --trace.memory
  --trace.nomemory
  --trace.noreturndata
  --trace.nostack
  --trace.returndata
```

**jochembrouwer** 15:03
This runs t8n from `ethereum-spec-evm` which seems to point to `execution-spec` repo. I think Reth wants to implement t8ntool to be used with Reth

**nordbjerg** 15:03
that seems to be modelled on `evm t8n` from geth (i assume that one existed first)

**samwilsn** 15:03
Yep

**nordbjerg** 15:04
yep

**samwilsn** 15:04
Ahh, I see

**nordbjerg** 15:04
essentially we want to be able to fill/generate tests as well for new eips:)

**samwilsn** 15:04
> if someone wanted to write a t8n tool for eels

threw me off

**nordbjerg** 15:06
sorry for the confusion.. i guess eels is https://github.com/ethereum/execution-specs ?

**peter.davies** 15:06
EELS: https://github.com/ethereum/execution-specs
EEST: https://github.com/ethereum/execution-spec-tests

**jochembrouwer** 15:07
Woops, I listed EELS in my readme, have edited, should be EEST. The readme I posted is about being able to fill execution-spec-tests. We are currently helping to fill the 7702 tests 🙂

**nordbjerg** 15:07
makes sense 🙇‍♂️ we want to write a t8n tool for eest in that case. seems like the pointers by jochem should be enough to get us started. we want to write t8n to fill 7702 tests and others going forward

**jochembrouwer** 15:07
So this is def. what you want: https://discord.com/channels/595666850260713488/753271902520213625/1275467965957013658

**danceratopz** 15:08
Just to clarify, yes, it's a config file for ethereum/execution-spec-tests (EEST) CI, but it doesn't have anything to do with ethereum/tests. It configures which t8n tool should be used to fill the different artifacts generated in EEST fixture releases (stable, develop, eip7692,...).


### 2024-08-21

**mpaulucci** 14:41
Hi! We're building a new execution client but we want to only support post-merge forks. Unfortunately, some hive tests seems to have pre-merge configurations, for example this one: https://github.com/ethereum/hive/blob/master/simulators/devp2p/init/genesis.json . Would it make sense for to update these to use a post merge configuration?

**lightclient** 15:11
generally makes sense, yeah

**marioevz** 17:03
First EEST release for Devnet-3: https://github.com/ethereum/execution-spec-tests/releases/tag/pectra-devnet-3%40v1.0.0

Contains updated spec and coverage for 7702. This is the first release using EthJS transition tool (many thanks to <@508125616940515329> !)

PTAL <@543900561460822016> <@758579010027782144> <@583892532644151312> <@827653956955406406> <@350408667356463104>

**lightclient** 17:03
thanks <@508125616940515329> ! congrats!!


### 2024-08-22

**lightclient** 02:21
okay im running these and it looks like there is an error in the gas accounting when doing extcodesize on a delegated address.

in test `test-single_valid_authorization_single_signer` of `account_warming`, i pass the test when the first extcodesize only costs 100 and the second costs 2600

however the first should cost 2700 because although the auth signer is warm, the account they delegate to is not. since extcodesize returns the size of the delegated account (`0x8a0a19589531694250d570040a0c4b74576919b8` in this case), it needs to access the delegated account and warm it. then the second extcodesize is now directly to `0x8a0a19589531694250d570040a0c4b74576919b8` and should only cost 100 since it is warm. this means the total gas cost is off by 100

**jochembrouwer** 06:47
Interesting, I thought I added this code! I will check tomorrow, will not be at desk today

**spencer_tb** 11:16
While we are still on the t8n tool sentiment I wanted to chime in! I'm super happy we have EthJS t8n support now within EEST (`execution-spec-tests`), and without it we wouldn't be able to fill the 7702 tests 😄

One of the biggest bottlenecks for our test releases (including this one with 7702) is simply not being able to fill the tests in the first place, where client implementations don't yet support t8n for specific EIPs. Supporting the t8n tool for multiple clients has huge advantages, like this case here where we only need 1 client to support filling for a specific EIP.  Our sentiment for a long time was that we should optimize for the latter. Although now that we can fill tests with an EELS (`execution-spec`) t8n we have the opportunity to remove the forcing function of EL client t8n tools for the test release loop

In the future we want to ideally be filling tests entirely with an EELS t8n. This becomes extremely powerful when we enforce a spec definition within EELS and basic tests within EEST before EIPs can be CFI'd. Assuming the latter we truly unlock TDD for EL clients where tests are available before implementations have even started (best case), allowing client devs to keep dev-ing, and not have to maintain or support a t8n tool for each fork. This is not to say we would stop supporting t8n's from other EL clients just that the latter is the path we want to move towards

**marioevz** 17:01
So set-code proxies effectively have to charge twice the warming fee?

**lightclient** 18:39
as of now, yeah. i think we could be fine just warming once and paying the relevant cold access fee

**marioevz** 18:41
Yeah it makes to me, I need to add more tests for this, mainly we are not covering an already-delegated account warm state

**lightclient** 18:41
does the issue i mentioned above make sense btw? or am i possibly misunderstanding?

**marioevz** 18:43
It makes sense yes, it was an oversight in the tests, I'll revisit and update 👍

**marioevz** 22:15
If the delegated account is also already warm, then the EXTCODESIZE should be 200? (100 accessing the warm set-code account + 100 accessing the warm delegated account) <@543900561460822016> <@508125616940515329>

**lightclient** 22:19
that’s how i expect

**marioevz** 22:21
okay I pushed a fix to the tests branch now: https://github.com/ethereum/execution-spec-tests/tree/eip-7702-devnet-3


### 2024-08-23

**jochembrouwer** 06:51
This is how I understood it too. Will check our code, there should be this logic but apparently it does not work as expected

**jochembrouwer** 12:14
Debugging execution-spec-tests with 7702 thread

**marioevz** 17:50
Second EEST release for Devnet-3: https://github.com/ethereum/execution-spec-tests/releases/tag/pectra-devnet-3%40v1.1.0

Contains gas-accounting fixes, PTAL <@543900561460822016> <@758579010027782144>  <@583892532644151312>  <@827653956955406406>  <@350408667356463104>


### 2024-08-26

**draganrakita** 10:50
<@508125616940515329> <@543900561460822016> can you trace one of the tests? I have state root missmatch and I am assuming it is gas related as bytecode is correctly set.

Test path is: `prague/eip7702_set_code_tx/set_code_txs/set_code_to_log.json`

Revm output is: 
```
{"pc":0,"op":97,"gas":"0x97e2d0","gasCost":"0x3","stack":[],"depth":1,"returnData":"0x","refund":"0x0","memSize":"0","opName":"PUSH2"}
{"pc":3,"op":96,"gas":"0x97e2cd","gasCost":"0x3","stack":["0x1234"],"depth":1,"returnData":"0x","refund":"0x0","memSize":"0","opName":"PUSH1"}
{"pc":5,"op":82,"gas":"0x97e2ca","gasCost":"0x6","stack":["0x1234","0x0"],"depth":1,"returnData":"0x","refund":"0x0","memSize":"0","opName":"MSTORE"}
{"pc":6,"op":96,"gas":"0x97e2c4","gasCost":"0x3","stack":[],"depth":1,"returnData":"0x","refund":"0x0","memSize":"32","opName":"PUSH1"}
{"pc":8,"op":96,"gas":"0x97e2c1","gasCost":"0x3","stack":["0x20"],"depth":1,"returnData":"0x","refund":"0x0","memSize":"32","opName":"PUSH1"}
{"pc":10,"op":160,"gas":"0x97e2be","gasCost":"0x277","stack":["0x20","0x0"],"depth":1,"returnData":"0x","refund":"0x0","memSize":"32","opName":"LOG0"}
{"pc":11,"op":0,"gas":"0x97e047","gasCost":"0x0","stack":[],"depth":1,"returnData":"0x","refund":"0x0","memSize":"32","opName":"STOP"}

gas_used: 37320,
gas_refunded: 9329,
```

**jochembrouwer** 10:51
Do you have the exact test name? EthJS does (currently) not support t8n tracing sadly but I will happily take a look at this test 🙂

**jochembrouwer** 10:52
Since we filled the tests we could also have a bug 🙂

**draganrakita** 10:53
`tests/prague/eip7702_set_code_tx/test_set_code_txs.py::test_set_code_to_log[fork_Prague-evm_code_type_LEGACY-state_test-log_opcode_LOG0]`

**jochembrouwer** 10:54
Your gas_refunded looks a bit off btw, not super sure how to get an odd number here? I will hack in a trace and check the test though

**draganrakita** 10:54
It is simpler test that delegated the bytecode and triggers the log

**draganrakita** 10:55
Hm, there should be a refund here,

**jochembrouwer** 10:55
Sorry let me not speculate on anything, I'll generate a trace-like object first

**draganrakita** 10:56
It shoud have refund as balance is present so no new account is created. It is strange as refund is limited to 1/5 of spend gas

**jochembrouwer** 10:56
Aha! This could be a problem, EthJS does not impose a limit here on the refunded gas

**jochembrouwer** 10:56
(for the auth lists)

**jochembrouwer** 10:57
If you remove the refund limit check it might pass. But I'm actually not sure if this matches the spec

**draganrakita** 10:57
It should go in usual flow of gas refund, same as any other refund

**jochembrouwer** 10:57
Well in this case I am actually not sure. <@543900561460822016> ?

**draganrakita** 10:59
Here is a question about it: https://discord.com/channels/595666850260713488/718596092828057631/1271054650279198731

**draganrakita** 11:00
And answer here: https://discord.com/channels/595666850260713488/718596092828057631/1271115495214551120 It is kinda strange as not full amount is returned, but it is usual refund flow that we have

**jochembrouwer** 11:01
Yes I see. We do credit the refund after the tx, but we do not have the 1/5 limit imposed I think

**jochembrouwer** 11:01
Let me check 🙂

**jochembrouwer** 11:02
However, I find this a bit strange and I do not think we should do this. We thus have the 1/5 limit based on the execution gas used. So if I only send a tx to delegate an account (which already exists in trie) but it does not execute any code (call to 0x0 for instance), then I thus do get 0 refund because I have not executed anything 🤔

**gurukamath** 11:02
I'm trying to run the following test on the EELS implementation. The sender and the authority do not seem to resolve to what the test suggests. 

```
{'test_file': 'blockchain_tests/prague/eip7702_eoa_code_tx/eoa_code_txs/set_code_to_self_caller.json', 'test_key': 'tests/prague/eip7702_eoa_code_tx/test_eoa_code_txs.py::test_set_code_to_self_caller[fork_Prague-blockchain_test-value_1000000000000000000-op_CALLCODE]'}
```

Sender resolves to `0x877f2d6fa9aebd6b71d0dad35c7065c96893a5af` instead of `0x8a0a19589531694250d570040a0c4b74576919b8`

And the authority resolves to `0x68fe0773837d8e64bd9002003c921497fa5f5a1c` instead of `0xa94f5374fce5edbc8e2a8697c15331677e6ebf0b`. Is this just us?

**jochembrouwer** 11:07
I will check this after resolving with revm 🙂

**jochembrouwer** 11:07
Ok, just checked, we actually have this refund cap, and we report 9329 refund. Will now do a trace

**jochembrouwer** 11:08
We also have same gas used

**jochembrouwer** 11:08
(37320)

**gurukamath** 11:11
Thanks <@508125616940515329>

**jochembrouwer** 11:12
LOG test with Revm thread

**jochembrouwer** 11:16
Hmm for some reason I do not have this test. On what EELS branch are you on?

**jochembrouwer** 11:16
Ahh wait a sec

**jochembrouwer** 11:17
I think you are on an outdated version of EELS

**jochembrouwer** 11:18
You should use `eip-7702-devnet-3`. I am rather sure that the `main` branch points to an outdated version of EIP 7702 (devnet-1 / devnet-2). The spec has changed a lot, for instance, the `nonce` field of 7702 authority lists is now not a list, it is a number 🙂

**jochembrouwer** 11:18
Wait, sorry, branch of EEST, not EELS

**marioevz** 14:03
Hey is this the release you are using https://github.com/ethereum/execution-spec-tests/releases/tag/pectra-devnet-3%40v1.1.0 ?
The path of the test in the log seems like an outdated test, could you try this one and let me know if this is still failing pls?

**gurukamath** 14:19
<@508125616940515329> Yeah. My bad. I had an older version

**jochembrouwer** 14:29
Ok cool! Let me know if you have issues with the recent ones (will likely have a new release shortly)


### 2024-08-27

**marioevz** 19:28
Third EEST release for Devnet-3: https://github.com/ethereum/execution-spec-tests/releases/tag/pectra-devnet-3%40v1.2.0

Contains fixes to the state root expected in the state tests. PTAL <@543900561460822016> <@758579010027782144>   <@583892532644151312>   <@827653956955406406>   <@429719902363058177>


### 2024-08-28

**shifuda** 10:39
state root mismatch

**marioevz** 15:27
Hot fix for blockchain tests is out: https://github.com/ethereum/execution-spec-tests/releases/tag/pectra-devnet-3%40v1.3.0

**marioevz** 15:28
PTAL <@543900561460822016> <@758579010027782144> <@583892532644151312>    <@827653956955406406>    <@429719902363058177> <@508125616940515329>

**marekm3498** 15:30
cc: <@348892132247076864> 🙂

**marioevz** 18:35
One more release for today: https://github.com/ethereum/execution-spec-tests/releases/tag/pectra-devnet-3%40v1.4.0

Fixes expectation on some tests with invalid authorization list signatures.

**estmcmxci** 21:57
<@892053833121923094> quick question: aside from understanding python, what other prerequisites should a test writer have to effectively generate tests?

**marioevz** 22:18
Do you mean like generating the fixtures or writing the test cases?

**estmcmxci** 22:22
either; i want to understand what skillset is necessary to carry out an execution spec test from start to finish, and what a testwriter should expect in terms of time commitment, etc.

**marioevz** 22:39
I'd say that EVM (Ethereum Virtual Machine) knowledge is extremely important, and the time commitment really depends on the EIP, it could be one week for a [simple EIP](https://eips.ethereum.org/EIPS/eip-5656), but some can take [months even](https://eips.ethereum.org/EIPS/eip-7692).
Take a look into the implemented tests here: https://github.com/ethereum/execution-spec-tests/tree/main/tests they are categorized into forks and then EIPs, so you can get an idea of the complexity difference


### 2024-08-29

**shifuda** 05:19
gas mismatch issue

**ak4222** 08:18
unfunded tx in tests

**estmcmxci** 14:01
This is great, thank you for the insight!


### 2024-09-02

**gurukamath** 15:22
Had a question about the following test in Pectra v1.0.4

```
{'test_file': 'blockchain_tests/prague/eip7702_set_code_tx/set_code_txs/set_code_to_precompile.json', 'test_key': 'tests/prague/eip7702_set_code_tx/test_set_code_txs.py::test_set_code_to_precompile[fork_Prague-precompile_0x000000000000000000000000000000000000000b-call_opcode_CALL-evm_code_type_LEGACY-blockchain_test]'}
```

This makes a call to the BLS12_381_ADD precompile with empty input, which as per the 2537 specs should result in an error. Not sure if the test reflects that.

**jochembrouwer** 15:24
Ah, good point, this is an edge case which should be clarified in the EIP 🙂

If you delegate an account using a 7702 tx to a precompile (which has no code), it should **NOT** run the precompile, it should rather exit early (as if the account has no code, which technically is the case)

**gurukamath** 15:39
Would you have any reference to discussions around this? I wonder if it would just be easier to not allow delegating to a pre-compile

**jochembrouwer** 15:39
Yes, I will find it

**jochembrouwer** 15:40
It's here https://discord.com/channels/595666850260713488/718596092828057631/1276906558915219496

**jochembrouwer** 15:41
And here https://discord.com/channels/595666850260713488/718596092828057631/1276588678050877592

**gumb00** 15:50
<@508125616940515329> Does ethereumjs warms up target `address` during delegation setting, and not only `authority`?

I'm debugging a tests and it seems so

**jochembrouwer** 15:51
Yes. This should also be clarified in the EIP

**jochembrouwer** 15:51
What test is it? Can TAL

**jochembrouwer** 15:51
I will also find the discussion on this point

**marioevz** 15:51
During authorization list parsing? It should not, right?

**jochembrouwer** 15:51
Oh wait, I misread

**jochembrouwer** 15:52
What test is this? Then I can take a look

**jochembrouwer** 15:52
I thought this was about txs calling a delegated account 😅

**gumb00** 15:52
`prague/eip7702_set_code_tx/test_set_code_txs.py::test_ext_code_on_self_set_code[fork_Prague-state_test-balance_0]`

**gumb00** 15:53
it should not according to EIP

**jochembrouwer** 15:53
Yeah this is the situation I thought this was about. Let me spin up our test runner

**marioevz** 15:53
I think in this specific case `authority == address`

**marioevz** 15:53
but let me double check

**gumb00** 15:54
no, I see in debugger they are different

**jochembrouwer** 15:54
This is likely the case: your tx calls into an account B, which is delegated to C. Now C calls EXTCODESIZE on either itself, or on the delegated account. However, a **tx-level call to a 7702-delegated account (B) should also add the delegated account (C) to warm**

**marioevz** 15:56
Yep, this is the explanation

**jochembrouwer** 15:56
Here is the ref for this discussion https://discord.com/channels/595666850260713488/718596092828057631/1272569089268912229

**marioevz** 15:56
Actually, tx enters directly into authority, so by entering here, we need to retrieve the code from address, hence the warmup

**jochembrouwer** 15:58
For clarifications in the EIP, I currently have this list:

1. This case (add tx-level delegated account to warm)
2. Precompiles will not be run once delegated to (treated as empty accounts)
3. EXTCODEHASH puts 0 on stack if the 7702-delegated account it is delegates to does not exist in trie (as opposed to empty hash keccak256("") of accounts which exists in trie, but have no code, i.e. EOAs (non-delegated to))

**gumb00** 16:02
I would also add
4. delegations are not reverted in case transaction fails
5. if delegation target account does not exist, nonce is checked to be 0

**gumb00** 16:03
yeah I think this is the explanation for the difference, we didn't warm up the delegation target for tx sender

Perhaps separate explict warming up test for this case would be nice

**jochembrouwer** 16:04
Oh right, 4. is a good point, we had this bug rolling back all delegations. For 5. I don't understand, if target account does not exist then that nonce should be zero anyways? And in the auth list if the nonce is nonzero, that authorization is invalid, so skip that one?

**gumb00** 16:06
yeah, it's a minor complaint, I mean the point `4. Verify the nonce of authority is equal to nonce.`  technically cannot be checked if `authority` does not exist (and so has no nonce), instead authorization nonce is checked to be 0

**gumb00** 16:06
maybe I'm overthinking

**gumb00** 16:07
but one could forget to check nonce if there's no authority nonce

**jochembrouwer** 16:08
Hmm we internally cast nonces to 0 if the account does not exist, but I could imagine other implementations cast this to `null`

**ak4222** 20:48
Has there been a discussion regarding 7702 refunds when txs fails?

**jochembrouwer** 21:34
In what context? The delegations are still put even if the evm exectution fails. So if evm execution fails, account delegations are still done (not reverted), thus the gas refund it should get when putting code on existing accounts should still be applied


### 2024-09-03

**danceratopz** 08:16
This is great, thank you for the insight

**ak4222** 09:21
I think its worth having a discussion around how the refunds should work in this instance, because it breaks with the conventional refund mechanism, and it would need some sort of special case handling.

**lightclient** 10:08
how does it break the conventional refund handling?

**ak4222** 11:27
I dont think there was refunds outside the EVM before and refunds did not happen if the tx failed

**chfast** 11:58
I'm confused about these releases: pectra-devnet-3@v1.4.0. Don't we have `fixtures_develop` for this?

**jochembrouwer** 12:04
Not sure here, think the spec is clear, add refunds to the global refund counter

**ak4222** 12:21
Maybe im just confused about the term "global refund counter". I have not come across it before this EIP.

**danceratopz** 12:21
ethereum/execution-spec-tests release names

**gurukamath** 13:47
In case of EXTCODESIZE opcode, if an account has delegated to itself, it looks like we are charging the access cost twice. I think we should charge the access cost only once in case of self delegation since we are not accessing a different account

Example - `{'test_file': 'blockchain_tests/prague/eip7702_set_code_tx/gas/self_set_code_cost.json', 'test_key': 'tests/prague/eip7702_set_code_tx/test_gas.py::test_self_set_code_cost[fork_Prague-blockchain_test-pre_authorized_False]'}`

**daniellehrner** 14:24
I have some troubles with some of the 7702 tests: Why do we in the `test_ext_code_on_set_code` tests, like for example `test_ext_code_on_set_code[fork_Prague-blockchain_test-EMPTY_ACCOUNT-balance_0]`,  expect that `EXTCODEHASH` should return `0x00`  for the authorizer account? The authorizer has no balance and has delegated its code to an account with no code, but its nonce is 1, because we have increased it after processing the valid authorization. So shouldn't we return `0xc5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470` according to EIP-1052, because it has a non-zero nonce?

**jochembrouwer** 14:26
Let me check

**jochembrouwer** 14:31
No, it should put 0. We extcodehash 0xa94f, which is delegated to 0x8a0a. We should thus report EXTCODEHASH of 0x8a0a, which is an account which does not exist, so per EIP-1052 we should put 0 on stack

**jochembrouwer** 14:31
So yes, 0xa94f is created, but the account it is delegated to does not exist. If instead 0x8a0a would exist in trie then we would indeed put `0xc5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470`

**marioevz** 14:45
The set-code address' nonce is not bumped during the authorization, only the authority nonce is bumped

**daniellehrner** 14:49
But we only get the code from `0x8a0a`, we still get the balance and the nonce from `0xa94f` in this case.  Or do I misunderstand that? Because in the 7702 EIP is says:

> This designator requires all code retrieving operations follow the address pointer to fill the accounts observable code.

I am understanding this as loading only the code, but keeping the other values of the account. If that is true, in this case we still need to check the nonce of `0xa94f` which is 1.

**jochembrouwer** 14:51
> The following instructions are impacted: EXTCODESIZE, EXTCODECOPY, EXTCODEHASH, CALL, CALLCODE, STATICCALL, DELEGATECALL.
> 
> For example, EXTCODESIZE would return the size of the code pointed to by address instead of 23 which would represent the delegation designation. CALL would similarly load the code from address and execute it in the context of authority.

**daniellehrner** 15:07
Maybe <@543900561460822016> can weigh in here on what's the correct interpretation of the EIP.

**daniellehrner** 15:07
To resolve the issue.

**marioevz** 15:08
Definitely, I think we should get to consensus, and your concern makes sense to me

**draganrakita** 15:35
This can get confusing, i would expect that we check emptiness of authorized account, not a mix of authorized account code and delegator nonce.

**draganrakita** 15:36
Code wise, either way is a trivial change


### 2024-09-04

**gumb00** 10:37
<@892053833121923094> I'm a bit confused about how state tests are supposed to behave when there is no chain_id in the transaction, but there is one in an authorization. It seems they expect to check authorizations against chain_id == 1 in this case, can you confirm?

**marioevz** 14:19
Yes I think this is the way to go, I thought that fixture format had the chain ID somewhere in the environment, but I just checked and this doesn't seem to be the case

**mpaulucci** 16:21
Hi, Im running the pyspec simulation  `./hive --sim ethereum/pyspec --client go-ethereum`  and it's failing with `[7b6a7c3e] panic: runtime error: invalid memory address or nil pointer dereference`. for every testcase. Am I running the command correctly?

**marioevz** 16:21
Which hive branch are you using?

**mpaulucci** 16:22
Latest master

**marioevz** 16:27
Yes it's expected, pyspec as is cannot parse the latest fixtures which include prague, <@755913785620824175> <@547171287831805972> I remember there was a branch that fixed this?

**gumb00** 16:55
<@892053833121923094>  I'm also confused about `eip7702_set_code_tx/test_set_code_txs.py::test_set_code_using_invalid_signatures` test
which cases are valid and which are not?
Some cases have `signer` field in authorization alongside `v`, `r`, `s` and some do not, what's the difference and expected test runner behavior?

**marioevz** 17:27
When it doesn't have the signer it means that `v` `r` `s` could not be ec-recovered, and the point is to see how the client behaves with such tx, which is still a valid tx

**spencer_tb** 23:09
You can try out this branch:  https://github.com/spencer-tb/hive/tree/consume-engine
We are replacing the `pyspec` simulator for a python port called `consume engine` or the `eest-engine` simulator. It can be run with the following:
```
./hive --sim ethereum/eest-block-rlp --client go-ethereum --docker.output
```
Hope this helps, and feel free to dm me if there are any issues 😄


### 2024-09-06

**lightclient** 15:46
for the 7702 tests `test_invalid_tx_invalid_auth_signature`, the current fixtures expect the tx to fail, however the intention is that the tx succeeds, it's just that the set code fails

**lightclient** 15:53
this PR clarifies the intention: https://github.com/ethereum/EIPs/pull/8845

**marioevz** 16:05
I think this is an easy change in the tests, but I think this can wait until devnet-4, whenever the PR lands in the EIP we will update the tests then and clients can test the changes using the devnet-4 tests release 🙂

**lightclient** 16:06
sg i can implement the tests as they are currently

**gumb00** 16:40
<@892053833121923094> I think I discovered a couple not covered cases, all tests still pass for me when I change this behavior.

1. Transaction into account that delegates to a precompile - this should not execute the precompile, can be checked by targeting some precompile that validates input and fails/consumes all gas when invalid. If it's a delegation, transaction should succeed.

2. This is a bit evmone-specific, but may be still worth checking. We had a bug when "delegation" mode was propagated to a deeper CALL frames (and it shouldn't), so the test should call a delegated account, the delegate code executes a call to precompile, expectation is precompile is executed.

**gumb00** 16:51
Also seems uncovered:

3. Set code transaction should be invalid before Prague

4. Set code transaction with empty `to` is invalid

5. OOG when charging for access to delegate account (arguably this is checked already by checking how much gas is spent in total)

**marioevz** 16:54
For (1) did `test_set_code_to_precompile` not hit the issue here? Or do you mean that specifically the `to` of the transaction is a delegated-to-precompile account?

**marioevz** 16:56
Added the rest to an open tracker for missing test cases, thanks for the suggestions: https://github.com/ethereum/execution-spec-tests/issues/703

**gumb00** 16:58
yes, `to` of a transaction is an account that delegates to precompile


### 2024-09-10

**chfast** 14:08
Now I'm confused about "develop" vs "pectra-devnet-3" again. The tests for EIP-2935 have been shrunk substantially. But the only change I can find is https://github.com/ethereum/execution-spec-tests/commit/06b8cb77358933ef1a8d958c1e254f6be1e118d3 which does not have any explanation. Are the slow tests omitted?

**marioevz** 14:26
The slow tests take hours to fill, so in order to release we cut them off to fill more quickly

**marioevz** 14:27
This is just the 256-block test, the 8196 block test could take days to fill

**_shemnon** 15:13
Does every 8196 block test need it's own 8196 prior blocks?  Could that be optimized with a memento and the asserts are loaded on top of that chain?

**marioevz** 15:15
Yes I think that is one option to do it, the only problem is re-generating the blocks on every fork for this, and updating the framework to allow putting this pre-generated information somewhere

**marioevz** 15:15
New release for Pectra-Devnet-3:
https://github.com/ethereum/execution-spec-tests/releases/tag/pectra-devnet-3%40v1.5.0


### 2024-09-12

**ak4222** 13:35
Invalid values in state test

**gumb00** 13:52
evmone implemenation now passes all tests (https://github.com/ethereum/evmone/pull/961)

**chfast** 14:28
7702 only though :/


### 2024-09-24

**marioevz** 00:24
Breaking Test Changes for Devnet-4


### 2024-09-26

**chfast** 07:29
Is anyone working on JSON schema for test formats?

**danceratopz** 07:31
Not currently, but we should be able to generate this directly using the tool we use to describe fixture models (pydantic). I didn't get it working last time I checked, but can check again.

**ak4222** 08:45
Hey <@892053833121923094>  i was just going through 
https://github.com/ethereum/execution-spec-tests/releases/tag/pectra-devnet-3%40v1.5.0 and was wondering if there are any reorgs tests?

**marioevz** 15:27
Hey, the EEST framework is not capable of doing re-org tests just yet, but it's something that we can work on, what EIP did you have in mind that requires these tests?

**ak4222** 15:38
Ok that is fine, but i think in general it would be a very strong feature to have, since many edge cases are around reorgs.

**marioevz** 18:09
Created an issue on EESTs repo: https://github.com/ethereum/execution-spec-tests/issues/843


### 2024-10-10

**jochembrouwer** 19:35
Hi all, if I compare the pseudocode for requests of EIP 6110 against 7002/7251 I think that it is incomplete. Here is the pseudocode:

```python
def parse_deposit_data(deposit_event_data) -> bytes[]:
  """
  Parses deposit data from DepositContract.DepositEvent data
  """
  pass

def event_data_to_deposit_request(deposit_event_data) -> bytes:
    deposit_data = parse_deposit_data(deposit_event_data)
    pubkey = Bytes48(deposit_data[0])
    withdrawal_credentials = Bytes32(deposit_data[1])
    amount = deposit_data[2]   # 8 bytes uint64 LE
    signature = Bytes96(deposit_data[3])
    index = deposit_data[4]    # 8 bytes uint64 LE

    return pubkey + withdrawal_credentials + amount + signature + index

def get_deposit_request_data(receipts)
    # Retrieve all deposits made in the block
    deposit_requests = []
    for receipt in receipts:
        for log in receipt.logs:
            if log.address == DEPOSIT_CONTRACT_ADDRESS:
                deposit_request = event_data_to_deposit_request(log.data)
                deposit_requests.append(deposit_request)

    # Concatenate list of deposit request data
    return b''.join(deposit_requests)
```

In order to get the correct Deposit request, I have to call `get_deposit_request_data(receipts)` where `receipts` are the reported blocks after I've ran all the transactions of the block. The data can be used to create the correct deposit request byte sequence to be used in, for instance, the `requestHash`.

In `event_data_to_deposit_request` I am not sure how to decode the event. Normally an index like `deposit_data[0]` would mean the first byte (in JS it is), but this is obivously incorrect. It also calls into `parse_deposit_data` which is currently an undefined function.

**lucassaldanhaconsensys** 21:08
I'm not an EL developer anymore, but I believe the indexed access on `deposit_data` correspond to each one of the fields in the event emited by the Deposit Contract. So you will probably use the same logic that is already implemented in EthereumJS to get it. It looks like the `parse_deposit_data` function is just a way to represent that you are consuming the log data to read the event fields.

```
event DepositEvent(
        bytes pubkey,   ---> deposit_data[0] (48 bytes)
        bytes withdrawal_credentials,   ---> deposit_data[1] (32 bytes)
        bytes amount,   ---> deposit_data[2] (8 bytes uint64 LE)
        bytes signature,   ---> deposit_data[3] (96 bytes)
        bytes index.  ---> deposit_data[4] (8 bytes uint64 LE)
    );
```

I hope I am not lying to you! 🙂

**jochembrouwer** 21:11
Ah sorry I should have updated that I have figured out. But, yes, you are correct 😄 We can actually re-use the code which we indeed have in EthereumJS. It just was not super clear after reading the EIP multiple times that the parse tx data should "just" be reading the ABI-encoded elements of the event. Thanks for the ping anyways 😄


### 2024-10-11

**.fjl** 15:27
Please note the deposit request has a slightly different encoding from the ABI event

**.fjl** 15:27
Some padding has to be removed

**.fjl** 15:28
We implemented the transform like this in Go: https://github.com/ethereum/go-ethereum/blob/master/core/types/deposit.go#L28


### 2024-10-12

**jochembrouwer** 12:25
I have to check the deposit contract but the event report `bytes` which could thus could mean the logged bytes could be of variable length. Hard-coding the index value which denotes the start of the bytes thus means that if the contract logs the event the bytes length is always of the same size 🤔

**jochembrouwer** 12:25
We are currently ABI-decoding it but if it is indeed fixed lenghts we can also hardcode these constant indices

**lightclient** 16:07
anyone else implement t9s? https://github.com/ethereum/go-ethereum/tree/master/cmd/evm#transaction-tool

I think to verify bounds of the 7702 txs clients will need to implement the t11s tool. It's a "transaction" checker which takes an RLP list of txs and verifies encoding / decoding integrity. e.g. to ensure that clients will reject transactions with a chain ID > 2^64, we would encode such a special tx RLP and try to decode with t11s

**jochembrouwer** 16:11
Doesn't eest test this also?

**jochembrouwer** 16:12
I think there are tests which are required to fail which check this

**lightclient** 16:22
the problem is filling / consuming the tests. we already fail during json deserialization. it's the same way we'd fail with block deserialization

**_shemnon** 18:01
Besu only has t8n and b11r.  The reasons for those are they are what the EEST loop uses.  Having EEST use t9s is the best way to encourage adoption, and is similar to the EOF validation checks.


### 2024-10-13

**jochembrouwer** 10:29
Ah right EOF validation would also use this t9n? We have a custom validator thing which might resemble t9n

**jochembrouwer** 10:52
Is there an interface doc for t9s?

**lightclient** 12:36
no, basically just this impl https://github.com/ethereum/go-ethereum/blob/master/cmd/evm/internal/t8ntool/transaction.go

**jochembrouwer** 16:05
Ok cool, and how would I consume these tests? Does it use the https://github.com/ethereum/tests/tree/develop/TransactionTests format?

**jochembrouwer** 16:07
Would we want to add t9n support in EEST (to fill tx tests), or should this be kept in ethereum/tests?

**jochembrouwer** 16:07
Also side-question, why is it called t9n? 🙂


### 2024-10-14

**marioevz** 04:03
EEST Pre-Release for Devnet-4: https://github.com/ethereum/execution-spec-tests/releases/tag/pectra-devnet-4%40v1.0.0

**marioevz** 04:09
Please take a look into the breaking changes for the consumption of the included fixtures!
The format has been change to take into account the specification changes in EIP-7685, more details in the release notes, but let me know if you need extra info.

**lightclient** 13:54
i think these should say `if block_body_override is not None`

https://github.com/ethereum/execution-spec-tests/blob/397c21a26653cb924ce4638d0a906c7686fd01da/tests/prague/eip7002_el_triggerable_withdrawals/test_withdrawal_requests.py#L722
https://github.com/ethereum/execution-spec-tests/blob/397c21a26653cb924ce4638d0a906c7686fd01da/tests/prague/eip7251_consolidations/test_consolidations.py#L773

otherwise it will not put the override header and there we'll accept the block as the `requestsHash` is correct

**lightclient** 13:59
unless others are passing and i’m missing something?

**marioevz** 14:01
I think you are right, let me check this

**marioevz** 14:02
It should only affect negative tests that swap a non-empty list for an empty list

**marioevz** 14:25
Transaction Fixture Tests (t9n)

**marioevz** 20:33
Made a second release with this fix: https://github.com/ethereum/execution-spec-tests/releases/tag/pectra-devnet-4%40v1.0.1


### 2024-10-15

**gurukamath** 10:30
Is there some way to see what the requests created in a test look like? I know they aren't part of the block but might be a good idea to include them in the test fixtures for debugging

**danceratopz** 10:32
Something like this? I know the formatting/representation could do with some work 😅 
https://ethereum.github.io/execution-spec-tests/main/tests/prague/eip7685_general_purpose_el_requests/test_deposits_withdrawals_consolidations/test_valid_deposit_withdrawal_consolidation_requests.html

**danceratopz** 10:34
This is for `main` and won't reflect the tests in `pectra-devnet-4@v1.0.1` 1-to-1 (yet). If it's helpful I can readlily publish the docs for this pre-release tag.

**gurukamath** 10:34
Yeah. This looks really helpful

**danceratopz** 11:18
Here's the Test Case Reference doc tagged at the latest devnet-4 release:
https://ethereum.github.io/execution-spec-tests/pectra-devnet-4@v1.0.1/tests/prague/

Look for links to a "standalone page" from test function pages to reach a page like the one linked above.

**danceratopz** 11:19
If I find time, I'll try to add better representations of these objects in the tables.


### 2024-10-16

**daniellehrner** 13:06
Is the following point of 7702 already tested in the execution spec test?

> If transaction execution results in failure (any exceptional condition or code reverting), setting delegation designations is not rolled back.

I have not yet implemented it in Besu and 5 tests are still failing, but none of them seems to be related to keeping an auth after a failed transaction.

**danceratopz** 14:27
Delegation clearing is covered by this test, but as I understand it, it looks like it's not consistent with this point ("setting delegations is not rolled back").
- https://ethereum.github.io/execution-spec-tests/pectra-devnet-4@v1.0.1/tests/prague/eip7702_set_code_tx/test_set_code_txs/test_delegation_clearing_failing_tx/

<@508125616940515329> could you take a look? Have I misinterpreted something here? (Mario's ooo until next week, btw.)

**jochembrouwer** 14:28
I will check, I am fairly certain that the delegation happens also if the execution fails 🙂

**jochembrouwer** 14:29
Could you list the tests which fail?

**jochembrouwer** 14:53
I just checked:

This test; `test_delegation_clearing_failing_tx[fork_Prague-blockchain_test-out_of_gas]`

Has 0xa94 delegated to 0x00..001000 pre-state
Has one tx: sets 0xa94 to 0x00..00 as delegation (so clears delegation)
This tx itself runs OOG
The post-state has 0xa94 cleared of 0x00.001000 (so code is now empty). Plus the nonce is bumped from 0x01 -> 0x02. This should be included in the fixtures which were released (at least 1.0.0, not sure if 1.0.1 was also filled by EthJS)

**danceratopz** 15:02
All right, thanks! Both `pectra-devnet-4@0v1.0.0` and `pectra-devnet-4@0v1.0.1` were filled with ethjs. There are no differences in the fixtures for this particular test `test_delegation_clearing_failing_tx` across 1.0.0 and 1.0.1.

Btw, if you have the fixtures handy, you can check the `_info` section, which will tell you which `t8n` filled them:
```json
        "_info": {
            "hash": "0xc4e7570d49dc12136d4505591b06193d5219f52a290f16cad92a74193604e799",
            "comment": "`execution-spec-tests` generated test",
            "filling-transition-tool": "ethereumjs t8n v1",
            "description": "Test function documentation:\n\n    Test clearing the delegation of an account in a transaction that fails, OOGs or reverts.",
            "url": "https://github.com/ethereum/execution-spec-tests/blob/pectra-devnet-4@v1.0.1/tests/prague/eip7702_set_code_tx/test_set_code_txs.py#L3055",
            "reference-spec": "https://github.com/ethereum/EIPs/blob/master/EIPS/eip-7702.md",
            "reference-spec-version": "4334df83395693dc3f629bb43c18320d9e22e8c9"
        }
```

**jochembrouwer** 15:44
Ah great 😄 Yes I have not yet ran 1.0.1 on our side but if we filled them we should pass (although this could be a nice sanity check, if we fill tests also make sure we pass them, since our filler != our test runner 🙂 )

**jochembrouwer** 23:17
We also pass 1.0.1. I should add a EthJS commit to the filler version of t8n / repo (it's now a stub "v1" 🙂 )


### 2024-10-21

**gumb00** 08:30
In `pectra-devnet-4@v1.0.1` in `invalid_tx_invalid_auth_signature` test, there are `r` and `s` values exceeding 256 bit. Previously state test format required such big int values be represented with special `bigint` notation, see https://ethereum-tests.readthedocs.io/en/latest/test_filler/test_src.html

Is this change in test format on purpose?

**gumb00** 14:54
Actually this question is overridden by the following one:

Previously I believe state tests did not include any transaction field values that would make transaction parsing fail, they were tested only with transaction tests, blockchain tests, weren't they? 
now we have tests with too wide values for `r`, `s`, `chain_id`, `nonce` in authorizations, is this change on what state tests allow intentional?

**lightclient** 15:40
yeah this is a complaint i also have about the current tests. i don’t think these tests should exist in state test and possibly also not in the blockchain tests

**spencer_tb** 18:32
I think this was an oversight! As currently we don't have the transaction format implemented within EEST

For blockchain tests I feel there is "some" value to check block invalidation for these txs, extending to the invalidation of a newPayload, when running the tests within `consume engine` (via hive)

**lightclient** 19:26
as long as we don't need to deserialize any bigger-than-expected-size values when parsing the json for filling, that's fine with me


### 2024-10-31

**gumb00** 12:17
can we get a fix for this?

**_shemnon** 14:31
If they are not in the blockchain tests how would we test for clients not enforcing field ranges when the data structure supports out of range values?  Blockchain tests feel the most logical because there is a facility to detect the rejection of a block as out-of-spec.  State-tests?  Not as good a facility. The trick is to ensure that the code section doing the rejection is the runtime code.  That's why engine tests are also a good place for it, no one is emulating engine parsing in their harneses.

**marioevz** 14:34
I think blockchain tests are still valuable, even if we don't have this as a state test because I agree it doesn't make sense, I would still like to see that if for some reason a block like this is produced, it's correctly rejected


### 2024-11-01

**jameshe5018** 22:15
<@360491619402776577> sorry to bother, was trying to upgrade some internal tooling with your tx-fuzzer v1.4.0, wondering how to properly call txfuzz.CreateAccessList(rpc, tx, sender)
i think i tried all the supported transaction types and still keep getting  both gasPrice and (maxFeePerGas or maxPriorityFeePerGas) specified. which transaction type should I be using to properly use the function above


### 2024-11-06

**dimitry8570** 20:05
Does anyone have issues runnibg the tests in pyspecs folder?

https://github.com/ethereum/tests/pull/1413

I think to refill all the tests for prague just in case


### 2024-11-12

**xrchz** 08:12
the tests in <https://github.com/ethereum/tests/tree/develop/BlockchainTests/GeneralStateTests/> have no way to check that correct logs were produced, right? it's only for checking the post state on chain?


### 2024-11-19

**ahamlat** 13:40
<@199561711278227457> <@412614104222531604> I'm playing with Xatu currently to reproduce the Devcon workshop numbers that Toni shared, could you please share with DM CLICKHOUSE_USER and CLICKHOUSE_PASSWORD ?

**barnabasbusa** 13:42
cc: <@84562395988508672> <@181594452228308992>


### 2024-11-22

**racytech** 09:26
I don't mean to rush anyone, just curious when approximately we can expect EOF tests on top of latest Pectra updates

**parithosh** 09:27
The idea is that we wait for devnet-5 spec releases, use that as break off point for client teams to rebase EOF/PeerDAS on top of pectra. I'd assume EOF tests would then go on top of the devnet-5 release.

**_shemnon** 16:38
The tests themselves are independent of pectra, so you could take the current 2.0 tests for eip-7692


### 2024-12-01

**0saurabh0** 19:37
Hi, apologies if I'm in wrong channel, but in the EEST repo's readme (https://github.com/ethereum/execution-spec-tests#prerequisites) its mentioned to go with `uv` but on the site (https://ethereum.github.io/execution-spec-tests/v3.0.0/getting_started/quick_start/) its handling everything with `pip` ??

**jochembrouwer** 20:21
Looks like the docs are outdated, you should use `uv` 🙂 Follow these steps instead: https://github.com/ethereum/execution-spec-tests?tab=readme-ov-file#getting-started

Note: this will also depend on what commit you have checked out the repo 🙂

CC <@755913785620824175> I think the docs need to be updated 🙂


### 2024-12-02

**spencer_tb** 05:28
Ahh yes! Our redirect on the repo does not point to the latest docs build

**spencer_tb** 05:29
https://ethereum.github.io/execution-spec-tests/main/getting_started/overview/

This should work for you!

**spencer_tb** 05:29
We will fix the redirect!


### 2024-12-05

**spencer_tb** 09:50
Do any EL clients have a ready devnet-5 branch? I'd like to validate some of our tests against a reference client 🙂

**parithosh** 10:01
i think reth was close? <@350408667356463104>

**nordbjerg** 12:38
yeah, we're close, not ready yet though

**jochembrouwer** 19:06
We have: https://github.com/ethereumjs/ethereumjs-monorepo/pull/3807

This is our devnet-5 ref branch but it only covers EIP-7702 and EIP-7685 (not 7691)


### 2024-12-09

**jochembrouwer** 18:00
I believe 7623 spec needs an update. Currently it says:

`Any transaction with a gas limit below 21000 + TOTAL_COST_FLOOR_PER_TOKEN * tokens_in_calldata is considered invalid. `

This is incomplete, it should also include the case for contract creation: 

`+ isContractCreation * (32000 + InitCodeWordGas * words(calldata))`

Have opened a PR for it https://github.com/ethereum/EIPs/pull/9121

**jochembrouwer** 18:27
Might be a bit too fast for this, but I believe that the "intrinsic gas cost" (min gas limit to be considered for inclusion in a block: lower than this an tx cannot be included) formula in the EIP is currently not correct. (Formula might need some edits)

**marioevz** 18:59
I'm finding EELS implementation so much easier to follow: https://github.com/ethereum/execution-specs/pull/966/files

**jochembrouwer** 19:07
Ok right that does make a lot of sense, especially this:

```python
    intrinsic_gas, tokens_in_calldata = calculate_intrinsic_cost(tx)
    floor = Uint(tokens_in_calldata * FLOOR_CALLDATA_COST + TX_BASE_COST)
    if max(intrinsic_gas, floor) > tx.gas:
       raise InvalidBlock
```

However this is not reflected in the EIP spec and should be added (EIP seems to indicate `if floor > tx.gas:` instead of taking the `max` of the intrinsic gas and this floor cost)

**_shemnon** 22:44
I concur with Jochem, and feel that PR #9121 should be merged. The intent of that section is "If we didn't execute the code and presumed it violated the EVM gas cost, could the TX pay for the gas?"  Since we can tell it's contract creation by the null value in the "to" field that should be part of transaction validation.  I should have included that in the comment where I propsoed that addition.

**jochembrouwer** 22:53
I think what is meant is that there is an additional gas limit floor now, besides the "usual" floor (see the PR with the discussion). I think this needs to be elaborated because the PR seems to imply that this "simple" formula of 21k + TOTAL_COST_FLOOR_PER_TOKEN * tokens_in_calldata is now the new minimum gas limit. 

Note that besides contract creation there is also rules regarding this min gas limit (I think we used to call this "intrinsic gas"?) for access lists and authority lists.

I also think that confusion here comes from multiple things, such as the discussion in the PR (and magicians) about what is "evm execution" and what is not. I would argue that execution is the part where we start to potentially execute opcodes, and upfront costs such as calldata, contract creation fee, access lists, authority lists is not part of the execution. But this is something we should standardize so when we review/read EIPs it is clear what is being meant here. Same goes for "invalid transaction", I always have the impression (or have to find out) if this means that the tx can be included in a block but revert/invalid (so all state changes are rolled back except nonce update and gas payment), or that this tx can never be included in block (for instance tx with gas limit below 21k).

**jochembrouwer** 22:58
So upon thinking about this the way EEST has currently implemented it sounds right:

1. Calculate intrinsic gas as before (like 7623 is not even there)
2. Also take into consideration this new data gas floor (7623 part). If tx is used for data purposes (which it should not do) rather than using data for execution calldata (which it should do), calculate this new gas limit. 
The intrinsic gas is now the maximum of the above 2 cases. (This thus also takes into account contract creation fee, access lists, authority lists, etc. etc.)

I also think that this is being meant by the EIP, especially since this quote:

Quote from Toni:  https://github.com/ethereum/EIPs/pull/9121#issuecomment-2529444427

> Note that a tx either pays the floor cost, OR it pays the standard price for execution, calldata + contract-related things. So the floor cost already ensures that enough gas is available for the tx to not run out of gas after execution.

**jochembrouwer** 22:59
This "OR" in the quote is not clear (by me) in the EIP and is also why I got so confused

**_shemnon** 23:26
from Toni in the PR
> Putting the contract-related cost into the pre-execution validation would cause transactions to be marked as invalid that would have actually been possible to execute.
It is exactly that in-between area where we need to know the evm cost that we need to get rid of.  We can't have "schrodinger's validity" where it has enough gas to cover it if the EVM does enough work.  Needing to know how much EVM gas was spent should not be part of *a priori* validity.  Hence the initcode validation belongs in the *a priori* consideration as it is used in both forks.


### 2024-12-10

**nero_eth** 12:32
Yeah my comment to the PR was misleading. So, the EELS implentation is correct but the wording of the eip needs to be updated?
Will merge your PR asap, it does exactly that.

Edit: actually, I think the sentence need to be rephrases. Something along the lines you suggested: "Any transaction needs to pay be able to pay it's intrinsic cost and the floor cost".

**jochembrouwer** 12:55
I will edit my PR 🙂 The formula which I changed / added should not be there (was convinced it should be there yesterday but now I am not anymore)

**jochembrouwer** 13:16
Have updated


### 2024-12-13

**.fjl** 16:30
hi guys

**.fjl** 16:30
can we have a quick discussion about removing old engine API tests in hive?

**.fjl** 16:31
Since Geth does not support the merge anymore, it cannot pass these tests anymore (`engine-*`)

**.fjl** 16:32
all tests start by waiting for terminal total difficulty to be reached

**.fjl** 16:32
can we remove this and start the test chain at the merge?

**marioevz** 16:33
I think there was only one simulator that contains these types of tests?

**marioevz** 16:38
But yes, sounds reasonable to me


### 2024-12-14

**.fjl** 14:31
I'm working on removing it


### 2024-12-16

**jochembrouwer** 15:13
How does EIP-7623 work with refunds? Can `evm_gas_used` become negative? I remember that in the past it was possible to send txs which would spend less than 21k gas (due to storage clearing for instance and then taking those refunds). Or is this not possible anymore due to the discounted refunds?

**lightclient** 15:14
no because it is always `max(normal pricing, 7623 pricing)`

**jochembrouwer** 15:15
Oh 🤦‍♂️ Right, thanks 😂

**.fjl** 15:22
Here's the PR for removing TTD in hive tests: https://github.com/ethereum/hive/pull/1186

**.fjl** 15:22
it still has some failures in withdrawals suite

**.fjl** 15:22
and there are some open questions around the sync suites

**.fjl** 15:23
the simulators/ethereum/engine sync tests use a custom chain, which is not merged at genesis.

**.fjl** 15:24
the 'test generator' tries to create a snap sync run with pivot < TTD

**.fjl** 15:24
this case cannot happen anymore on mainnet, so I think we should remove it

**.fjl** 15:24
I can also regenerate the sync test chain to have the merge at genesis

**marioevz** 15:34
Yes, the point of that test was to verify that a client that became disconnected right before the merge happened could sync without issues, but this is no longer something we need to actively test so I think it's safe to remove.

We need to rework the sync suit to test syncing the latest changes though.

**.fjl** 15:34
I think it's mostly covered by simulators/ethereum/sync, honestly

**.fjl** 15:34
that one is at cancun right now

**.fjl** 15:35
I can add some prague stuff in cmd/hivechain (newPayloadV4, requests, etc.) and then it will be good to go

**.fjl** 15:36
the other feature in simulators/ethereum/engine/suites/sync is trying full sync and archive sync with the clients that support it

**.fjl** 15:36
whereas simulators/ethereum/sync just uses whatever the client sets as default

**.fjl** 15:36
I think it would be best to extend the sync simulator with these features

**.fjl** 15:37
it would lead to a complexity reduction in the engine simulator because quite a few features were added just to support the sync tests

**.fjl** 15:51
<@892053833121923094> anyway it would be great if someone from testing could check out the PR and look into the failures of engine suites

**.fjl** 15:51
there are probably still some config changes to do to make them all work again


### 2024-12-17

**marioevz** 17:40
Will try to do this soon 👍


### 2024-12-19

**chfast** 18:27
Do you need help with updating BLS tests?

**marioevz** 18:28
A PR for https://github.com/ethereum/EIPs/pull/8945 in EELS and another one in EEST is absolutely welcome 😄

**chfast** 18:31
Ok, can I start with EEST first?

**marioevz** 18:31
Yes of course

**marioevz** 18:32
We are adding a generic precompile absence check test in this PR, so we should be covered in case someone forgets to remove the precompile from their implementation: https://github.com/ethereum/execution-spec-tests/pull/1036

**marioevz** 18:33
So it's only a matter of removing the precompile checks and tests

**chfast** 18:36
Great. But we don't have to remove the tests: you can redirect all MUL tests to MSM precompiles... (and potentially find and remove duplicates)

**marioevz** 18:37
Sounds like a plan 😄

**marioevz** 18:39
I'll be merging https://github.com/ethereum/execution-spec-tests/pull/1032 in a little bit, which directly affects BLS tests

**chfast** 18:39
Ok, my commitment for tomorrow:
1. Implement gas changes in evmone.
2. Check https://github.com/ethereum/execution-spec-tests/pull/1032.
3. Remove MUL in EEST.

The EELS change can be done in parallel

**chfast** 20:11
MUL removal MVP: https://github.com/ethereum/execution-spec-tests/pull/1039


### 2024-12-20

**chfast** 09:08
There is the EELS change already: https://github.com/ethereum/execution-specs/pull/1063

**chfast** 09:08
Do you have instructions how to use EEST with EELS?


### 2024-12-22

**jochembrouwer** 12:02
Hey all, https://eips.ethereum.org/EIPS/eip-4803 this is also not in `ethereum/tests` (TransactionTests), there are tests there (it seems) for `2^64-1`. CC <@393119312350543872>

**dimitry8570** 12:07
We make TransactionTests in python now as well.

**jochembrouwer** 12:24
Cool! But these tests should be updated for the check `2^63-1`, not the current `2^64-1` 🙂


### 2024-12-23

**marioevz** 18:08
EEST Devnet-5 release 1.0.0: https://github.com/ethereum/execution-spec-tests/releases/tag/pectra-devnet-5%40v1.0.0


### 2024-12-24

**jochembrouwer** 15:21
Hey all, how do I fill the Verkle tests with Geth? I am on EEST `verkle/main` branch and for geth I am using this: https://github.com/gballet/go-ethereum 

If I `uv run fill --fork Verkle tests/verkle/eip4762_verkle_gas_witness -k "test_extcodehash[fork_Verkle-blockchain_test_engine-system_contract]" --evm-bin ~/Documents/ejs/clients/go-ethereum/build/bin/evm` I then get: 

```
================================================================================================== FAILURES ==================================================================================================
____________________________________________________________________ test_extcodehash[fork_Verkle-blockchain_test_engine-system_contract] ____________________________________________________________________
tests/verkle/eip4762_verkle_gas_witness/test_extcodehash.py:75: in test_extcodehash
    _extcodehash(blockchain_test, target, witness_check_extra)
tests/verkle/eip4762_verkle_gas_witness/test_extcodehash.py:174: in _extcodehash
    blockchain_test(
src/pytest_plugins/filler/filler.py:805: in __init__
    fixture = self.generate(
src/ethereum_test_specs/blockchain.py:1059: in generate
    return self.make_hive_fixture(t8n, fork, eips)
src/ethereum_test_specs/blockchain.py:969: in make_hive_fixture
    self.generate_block_data(
src/ethereum_test_specs/blockchain.py:536: in generate_block_data
    raise e
src/ethereum_test_specs/blockchain.py:495: in generate_block_data
    raise Exception(
E   Exception: no state diff in transition tool output, cannot verify witness
```


### 2024-12-25

**robrob47_** 11:04
Effortless Profits, Zero Market Stress!
Just last week, I raked in $4989 by sniping newly listed coins with ease! With SnipeBit, you can earn big even in a volatile market. The bot grabs coins at listing price in just 0.001 seconds, so you don't have to worry. In just 2 months, my total gains have skyrocketed. This amazing tool is crafted by Billy G., the top algo trader on Gate.io. Join the exclusive free discord and 10x sniping challenge now and start winning. Link in bio!
[attachment: IMG_0763.JPG]


### 2024-12-26

**marioevz** 18:51
Hey I don’t have a response on hand for this, I need to dig in a bit, maybe <@774033563732541451>

**jochembrouwer** 18:56
I just realized I can also check the GH actions which released the fixtures to see what's going on there 😅

**marioevz** 19:10
Yes that is one of the advantages of building the fixtures directly in the CI, except for devnet-5 release which produced too many tests (not sure if this is the actual reason) and broke our CI 😓

**jochembrouwer** 19:15
Aha seems like I was on the wrong branch 🙂

**jochembrouwer** 19:31
Ok, I still cannot get it to work. I am at the geth commit which filled the fixtures, and have downloaded the EEST source code from that release (commit it points to is outside the main repo). If I build geth and then run the tests, they still fail 🤔 Also checked the CI action to see if there are any additional args used (there arent) 🤔 

Would love to know how to fill the tests so I can also use that geth binary to create local traces 😄

**jsign** 20:12
<@508125616940515329> the `github.com/gballet/go-ethereum` branch to use to fill is the main branch `kaustinen-with-shapella`. In the main branch I created a gh workflow which always fill tests so we know they're never broken (https://github.com/gballet/go-ethereum/blob/kaustinen-with-shapella/.github/workflows/spec-tests-branch.yml#L44-L78).

Your command looks correct. From the error, I feel you might not be pointing the a correct `--evm-bin` binary, which should be the compiled version of `./cmd/evm` from `github.com/gballet/go-ethereum` main branch (i.e: `kaustinen-with-shapella`)?

Just ran `uv run fill --fork Verkle tests/verkle/eip4762_verkle_gas_witness -v -m blockchain_test --evm-bin=/data/kaustinen/go-ethereum/evm -k "test_extcodehash"` to verify, and all looks good. (Full output: https://pastebin.com/raw/Y4m3Dj0x)

**jochembrouwer** 20:21
I just re-tried, I re-built Geth with commit `f0d4c32e9522a672e1ec92cfe84a219a2b579b35`, this should be `gballet/kaustinen-with-shapella`. I explicitly checked that `evm-bin` points to the built binary, but I still get the same error 😦

**jochembrouwer** 20:26
I don't get it, even the evm binary seems to be correct:

```
platform linux -- Python 3.12.3, pytest-7.4.4, pluggy-1.5.0
Executing tests for: Verkle
evm version 1.12.1-unstable-f0d4c32e-20241210, 0.8.24
```

**jsign** 20:28
Sounds weird yeah. In my full output I'm compiling that exact same commit (apart from the fixtures are generated fine in that commit GH workflow https://github.com/gballet/go-ethereum/actions/runs/12264124411)

**jsign** 20:28
Are you sure the `evm` binary is in `~/Documents/ejs/clients/go-ethereum/build/bin/evm` ?

**jsign** 20:29
Maybe worth a `uv` clean and start fresh?

**jochembrouwer** 20:29
How do I do that? 😅

**jochembrouwer** 20:29
For EEST is `verkle/main` the right branch?

**marioevz** 20:30
try `uv sync --reinstall`

**marioevz** 20:31
also if you add `--evm-dump-dir` to the fill command, you will see the exact output from the evm binary in the directory you specify

**jsign** 20:32
Yes
```
~/code/execution-spec-tests on  verkle/main! ⌚ 17:31:55
$ git rev-parse HEAD                                                                                                                                     
6e79a747ff200b1797f8279643f7c922b719874e
```

**jochembrouwer** 20:36
Huh. I got it passing ... let me dump the working and non-working command

**marioevz** 20:36
When doing this, check the output of the t8n, `result.json`, it should contain a key named `state_diff`

**jochembrouwer** 20:37
Works: (copied from ignacio)
`uv run fill --fork Verkle tests/verkle/eip4762_verkle_gas_witness -v -m blockchain_test --evm-bin=/home/jochem/Documents/ejs/clients/go-ethereum/evm -k "test_extcodehash"`

Does not work: 
`uv run fill --fork Verkle -k "test_extcodehash[fork_Verkle-blockchain_test_engine-system_contract]" --evm-bin=/home/jochem/Documents/ejs/clients/go-ethereum/evm --traces --evm-dump-dir=./dump/ tests/verkle/eip4762_verkle_gas_witness`

**jsign** 20:39
I confirmed that if I *don't* remove the square brackets part in `-k` I get your error.

**jochembrouwer** 20:40
If you add them to -k right?

**jsign** 20:40
Yes

**jochembrouwer** 20:41
Weird, if I run this
`uv run fill --fork Verkle tests/verkle/eip4762_verkle_gas_witness -v -m blockchain_test --evm-bin=/home/jochem/Documents/ejs/clients/go-ethereum/evm -k "test_extcodehash[fork_Verkle-blockchain_test_engine-system_contract]"`

then it does not test anything at all

If I instead do
`uv run fill --fork Verkle tests/verkle/eip4762_verkle_gas_witness -v -m blockchain_test --evm-bin=/home/jochem/Documents/ejs/clients/go-ethereum/evm -k "test_extcodehash"` then it tests 8

**marioevz** 20:43
the -k contains `blockchain_test_engine` and that's mutually exclusive with `-m blockchain_test`

**jochembrouwer** 20:44
Oh whoops sorry indeed I forgot that those have `-m`. Anyways, I can now generate the traces 😄 🎉

**jochembrouwer** 20:44
Thanks all 😄

**marioevz** 20:44
I can reproduce your error with
```
uv run fill --fork Verkle tests/verkle/eip4762_verkle_gas_witness -v -m blockchain_test_engine --
evm-bin=evm -k "test_extcodehash[fork_Verkle-blockchain_test_engine-system_contract]"
```

**marioevz** 20:49
The blockchain engine version crashes while the blockchain version does pass, and checking the t8n commands they are indeed different, the engine version is missing the `--input.vkt=stdin`, so there's definitely a bug somewhere, I'll try to debug

**marioevz** 20:55
Fix https://github.com/ethereum/execution-spec-tests/pull/1043 <@774033563732541451>

**marioevz** 20:57
Thanks for finding and raising this! 🙌


### 2024-12-27

**chfast** 09:49
What is this system contract ending with CCCC? `0x0f792be4b0c0cb4dae440ef133e90c0ecd48cccc`

**chfast** 09:59
It looks like the address of the updated EIP-2935 coming from the unmerged PR. Fuck yeah!

**chfast** 09:59
Marry Christmas everyone


### 2024-12-30

**marioevz** 01:21
We optimistically sync'd to this list over here: https://notes.ethereum.org/@ethpandaops/pectra-devnet-5
in order to give something to the clients to test their implementations, we can roll back if that's not what ends up in Prague


### 2025-01-03

**marioevz** 15:17
New release for pectra devnet-5 EEST fixtures: https://github.com/ethereum/execution-spec-tests/releases/tag/pectra-devnet-5%40v1.1.0

Fixes an issue found by <@519796549279023105> and introduces more tests for EIP-7685!

**parithosh** 16:05
updated hive too, https://hive.pectra-devnet-5.ethpandaops.io/ should now use the new fixtures.

**denverparaflyer** 18:02
Does this CPU usage by RETH seem normal? This is on a g3mini w/ Intel(R) Core(TM) i5-6500T CPU @ 2.50GHz & 32GB RAM. Wondering if I am experiencing this issue -> https://github.com/paradigmxyz/reth/issues/13218.
[attachment: image.png]
[attachment: image.png]

**ethdreamer** 18:24
Think you may want someone on the reth team 😁

**denverparaflyer** 19:25
Ahh my bad, forgot you are with the LH team.


### 2025-01-06

**jochembrouwer** 06:33
Hi all, EIP 2537 did get an update which did 2 big things: (1) it removed some precompiles and (2) it changed the gas schedule. However, these files: https://eips.ethereum.org/assets/eip-2537/test-vectors point to old test vectors. The gas is not updated and the removed precompiles are still there. Could this be updated? 🙂

**jochembrouwer** 06:35
The data for these test vectors is located here: https://github.com/ethereum/EIPs/tree/master/assets/eip-2537

**jochembrouwer** 09:19
I'll open a PR for this

**jochembrouwer** 12:13
https://github.com/ethereum/EIPs/pull/9217/

**jochembrouwer** 12:14
If another EL client could also run these test files to verify those are correct, that would be great. EthJS passes BLS tests on the latest pectra tests release and that version is also used to modify those files, so this should be correct


### 2025-01-08

**siladu** 07:51
For https://github.com/ethereum/execution-spec-tests/releases/tag/pectra-devnet-5%40v1.1.0...
Regarding the state_tests (as opposed to blockchain_tests) e.g. 

`"tests/prague/eip2537_bls_12_381_precompiles/test_bls12_pairing.py::test_call_types[fork_Prague-state_test-inf_pair-call_opcode_STATICCALL-]"`
in this file `fixtures/state_tests/prague/eip2537_bls_12_381_precompiles/bls12_pairing/call_types.json`

Do the state_tests consider the state root change as a result of EIP-2935 in their output (i.e. in `post.Prague.hash`)?
i.e. after the transaction is applied, we should consider the history storage update to the state (that would normally happen during block processing)

I'd expect the answer is yes (which makes sense from an e2e test point of view) but it leads to an odd problem in how Besu consumes these tests. Currently, we consume state_tests by passing them into our transaction processor code, which doesn't trigger this block-scoped system contract processing and thus doesn't update history_storage_address and alter the state root.

It's probably a Besu test runner-specific issue but I wanted to confirm for sure what the test expectation is.
Also whether other clients have run into this issue, think it might be unique to Prague because EIP-2935 should always run after every block (we passed all the execution-spec-tests previously AFAIK).

**jochembrouwer** 16:59
EthJS passes the state tests, I'll TAL what we do there

**jochembrouwer** 17:00
I'm not sure here, 2935 is applied before any txs? It saves the parent block hash into the state. If you would save the "current block hash" into state after running the txs, this would alter the state root and thus the block hash

**jochembrouwer** 17:04
What our state test runner does is: it imports the pre-state (this includes stuff like the `env` like `timestamp`) and then runs all txs on top of it. This does not run any block-related logic, for instance 2935 is also not used so no block hash is imported.
Also note: in most (all?) the 2935 contract (and related contracts) is not populated (there is no code)

**s1na** 17:56
Is there a plan to update these tests with the recent EIP-2537 changes? https://github.com/ethereum/tests/tree/develop/EIPTests/StateTests/stEIP2537

**jochembrouwer** 19:29
Hey thats interesting, seem like the test files in the EIP as well, I opened a PR for that https://github.com/ethereum/EIPs/pull/9217 
Might as well open a PR in the ethereum/tests dir (should maybe have done that in the first place since it seems to be sourced from that?)

**siladu** 20:53
ah yes, it is indeed applied _before_ any txs, I misunderstood...so the post state root shouldn't account for EIP-2935 in these tests. 

> This does not run any block-related logic, for instance 2935 is also not used so no block hash is imported.
That's good to know, thanks. Presumably your post state account data doesn't contain the modified history storage account as well then?

There must be something else wrong with our runner or code then, thanks for checking 🙂

**jochembrouwer** 22:44
ah yes, it is indeed applied _before_


### 2025-01-09

**chfast** 06:54
<@341574016160497665> <@758579010027782144> <@892053833121923094> <@689161464829050960> <@1126229231572094976> 

Hi there, I'm late to the party, but I spent the last night debugging 7623. I think EELS implemented it incorrectly and EEST followed with incorrect tests.

I believe the `evm_gas_used` from the spec should include the gas refund (i.e. `evm_gas_used` should have the refund subtracted from). Otherwise the total tx gas used don't adds up. So the "floor" gas correction should be applied after gas refunds. However, EELS implements it _before_ and EEST has dedicated tests for this behavior. I plan to send an update to the EIP to clarify this.

But for you to quickly verify this claim is to move the "floor" gas application _before_ the gas refund. You should pass much more tests this way.

**siladu** 06:59
cc <@508125616940515329>

**siladu** 09:01
I'm not following how the refund comes into it. 

In EELS "evm_gas_used" appears to be `access_list_cost + auth_cost` as part of `calculate_instrinsic_cost()`

There's something weird about the tests though because if I completely remove the floor cost, I pass more of them.

**chfast** 09:08
You either do (EEST):

```python
gas_used = max(gas_used, floor_cost)
gas_used -= refund
```

or (spec):

```python
gas_used -= refund
gas_used = max(gas_used, floor_cost)
```

**chfast** 09:35
https://github.com/ethereum/EIPs/pull/9227

**jochembrouwer** 12:17
Interesting, EthJS implementation matches EEST. Will re-check

**jochembrouwer** 12:20
The latter definitely looks more logical and correct 🙂

**chfast** 12:22
Good to know it's not only me 🙂

**jochembrouwer** 12:24
I think some confusion might come because of the somewhat "newly" introduced term execution gas used / evm gas used. This was also introduced (?) with 7702 on the refunds, where the discussion was if authority items were part of the 'execution gas' or not.

**jochembrouwer** 12:25
Interesting to see how this got triggered on Besu also but when investigating 2537 tests 🙂 (Which was one of the many failing tests, but the initial focus points) - How sometimes the tests can be "deceptive" and it is instead another EIP which (might) be wrong 🙂

**jochembrouwer** 12:28
Ok we definitely apply refunds after checking the floor costs

**jochembrouwer** 12:31
I have to think a little bit more over if I think the change is correct though (initially thought this was indeed logical). Have to think a little bit more 🙂

**jochembrouwer** 12:32
Does someone have a quick pointer to what refunds we still apply? There are not a lot. I think it's only SSTORE nonzero -> zero right?

**jochembrouwer** 12:52
SSTORE and auth (7702) refunds on authorizing existing accounts are the only existing refunds (I could find) in Prague

**chfast** 12:53
EIP-7623 affects the transaction gas cost in a lot of tests because a lot of tests use small transactions with data.

**jochembrouwer** 13:11
I'm not super sure now when thinking about applying the refunds. Here is a situation:

Simple tx which calls into a contract which sets a nonzero storage slot to zero: PUSH 0 PUSH 0 SSTORE. This yields a net gas of 13003 for me.

If we instead do the new rule (apply refunds before calculating the floor), this now means that I pay 21k gas. (there is no calldata, but we still apply this new floor rule).

This looks weird to me?

**chfast** 17:23
I'm not sure what you mean. The "apply the new floor rule" works in other direction and in this case it has no effect (you still pays 13003).

**jochembrouwer** 17:57
🤦‍♂️ woops, my mistake, I applied the formula wrong. Disregard my comment

**jochembrouwer** 18:15
Ok I am now convinced that the "new" formula is correct (take max after applying the refund). Will update the EthJS branch on this as well

**jochembrouwer** 20:23
I left my thoughts here: https://github.com/ethereum/EIPs/pull/9227#pullrequestreview-2540856576 for completeness 😄


### 2025-01-10

**chfast** 09:58
<@689161464829050960> Are you planning to do the fix in EELS?

**gurukamath** 11:06
There is already a PR

https://github.com/ethereum/execution-specs/pull/1076

**marioevz** 22:34
PSA just a heads up that tests in the last release under `cancun/eip4844_*` do contain filled tests for Prague fork.

This is because we parametrize tests to automatically update previous-fork tests to fill using new parameters.

In this case, the 4844 tests have been updated from `target=3,max=6` to `target=6,max=9` due to EIP-7691, so these new tests are filled and placed in the same folder!


### 2025-01-13

**gumb00** 14:21
I argued here for removing of state tests with too wide values of `chain_id` etc.

 `pectra-devnet-5@v1.2.0` release still has such tests (`set_code_txs.valid_tx_invalid_chain_id`), any plans to resolve this? <@892053833121923094>

**jochembrouwer** 14:26
Do those tests have chain id > ~~2^64~~ 2^256-1?

**jochembrouwer** 14:33
Can report that EthJS successfully passes all blockchain/state/transaction tests in the 1.2.0 release 😄

**_shemnon** 15:10
as you corrected, I think 2^256-1 should be formalized as the upper bound, as the 7702 authorization tuple was updated to allow that limit.  That limit was 64 bits for a while

**jochembrouwer** 15:11
I don't recall the specific reason but I think some clients could not import tests with chain IDs > 2^256-1 which is why we have tx tests now also?

**jochembrouwer** 15:12
State/blockchain tests should still have the 2^256-1 check though since those are valid txs and we'll fork if some client rejects such tx

**_shemnon** 15:15
Are the tests verifying the blocks out of spec are not imported?  I guess it depends on how the clients fail when they receive that invalid data.

**jochembrouwer** 15:18
Ah right I think this was part of the "problem", it was (without tx tests) not possible to see if the import failed at block-level or at tx-level

**jochembrouwer** 15:20
Ah yes the 2^256-1 test is there

```python
@pytest.mark.parametrize(
    "auth_chain_id",
    [
        pytest.param(Spec.MAX_AUTH_CHAIN_ID, id="auth_chain_id=2**256-1"),
        pytest.param(2, id="chain_id=2"),
    ],
)
def test_valid_tx_invalid_chain_id(
    state_test: StateTestFiller,
    pre: Alloc,
    auth_chain_id: int,
):
```

**marioevz** 16:54
Yes this one is correct I think, the invalid one would be 2^256, which is included as a transaction test, <@275684146658148352>  this was a spec update that allowed up to 2^256-1

**gumb00** 16:55
Ah right I forgot about this spec update sorry

**jochembrouwer** 17:23
So in the latest spec release there are also some fixtures in there of "older" forks - for 4844/Cancun I can see why these are in there (max blobs changed), but for the other forks like byzantium I do not see why these tests are in the fixture release. Out of interest what triggers including fixture files in a release? Is it a diff where there's now some different post-state than to another fork? (Which would make sense if a lot of tests get included due to the new floor price of 7623)


### 2025-01-14

**siladu** 02:01
Wondering why `signer` exists in the EEST transaction data, it's not in the spec? Not super familiar with 7702 spec, but guessing we are OK to ignore it?
```
          "authorizationList": [
                {
                    "chainId": "0x00",
                    "address": "0x0000000000000000000000000000000000000001",
                    "nonce": "0x00",
                    "v": "0x00",
                    "r": "0x33a629f82b5aaff5b4bfe6b9ab53bb3646b92cda403d7c834f72c9a5073aec20",
                    "s": "0x16902e4a3c089e05d649cab6bd74b6f424fae0eefad3a4944fa452ff7413b5d3",
                    "signer": "0x8a0a19589531694250d570040a0c4b74576919b8"
                }
            ],
```

**lightclient** 02:12
i think it’s just for convenience


### 2025-01-15

**chfast** 14:16
We are investigating the only BLS test failure of `tests/prague/eip2537_bls_12_381_precompiles/test_bls12_g1add.py::test_invalid[fork_Prague-state_test--bls_g1add_large_input-]`. Is this maybe a known issue? <@450651770243252225> <@508125616940515329>

**jochembrouwer** 14:17
All pass for EthJS

**chfast** 14:17
And no update to EEST is expected?

**jochembrouwer** 14:17
Wdym? We pass 1.2.0 tests

**chfast** 14:19
Just checking because not everything is in sync... e.g. https://github.com/ethereum/EIPs/pull/9217

**jochembrouwer** 14:19
This one should be up to date now (or I might have messed up). It changes gas used of those files

**rodiazet** 14:20
This test for G1 ADD has wrong gas cost. The old one 500
https://github.com/ethereum/execution-spec-tests/blob/pectra-devnet-5%40v1.2.0/tests/prague/eip2537_bls_12_381_precompiles/vectors/add_G1_bls.json#L6

**jochembrouwer** 14:23
This is from the EEST fixture releases right?

**chfast** 14:24
I'm not sure if EEST actually uses this value from JSON. It rather only takes inputs.

**rodiazet** 14:28
Yes from this release https://github.com/ethereum/execution-spec-tests/releases/tag/pectra-devnet-5%40v1.2.0

**jochembrouwer** 14:28
Ok, EthJS passes those, but if there is a problem with the fixture then there is (obviously) something wrong at our side 😅

**rodiazet** 14:29
Not sure that this "Gas" means in this case. Maybe it's not updated beacuse it's not used by EEST.

**rodiazet** 14:36
Ok after applying changes related to 7623 these tests pass on evmone. (thanks <@425274498732916736> )But the question if "Gas" needs to be updated too remains.

**jochembrouwer** 14:38
EthJS has a runner for those specific JSON files. What it does is: it calls the relevant precompile with `Input`, it then checks if the `Output` (so the RETURNDATA) of the call is this output, and checks if the gas used matches the `Gas` field. 
If an `ExpectedError` field is present in the json entry, the call with the `Input` is supposed to fail, i.e. the returndata is empty and the call output puts 0 on the stack.

So note: these tests are not txs, they are rather raw inputs to the precompiles (and thus do not interact with 7623). One can see this as an EVM `CALL` operation to the precompile where we check here if the input/output/gas matches

**jochembrouwer** 14:39
So for clarity: those https://github.com/ethereum/EIPs/pull/9217 and https://github.com/ethereum/EIPs/tree/master/assets/eip-2537

**jochembrouwer** 14:40
These are also linked in the EIP 2537 https://eips.ethereum.org/EIPS/eip-2537#test-cases

**jochembrouwer** 14:40
(but: the files linked in the eip right now are of the old gas schedule and thus incorrect, hence my EIP pull above to fix these cases)

**jochembrouwer** 14:41
Oh! This might be relevant! See this comment: https://github.com/ethereum/EIPs/pull/9217#issuecomment-2578891301

The `Gas` field is ignored in EEST, so updating the files did not change any

From <@892053833121923094> 

> The gas in our JSON files was outdated, but this was a no-op because EEST has the formulas built-in and disregarded the value in the JSON.

**marioevz** 14:41
Yes exactly, these values are ignored, we re-calculate everything on the fly, and those should be correct

**rodiazet** 14:42
So EEST takes the vectors from the EIPs?

**marioevz** 14:50
Yes, it just ignores the gas, we actually have a PR to update to the correct gas value in the JSON files, but it's a no-op since we ignore them when filling, it's just for correctness of the files

**rodiazet** 14:51
Just wanted to clarify this

**marioevz** 14:51
I also generated the tests before and after changing the JSON files and the generated tests are exactly the same

**jochembrouwer** 14:55
Could you (if time allows) maybe re-check the files I generated in https://github.com/ethereum/EIPs/pull/9217 ? I added the `mul`files back (deleted them previously). If those are good we can merge such that those test files are correct in the EIP 🙂

**marioevz** 15:36
It all looks good, I added a cross-check and updated the vectors in this PR: https://github.com/ethereum/execution-spec-tests/pull/1063 
Pls also approve if possible 🙂


### 2025-01-16

**danceratopz** 15:39
Hi! PSA about two recent issues in EEST:

**danceratopz** 15:40
1. Open PRs in EEST will have to be rebased on main or include [this commit](https://github.com/ethereum/execution-spec-tests/commit/2813b70414a5894b847f27c99234106c747da588) to get CI to pass, sorry about that!

TLDR: There was an unwanted dependency on execution-specs master AND execution-specs made a breaking change. This  borked filling tests for `Paris` locally and in EEST's CI. Full explanation [here](https://github.com/ethereum/execution-spec-tests/issues/1083#issuecomment-2595249139).

**danceratopz** 15:40
2. If you hit this error running `uv` (or `tox`):
```
Installed 13 packages in 6ms
lint: venv> /home/runner/work/_temp/setup-uv-cache/archive-v0/EetQZCfm-NHIf5yLwxK7u/bin/uv venv -p /home/runner/work/_temp/setup-uv-cache/archive-v0/EetQZCfm-NHIf5yLwxK7u/bin/python --allow-existing /home/runner/work/execution-spec-tests/execution-spec-tests/.tox/lint
lint: uv-sync> uv sync --frozen --extra lint --no-dev
error: Failed to parse `uv.lock`
  Caused by: TOML parse error at line 1307, column 10
     |
1307 | wheels = [
     |          ^
failed to parse `pycryptodome-3.15.0-pp27-pypy_73-macosx_10_9_x86_64.whl` as wheel filename: The wheel filename "pycryptodome-3.15.0-pp27-pypy_73-macosx_10_9_x86_64.whl" has an invalid ABI tag: Missing major version in PyPy ABI tag: pypy_73
```
please update `uv`  to 0.5.20, if you curl-installed `uv`, you can simply run:
```
uv self update
```

**_shemnon** 15:54
Do we need to consider different branches for future fork development?  For example if we are writing a test on a new EIP and want to use the constant from EELS, should we make a local copy of the constant instead?

**danceratopz** 16:07
EEST branches and EIP developement

**jochembrouwer** 21:18
In EEST do we have fork tests regarding EIP-7691, more specifically a check that we can now have the first fork block with 7/8/9 blobs in them? I don't see a 7691 dir 🤔

**marioevz** 21:53
There’s no 7691 folder, all tests are in the same folder as 4844, see https://github.com/ethereum/execution-spec-tests/pull/1082

**marioevz** 21:54
Basically they are the same tests but re-parametrized with the new values, including the fork transition tests in that PR

**jochembrouwer** 21:56
Oh right, sorry should have known, since 4844 fixtures are also in the releases. Thanks 🙂


### 2025-01-17

**marioevz** 01:58
No worries 😄 it’s a bit confusing, we could consider moving the fixtures to the proper fork folder even if the py tests is in the original fork folder

**jochembrouwer** 14:12
For 7691 it actually makes a lot of sense, since the "only" change to EL is the blob schedule. It would be a bit overkill to create a whole new directory and "new tests" for it 🙂

**jochembrouwer** 14:13
Maybe for clarity, if it is not there, docs on EIP-7691 could point to the 4844 tests 🙂

**jochembrouwer** 14:14
Hmm, but thinking about this, I actually don't think we run fork transition tests, because I think I have to run our test runner with a different flag. Let me figure out how to run those and cross-check for completeness that those fork transitions tests are in the release 🙂

**jochembrouwer** 15:49
Ok, this is also a reminder for myself that I should update our test runner to ensure we run **ALL** tests. I have claimed before that we pass all fixtures but those were only for the Prague tests, not for the CancunToPragueAtTime15k config. (Currently running those)

Side-note, maybe for blockchain tests we want to start overhauling the network config format. We currently parse these "special" networks with a regex to figure out the config. Since the merge we have `XToYAtTimeZ` configs and before we had `XToYAtZ` where Z was a block number. I'm not sure if it's worth the effort though, but maybe in the future we want to tune these configs specifically for some specific timestamps / blocks (?)

**jochembrouwer** 15:53
Ok great, we pass all. However, I do not see any 4844 tests for the fork?
[attachment: message.txt]

**jochembrouwer** 15:53
These are the CancunToPragueAtTime15k tests which we run. The only other fork in the fixtures is Prague

**jochembrouwer** 15:54
I'm mainly interested to see if we do this correct: https://github.com/ethereum/EIPs/pull/9249

**jochembrouwer** 15:59
Ahh I think https://github.com/ethereum/execution-spec-tests/pull/1082 is not part of the fixture release yet

**jochembrouwer** 21:01
Small note regarding the Prague fork and updating the 4844 blob schedule params: if we update the blob update fraction, then this has direct impact on the blob gas price, and since we now increase the denominator this means the fee will go down significantly.


### 2025-01-20

**chfast** 18:48
Any plans for a new EEST stable release?


### 2025-01-21

**dimitry8570** 09:31
State test format change back

**danceratopz** 12:04
Any plans for a new EEST stable release?

**daniellehrner** 13:26
There are 2 exception messages in the exception manager for Besu that need to be updated. I can create the PR, but against which branch of EEST should it be?

**danceratopz** 13:26
Thanks, I think `main` is fine!

**marioevz** 16:29
<@425274498732916736> we are trying to decide where the Blob Schedule from EIP-7840 should be placed within the fixture formats, we could use your input in https://github.com/ethereum/execution-spec-tests/pull/1040#pullrequestreview-2564366563 🙏

**pdobacz** 16:53
Question to `execution-spec-tests` - to format, lint and check source and tests I used to do
```
black tests && flake8 tests && isort tests && mypy tests
black src && flake8 src && isort src && mypy src && pytest -c ./pytest-framework.ini ...
```
since `ruff`, this doesn't seem to work. What is the replacement (I'm after commandline one-liners, not vscode). Thank you 🙂

**samwilsn** 16:55
`uv run ruff format` if I were to take a guess?

**marioevz** 16:56
Exactly, and also `uv run ruff check` is the other one that the CI runs

**pdobacz** 17:48
oook, I was missing the `uv` (tox.ini leaves it out) and also an `uv sync --all-extras` before and somehow got stuck. Thx

**marioevz** 19:53
Hey <@543900561460822016> <@758579010027782144> <@583892532644151312> <@827653956955406406> <@508125616940515329>, we have the PR to add the blob scheduling to the state and blockchain fixtures, and Pawel raised a good point. Do we want to generate tests where the blob schedule deviates from mainnet and test that the client follows these modified values? Please some input would be appreciated: https://github.com/ethereum/execution-spec-tests/pull/1040#issuecomment-2605608168

**jochembrouwer** 20:08
Hmm first Q would there be any impact of the blob schedule on state tests? These only contain one tx, right? I could only see the one thing which could be tested there is the correct calculation of blob gas price from the environment excess blob gas?

**jochembrouwer** 20:11
The question if we want to test changing the blob schedule params raises also some questions for me, what was actually the original idea of these values? (EIP-7840). I had the idea that this was intended for simple configs for future forks where we want to change the max/target blob gas.

My initial thought here would be that it would be nice, but it is not strictly necessary since we want to test the mainnet fork here. Obviously if similar networks want to fork but with different params it would definitely be a requirement to add these tests. 

(Will think about this a bit more and then reply on the GH PR also)

**marioevz** 20:21
For state tests, it only affects for the rejection of transactions exceeding the maximum amount of blobs, which would not be the best of tests because that would be better off as a blockchain test

**jochembrouwer** 20:23
Ah right, forgot the ability of state tests to check for rejected txs, was more thinking along the lines of block-per-block interaction or per-tx interaction (max X blobs per block). But yeah good point the max blobs could be tested in state tests as well


### 2025-01-22

**chfast** 13:04
cc <@907931206081990666>

**somnergy** 13:40
<@892053833121923094> 
Tests with `executionRequests` that look like
```
  [
      "0x03"
  ]
```
Should not expect block exception, as it has size=1, and thus gets -32602 InvalidParams error. When passed through `newPayloadV4`, it shouldn't be expected to be processed. Currently erigon is failing 10 such tests.
Further, there is no mention of unknown request types errors in the specs, if that was the purpose of some of these tests.
For instance, `tests/prague/eip7685_general_purpose_el_requests/test_request_types.py::test_invalid_request_type[fork_Prague-blockchain_test_engine--no_data-include_valid_requests_False]`

**marioevz** 14:37
If you are referring to the hive tests, these are outdated in the currently running version of hive and we have an open PR to address this right now: https://github.com/ethereum/execution-spec-tests/pull/1097

**somnergy** 14:45
Yes, Hive-EEST, that are present in the `blockchain_tests_engine` folder of the fixtures, and whose results are in https://hive.pectra-devnet-5.ethpandaops.io/ . For some reason other clients may be passing these tests, I am not sure why.

**marioevz** 17:48
They will probably start failing once we update the tests


### 2025-01-23

**chfast** 10:33
What is the difference?
[attachment: image.png]

**robocopsgonemad** 13:07
yes, i think we do, otherwise configuring this from genesis is not really covered by tests. are we also testing that blocks are rejected for exceeding these configured maximums? those two should be linked.

**chfast** 13:34
How to create the Address type out of shorter bytes array. The suggestion doesn't work. `Address(my_bytes, left_padding=True)`.

**dimitry8570** 13:35
what does it say ?

**chfast** 13:39
This is the exception I try to fix:
```
tests/osaka/eip7692_eof_v1/eip7069_extcall/test_address_space_extension.py:128: in test_address_space_extension
    pre.fund_address(Address(stripped_address), 10**18)
src/ethereum_test_base_types/base_types.py:304: in __new__
    instance = super(Address, cls).__new__(cls, input_bytes)
src/ethereum_test_base_types/base_types.py:257: in __new__
    to_fixed_size_bytes(
src/ethereum_test_base_types/conversions.py:80: in to_fixed_size_bytes
    raise Exception(
E   Exception: input is too small for fixed size bytes: 0 < 20
E   Use `left_padding=True` or `right_padding=True` to allow padding.
```

but the Address don't have this argument.

```
tests/osaka/eip7692_eof_v1/eip7069_extcall/test_address_space_extension.py:72: in test_address_space_extension
    stripped_address = Address(target_address[-20:] if ase_address else target_address, left_padding=True)
E   TypeError: Address.__new__() got an unexpected keyword argument 'left_padding'
```

**chfast** 13:53
This is a bug in `Address`. I will fix it.

**dimitry8570** 13:55
this is the fix
```
class Address(FixedSizeBytes[20]):  # type: ignore
    """Class that helps represent Ethereum addresses in tests."""

    label: str | None = None

    def __new__(
        cls,
        input_bytes: "FixedSizeBytesConvertible | Address",
        *,
        label: str | None = None,
        **kwargs,
    ):
        """Create a new Address object with an optional label."""
        instance = super(Address, cls).__new__(cls, input_bytes, **kwargs)
        if isinstance(input_bytes, Address) and label is None:
            instance.label = input_bytes.label
        else:
            instance.label = label
        return instance
```

**chfast** 14:06
https://github.com/ethereum/execution-spec-tests/pull/1113

**chfast** 14:06
but I don't know how to run the tests

**dimitry8570** 14:08
uvx --with=tox-uv tox -e pytest

**danceratopz** 14:09
or directly, without tox with
```
uv run pytest -c pytest-framework.ini src/ethereum_test_base_types/tests/test_base_types.py
```

**chfast** 14:17
ok, please review

**marioevz** 22:39
New release for Pectra Devnet-5 v1.3.0: https://github.com/ethereum/execution-spec-tests/releases/tag/pectra-devnet-5%40v1.3.0

**marioevz** 22:40
I had to manually produce these fixtures due to a CI error, if anyone finds any issues please let me know


### 2025-01-24

**jochembrouwer** 05:26
EthJS passes blockchain/state/transaction tests without problems 🙂

**siladu** 06:20
Besu is failing 10 of these (using `--fork=Prague`)

This should fix 6 of them https://github.com/ethereum/execution-spec-tests/pull/1121

4 to go 😅

**siladu** 06:40
I have a potentially in depth question about one of the v1.3.0 tests...

**draganrakita** 15:39
Revm is passing state tests

**jochembrouwer** 21:09
I would like to do some static analysis on mainnet bytecode. Does someone know if there is a quick way to download all deployed bytecode on mainnet? And, if possible, also a duplication count of said bytecode (for instance proxy contracts will be duplicated a lot)

**jochembrouwer** 21:16
Or maybe a team has such dataset? 🙂


### 2025-01-25

**savid** 12:11
yep we've got data via [cryo](https://github.com/paradigmxyz/cryo) stored in clickhouse and parquet files https://ethpandaops.io/data/xatu/schema/canonical_execution_/#canonical_execution_contracts
I can possibly dedupe via clickhouse and export to parquet file(s) for you


### 2025-01-26

**jochembrouwer** 00:28
Hey there, thanks! I was not aware of this project at all, will check it out, thanks a lot! 😄

**jochembrouwer** 08:38
Hey all, I'm debugging some of our failing hive tests and I think we have some historical code debt regarding the "live Merge transition" regarding hot swapping PoW -> PoS which we are taking out of our code. I can't seem to find the answer on this question: at the Merge, regarding the forkID as of https://github.com/ethereum/EIPs/blob/master/EIPS/eip-2124.md did we hard-code a `FORK_NEXT` identifier for Merge-ready clients? (Since block/timestamp could not be calculated live back then?). It seems to be? https://eips.ethereum.org/EIPS/eip-3675#eip-2124-fork-identifier
Does someone have a doc/code pointer to this? I checked out Geth releases from back in that time but it does not seem to include a hardcoded `FORK_NEXT`?

**siladu** 11:43
It appears EEST doesn't respect https://github.com/ethereum/EIPs/blob/master/EIPS/eip-2935.md
> the account at HISTORY_STORAGE_ADDRESS will have code and a nonce of 1, and will be exempt from EIP-161 cleanup.
For this test https://github.com/ethereum/execution-spec-tests/blob/main/tests/prague/eip2935_historical_block_hashes_from_state/test_contract_deployment.py
The alloc for this account has a nonce of 0 and so in Besu the account is cleaned and causes test failures.


### 2025-01-27

**jochembrouwer** 04:52
Hi, the EEST team has to confirm, but I think this specific test tests the behavior if the system contract is NOT deployed at the fork. The reasoning for this is that the system contract is deployed by normal means: i.e. a transaction. The transaction can be found here: https://github.com/ethereum/EIPs/blob/master/EIPS/eip-2935.md#deployment

If the tx is sent before the fork, all works as expected. If this is not the case, then the system contract is not deployed and we have some additional logic (or actually: "non-logic" since nothing happens). From the EIP:

`if no code exists at HISTORY_STORAGE_ADDRESS, the call must fail silently`

See: https://github.com/ethereum/EIPs/blob/master/EIPS/eip-2935.md#block-processing

How does Besu handle this system contract? Does it write to the system storage directly? Or does it perform an EVM call into the contract? 

EthJS checks if the system contract is present when performing EIP-2935 logic and if it is not there, then it will exit early:

```ts
  const code = await vm.stateManager.getCode(historyAddress)

  if (code.length === 0) {
    // Exit early, system contract has no code so no storage is written
    return
  }
```

**siladu** 05:05
This is the exact test `FAILED tests/prague/eip2935_historical_block_hashes_from_state/test_contract_deployment.py::test_system_contract_deployment[fork_CancunToPragueAtTime15k-blockchain_test-deploy_after_fork] - ethereum_test_types.types.Alloc.MissingAccountError: Account missing from allocation 0x0f792be4b0c0cb4dae440ef133e90c0ecd48cccc`
(and it dumps 4 directories under here, it's the last one that seems to have this issue `./prague-2935-fix/prague__eip2935_historical_block_hashes_from_state__test_contract_deployment__test_system_contract_deployment/fork_CancunToPragueAtTime15k_blockchain_test_deploy_after_fork/3/`)

So yes it is after the fork as you say.
Besu does write to the storage directly, not via a contract.

However, the test input and output have it like this in alloc.json
```
    "0x0f792be4b0c0cb4dae440ef133e90c0ecd48cccc": {
        "nonce": "0x00",
        "balance": "0x00",
        "code": "0x",
        "storage": {
            "0x02": "0x78af9a0fe2366992c84daa5ceac63bff676599fe9a0fcfd085f10ff29301af4e"
        }
    },
```
so I think the expectation is it still exists.

**jochembrouwer** 05:07
Besu EIP-2935 tests failing thread

**siladu** 08:35
just confirming this isn't an EEST issue, rather a besu/me issue 🙂


### 2025-01-28

**jochembrouwer** 02:16
Hey all, feel somewhat ashamed... How do I run the `consume-engine` tests? 

I get this error
[attachment: message.txt]

**jochembrouwer** 02:17
I run `./hive --sim eest --sim.limit consume-engine --client ethereumjs --docker.output`. `Dockerfile.local` has been renamed to `Dockerfile` so I'm running my local branch

**jochembrouwer** 02:17
I'm on hive master @ `538045cb563a2d68053abb527f75d59988dde438`

**siladu** 04:53
We've been doing this
```
./hive --sim "ethereum/eest/consume-engine" --client "besu" --sim.buildarg fixtures=https://github.com/ethereum/execution-spec-tests/releases/download/pectra-devnet-5%40v1.3.0/fixtures_pectra-devnet-5.tar.gz --client.checktimelimit=60s --sim.parallelism=4 -sim.limit tests/prague
```

**jochembrouwer** 05:04
Hey great, that works 🙂 This will limit it to the `tests/prague` directory right? How did you construct this command?

**siladu** 05:10
It was actually <@761154847432769577> that constructed it, think he took inspiration from https://github.com/ethpandaops/pectra-devnets/actions/runs/12807817870/job/35709210009

**marioevz** 21:08
I wrote down an idea on how to create a new fixture format to validate (to some degree) block production: https://github.com/ethereum/execution-spec-tests/discussions/1143

Input from the EL devs would be greatly appreciated 🙏


### 2025-01-29

**jochembrouwer** 06:38
Interesting, have replied 😄

The EEST `consume` tool is essentially a tool to construct the correct engine API requests to run a test, right? (In hive)

**marioevz** 14:22
Yes, we run both blockchain test types with this, and we could run this new type also with the same tool with minimal modifications.

**chfast** 17:46
Can we have a place for benchmarks in EEST? 😉 
https://github.com/ethereum/execution-spec-tests/pull/1151


### 2025-01-30

**siladu** 10:49
This is to support the nonce mismatch test in EEST v1.3.1
https://github.com/ethereum/execution-spec-tests/pull/1158

Question: without this exception mapping in place, should we expect the hive version (`consume-engine`) of this test to fail as well, or is it only checked when running `uv fill ...`?

**marioevz** 13:01
It's only checked with fill, we need to update consume engine but this PR looks good to me 👍

**marioevz** 19:56
Devnet-6 v1.0.0 is out!

https://github.com/ethereum/execution-spec-tests/releases/tag/pectra-devnet-6%40v1.0.0

**marioevz** 19:57
cc <@341574016160497665> <@508125616940515329> <@543900561460822016> <@827653956955406406> <@429719902363058177> <@758579010027782144>

**jameshe5018** 20:19
<@259648573401071617> 👋 sorry to bother. I'm updating the prysm end to end testing code for electra by using your branch
```
// devnet 5 version
replace github.com/ethereum/go-ethereum => github.com/s1na/go-ethereum v1.8.4-0.20241219180720-88dadb7c83c4
```
did something change between your branch and 1.14.12 around `output, err = c.caller.CallContract(ctx, msg, opts.BlockNumber)`
some of our old tests TestMerkleTrieRoot_EmptyTrie
have been returning 0 on output changing 1.14.12 to your branch and saying `no contract at that address`
```
err := _DepositContract.contract.Call(opts, &out, "get_deposit_root")
```
forgive my novice understanding on the execution side 🙏

**s1na** 22:57
Hm I can’t think of any reason why that would happen at the top of my head. But if you send over a repro happy to look into it


### 2025-01-31

**jochembrouwer** 00:16
EthJS passes: blockchain/state/tx tests 🙂 (We do not yet have a `blockchain_engine_tests` runner yet, will tackle this soon! We also fail some hive tests regarding the engine API, will also look into that ASAP)


### 2025-02-06

**arnetheduck** 08:34
any <@&1070471163219824730> folks around? 
```
DBG 2025-02-06 09:29:29.614+01:00 Useless peer while accepting               topics="eth p2p rlpx" err="Eth handshake for different network" clientId=reth/v1.0.5 remote=Node[54.183.62.148:58805]
DBG 2025-02-06 09:29:29.614+01:00 Useless peer while accepting               topics="eth p2p rlpx" err="Eth handshake for different network" clientId=reth/v1.0.5 remote=Node[54.183.62.148:54593]
DBG 2025-02-06 09:29:29.614+01:00 Useless peer while accepting               topics="eth p2p rlpx" err="Eth handshake for different network" clientId=reth/v1.0.5 remote=Node[54.183.62.148:43973]
DBG 2025-02-06 09:29:29.614+01:00 Useless peer while accepting               topics="eth p2p rlpx" err="Eth handshake for different network" clientId=reth/v1.0.5 remote=Node[54.183.62.148:41139]
DBG 2025-02-06 09:29:29.614+01:00 Useless peer while accepting               topics="eth p2p rlpx" err="Eth handshake for different network" clientId=reth/v1.0.5 remote=Node[54.183.62.148:43451]
DBG 2025-02-06 09:29:29.615+01:00 Useless peer while accepting               topics="eth p2p rlpx" err="Eth handshake for different network" clientId=reth/v1.0.5 remote=Node[54.183.62.148:58743]
DBG 2025-02-06 09:29:29.615+01:00 Useless peer while accepting               topics="eth p2p rlpx" err="Eth handshake for different network" clientId=reth/v1.0.5 remote=Node[54.183.62.148:39505]
DBG 2025-02-06 09:29:29.615+01:00 Useless peer while accepting               topics="eth p2p rlpx" err="Eth handshake for different network" clientId=reth/v1.0.5 remote=Node[54.183.62.148:36907]
DBG 2025-02-06 09:29:29.615+01:00 Useless peer while accepting               topics="eth p2p rlpx" err="Eth handshake for different network" clientId=reth/v1.0.5 remote=Node[54.183.62.148:38351]
```
noticed this in the logs by chance, not sure if this is a single node spamming connection attempts or a cabal of nodes looking to stress test the network, but might be worth a look


### 2025-02-07

**dimitry8570** 09:35
https://github.com/ethereum/tests/releases/tag/v15.0


### 2025-02-10

**dimitry8570** 14:23
I have generated state tests (ethereum/tests) in Prague format, check it out 
https://github.com/ethereum/tests/pull/1416

**chfast** 14:52
What it does exactly?

**dimitry8570** 14:56
Asks evmone t8n to calculate transition using Prague flag

**dimitry8570** 14:57
Most tests unaffected by the fork

**chfast** 16:38
I.e. old tests for Pectra fork?

**dimitry8570** 16:41
Yes. The one not converted from json/yml

**chfast** 17:01
Can we have a state test with 7702 transaction with empty authorization list?

**chfast** 17:59
What this means exactly? I can see this test in the pectra-devnet-6 although it is marked as skip. https://github.com/ethereum/execution-spec-tests/blame/main/tests/prague/eip7702_set_code_tx/test_set_code_txs.py#L218


### 2025-02-11

**chfast** 10:51
In 7702, having the authorization list:
1. (A, nonce=1)
2. (A, nonce=0)
3. (A, nonce=1)

We have:

1. no refund because fails but creates the account.
2. refund although A exists.
3. no refund because A exists.

**gumb00** 15:04
In 7702, having the authorization list:


### 2025-02-12

**chfast** 12:48
We don't run transaction tests in evmone (because we don't care about RLP decoding). Any tips how to consume invalid transaction tests for 7702? Many of these are invalid for reasons other than RLP.


### 2025-02-13

**dimitry8570** 08:50
<@892053833121923094>

**dimitry8570** 08:51
Invalid rlp tra saction must be rejected. But this example is rather logical violations that should be rejected too.

**marioevz** 12:57
To be fair, most of the invalid type-4 tests are still state tests, we only have in transaction tests for things like oversized fields, and these were a result of clients mentioning they were having issues consuming these oversized fields in the state test jsons

**chfast** 17:06
Maybe I confused myself by the `tests/prague/eip7702_set_code_tx/test_invalid_tx.py` - it only contains the transaction tests. Where should I contribute a state test with empty authorization list?

**marioevz** 17:28
This should be the file: `tests/prague/eip7702_set_code_tx/test_set_code_txs.py` 👍


### 2025-02-16

**chfast** 14:28
What are the current recommendations for consuming ethereum/tests (including its legacy fork)? Can you document it in EEST?


### 2025-02-17

**chfast** 09:45
Here it is: https://github.com/ethereum/execution-spec-tests/pull/1224

**spencer_tb** 14:03
🧪 New EEST **full** release!!

Key framework changes are in the release notes.

Note: `fixtures_develop.tar.gz` is equivalent to the latest `pectra-devnet-6`  fixture pre-release.

https://github.com/ethereum/execution-spec-tests/releases/tag/v4.0.0

**tmiychao** 14:41
Love the naming! Letná is home of Prague football team, this stuff comes to mind 😅 Sorry for OT! https://www.youtube.com/watch?v=q3kSXfvN1CU


### 2025-02-18

**siladu** 01:09
Thanks! Can you explain the difference between fixtures_stable and fixtures_develop please? I pulled in stable and still got Prague tests, which I wasn't expecting if develop is equivalent to pectra-devnet-6 release.

**gumb00** 11:52
<@892053833121923094>  ☝️  this linked test violates EIP-7523: Empty accounts deprecation (it has empty account with non-empty storage in prestate), I think it should be removed or skipped from releases?

**chfast** 12:03
Maybe better to send a PR with removal or replacement

**jochembrouwer** 12:11
We agreed to activate this EIP right? https://eips.ethereum.org/EIPS/eip-4803

**chfast** 12:16
Does EEST ever do `t8n --state.reward -1`?

**dimitry8570** 12:17
seems like no. but I also wonder how genesis state is calculated for new prague

**spencer_tb** 12:42
The stable version should contain test fixtures for all forks up to Cancun, configured for all forks (up to Cancun)! For example: tests for Frontier configured only for Frontier, then all the Frontier & Homestead tests configured for Homestead..., up to the tests for all stable forks configured for Cancun! We'll aim to move Prague into stable after the hardfork 😄

I just tried pulling in stable and don't see Prague within it. Could you confirm that we have the same root hash within `v4.0.0/fixtures_stable/fixtures/.meta/index.json`:
`0x969978e723a535333846fa0abeab3e9e96d7e0c21b6911e184015eb8de1271d`

**gumb00** 13:01
still not sure how that skip flag works

**spencer_tb** 13:16
It looks like it is only skipped for the `execute` command and not `fill` so it would show up in releases for this reason

**dimitry8570** 18:25
Pyspecs uses eels classes to calculate state root hash so it doesn't require a t8n call for that

**siladu** 21:46
Thanks for the extra details. It was an issue on my end - our runner must have been caching some previous tests, it works as expected now 🙂

**siladu** 21:51
> We'll aim to move Prague into stable after the hardfork
Will this be in another release, e.g. 4.1.0 or 5.0.0?


### 2025-02-19

**spencer_tb** 13:31
Yeah exactly! We'd like to do full releases more often (monthly etc)!


### 2025-02-24

**pdobacz** 13:11
Hello, I'm having trouble installing EEST:

```
user@pop-os:~/sources/ethereum/execution-spec-tests$ uv sync --all-extras
error: Failed to generate package metadata for `ethereum-execution-spec-tests==1.0.0 @ editable+.`
  Caused by: Failed to parse entry for: `ethereum`
  Caused by: Can't combine URLs from both `project.dependencies` and `tool.uv.sources`
```
In fact, if I removed `tool.uv.sources` entry from the pyproject.toml, things appear to progress smoothly, not sure what it's about or what is the proper solution (or if it's an issue with my local installation).

**danceratopz** 13:12
Can you try upgrading `uv`? Try `uv self update`.

**pdobacz** 13:21
That didn't work out of the box, I needed to completely uninstall and reinstall uv, which seems to have jammed at some old cargo version (?). Thank you for the pointer 🙂

**danceratopz** 13:22
Sorry about that. I recommend to install `uv` using `curl` (not via `pip`). If installed via `curl`, `uv self udpate` should work (it's not supported if it's `pip` installed).


### 2025-02-26

**dimitry8570** 11:03
https://github.com/ethereum/tests/releases/tag/v16.0

**yperbasis** 11:05
But it says "Prague devnet 5". They should be generated using the latest spec, https://notes.ethereum.org/@ethpandaops/pectra-devnet-6

**dimitry8570** 11:05
using evmone master branch

**dimitry8570** 11:06
evmone 0.14.0 "Pectra"

**yperbasis** 11:07
<@425274498732916736> is that pectra-devnet-5 or pectra-devnet-6?

**dimitry8570** 11:07
most of tests unaffected by Prague. this is just the refill of all test vectors in prague evm revision

**chfast** 11:17
pectra-devnet-6

**yperbasis** 11:19
Cool. Then <@393119312350543872> could you update the release notes please to say "devnet 6" instead of "devnet 5".

**chfast** 11:20
Or "final" pectra spec

**siladu** 22:36
Anyone know why hive tests don't seem to have run recently https://hive.ethpandaops.io/pectra-devnet-6/index.html ?
Besu's last run was ~12 days ago :/
Most recent client was 5 days ago.


### 2025-02-27

**danceratopz** 08:52
Missing Besu Results on hive.ethpandaops.io/pectra-devnet-6


### 2025-03-10

**chfast** 08:50
Do you plan to move the deposit address to the tests' parameter? Ar maybe agree that all future testnets to have the same address?

**barnabasbusa** 08:54
I think testing team is working on some tests for deposit address. I think its generally a bad idea to assume that the deposit address is always the same. As this would probably introduce some clients to just hardcode it, and that could also lead to some breaking changes down the line.

**chfast** 09:07
There is similar issue with chain id. evmone happily passes all EEST tests with chain id and deposit contract hardcoded 🙂

**danceratopz** 09:12
Ideally, we'd:
1. Generate test releases per chain.
2. Add: i. A new endpoint to execution layer clients that reports the client's current config, ii. A pre-defined config spec per chain (to the Fork Meta EIP?). iii. Tests that ensure they match. 

Personally, I'd like to have both. But 1. adds quite a lot of overhead (all CI test infra and monitoring gets duplicated per testnet).

**danceratopz** 09:13
But I'm not sure whether this should be the focus before pectra mainnet, as we're all outta testnets. Now, we should focus on the mainnet config. Plz correct me if I'm wrong.

**dimitry8570** 10:38
Test addresses already dynamic  with pre.sender_eoa

**_shemnon** 12:30
What we are discussing in <#1344794120731758654> will likely address  2.i - https://hackmd.io/@shemnon/eth_config#Test-Cases - If there are any other configs that have broken a devnet or testnet let me know what we need to add.


### 2025-03-11

**chfast** 08:50
There is some confusion about the latest ethereum/tests release (cc <@259648573401071617>):
1. The EIPTests/StateTests/stEIP2537 contains outdated tests for BLS precompiles. These probably should be completely deleted.
2. ethereum/tests imports EEST in `Pyspecs` directories, but I don't see Prague tests there.

**danceratopz** 08:53
Thanks for reporting, cc <@393119312350543872>

**danceratopz** 08:53
About 2. I would recommend running EEST tests from EEST release tarballs, not from ethereum/tests. EEST will probably release more frequently than ethereum/tests. There's a new EEST release planned for later today, btw.

**chfast** 08:56
I agree on this and this is what evmone is doing (I recommend to keep the list of the test sources in a CI config, not as git submodules). That's why my opinion is to remove any EEST tests from ethereum/tests not to give false sense of "all tests are here". (it will also save me time executing the same tests twice 😉 )

**jochembrouwer** 09:03
I agree here, tests should move one way (ethereum/tests -> EEST) and not the other way around or both 🙂

**chfast** 09:07
Biggest contribution ever: https://github.com/ethereum/tests/pull/1466

**jochembrouwer** 09:09
Now let's review this PR line-by-line 🙂

**dimitry8570** 09:34
some teams prefer to have repo with .json to tar balls. 
I would suggest reorganizing releases into ethereum/tests after we clean up all .json fillers

**dimitry8570** 10:56
ok. to avoid confusion about pyspec vectors I think it is better to keep it at one place 
https://github.com/ethereum/tests/pull/1467

**dimitry8570** 10:57
is everyone ok with that ?

**spencer_tb** 11:14
Purge away!

**dimitry8570** 11:15
that was the only verification of json schema consistency (

**spencer_tb** 18:02
🧪 EEST **v4.1.0** release! 

Predominantly adds additional coverage for EIP-2357. Please bump to this version in your EL client CI.

https://github.com/ethereum/execution-spec-tests/releases/tag/v4.1.0


### 2025-03-13

**dimitry8570** 09:49
Tests reorganization. 
https://github.com/ethereum/tests/releases/tag/v17.0

**chfast** 09:59
It would be easier to work with these tarballs if they are organized as EEST:
- single tarbal,
- blockchain tests in `blockchain_tests`,
- general state tests in `state_tests`,

**danceratopz** 09:59
We're working on this right now 🙂

**chfast** 10:00
BTW, do they contain legacy² tests?

**dimitry8570** 10:00
with arbitrary folder names inside blockchain_tests and state_tests

**dimitry8570** 10:00
not yet. this is a test run to adjust CIs with releases tarballs

**chfast** 10:02
Can be arbitrary dirs inside. I know projects partitioning the tests by type using the top-level directory name.

**danceratopz** 10:02
Appreciate the feedback!

**chfast** 10:03
This would be handy too. Maybe another tarbal? `fixtures_legacy_tests.tgz`?

**chfast** 10:04
Using git clone to get tests on CI takes ~1 min. This should have us a lot.

**danceratopz** 10:05
Dimitry, could you create the tarball to unpack as:
```
fixtures_ethereum_tests/.meta/index.json
fixtures_ethereum_tests/state_tests/  # contains contents of GeneralizedStateTest
fixtures_ethereum_tests/blockchain_tests/ # contains contents of BlockchainTests
```
You can include the tag in the diretory base name if you want.


<@425274498732916736> how's this?

**danceratopz** 10:05
<@393119312350543872> Let me know if you need more clarification!

**chfast** 10:06
Looks good. This should allow us unify CI testing jobs: should be the same pattern with just URL different 🙂

**dimitry8570** 10:21
<@547171287831805972> and .meta index build in the root so it has paths  state_tests/test
blockchain_tests/test
?

**danceratopz** 10:23
I would like to do it that way. This will work for the pectra hive changes to run ethereum/tests blockchain tests. But, we need to fix `genindex` for state tests first.

**daniellehrner** 11:21
When I run the execution spec tests (v4.1.0) I always get the following error at the end:
```
Error loading fixtures from fixtures/blockchain_tests/byzantium/eip198_modexp_precompile/modexp/modexp.json
/Users/daniel/projects/execution-spec-tests/.venv/lib/python3.13/site-packages/_pytest/main.py:306: PluggyTeardownRaisedWarning: A plugin raised an exception during an old-style hookwrapper teardown.
Plugin: terminalreporter, Hook: pytest_sessionfinish
```
It seems because of that the test report is not generated correctly. Does anybody know how to fix that?


### 2025-03-14

**dimitry8570** 06:33
Sometimes I have similar issues because of fixture folder left with some old tests. Do you run from a fresh folder `fixtures`?

**daniellehrner** 09:52
Yes, that was the case. <@547171287831805972> pointed that out as well and after delefing the folder it works again.


### 2025-03-16

**jochembrouwer** 22:30
I want to discuss this PR https://github.com/ethereum/EIPs/pull/9460 tomorrow in the testing call. Also see the relevant discussion here: https://discord.com/channels/595666850260713488/1348653105239298111

The point is that EIP-6110 currently does not spec `parse_deposit_data` and I want to spec it so we can also write tests. We have seen on Sepolia the contract code for the deposit contract is different than the one on mainnet. This thus also means that the  `DepositEvent(bytes,bytes,bytes,bytes,bytes)` can emit event data with arbitrary byte length (as opposed to mainnet: the event signature is the same, but the actual data emitted is always of the same length). 

There are two possibilities to spec it:

1. Explicitly define in the EIP that the event itself should be ABI-decoded. The risk of this is that we enshrine the ABI in the protocol. 
2. Hardcode the offset/sizes to decode the data (this is in the PR). This currently works for the relevant networks (Mainnet, Sepolia) since the offsets/sizes of the data is the same. This does not enshrine the ABI in the protocol.

Also take in mind that by spec-ing (2) we also implicitly define that any other network which emits `DepositEvent` with different offset/sizes than Mainnet/Sepolia, this is not directly supported.

Also note that the EIP-7685 request data is of fixed sizes (see pic), thus if a new network would emit events with more data, then by the EIP it is not clear what slice of the data should go in the request, and thus also some event data will be lost.

I think I favor (2) a bit more because this does not put ABI decoding in a core EIP.
[attachment: image.png]


### 2025-03-17

**draganrakita** 10:26
Whats the difference between `_stable` and `_development` fixtures?

**spencer_tb** 10:30
Stable right now is Cancun downwards. Development is stable+ Prague.  Prague will be moved to stable at the hard fork & development will then include Osaka tests!

**draganrakita** 12:08
One more question, what do people thing about fixture git repo with all aggregated json's, it is easier for CI to fetch files from git repo than for me to bump local test folder with new fixtures?

**chfast** 13:02
For CI we are happy to fetch tests from tar.gz. In our case we work with multiple sources anyway so the single git repo with everything will never work for us. I also try to convince Erigon to switch to fetching tests via URL instead of git submodule... In other words, evmone's documentation/spec what tests it supports and passes is the CI config and this works very well.

I will obviously don't oppose any other way to distributing tests, just wanted to share some good practice.

**draganrakita** 15:52
For CI we are happy to fetch tests from


### 2025-03-19

**somnergy** 09:37
Does anyone know of a transaction explorer to find 7702 transactions?


### 2025-03-21

**chfast** 18:08
Does EEST use any of these complicated multi-dimensional features of state tests? E.g. array of gas limits, etc? I'd like to "flatten" my implementation. This format is really inconvenient to work with.


### 2025-03-23

**lucassaldanhaconsensys** 22:05
<@&652918665943056397> Does the Netheremind node stops responsing to JSON-RPC calls while syncing?
I am seeing the following in one of our nodes:

> Syncing previously downloaded blocks from DB (partial offline mode until it finishes)

And JSON-RPC or Engine API aren't working. I am not sure if it is a config issue or if the APIs are down while on this syncing state or something.

**__flcl** 22:22
Not sure, but neth will diffenetelly not respond before initialization banner appearence in the log

**lucassaldanhaconsensys** 23:00
ok I'll give it some time and see if catches up and eveyrhint else comes online

**smartprogrammer** 23:34
Yeah, nethermind processes previously downloaded blocks before initialization of the RPC services. Some time should eleviate that


### 2025-03-24

**ben_a_adams** 07:24
If Nethermind is restarted and it has a ton of backlog blocks already to process then it will wait until it processed them before activating rpc. It doesn't switch it off though, so depends if restarted

**danceratopz** 09:28
Multi-dimensional State Test Features in EEST


### 2025-03-25

**robocopsgonemad** 17:55
in older iterations of Hive, there was a `consensus` suite of tests, for example: https://hivetests.ethdevops.io/suite.html?suiteid=1735344263-8f090a206ce8461988a0e7ce7323060d.json&suitename=consensus

**robocopsgonemad** 17:55
now looking at https://hivetests2.ethdevops.io/#summary-sort=name&group-by=client i'm not quite sure what the replacement is... would it be the engine-api and engine-cancun suites?


### 2025-03-26

**danceratopz** 14:22
Hey, the original`consensus` simulator has been re-written as `eest/consume-rlp` simulator, you can find the results for EEST tests here:
https://hive.ethpandaops.io/pectra/index.html#summary-sort=name


### 2025-04-11

**chfast** 10:52
Is this now specified what to do if the system contract execution fails? I seems this is now tested, but I cannot find the spec update...

**danceratopz** 10:53
https://github.com/ethereum/EIPs/pull/9582/

**danceratopz** 10:54
Was it this one? There's a thread here icymi: https://discord.com/channels/595666850260713488/1351309992837251195


### 2025-04-14

**chfast** 13:18
If filling static tests, do you use this feature of multi-transactions in the state tests?

**marioevz** 19:52
Client Exceptions in Tests


### 2025-04-15

**chfast** 08:31
ping

**chfast** 09:24
Are we expecting more test for the deposit contract logs parsing? I have not implemented any changes and I'm still passing all the tests in the latest EEST.

**marioevz** 17:57
There's an open PR that <@508125616940515329> is helping us put together: https://github.com/ethereum/execution-spec-tests/pull/1371

You could try to fill these tests with evmone and see what the outcome is, I feel like this would need the `blockException` field in the t8n, just like 7002 and 7251 tests.

**marioevz** 17:57
We use a single tx always for state tests, it's actuallly an error to try to do one with multiple txs (afaik)


### 2025-04-18

**marioevz** 19:06
New EEST Release v4.3.0: https://github.com/ethereum/execution-spec-tests/releases/tag/v4.3.0


### 2025-04-23

**chfast** 09:52
The test `tests/prague/eip7002_el_triggerable_withdrawals/test_modified_withdrawal_contract.py::test_extra_withdrawals[fork_Prague-blockchain_test-15_withdrawal_requests]` in EEST v4.2.0 looks like completely broken. The bytecode for 7002 starts with "333337..." what is `CALLER CALLER CODEDATACOPY` what causes EVM stack underflow.

**felix314159_** 09:55
hi we made changes to this in our new release, please use eest 4.3.0

**chfast** 10:00
Shouldn't you put this in the changelog?

**danceratopz** 10:11
The changes to 7002 and 7251 are listed in breaking changes? The PR is: https://github.com/ethereum/execution-spec-tests/pull/1394

**chfast** 12:03
This doesn't explain it fully, but nvm

**chfast** 15:10
The recent changes to requests system contracts made EEST v4.3.0 incompatible with ethereum/tests. ethereum/tests had not been updated. Nobody runs it anymore? <@393119312350543872> <@892053833121923094>

**marioevz** 15:19
We've heard complains definitely, it just takes a bit more time to propagate the updates back to ethereum/tests since it's separate tooling that needs to be updated and <@393119312350543872> is the only person that can do this atm.
We already have support in EEST to fill the yml/json fillers, but it's going to take a couple more weeks for us to bring this fillers to eest and basically deprecate ethereum/tests.

**dimitry8570** 15:28
Which tests are affected? State tests can be refilled using pyspecs already

**dimitry8570** 15:28
What are the braking changes?

**chfast** 15:28
All Blockchain tests for Pectra

**chfast** 15:29
Can we at least delete these?

**dimitry8570** 15:29
Prague?

**marioevz** 15:30
I think the issue is that if the 7002 or 7251 contracts are missing the block is invalid, this is a recent EIP change

**dimitry8570** 15:31
So basically just need to deploy more Prague contracts into pre state of the tests?

**marioevz** 15:32
Yes, basically, but either we go back and implement this in retesteth, or we fill ethereum/tests fillers with eest, which I think it's almost ready?

**dimitry8570** 15:32
For state tests yes

**dimitry8570** 15:32
It is ready

**marioevz** 15:34
I think we can simply push to merge the two PRs in eest to fill these tests, and make a new eest release

**dimitry8570** 15:36
In (https://github.com/ethereum/execution-spec-tests/pull/1439)

Comment docker lllc,
Uncomment local lllc
Add comments that if docker lllc ever be used it requires to call container stop function.
And the following PR with json fillers is ready. (https://github.com/ethereum/execution-spec-tests/pull/1442)

**marioevz** 18:04
Addressing these right now, it seems there's a couple of "slow" tests that we need to somehow mark as slow, I'm working on implementing these markers for those tests

**dimitry8570** 18:06
With evmone fill takes 5 min

**dimitry8570** 18:07
Slow tests can be blake 50k calls


### 2025-04-24

**chfast** 17:33
Some of these tests should be revisit. I don't think there is any benefit of having a test which calls SHA256 50000x over a one which calls SHA256 5x. Similarly, invoking blake2b with 4B iterations.

**dimitry8570** 17:35
Indeed. That's rather a benchmark test

**chfast** 17:39
I'm happy to write benchmarks for EVM if there is a framework in EEST for it.


### 2025-04-28

**macfarla** 05:20
besu has [changed](https://github.com/hyperledger/besu/pull/8567) to fail early if system contract addresses are not present. hive genesis has already been updated (thanks <@761154847432769577>), here are some PRs to update genesis files in eth-clients

https://github.com/eth-clients/sepolia/pull/103
https://github.com/eth-clients/hoodi/pull/15
https://github.com/eth-clients/mainnet/pull/6

This will also affect ephemery - <@808969530608451584>  are you able to add these addresses to the ephemery genesis file there?

**barnabasbusa** 07:07
For completeness sake, could you also please open a pr for holesky?

**macfarla** 07:23
sure - https://github.com/eth-clients/holesky/pull/124


### 2025-04-29

**spencer_tb** 16:13
🧪 New EEST release: **v4.4.0** (Stromovka)
https://github.com/ethereum/execution-spec-tests/releases/tag/v4.4.0


### 2025-04-30

**somnergy** 14:53
Heads up for Deposit logs tests with too big "offset" or "size"


### 2025-05-13

**dimitry8570** 14:50
https://github.com/ethereum/tests/releases/tag/v17.1


### 2025-05-14

**spencer_tb** 15:32
🧪 Final Prague EEST release: **v4.5.0** (Hradčany)
https://github.com/ethereum/execution-spec-tests/releases/tag/v4.5.0

Osaka v5.0.0 release coming soon to a theatre near you 🍿


### 2025-05-16

**jochembrouwer** 15:28
Which EIPs are in the Osaka release? Is that the devnet-0 release?

**barnabasbusa** 20:00
https://notes.ethereum.org/@ethpandaops/fusaka-devnet-0

**jochembrouwer** 20:31
Ty 😄


### 2025-05-22

**marioevz** 00:52
First EEST Release for Fusaka Devnet-0: https://github.com/ethereum/execution-spec-tests/releases/tag/fusaka-devnet-0%40v1.0.0

It does _not_ contain any PeerDAS tests, we are still working on those and they are close to being finished, and will be added to hive in the following days.

Please let us know if you encounter any issues! 🙏


### 2025-05-23

**mariusvanderwijden** 07:23
<@&595685821026271242> ^

**eljobe** 07:47
Hello folks. I work on the OffchainLabs/nitro project. We are a fork of the go-ethereum project, and we noticed that our go-ethereum CI stopped working several hours ago with this error:
```
go run build/ci.go test
build/cache/fixtures_pectra-devnet-6.tar.gz is stale
downloading from https://github.com/ethereum/execution-spec-tests/releases/download/pectra-devnet-6@v1.0.0/fixtures_pectra-devnet-6.tar.gz
10%...20%...30%...40%...50%...60%...70%...80%...90%...100%
ci.go:342: invalid file hash: 5ed3bec40a02776a4096c17b84b59fb20fd99fbabba8101fdac3d35a001cf82a fixtures_pectra-devnet-6.tar.gz
```
This is almost certainly due to the accidental deletion of the `pectra-devnet-6@v1.0.0` release from the execution-spec-tests repository. But, I'm *nervous* about just updating the `checksums.txt` file because it seems like it could be a possible way that a compromised GitHub admin account for the `execution-spec-tests` repo could be trying to get me to run some arbitrary code on my CI machines or my development machine.

Can someone confirm that this release https://github.com/ethereum/execution-spec-tests/releases/tag/pectra-devnet-6%40v1.0.0 is legitimate in spite of the checksum changing and the release not being from a "verified" source?

**parithosh** 07:56
cc <@755913785620824175> <@547171287831805972> <@689161464829050960> <@892053833121923094> who handle the EEST/EELS repos 🙂

**danceratopz** 08:09
Yes, it seemingly got deleted accidentally and has since been rebuilt. Sorry about the noise! 
Relevant issue
https://github.com/ethereum/execution-spec-tests/issues/1640

**.fjl** 21:10
wait, so you put it back, but with a different hash?


### 2025-05-26

**marioevz** 12:59
Yes, the metadata changed the hash and we rebuilt it using the CI so it's impossible to match the original one :/

**.fjl** 13:03
But why not just upload the old file again?

**marioevz** 14:44
I could not find it 🙃

**marioevz** 14:48
Here's the run for the original CI fixtures build: https://github.com/ethereum/execution-spec-tests/actions/runs/13057569674
And the artifacts had already expired.
Here's the new ones: https://github.com/ethereum/execution-spec-tests/actions/runs/15196763691
Basically built the same way it's just that the metadata makes everything change.


### 2025-05-27

**chfast** 11:41
Having Engine API `newPayload` standardized, and the genesis JSON being standardized, can we bump the blockchain test format to use these 2?


### 2025-05-29

**robocopsgonemad** 21:03
hey testers and pandas - my EIP for spec'ing genesis json does NOT include any peering or discovery stuff at all. thoughts on that?

**robocopsgonemad** 21:03
https://github.com/ethereum/EIPs/pull/9801

**parithosh** 21:14
hey testers and pandas - my EIP for spec


### 2025-06-03

**macfarla** 02:09
Related to Engine API newPayload, we had an issue reported to Besu https://github.com/hyperledger/besu/issues/8640 where we are behaving different to other ELs - returning status INVALID rather than error response for params invalid - are there hive or other tests for this that I'm missing? - parameter validation checks for engine_newPayloadVx ?


### 2025-06-04

**dimitry8570** 11:36
One more last tests update
https://github.com/ethereum/tests/releases/tag/v17.2

**spencer_tb** 13:32
We have the `blockchain_test_engine` format in our releases, that we use for within the `eest/consume-engine` simulator against a fully instantiated client: https://hive.ethpandaops.io/#/group/fusaka-devnet-0

I'd be in favour of clients creating a runner for these tests (like they do for the  `blockchain_test` format) in the future! The format is defined here: https://eest.ethereum.org/main/consuming_tests/blockchain_test_engine/

I wont push hard for it though as we get more coverage with the hive simulator

**spencer_tb** 13:35
We are not currently running this type of test in hive but we can and should. Planning to get the default `engine` simulator back up to speed to for Fusaka


### 2025-06-05

**spencer_tb** 22:55
🧪 **Fusaka Devnet-1 EEST release v1.0.0:** https://github.com/ethereum/execution-spec-tests/releases/tag/fusaka-devnet-1@v1.0.0

Includes an initial set of tests for EIP-7825 & EIP-7918.
Additionally some extra vectors for EIP-7823 & EIP-7883.
We may have a second devnet-1 release as we plan to add more cases to each EIP.

Please ping if there are any issues!


### 2025-06-06

**__flcl** 11:31
Release fusaka-devnet-1@v1.0.0 · ethereu...


### 2025-06-20

**spencer_tb** 16:32
🧪 Fusaka Devnet-2 EEST release v1.2.0: https://github.com/ethereum/execution-spec-tests/releases/tag/fusaka-devnet-2@v1.2.0

Includes tests for** EIP-7951, EIP-7934, EIP-7939** and an initial set for **EIP-7907**.

As always ping for any issues!


### 2025-06-22

**txtiger** 21:18
~~ When implementing an EIP in EEST and EELS, is there a way to run the modified EEST tests against the modified EESL repo? ~~

I have taken to overriding `eels_resolutions.json` with a local path and running `uv run fill tests/osaka --fork Osaka`. If this is incorrect, could someone tell me the correct way to do this? Especially since I need to run coverage tests as well...


### 2025-06-23

**spencer_tb** 11:41
This is the best way for now (afaik). Local change in EELS. Fill with new change in EEST. It will be easier in the near future!
cc <@547171287831805972> <@830368514225340436> - if there is a better way 😄
(i usually push to git branches, change eels resolutions to the git branch, so not the best way :P)

**danceratopz** 11:44
I'm not sure how you're overriding, but I've found it convenient to do this (`fish` syntax):
```console
set -x EELS_RESOLUTIONS '{"Osaka": {"path": "/home/path/to/execution-specs/"}}'
```

**danceratopz** 11:45
As <@755913785620824175> mentioned, this should get easier soon. We plan to move the `./tests` directory from `execution-spec-tests` to `execution-specs` so that spec and test implementers need only concern themselves with one repo & branch .

**danceratopz** 11:46
<@735470118577897474> did you manage to run coverage (against EELS) at all?

**txtiger** 11:47
Never really found out how... apparently I could add `--cov` to `uv run fill` but did not seem to do much

**danceratopz** 11:49
Yeah, that would be the way, but because the EELS implementation (branch) is "resolved" via the `ethereum-spec-evm-resolver`, `coverage.py`/`pytest-cov` can't track the EELS source. I think I hacked it once, but I'm not sure. Let me ask a friend and get back to you later.

**danceratopz** 11:51
Actually, <@830368514225340436> is that/my friend, you once generated coverage of EELS against EEST, right? How did you do it?

**danceratopz** 11:51
This will also be solved by moving ./tests to execution-specs btw.

**txtiger** 11:52
Seems like 99% of all problems can be solved by moving `./tests` to `execution-specs`

**txtiger** 11:52
Thank you for the info though

**danceratopz** 11:52
Yup, it's time to clean up this historical tech debt.

**danceratopz** 11:53
Would you mind sharing what you're using EELS/EEST for? No obligation.

**txtiger** 11:54
I am (attempting) to write an implementation of [EIP-7932](https://eips.ethereum.org/EIPS/eip-7932)

**txtiger** 11:56
I have been told it makes life easier for client teams, instead of just going "Here is a problem, it is your problem now."

**danceratopz** 12:00
It certainly makes it easier to assess the required effort if an EELS implementation and (basic) tests are available. This helps when deciding whether it's included in a fork, or not. I understand it requires some effort though.

**gurukamath** 12:01
That coverage report was generated by running the json fixtures against EELS

**danceratopz** 12:02
Makese sense. Do you have a command for EELS to do that?

**gurukamath** 12:08
Update this [line](https://github.com/ethereum/execution-specs/blob/e33bb9a8b4b6a4898bd19f731685e38c366817cc/tests/helpers/__init__.py#L26) to point to the appropriate json fixtures containing all the tests you want to run.

Then
```
pytest -m "not slow" -n auto --maxprocesses 10 --cov-config=pyproject.toml --cov=ethereum --cov-report=term --cov-report "xml:coverage.xml" --no-cov-on-fail --cov-branch --ignore-glob='tests/fixtures/*'
```

**danceratopz** 12:10
cc <@735470118577897474>

**txtiger** 12:16
Thank you, this makes my life significantly easier.


### 2025-07-14

**chfast** 09:34
can you use `consume` to execute benchmarks?

**danceratopz** 09:35
not yet but that would be the goal 🙂

**chfast** 09:37
Does it at least show any execution times?

**chfast** 10:58
For the "engine mode", can I generate a list of commands executed? I want to profile Erigon this way

**chfast** 10:59
Nice EEST repo update

> Receiving objects: 100% (129676/129676), 1.17 GiB | 4.49 MiB/s, done.

**spencer_tb** 12:50
We have the `--timing-data` flag for `consume engine` & `consume rlp` currently - hive only simulators. This only prints the test stage timings such as client start-up, payload response time etc

**spencer_tb** 12:51
Plus on this 😄


### 2025-07-15

**__flcl** 12:55
<@&836981603216654336> hi guys. Could you confirm besu/v25.5-develop-ce35a69/linux-x86_64/openjdk-java-21 is an outdated version?

**gtrintinalia** 12:57
Current release is 25.7.0. What is the context?

**__flcl** 12:59
We have connections with such nodes on the devnet and there are issues with deserialization of eth69 messages

**gtrintinalia** 12:59
Right, what is the issue? Which message?

**draganrakita** 19:11
What is status for testing devnet-3 EIP-7907 changes?


### 2025-07-16

**spencer_tb** 11:41
From EEST side its a WIP atm! It will be included in the next release 🔜


### 2025-07-18

**mpaulucci** 13:16
Hi <@194432762315407360> , would like to get your thoughts on https://github.com/ethereum/hive/pull/1303 when you have some time 🙂

**spencer_tb** 20:22
🧪 Fusaka Devnet-3 EEST release v1.0.0: https://github.com/ethereum/execution-spec-tests/releases/tag/fusaka-devnet-3@v1.0.0

- Updates the gas prices for EIP-7883, EIP-7939 and EIP-7951.
- Changes the blob base fee cost for EIP-7918. 
- Reduces the transaction gas limit for EIP-7825.
- Adds tests for the new `maxBlobsPerTx` limit.
- Includes additional tests for EIP-7934 & EIP-7939.
- Removes tests for EIP-7907. 

Ping for any issues!


### 2025-07-21

**chfast** 18:51
When final switcheroo ethereum/tests → EEST?


### 2025-07-22

**chfast** 08:30
I've modified evmone's test coverage builds (now runs in seconds) and its reporting for EEST:
https://app.codecov.io/github/ipsilon/evmone/flags/master?flags[0]=eest-develop&flags[1]=eest-legacy&flags[2]=eest-static&flags[3]=eest-fusaka

where `eest-legacy` stands for some combination of ethereum/tests and ethereum/legacytests...

**draganrakita** 12:16
Release fusaka-devnet-3@v1.0.0 · ethereu...


### 2025-07-28

**cskiraly** 13:48
I've started to draft a document on mempool blob scaling, with a first part on making sure we know what capacity we can support for Fusaka and following BPOs, and a second part on mempool sharding and related ideas.

Work is already in progress on both aspects in many groups, but I think we could use a dedicated channel to discuss and coordinate the mempool specific aspects. What do you think? What are your preferences?

It would also be great to have a list of the people working on the mempool from different EL teams. From Geth side I'm currently on it.

https://notes.ethereum.org/@cskiraly/mempool-scaling-blobs

The doc is very preliminary (I'm just back from holidays), but I plan to extend it in the next few days.


### 2025-08-05

**robocopsgonemad** 12:48
for besu, <@741651225576996935> is our TxPool expert, and I'm working with some other folks re: mempool encryption


### 2025-08-06

**bshastry** 08:44
Good morning! I made a small PR to extend test vectors for EIP 7883 here: https://github.com/ethereum/execution-spec-tests/pull/1993

I followed the contribution guide and made sure lint checks pass but the CI reports that the fill tests fail. This is my first contribution. Glad to have someone here help me out 🙏


### 2025-08-11

**marioevz** 16:43
New Benchmarking release for EEST: https://github.com/ethereum/execution-spec-tests/releases/tag/benchmark%40v0.0.4

<@1009418255913472000> <@334704997122179072>


### 2025-08-15

**calvix.** 10:21
Hello does anyone has some idea how much storage is needed for sepolia full archive node? geth for example?

**chfast** 10:44
I'd like to request fusaka-devnet-4 release, possibly with https://github.com/ethereum/execution-spec-tests/pull/2042.

**chfast** 10:44
Also v5.0.0 has been tagged but not released.

**danceratopz** 10:50
Thanks! We'll take a look.

**danceratopz** 10:50
v5.0.0 is still WIP.

**spencer_tb** 11:17
Definitely! Lets get it in v5 😄

**marioevz** 14:42
We changed many things that fixture building was breaking, but that's fixed now, we are now waiting on BPO tests but will release shortly after that! 👍


### 2025-08-18

**spencer_tb** 18:40
🧪 Fusaka Devnet-5 EEST release v1.0.0: https://github.com/ethereum/execution-spec-tests/releases/tag/fusaka-devnet-5@v1.0.0

- Adds tests to cover the EIP-7918/BPO bug on `fusaka-devnet-4`.
- Additional tests for EIP-7883/7823.
- Tests are now filled from Prague, so all EEST test cases are filled/refilled for both Prague/Osaka.

**Some comments**:
- We define BPOs as there own hard forks within the test fixtures for the new EIP-7918/BPO cases. For example `BPO1`, `OsakaToBPO1AtTime15k`, `BPO2`,  `BPO1ToBPO2AtTime15k`, etc. These are blockchain tests. If running these locally (not hive) you will need to define these forks for the test runner.
  - Additionally the `blobSchedule` must be loaded from the config defined in the fixture `config`. These differ from those used on the devnet to tests different scenarios.


<@412614104222531604> - we'll get this rolling on hiveview tmo!

Ping for any issues! Start a thread etc


### 2025-08-21

**spencer_tb** 14:38
What do EL teams prefer for our fixture releases? Any complaints or improvements?


### 2025-08-23

**spencer_tb** 09:34
🧪 Fusaka Devnet-5 EEST release v1.1.0: https://github.com/ethereum/execution-spec-tests/releases/tag/fusaka-devnet-5@v1.1.0

- Additional tests for EIP-7883/7825.
- Fixes an issue with an EIP-4844 transition test that used the EIP-7918 reserve price activation, more context -> https://discord.com/channels/595666850260713488/1407659568850407434


### 2025-09-02

**spencer_tb** 12:27
🧪 Fusaka Devnet-5 EEST release v2.0.0: https://github.com/ethereum/execution-spec-tests/releases/tag/fusaka-devnet-5@v2.0.0

- Includes additional tests for EIP-7823, and the BPO x EIP-7918 reserve price activation on a update fraction decrease.
- Removes the Prague fixtures so this release only contains fixtures from Osaka to BPO forks @Som (OOO till 7 Sep). Prague tests will be included in the next full release very soon.


### 2025-09-04

**__flcl** 14:44
<@393119312350543872> hi! Is there any way to figure out why this state root https://github.com/ethereum/legacytests/blob/master/Cancun/GeneralStateTests/stExample/eip1559.json#L91  is different from https://github.com/ethereum/legacytests/blob/master/Cancun/GeneralStateTests/stExample/eip1559.json#L104

**dimitry8570** 14:50
Check the blockchain version of the test it comes with full state printed. If identical, can ask go evm or evmone to trace execution. Eip 158 might be to account touch?
This test is to check how 1559 tx gets rejected. But the test is generated using transition tool which might handle the state weird.

**__flcl** 14:55
The roots are for blocks without txs. The tx is rejected in both cases

**__flcl** 14:56
Just something weird with pre-states or so (which are not falling under EIP-158 cut, cos having nonces=0x1 and balances)

**dimitry8570** 14:59
Is coinbase acount in pre state? If its empty it still calculated as touched in empty blocks

**__flcl** 15:00
Oh it's different in Blockchain tests https://github.com/ethereum/legacytests/blob/master/Cancun/BlockchainTests/GeneralStateTests/stExample/eip1559.json#L753

**__flcl** 15:03
No, not there

**__flcl** 15:06
Oh man thank you a lot! Passes now

**dimitry8570** 15:08
Ok. Thats a common issue. Shall mark it that t8n calculates an empty block if transaction is rejected and stores its post hash. 

And bc version of the test has invalid block (since tx is rejected) and state remains pre state. 

In legacy tests

**m0_ox** 21:47
🧪 EEST Block-Level Access Lists (BAL) pre-release v1.0.0: https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v1.0.0

This release only includes initial test fixtures for Block-Level Access lists, which are only available for the `Amsterdam` hard fork.

----
edit: ❗See release note, there were necessary changes to both the specifications and tests that will be present in a future release.


### 2025-09-08

**spencer_tb** 10:14
**🧪 EEST full release v5.0.0:** https://github.com/ethereum/execution-spec-tests/releases/tag/v5.0.0

- `fixtures_stable.tar.gz` contains tests filled for forks until Prague, including `GeneralStateTests`  from `ethereum/tests`.
- `fixtures_develop.tar.gz` contains tests filled for forks until Osaka, including `GeneralStateTests`  from `ethereum/tests`.
  - Note: the refilled `GeneralStateTests`  from `ethereum/tests` are filled only from Cancun.

**Please read release notes!** They contain important information on the current status quo for EL tests and our future plans to merge the EEST repo with EELS - "the weld".

As always, if there are any questions or comments, please create a thread here!


### 2025-09-10

**m0_ox** 20:40
Cross-posting for visibility. Updated patch release for initial Block-Level Access List test vectors was just made available: https://discord.com/channels/595666850260713488/1364000387195076608/1415436173895008347


### 2025-09-21

**jochembrouwer** 16:44
(TL;DR: Where is `nethermindeth/nethermind:gp-hacked` source code located?)

Hi all, I'm investigating worst-case scenarios when we bump the block gas limit to 60M in the context of doing a lot of heavy (read/)writes to the trie (targeting contracts with a big trie depth, like XEN). It seems like EIP-7935 will get an update to target 60M but without checking out these heavy situations I am not comfortable going to 60M yet. I am also focusing only on generating these reports at the moment, since we want to finalize the fork spec. I need help investigating these scenarios though:

For this I am using https://github.com/NethermindEth/gas-benchmarks. This uses a modified version of Nethermind to help create the payloads in order to run these tests: `nethermindeth/nethermind:gp-hacked`. I believe I have to slightly modify this tool, because it currently does not allow me to set the gas limit of the block to the desired limit (from 45M to 60M, only 100 payloads are generated to bump the gas limit which gives me a limit of 49M). I think the logic for this gas limit bump is in the modified Nethermind code. I can't find the source code for this though, Nethermind does not have a `gp-hacked` branch. I also checked if some developers forked the source but also cannot find it there. 

Since <@889542182611083334> published the `gp-hacked` to docker registry, could you maybe point me to the location where this source code is located? Or help me to get the gas limit bumps done correctly? I thus only get 100 gas limit bump payloads. I'd need this setup to start testing the target state-heavy scenarios.

**jochembrouwer** 16:49
Ah ok found the issue, it is not in `gp-hacked`. Would nevertheles still like to see the changes there 😄 👍

**jochembrouwer** 16:59
Yer I will likely still need to edit that code in `gp-hacked` because I need to fast-forward the timestamp by a day, and it currently only +1s the timestamp on newPayloads, so in order to achieve that I need 86400 blocks/payloads to reach that timestamp, which is a bit of overkill

**jochembrouwer** 20:39
Yes am now rather convinced I need to hack in this timestamp fast-forward "feature" on the already modified engine API of `gp-hacked`. And maybe also disabling timestamp checks to allow timestamps in the future to be accepted/ran as payloads. Will stop for today, but if someone knows where the `nethermindeth/nethermind:gp-hacked` edits are that would  be very helpful 😄


### 2025-09-22

**alleysira_81649** 11:12
Hi there, would like to know that whether erigon team has a public json-rpc server? Thanks!

**somnergy** 18:33
Not that I know of cc <@1146819096831340584> <@1256998075164004477>

**mm.999** 20:37
We currently don't (as far as "public" is concerned) cc <@528049157710151690>

**alleysira_81649** 23:21
OK, thanks.


### 2025-09-25

**lukaszrozmej** 14:32
<@&836981603216654336> <@&688090867927482525> can you confirm that in https://eips.ethereum.org/EIPS/eip-7823 when baseLenght is 1025 (exp lenght 0, mod lenght 0) you consume all gas.

From spec `If any of these inputs are larger than the limit, the precompile execution stops, returns an error, and consumes all gas.`

Got a submission that we consume, but you don't.

**lu_pinto** 14:39
we do halt and consume all gas - that should be in execution spec tests no? it's part of our CI

**mariusvanderwijden** 14:51
<@&1360245480965017739> I am pretty sure there is a test for this

**lukaszrozmej** 14:53
Thx I think the submission is wrong then, wanted to confirm

**spencer_tb** 14:55
https://github.com/ethereum/execution-spec-tests/blob/main/tests/osaka/eip7823_modexp_upper_bounds/test_modexp_upper_bounds.py#L107-L116


### 2025-09-29

**ahamlat** 14:40
<@508125616940515329> To followup on the kind of tests that would be interesting for EL clients. A scenario that does a lot of zero reads (non existing values) would be very interesting for besu.

**louistsai0402** 14:43
Could you please expand more on the issue and maybe create a comment [here](https://github.com/ethereum/execution-spec-tests/issues/1923). This would help EEST track the benchmark progress, thanks 👍


### 2025-09-30

**louistsai0402** 08:12
Do you think the following test case covers your scenario?

This [test](https://github.com/ethereum/execution-spec-tests/blob/28e339e9cbb94441505a598994e9d6f36b123da8/tests/benchmark/test_worst_stateful_opcodes.py#L396) performs `SLOAD` across sequential storage slots as much as possible within a single block. We also have additional tests for `BALANCE` and other stateful operations.

**ahamlat** 09:52
It depends if those sequential storage slots exist or not in the contract storage. If they exist, that will not cover the case I shared, if they don't exist or most of them don't exist, that will be sufficient.


### 2025-10-01

**felix314159_** 17:44
https://cdn.discordapp.com/attachments/1386725730783854623/1422954432328499211/0_overview.png?ex=68de8d15&is=68dd3b95&hm=1c2159cb1588b24ffe7910d35030fdfa28c623b8ff03ca5c76b06f6a70219e75&

**felix314159_** 17:44
i did some eth_config response comparisons for the holesky config, basically just initializing the provided genesis and then comparing json rpc responses. i think we need to align on this, from a testing perspective i would like it if we reached a point where all responses are exactly the same. yes it is a bit of an odd case (latest block is block 0), feel free to give ur take what response is most aligned to the specs. to me geth or nethermind makes the most sense tbh, but the eip mentions besu as reference implementation (but their response makes no sense to me). lmk what u think if u find the time, its not urgent

**felix314159_** 17:45
reth is missing cuz they are currently reworking eth_config related code


### 2025-10-02

**felix314159_** 10:29
to clarify: this is only for that block 0 case which allows us to easily check these responses before any node is actually started in a devnet. the responses of all live holesky nodes ran by ethpandaops currently are the same which is good, that's why i mentioned that its not urgent

**raxhvl** 15:40
Would defining a formal json schema help? https://json-schema.org/, this can be easily validated in tests.


### 2025-10-03

**siladu** 01:32
Which fork details do you expect should be returned for current/next/last when there's only the genesis block available?

Client implementation quirks aside, this case is a little weird because the forks were activated on block number before switching to timestamp at shanghai, so for holesky, paris is the latest block 0 fork when the node is also on block 0.
So, my strict interpretation for holesky is that
`current` should be `paris`
`next` should be `shanghai` 
`last` should be `bpo2`
which I _think_ is what nethermind and geth are showing.

This will be different for other testnets because e.g. sepolia started at `london`, hoodi at `cancun`; mainnet will always be `frontier`.

However, isn't that useless for what you're trying to test?
We want `next` to be bpo1 at this point in time don't we? - or are you only interested in `last`?

I disagreed at the time but starting to think listing all forks might be a better approach afterall to take the time element out of it.

**siladu** 01:43
I was thinking along the lines of human readability rather than automation tbf


### 2025-10-06

**felix314159_** 09:05
> So, my strict interpretation for holesky is that
> current should be paris
> next should be shanghai 
> last should be bpo2
> which I think is what nethermind and geth are showing.
yes exactly. and re-reading the eip it says 'activation time: [..] If a fork is activated at genesis, the value 0 is used' so i think i prefer netherminds response.

> This will be different for other testnets
yes, if a different genesis.json is used in some testnet the response can be different. but the eip clearly defines what the correct response is

> We want next to be bpo1 at this point in time don't we?
no, like you said 'next' should be shanghai. if bpo1 should be next then the EIP has to be reworded

> listing all forks might be a better approach afterall
are you referring to the genesis.json or to the eth_config response? if you refer to the response i agree with you, it would be way easier for testing if the reponse we get is complete. we currently have to re-run our tests whenever 'current' changes and 'next' != 'last' to ensure that each client uses the same 'next'

**_shemnon** 13:43
If we are evaluating eth_config at block zero for unsynced nodes then it should be considered at the time in the genesis block. The 'time' should be the block clock, not the wall-clock

**jenpaff** 14:50
gm ! On Reth we saw some issues on eth_config last week, but should be fixed now- just checked the output & matches Besu/Erigon response. Feel free to ping if you notice any more issues on Reth

**__flcl** 17:59
We can try to add optional `time` param and calculate forks for it for testing

**siladu** 20:13
What are you trying to test?

My point about bpo1 is that I’m assuming there’s some value in testing upcoming forks, and no value I can see in testing previous forks. Therefore testing @ block 0 is only valuable for checking `last`?

**siladu** 20:17
If the main user of eth_config is automated tests rather than humans then yeh I think the response would be better to be exhaustive


### 2025-10-07

**felix314159_** 07:54
yeah its mainly for ensuring system contract addresses like deposit have been correctly set and that everyone uses same bpo schedules.. would there be some dos concern if the response is longer than now (as in, just respond with current+everything after instead of the current,next,last format)? having an exhaustive reponse would make testing much more efficient and less error prone


### 2025-10-10

**spencer_tb** 12:16
🧪 **EEST release v5.3.0:** https://github.com/ethereum/execution-spec-tests/releases/tag/v5.3.0

Includes hive related fixes on top of v5.0.0, with updated BPO parameters to align with the testnets. 
- Additionally new test cases for EIP-7883, EIP-7934 and critical cases for EIP-7951.

This will be running in todays hive CI! Thanks 😉

**leeederek** 20:11
Hey! Wanted to cross-post this to the el-testing channel. We're from Offchain Labs and wanted to flag this in case others hit similar issues. For the time being, we're going to ask Arbitrum node operators to use a different EL client for their L1 RPC connection ahead of Oct 14 - thanks!


### 2025-10-21

**taratorio** 11:54
Hey, fyi just fixed this scenario for eth_config in Erigon, should be on latest `main` and `release/3.2` branches in case you want to try it out. Lmk if you find issues.

**felix314159_** 12:41
edit: see thread below

**taratorio** 12:52
the fix is not in 3.2.1, it will be in 3.2.2, it is just on the `release/3.2` branch atm - you can checkout the latest version of it and run `make erigon` to build

**tristan_wilson** 14:13
geth still hardcodes a max blobs per tx to 6 https://github.com/ethereum/go-ethereum/blob/407d9faf713fa8dfd93282502de89ce93ea66bbe/params/protocol_params.go#L180

**tristan_wilson** 14:15
we noticed posting to blobs to geth failing after BPO1 on sepolia

**tristan_wilson** 14:16
<@360491619402776577>

**tristan_wilson** 14:22
"transaction blob limit exceeded: blob count 7, limit 6" is the error we get from geth doing its txpool validation

**tristan_wilson** 14:27
anyway, created an issue to track it https://github.com/ethereum/go-ethereum/issues/32990

**mariusvanderwijden** 14:33
We are placing a soft limit on blobs in geth. You can still submit them via other clients, but geth will not accept transactions with more than 6 blobs

**tristan_wilson** 14:42
ok, thanks for letting me know. https://github.com/ethereum/EIPs/pull/9623/files  In here it looks at some point it was part of the EIP but it isn't in the final one https://eips.ethereum.org/EIPS/eip-7892#execution-layer-configuration

**tristan_wilson** 14:44
ah it was removed, but simultaneously an across the board 6 blob limit was introduced in a different EIP-7594 https://github.com/ethereum/EIPs/commit/cf1a3edbdd400eb85e0819dd36c20206b0bde5be

**__flcl** 19:02
Is a block with 7 blobs in a tx valid according to geth?

**mariusvanderwijden** 19:12
yes (before fusaka)


### 2025-12-02

**not.rithik** 08:12
https://security.ethereum.org/wishlist <- for the wishlist tools here, does anyone have suggestions on what clients / particular codebases would be good places to start testing out these tools if i built them? I would like to try them on codebases that could use more rigorous testing

**siladu** 12:33
As we improve Besu performance of some core EVM components (which tend to have less comprehensive reference tests than newer EIPs), it's been useful to have differential fuzzing to regression test against other clients. 
Not sure if that's an additional item on the wishlist. I guess Differential LLMing could help us here as well, to tease out client-specifics optimisations (or lack of)
cc <@764128349488152606> <@1252939266871263294>

**not.rithik** 13:35
Ooh I'd love to do that. If you know any specific commits that might have caused major changes, I could try differential LLMing those parts with other clients' equivalent components

**siladu** 15:53
This was a recent significant change that we put through a lot of fuzzing and various testing https://github.com/hyperledger/besu/commit/0db2a0a38a8e6b9dae40fb866fd07a6612081a18


### 2025-12-03

**not.rithik** 04:17
Got a lot of traveling to do. As soon as I'm done, I'll look into this. Thankyou!


### 2025-12-08

**raxhvl** 15:05
Re: Amsterdam tests

Lets release Amsterdam tests on top of BAL:
*  BAL is moderately stable enough now. Let’s use it to build other EIPs.
* Any EIP that touches state needs BAL verification too (beyond regular tests). Effective  way to do that now is on top of BAL.

Unless this slows us down a ton, we should do it. We’ll have to eventually, and it’ll save time and catch edge cases sooner


### 2025-12-18

**__ruebezahl__** 16:35
Hello all! I spent some time after devconnect working on setting up EL differential fuzzing for Besu, Netheremind and EVM via state-tests.

Here's a blog about my current approach, which allows for **in-process, coverage guided fuzzing for all three** with each test case taking around 6-10ms on a laptop.
 Servers can go up to 2-3x the speed!


Feedback/thoughts/suggestions welcome!

https://r9295.github.io/posts/differential-fuzzing-accross-languages/


### 2025-12-19

**chfast** 12:17
Very cool. I have geth+revm+evmone for companion...

**__ruebezahl__** 13:13
Nice! Have you implemented state-test support for revm? Considered adding it too but was discouraged due to the lack of state-test support

**mariusvanderwijden** 13:23
All clients have state-test support... We've been using it forever for fuzzing

**mariusvanderwijden** 13:23
https://github.com/holiman/goevmlab/tree/master/evms

**__ruebezahl__** 13:28
Looks like I missed the implementation. Thanks Marius!


### 2026-01-20

**qu0b** 11:54
Updated the `bal-devnet-2` spec page <https://notes.ethereum.org/@ethpandaops/bal-devnet-2> to track readiness


### 2026-01-23

**m0_ox** 23:25
[bal@v4.0.0](https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v4.0.0) was released with full `bal-devnet-2` support - EIP-7928 (BALs) was extended with spec implementation and tests for EIP-7708, EIP-7778, EIP-7843, and EIP-8024 filled for Amsterdam. Please use these to test against `bal-devnet-2` branches.

**m0_ox** 23:45
^ note that this _does_ include EIP-7778 `gasSpent` for transaction receipts (current spec). So if this is _not_ implemented clients will not pass this with receipts root mismatches. This looks like it's in flux and should ideally be decided on ACDT. If this does change in the spec, we will release an updated version of the tests asap.

edit: put up a [discussion point](https://github.com/ethereum/pm/issues/1882#issuecomment-3793080772) to try to get consensus on this by ACDT


### 2026-01-26

**m0_ox** 23:56
[bal@v5.0.0](https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v5.0.0) was just released. Major bump due to the breaking change from the early `bal-devnet-2` spec tests release - as agreed this morning on ACDT, there are now no changes to transaction receipts for EIP-7778. This release updates the EIP-7778 spec to reflect this and re-fills all tests. This should be up-to-date with the specs for `bal-devnet-2 ` now so please feel free to ping `@STEEL` if anything seems off 🙂


### 2026-01-27

**jochembrouwer** 06:38
Are more people having problems downloading these tars from GH? 
Also happened last week for me, switching to `wget` fixes
[attachment: image.png]

**jochembrouwer** 06:45
Cool, and BAL entries are back in the blockchain tests 😄 Great work!

**barnabasbusa** 07:42
sounds like bandwidth limiting on gh side tbh.

**holgerd77** 16:10
Hi, would it be possible to add the serialized BAL RLP to the test data from blockchain tests? That would be helpful to debug serialization issues! 🙏

**m0_ox** 16:25
We could add this to blockchain test, but you can reference the `blockchain_engine` version of the same test as it is part of the engine requests. Does this help?

**draganrakita** 18:17
I was running v4.0.0 state tests and they fail a lot on transfer logs and selfdestruct logic 🧵

**jochembrouwer** 18:53
Ahhhh nice! Yes I see now blockchain test has JSON format and engine has the access list as RLP.

Question regarding the engine API design, why is this part of the ExecutionPayload and not part of the extra params of request like e.g. `executionRequests`?
I'm confused here why BAL is part of ExecutionPayload and why executionRequests it /not/ part of ExecutionPayload

**draganrakita** 20:10
In v5.0.0 tests, transfer to itself produces the transfer log. This looks like a waste as no balance was transferred. Imo EIP needs clarification in this case, and would clarify it by adding if `address == target` do not create the transfer log.

**jwasinger** 20:56
I think it was decided to just emit a log rather than create a special edge case.

**jwasinger** 20:57
but I agree that the spec should not emit a log in this case.  we still have time to change it.

**jochembrouwer** 23:03
This would match the case for `CALL`: 
> Any nonzero-value-transferring CALL to a different account, at the time that the value transfer executes
The tx one now has an edge case and is treated different than CALL, as tx thus emits a log also if target is self.

**jochembrouwer** 23:04
I find the `SELFDESTRUCT` section slightly ambiguous, dus this only mean selfdestruct in the sense of https://eips.ethereum.org/EIPS/eip-6780 (so not in case of `SENDALL` ?)

**m0_ox** 23:12
Yeah this does not feel so clear. Related conversation [here](https://discord.com/channels/595666850260713488/688075293562503241/1465722727481475174)

**m0_ox** 23:13
likewise, related conversation here https://discord.com/channels/595666850260713488/688075293562503241/1465804585187803283


### 2026-01-28

**holgerd77** 07:43
Hi, cool, thanks, that helps! 🙂 🙏 

(if someone reads along for some more context, so you have to look along corresponding test files in the `amsterdam` folders from the EST fixtures in both `blockchain_tests` (1) and `blockchain_tests_engine` (2). There should be a block hash matching, for (1) along `blocks`, for (2) in `engineNewPayloads`. In (2) you then have a field `blockAccessList`, this the corresponds to both `blockAccessListHash` and `blockAccessList` from (1))

**holgerd77** 07:44
So and this is the relevant release.

**draganrakita** 10:46
I have strange behavior regarding EIP-7708 in selfdestruct.

if I don't send selfdestruct log on `address == target` i am failing 40 state tests
if I send it I am failing just one ( I still need to cover case of local selfdestruct with added balance).

But reading the EIP this log shouldn't be sent.

**jochembrouwer** 11:50
The EIP just got updated (8h ago) (in fact your commit 🙂 )

If you test the fixtures in the metadata you should be able to find out (?) what commit hash the tests were built on. So the tests are outdated. ( CC <@796570016966770688> ? How do we find out EIP commit hash from fixture release tar?)

**jochembrouwer** 11:50
https://github.com/ethereum/EIPs/blob/master/EIPS/eip-7708.md

**draganrakita** 12:04
The EIP just got updated (8h ago) (in

**holgerd77** 17:05
Ok, cool, the first BAL serialization and hash values now do match, thanks for the support! 🙏


### 2026-01-29

**jochembrouwer** 15:50
Q: BALs + Slotnum both introduce a new header field. How was the order of these fields in devnet-2 choosen? I also don't see this order in the spec 🤔 Swapping the two fields obviously leads to a different block hash and thus a different block


### 2026-01-30

**spencer_tb** 12:17
🧪 https://github.com/ethereum/execution-spec-tests/releases/tag/bal@v5.1.0

Follow-up EELS test release to the latest `bal-devnet-2` specs! These are updated to run in hive today: https://hive.ethpandaops.io/#/group/

For context on hive:
- `bal-quick` are all the BAL specific tests plus the 4 EIPs in devnet-2 (please prio passing these)
- `bal` is the latter plus every test we have filled for Amsterdam.


### 2026-02-03

**holgerd77** 13:03
Good EthereumJS progress on BAL, work here:
https://github.com/ethereumjs/ethereumjs-monorepo/pull/4233
[attachment: grafik.png]


### 2026-02-04

**jochembrouwer** 14:54
EL benchmarking thread CC OP Labs

**jochembrouwer** 14:56
^ Thread for Josh | OP Labs 🙂


### 2026-02-06

**louistsai0402** 07:30
EELS Benchmark Test Release v0.0.7

Link: https://github.com/ethereum/execution-spec-tests/releases/tag/benchmark%40v0.0.7
### Major Changes
- All benchmarks are now Osaka-compatible
- Added support for fixed-opcode-count benchmarks for repricing analysis
- Published up-to-date benchmark documentation ([link](https://github.com/ethereum/execution-specs/blob/forks/amsterdam/docs/writing_tests/benchmarks.md))
### Notes
- `test_blockhash` is excluded from this release due to excessive execution time and resource usage


### 2026-02-26

**danceratopz** 13:59
**Heads-up for EL client teams / Execution-Specs Fixture Consumers**  

**Test fixtures have a new directory layout ([#2134](https://github.com/ethereum/execution-specs/pull/2134)).**

Previously, fixture JSON files accumulated test cases for every target fork in a single file, meaning each file grew with every new fork. Fixtures are now split into per-fork sub-directories, keeping file sizes bounded and letting you point your runner at exactly the fork you need to test.

The underlying JSON fixture formats / schemas have **not** changed.

All future releases will use this layout (**including the upcoming devnet-3 release**), and benchmark artifacts already do.

**If you have concerns or suggestions, please create a thread against this announcement.**

🧪 **Consensus fixtures**

Each target fork gets its own `for_{fork}/` directory. Below it, the test-source layout is preserved:

```
blockchain_tests_engine/
├── for_paris/
│   ├── paris/
│   │   ├── eip7610_create_collision/
│   │   ├── revert_in_create/
│   │   └── security/
│   └── shanghai/
│       └── eip3651_warm_coinbase/
└── for_shanghai/
    ├── paris/
    │   ├── eip7610_create_collision/
    │   └── ...
    └── shanghai/
        ├── eip3651_warm_coinbase/
        ├── eip3855_push0/
        ├── eip3860_initcode/
        └── eip4895_withdrawals/
```

To consume only one fork, point your runner at e.g. `blockchain_tests/for_osaka/`.

**danceratopz** 14:00
⏱️ **Benchmark fixtures**

Benchmark fixtures add a second level: Either gas limit or opcode count:

1. `--gas-benchmark-values` produces `for_{fork}_at_{gas}M/` (zero-padded):

    ```text
    blockchain_tests_engine_x/
    ├── for_osaka_at_0001M/compute/precompile/bls12_381/
    ├── for_osaka_at_0002M/compute/precompile/bls12_381/
    └── for_osaka_at_0005M/compute/precompile/bls12_381/
    ```

2. `--fixed-opcode-count` produces `for_{fork}_at_opcount_{N}K/`:

    ```text
    blockchain_tests_engine_x/
    ├── for_osaka_at_opcount_1.5K/compute/precompile/bls12_381/
    └── for_osaka_at_opcount_2.0K/compute/precompile/bls12_381/
    ```

Docs: [Release Fixture Output Directory Structure for Consensus Tests](https://github.com/ethereum/execution-specs/blob/9460f9332968de9ce6370aeab3b1cc7af8b1f8f5/docs/running_tests/releases.md?#fixture-output-directory-structure) | [Benchmark Output Layout](https://github.com/ethereum/execution-specs/blob/9460f9332968de9ce6370aeab3b1cc7af8b1f8f5/docs/writing_tests/benchmarks.md?#benchmark-modes).


### 2026-02-28

**spencer_tb** 15:49
🧪 **bal-devnet-3** test release: https://github.com/ethereum/execution-spec-tests/releases/tag/bal@v5.2.0

**spencer_tb** 15:49
^^Our first test release for bal devnet 3 is out in alignment with: https://notes.ethereum.org/@ethpandaops/bal-devnet-3

EIP-8037 was a difficult EIP to integrate fully in the framework, so for this release we have skipped some of the [static tests](https://github.com/ethereum/execution-specs/blob/9a5380949ee929bfe100174efa0a4bcc91e4547c/tests/static/amsterdam_skip_list.txt) (re-filled ethereum/tests yaml), as the logic required to update these failing tests is not possible within yaml. The solution for this is to fully port the yaml files to python which we have [draft PR](https://github.com/ethereum/execution-specs/pull/2321) for, as we can add the required 8037 logic to fix the tests once they are ported fully to python. As a result these skipped tests will be included in devnet-4, and we deem them not essential for devnet 3.

As always please ping for any issues or mismatches. We have not tested against any other EL client yet.

**New EIPs**
- EIP-7954: Increase Maximum Contract Size (https://github.com/ethereum/execution-specs/pull/2276)
- EIP-8037: State Creation Gas Cost Increase, **using a static `cost_per_state_byte` of 1174 for devnet-3 only** (https://github.com/ethereum/execution-specs/pull/2363)
  - EIP changes: https://github.com/ethereum/EIPs/pull/11328

**Note:** Hive will automatically pick this release up on the next run so if EL clients can prepare there devnet-3 branches (even if incomplete) it would help us get visablity on initial progress.


### 2026-03-05

**__ruebezahl__** 15:20
Hello all! 

I'm thrilled to share a tool I've built to translate a fuzzer friendly input format to a spec compliant ethereum block test. 
Those familiar with fuzzing via block tests knows how difficult it is due to the complexity of the format. This abstracts away everything and can be used to differentially fuzz EL client implementations.

All you need to do is provide:
1. pre-state (accounts, code, balance, etc etc) 
2. a list of blocks which contain transactions 
3. few environment fields (currrent random/difficulty etc ..) 

This will create a block test with accurate genesis and block headers. You can then run an EL client's block test command with the generated fixture and make sure they all agree on the test result.

Fuzzing with this library yielded two novel bugs (non security/exploitable, but still bugs) on Besu!
https://github.com/hyperledger/besu/issues/9840
https://github.com/hyperledger/besu/issues/9868

Happy to answer questions! Also, contributions are welcome.
https://github.com/R9295/blocktest-converter/


### 2026-03-06

**spencer_tb** 23:58
🧪 Follow up test release for bal-devnet-3: https://github.com/ethereum/execution-spec-tests/releases/tag/bal@v5.3.0


### 2026-03-12

**spencer_tb** 09:58
🧪 Follow up round 2!  New test release for bal-devnet-3 **v5.4.0**: https://github.com/ethereum/execution-spec-tests/releases/tag/bal@v5.4.0


### 2026-03-18

**spencer_tb** 21:10
🧪 Follow up test release for **bal-devnet-3 v5.5.1**: https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v5.5.1

I sincerely hope this is the last one before devnet-4. We'll be checking the hive failures over the next coming days. Thanks!


### 2026-03-23

**draganrakita** 10:34
Have few things here.

**draganrakita** 10:34
Static call check for CREATE/CREATE2 opcodes is done after state/regular gas deduction. This do refill the state gas. Imo spec code should be changed to do static call check first

**draganrakita** 10:44
Refill of the reservoir does not happen on top level call halt/revert. This is a different behavior from how it is done inside subcalls. Aka if there is SSTORE at depth 0 (state gas is used) and the call reverts/halts, the state gas is not added back to reservoir.

This behaviour is charging for something that is not happening. <@755913785620824175> this was a issue I reported previously. 

EIP wording is kinda ambiguous on this: `The state_gas_reservoir is not consumed, it is returned to the parent frame or preserved at the top level for refund, consistent with the principle that state gas pays for long-term state growth which does not occur on failure.` have pinged Maria (she is ooo this week).

**spencer_tb** 13:29
Thanks you're right here, the spec code currently charges regular + state gas before the `is_static` check which is wasteful and is inconsistent with SSTORE, CALL, etc which all check static context first. The ordering should match the other opcodes. We'll fix this in the spec!

**spencer_tb** 13:46
Agreed this is inconsistent, currently on revert in subcalls,  state gas is returned to the parent reservoir, so state gas for reverted operations is not consumed. For the outer most call this means the state gas stays consumed even though the state was rolled back

Shall we add something like:
> On revert or exceptional halt, state gas consumed during execution is not charged. In subcalls, it is returned to the parent frame's reservoir. At the top level, it is returned to the transaction's remaining gas for refund to the sender.

We can open a PR for next week when Maria is back, and add this change for devnet 4, include it as a topic for next weeks ACDT

I feel like we should stick with what we have for devnet-3 currently, just to align on something then we can finalize the rest for devnet-4, wdyt?

**draganrakita** 13:49
> I feel like we should stick with what we have for devnet-3 currently, just to align on something then we can finalize the rest for devnet-4, wdyt? 
Do agree with this

**draganrakita** 13:50
> 
> On revert or exceptional halt, state gas consumed during execution is not charged. In subcalls, it is returned to the parent frame's reservoir. At the top level, it is returned to the transaction's remaining gas for refund to the sender.
> 
Would not use `refund` here as it has different meaning (it is capped) i use `reimburs` caller in revm. But otherwise sounds good!


### 2026-04-02

**spencer_tb** 11:31
🧪 Follow up test release for bal-devnet-3 v5.6.0: https://github.com/ethereum/execution-spec-tests/releases/tag/bal@v5.6.0

Please take a look at the release notes for the updated spec changes and new tests, and future discussion points for EIP-8037!

**danceratopz** 12:50
## execution-specs build tool migration: `tox` → `just`

*This post is only relevant for [ethereum/execution-specs](https://github.com/ethereum/execution-specs) devs and contributors!*

The execution-specs repo has migrated its build tool from **tox** to **[just](https://just.systems)**. `just` is a lighter task runner, with some similarities to `make`, but improved developer ergonomics.

### Installing `just`

**Minimum required version: 1.43**

Please consult the [installation docs](https://just.systems/man/en/packages.html) and its package manager versioning table - e.g., the version included in Ubuntu 24.04 is too old; there are many alternative installation paths (cargo, snap, curl, etc.). On macOS: `brew install just`.

### What changed

The old tox environment names have been normalized and improved. Run `just` to see all available recipes - they should be self-explanatory. If you're coming from tox, you can also run `tox -e old_env_name` to find out the corresponding new recipe name.

### Highlights

- **`just static`** - parallelized static checks (runs mypy, ruff, codespell, etc. concurrently).
- **`just fix`** - applies automatic formatting and safe lint fixes in one step.
- **`just fill tests/istanbul/eip1344_chainid/`** - easy argument pass-through to limit test set and speed up collection.
- **Tab completion** - `just li<tab>` completes recipe names; setup instructions at [shell-completion-scripts](https://just.systems/man/en/shell-completion-scripts.html).

### More Info

- [ethereum/execution-specs#2555 - feat(ci,tooling): replace `tox` with `just`](https://github.com/ethereum/execution-specs/pull/2555).
- [ethereum/execution-specs#2559 - Task Runner Comparison: Re-evaluating `tox`](https://github.com/ethereum/execution-specs/discussions/2559).
- [CONTRIBUTING.md dev section](https://github.com/ethereum/execution-specs/blob/8ae9dcc11a95c9ee9a24ab2f94fd9b59d41edef6/CONTRIBUTING.md#development).

Happy hacking!


### 2026-04-17

**devs_jun** 15:18
I was looking at the BAL invalid-test modifiers and noticed that
`modify_nonce` / `modify_balance` / `modify_storage` / `modify_code`
check that the target account exists, but are silent no-ops when the
requested `block_access_index` (or storage slot) isn't found.

The `duplicate_*` helpers already raise `ValueError` on a missing
target, so I'm not sure if the difference is intentional.

None of the current call sites hit this path (they all target entries
that exist), so nothing is broken today — but a silent no-op in an
invalid-fixture modifier could let a bad test slip through unnoticed.
Worth adding a `ValueError` there too, or is the lenient handling
preferred for composability?

**m0_ox** 15:47
Thanks for the heads up 🫡 . I think it's ideal to have these guardrails in place with some unit tests. I found a few more low-hanging fruit and added some unit tests for this [here](https://github.com/ethereum/execution-specs/pull/2710).


### 2026-04-18

**.shreee** 11:54
is there a particular channel or discord where `el-testing` team communicates or are there any weekly calls or something?

**m0_ox** 18:58
This is a good channel for that 👍🏽 . ACDT calls are every Monday https://discord.com/channels/595666850260713488/745077610685661265/1493229550686048276


### 2026-04-22

**ahamlat** 08:48
<@412614104222531604> <@199561711278227457> I would like to confirm the size of a debug trace output with memory enabled on this block [#24833917](https://etherscan.io/block/24833917) (hex. 0x017AEF7D) on mainnet. Do you have available archive node other than besu to run the request ? (the output should be very big)  🙏🏼 
```
curl --location 'http://rpc-endpoint' \
--header 'Content-Type: application/json' \
--data '{
    "jsonrpc": "2.0",
    "method": "debug_traceBlockByNumber",
    "params": [
        "0x017AEF7D",
        {
            "enableMemory": true,
            "disableStorage": false,
            "disableStack": false
        }
    ],
    "id": 1
}'
```

**barnabasbusa** 09:10
@Barnabas @parithosh I would like to


### 2026-05-04

**jtraglia** 08:20
Deposit testing with higher gas limits

**draganrakita** 09:09
List of found bugs that were confirmed with steel team. Clients that currently pass latest fixture will need to fix them:

**draganrakita** 09:10
1. Tx create on halt/revert refund is not done (multiple tests)

**draganrakita** 09:10
2. block.state_gas_used does not include eip7702 state refund. It is higher than expected. (Around 8 tests)

**draganrakita** 09:10
3. State refund propagated by mistake if store 0 -> x, sstore x -> 0, revert is done in one frame. (Around 5 tests)

**draganrakita** 09:10
4. Tx create collision test (Not possible to happen on chain) regular gas was not consumed (1 test)
tests/ported_static/stCreateTest/test_transaction_collision_to_empty_but_nonce.py::test_transaction_collision_to_empty_but_nonce[fork_Amsterdam-blockchain_test_from_state_test--g0-v0]"

**ben_a_adams** 10:04
Also is a Create+ Selfdestruct initcode; but I think test being done for that <@&1498675099480363029> ?

**jochembrouwer** 12:50
I assume the wrong tests are from this release: https://github.com/ethereum/execution-specs/releases/tag/tests-snobal-devnet-6@v1.1.1  <@429719902363058177>? So top one from: https://github.com/ethereum/execution-spec-tests/releases 
We should thus currently wait for a new release with the fixed tests and not run current tests as the tests are faulty?

Also on https://github.com/ethereum/execution-spec-tests/tags I see (pic), the release date seems wrong moving it much lower on the releases if we check by tag (see pic). It (execution-spec-tests) seems to point to https://github.com/ethereum/execution-specs/tags (so execution-specs), which I find confusing, is there a reason for this? I would either put all testing releases (fixtures) into execution-spec-tests and all python client/tools releases into execution-specs releases 🤔 

CC <@436244295544995840>
[attachment: image.png]

**draganrakita** 15:52
Yeah `snobal-devnet-6 v1.1.0`, is newest release and those bugs are there


### 2026-05-05

**gabrocheleau** 15:27
Thanks <@429719902363058177> !

**ivanlitteri** 21:01
I'd discard this, didn't make any progress here

**ivanlitteri** 21:02
Thanks! Is progress on tests being tracked somewhere?


### 2026-05-06

**kclowes** 16:16
issue here: https://github.com/ethereum/execution-specs/issues/2804


### 2026-05-07

**qu0b** 14:22
> Ask to clients: Should we add more gas accounting information to the transaction receipts or how should we make it easier to debug gas accounting differences between clients. Bens proposal would be debug_getBlockReceipts.
from: <https://github.com/ethereum/pm/issues/2033#issuecomment-4397074196>

- Gas tracing format
- Extend existing trace format
- Add it to user facing RPC endpoints
- Add it to debug RPC endpoint


### 2026-05-11

**omerfirmak** 14:35
<@577788234810130432>, https://notes.ethereum.org/@ethpandaops/bal-devnet-7 is private


### 2026-05-12

**qu0b** 11:09
seems to be a hackmd issue, working on it, we have this backup for now  <https://gist.github.com/qu0b/f3f905cadee4464a1a941838a5a5fadb>


### 2026-05-13

**qu0b** 07:44
This should work now, can you check?

**qu0b** 08:03
possible design <https://github.com/ethereum/execution-apis/pull/800> <@429719902363058177> <@360491619402776577> wdyt? It seems to be the easist to implement vs a gas tracer and already gives a lot of value for debugging

**draganrakita** 08:24
possible design <https://github.com/

**omerfirmak** 08:49
Looks good now, thanks!


### 2026-05-25

**smartprogrammer** 07:51
Hey Team,
Seems like eth_config rpc-compat hive test is failing and requires a small change to the mapper. small fix here: https://github.com/ethereum/hive/pull/1507


### 2026-05-27

**smartprogrammer** 21:31
cc, <@892053833121923094> <@547171287831805972>


### 2026-06-12

**gabrocheleau** 14:35
Hey! Upgraded EthereumJS with the latest BAL 7.3.0 fixtures and we think we've found one that might be mathematically inconsistent with EIP-8037's block-gas formula. 

Per the EIP, the block header gas is:

`gas_used = max(block_regular_gas_used, block_state_gas_used)`
For a single-tx block with no calldata floor binding, `block_regular + block_state == tx_gas_used_after_refund == cumulativeGasUsed`. So `header = max(a, b) where a + b = cum ⇒ header ≥ cum/2` always.

Now the fixture `eip7928.../bal_create_in_static_context` asserts:

`cumulativeGasUsed = 943,147 → cum/2 = 471,574`
`header gas_used = 97,920`
97,920 < 471,574, so there's no possible (regular, state) split that produces this header under the EIP formula. Per spec it should be 845,227 (= 943,147 − 97,920, the new-account state precharge).

**spencer_tb** 14:46
Hey, sorry!

> 🧪  **v7.3.1** patch release fixing a spec regression and a BAL exception test: https://github.com/ethereum/execution-specs/releases/tag/tests-bal@v7.3.1
> 
> PTAL at the test release tracker for more information: https://github.com/ethereum/execution-specs/issues/2979

Should fix it for you!

**gabrocheleau** 14:54
Great! Hadn't looked this morning

**gabrocheleau** 17:42
Have upgraded the ethjs monorepo, all test passing

**gabrocheleau** 17:42
ty <@755913785620824175>


### 2026-06-15

**spencer_tb** 14:37
fyi: https://github.com/ethereum/execution-specs/releases/tag/tests-bal@v7.3.2


### 2026-06-16

**soubhiksmp77** 13:24
Hey sorry for distributing , can anyone please merge this?
https://github.com/ethereum/hive/pull/1538


### 2026-06-19

**soubhiksmp77** 12:54
https://github.com/ethereum/hive/pull/1549
Please also this one 🙏 
This should theoretically fix this issue 
https://github.com/ethpandaops/hive-tests/actions/runs/27673013714/job/81841605419

**spencer_tb** 19:26
cc-ing from the STEEL discord!
> 🧪 Our **`glamsterdam-denvet@v6.0.0`** release  is out!
> 
> -> https://github.com/ethereum/execution-specs/releases/tag/tests-glamsterdam-devnet@v6.0.0
> 
> PTAL at the release notes & the [test release tracker](https://github.com/ethereum/execution-specs/issues/2915) for the full scope.
> 
> This release is built upon the previous `bal-devnet-7` spec, and note that there are a lot of spec changes including 5 new EIPs. Please be meticulous when running the tests as its possible a small bug has sneaked into our spec changes. EIP-8070 tests are deferred to a follow up release as it is not a consensus breaking EIP.
> 
> No "claude pass all the tests, make no mistakes" please 😅 !


### 2026-06-22

**omerfirmak** 12:22
is the STEEL discord public?


### 2026-06-25

**danceratopz** 11:40
🧪  **`tests-glamsterdam-devnet@v6.1.0`**

Specs & tests bug fix release for a subtle [EIP-2780](https://github.com/ethereum/EIPs/blob/master/EIPS/eip-2780.md) inconsistency with [EIP-161](https://eips.ethereum.org/EIPS/eip-161): As v6.1.0, EELS charges account creation costs if value is transferred to a precompile with previously zero-balance; this was omitted in previous `v6` releases.

This affected one test; one new test was added. Details in:
- https://github.com/ethereum/execution-specs/pull/3048

**danceratopz** 14:14
Hey, sorry for the slow response. It's open to all protocol and L2 devs, but we try to keep traffic there restricted to day-to-day bug fixing and tasks and keep the important topics here. Are you on a team/would you like to join the server?


### 2026-06-26

**bubbly_gull_18605** 11:33
Hi all, I’m looking for a focused EPF task around EELS tooling.

I noticed #2939, which came from the review discussion in #2924.

Would this still be useful for a fellow to pick up? My rough plan would be to keep CLI JSONL trace output unchanged, but add an in-memory trace collection path for the in-process transition tool, preserving debug output behavior and adding focused tests.

Should this wait for #2924 to land, or is it reasonable as a smaller PR against the current `forks/amsterdam` branch?

**gurukamath** 11:45
Hey. Thank you for looking into this. It is a nice win for the eels t8n integration with the testing framework. 

My thinking is that an in-memory trace collection is most useful (and perhaps easier to implement?) in a world where the in-process transition tool path already exists and that happens only after #2924 lands. As it stands, the t8n communicates with the testing framework via the cli options and json outputs.

**bubbly_gull_18605** 11:52
Thanks!  I’ll wait for #2924 to land before starting #2939, since the in-memory trace path fits better once the in-process transition tool path is in place.


### 2026-06-30


### 2026-07-02

**spencer_tb** 15:32
🌞 Our first mainnet test release from EELS is out: https://github.com/ethereum/execution-specs/releases/tag/tests@v20.0.0

**Note this is up to Osaka/BPO2 only (current stable mainnet)!**

All fixture releases will be published from EELS moving forward as EEST is now fully archived, further details on the latter will be communicated within <#595701770034872362> 🔜 tm.

Please note this release replaces the old `fixtures_stable` artifact, and uses our new release schedule format from this [PR](https://github.com/ethereum/execution-specs/pull/2888). Our releases docs [page](https://steel.ethereum.foundation/docs/execution-specs/running_tests/releases/) additionally contains these details.

🆙 What changes for you:
- One release type for mainnet CI: `tests@vX.Y.Z`, a single `fixtures.tar.gz` with all tests for all forks up to the latest mainnet fork.
- Why v20? BPO2 is the 20th mainnet fork, so this release is up to date with Osaka + BPO1 + BPO2.
- Expect `v20.0.z` bumps as new tests land. `tests@v21.0.0` will be tagged as the first Amsterdam mainnet release for the first testnet.
- Devnet / benchmark / zkevm releases continue separately as `tests-<feature>@vX.Y.Z`.

PTAL at the release notes for versioning and download options! As always please ping if there are any issues.

**spencer_tb** 21:45
🧪  **`glamsterdam-denvet@v6.1.1`** the last release we will create for `glamsterdam-devnet-6`.

-> https://github.com/ethereum/execution-specs/releases/tag/tests-glamsterdam-devnet@v6.1.1

PTAL at the release notes & the [test release tracker](https://github.com/ethereum/execution-specs/issues/3049) for the full scope. This is a spec refactor and test addition only release. Huge h/t to <@425274498732916736> for all the extra test coverage 🙏 

Next up **`glamsterdam-denvet@v7.0.0`**!


### 2026-07-08

**spencer_tb** 20:36
🧪  `glamsterdam-devnet@v7.0.0`: https://github.com/ethereum/execution-specs/releases/tag/tests-glamsterdam-devnet@v7.0.0

We are using this EELS branch for reference: [`devnets/glamsterdam/7`](https://github.com/ethereum/execution-specs/tree/devnets/glamsterdam/7)

PTAL at the release notes & the test [release tracker](https://github.com/ethereum/execution-specs/issues/3034) for the full scope.
No new EIPs. Repricing numbers (EIP-2780, EIP-8038) are unchanged from devnet-6.

**New in v7.0.0:**
- EIP-2780/EIP-8037 intrinsic gas rework: state-dependent tx costs move out of intrinsic gas into runtime charges at the top frame [EIPs#11844](https://github.com/ethereum/EIPs/pull/11844) & [EIPs#11891](https://github.com/ethereum/EIPs/pull/11891), for more info: https://discord.com/channels/595666850260713488/1504670887851327648.
- EIP-8037 account creation state gas is now charged at access [EIPs#11858](https://github.com/ethereum/EIPs/pull/11858).
- Calldata floor is now anchored on the decomposed EIP-2780 base, EELS <-> EIP text alignment.
- EIP-8038/EIP-7928: SSTORE access cost check moved before the storage read [EIPs#11854](https://github.com/ethereum/EIPs/pull/11854).
- Final EIP-8282 builder contracts with disable switch, at new mined addresses [EIPs#11899](https://github.com/ethereum/EIPs/pull/11899).
  - Builder Deposit Contract: `0x0000BFF46984E3725691FA540A8C7589300D8282`
  - Builder Exit Contract: `0x000064D678505AD48F8CCB093BC65613800E8282`


### 2026-07-09

**spencer_tb** 15:47
🧪  `glamsterdam-devnet@v7.1.0`: https://github.com/ethereum/execution-specs/releases/tag/tests-glamsterdam-devnet@v7.1.0

We are using this EELS branch for reference: [`devnets/glamsterdam/7`](https://github.com/ethereum/execution-specs/tree/devnets/glamsterdam/7)

PTAL at the release notes & the **new** test [release tracker](https://github.com/ethereum/execution-specs/issues/3132) for the full scope.

**New in v7.1.0:**
- EIP-7928/EIP-2780: exclude unloaded recipient from BAL, [EIPs#11902](https://github.com/ethereum/EIPs/pull/11902).


### 2026-07-10

**spencer_tb** 11:12
🧪  `glamsterdam-devnet@v7.2.0`: https://github.com/ethereum/execution-specs/releases/tag/tests-glamsterdam-devnet@v7.2.0

We are using this EELS branch for reference: `devnets/glamsterdam/7`. [Release notes](https://github.com/ethereum/execution-specs/releases/tag/tests-glamsterdam-devnet@v7.2.0) & [new test release tracker](https://github.com/ethereum/execution-specs/issues/3147).

A small spec change (bug fix) with minor test updates, no new EIPs. Thanks <@508125616940515329> & <@792404665068158998>!

**New in v7.2.0:**
- EIP-8037: calldata floor now applies to block-level regular gas, so state gas cannot discount the floor, [EIPs#11908](https://github.com/ethereum/EIPs/pull/11908).


### 2026-07-14

**omerfirmak** 06:19
small issue with a newly added test https://github.com/ethereum/execution-specs/pull/3036#discussion_r3576444396

**spencer_tb** 10:47
https://github.com/ethereum/execution-specs/pull/3165


### 2026-07-15

**omerfirmak** 16:27
Can't post on <#892088344438255616> so asking here,  are there any public RPCs for glamsterdam-devnet-7?

**danceratopz** 16:46
🦓 New mainnet test release: `tests@v20.0.1` — https://github.com/ethereum/execution-specs/releases/tag/tests@v20.0.1

**Fusaka only; up to Osaka/BPO2!** This is a [`Z` patch bump](https://steel.ethereum.foundation/docs/execution-specs/running_tests/releases/#versioning-scheme): new tests and tooling.

⏱️ The main driver for this release is a [`consume-enginex`](https://steel.ethereum.foundation/docs/execution-specs/running_tests/running/#enginex) simulator speed-up ([#3122](https://github.com/ethereum/execution-specs/pull/3122)):
- Reduces Engine X pre-alloc groups from `5458` → `3279`, so ~`40%` fewer client boots per run.
- `consume enginex` boots one client per group, so fewer groups means less container churn.
- Results available here (runtimes so far: ~`16min` for geth, ~`21m` for reth, ~`22m` for erigon): https://hive.ethpandaops.io/#/group/generic?suites=eels%2Fconsume-engine%2Ceels%2Fconsume-enginex 


🆕 Also in this release:
- Add Python ports of `sstore_combinations` tests (Istanbul) after they were dropped by a ported-static regeneration sweep <@425274498732916736>.
- New tx-nonce validation (max nonce at the `u64` boundary + overflow) and access-list slot warmth surviving a failed `CREATE2` <@425274498732916736>.
- State-test fixtures now emit `chainId` in the transaction <@755913785620824175>.

PTAL at the [release notes](https://github.com/ethereum/execution-specs/releases/tag/tests@v20.0.1) for the full list. As always, please ping if there are any issues!

**danceratopz** 16:46
Maybe <@577788234810130432> knows?

**qu0b** 18:05
you should be able to find all relevant information about devnet-7 here <https://ethpandaops.io/networks/glamsterdam-devnet-7>

**qu0b** 18:05
<https://rpc.glamsterdam-devnet-7.ethpandaops.io/>

**qu0b** 18:05
let me know if someething is not working yet

**omerfirmak** 18:05
I was just looking at that:) Thanks!

**omerfirmak** 18:22
quick question, is there a way to fetch BAL from RPC?

**qu0b** 18:26
execution api specs define `eth_getBlockAccessList`

**omerfirmak** 18:28
thanks!

**omerfirmak** 18:29
but it seems it is blocked on the public url.

**omerfirmak** 18:30
dora has them too, maybe I'll have better luck with that

**omerfirmak** 19:13
managed to piece enough information from RPC and Dora to get what's needed for zevm to follow devnet7 live
[attachment: Screen_Recording_2026-07-15_at_22.10.13.mov]


### 2026-07-16

**omerfirmak** 12:41
is there a dashboard to keep track of ELs' processing speed on devnet-7? https://lab.ethpandaops.io/ethereum/execution/timings?network=glamsterdam-devnet-7&range=1hour is empty

**qu0b** 12:57
cc <@84562395988508672>


### 2026-07-31

**spencer_tb** 11:12
🧪  **glamsterdam-devnet@v8.0.0**: https://github.com/ethereum/execution-specs/releases/tag/tests-glamsterdam-devnet@v8.0.0

EELS [branch](https://github.com/ethereum/execution-specs/tree/tests-glamsterdam-devnet%40v8.0.0). PTAL at the release notes & test release [tracker](https://github.com/ethereum/execution-specs/issues/3167) for the full scope!

**New in v8.0.0:**
- EIP-2780: transfer log cost folded into `TX_VALUE_COST`.
- EIP-8038: access-list costs are now the cold cost minus warm.
- EIP-8037: "regular gas" to "execution gas", terminology only.


### 2026-08-05

**spencer_tb** 11:56
🧪 ** glamsterdam-devnet@v8.1.0**: https://github.com/ethereum/execution-specs/releases/tag/tests-glamsterdam-devnet@v8.1.0

[EELS branch](https://github.com/ethereum/execution-specs/tree/devnets/glamsterdam/8), the [release notes](https://github.com/ethereum/execution-specs/releases/tag/tests-glamsterdam-devnet@v8.1.0) & [test release tracker](https://github.com/ethereum/execution-specs/issues/3295)!

The only update is the revised repricing schedule ([EIPs#12083](https://github.com/ethereum/EIPs/pull/12083)) plus extra test coverage for EIP-2780! Can EL clients please add these repricing updates ASAP!


### 2026-08-11

**soubhiksmp77** 13:45
https://hive.ethpandaops.io/#/test/glamsterdam/1786373660-427bd3060614914a9f4727525668606f?testnumber=3
Btw I see a lot of the tests fail with `intrinsic gas too low` , this is a test issue I believe?

**edgl_dev** 14:31
i think so

**spencer_tb** 14:58
https://discord.com/channels/595666850260713488/1511777658491633727/1536357929412988978


### 2026-08-13

**shubham_5080** 13:56
hey <@755913785620824175> started learning execution-specs / the python spec and tests. still pretty new to this side of ethereum so going through the repo slowly .
if you have any pointers on how to learn this properly (what to read first, what to ignore for now) that would help a lot. not trying to jump into a pr yet, just want to not learn it in a random order

**shubham_5080** 13:58
I understand the architecture of the repo /execution specs now i am reading the docs and contributor Guide .


### 2026-08-14

**holgerd77** 12:47
Hey hey, LLM suggests that this test in v8.1.0 might be wrong:
**test_block_access_lists_eip8282.py::test_bal_builder_request_dequeue[fork_Amsterdam-blockchain_test-carry_over_from_contract-deposit]**

---

tests-glamsterdam-devnet@v8.1.0 — bal_builder_request_dequeue.json, variant carry_over_from_contract-deposit, block 1:

JSON blockAccessList hashes to 0xccc45fa3b2aa3b6a62b7cce12cbaecdce7d47dc9dbd355d6ac0abc3f5687fa93
Block RLP blockAccessListHash is 0x79384e5cd0fc52f4df41d86f6631a8307b3776d3c5a741c73edbc4eaa2f20dab
EthereumJS generates a BAL identical to the JSON (compareBAL ✓); only the header/RLP field is wrong
Other five variants in the same file are consistent
Suggested upstream fix: re-export block 1 for that variant so blockAccessListHash, block hash, and RLP match keccak256(JSON BAL).

**shubham_5080** 13:42
<@547171287831805972>  <@830368514225340436> I Would like to join the STEEL server .

**barnabasbusa** 13:58
are you a protocol or l2 dev?

**shubham_5080** 14:04
neither really — cs student, gsoc 2026. background is solidity/foundry. started learning execution-specs (python spec + tests) and want to contribute there. not working on an l2

**holgerd77** 17:06
<@755913785620824175> (or other) and another suggestion for a missing case based on this PR we got https://github.com/ethereumjs/ethereumjs-monorepo/pull/4341 (and also on top of v8.1.0:

---

Title: EIP-7928: fixture for BAL storage slot numeric ordering (mixed minimal-length keys)

Problem: Existing BAL opcode tests only use small same-length slots (0x00–0x03). Clients that sort storage keys by byte-prefix on minimal-length representations instead of numeric (32-byte) order can produce wrong blockAccessListHash without failing any current fixture.

Request: Add a blockchain test where a single account accesses slots 0x02 and 0x0100 in one transaction (SSTORE and/or SLOAD), with fixture asserting the full BAL and blockAccessListHash. Reference ordering: 0x02 before 0x0100.

Repro: compare('0x02', '0x0100') returns +1 with prefix-first compare but should return -1.


### 2026-08-16

**spencer_tb** 12:13
Thx! Will take a look tmo 🙂


### 2026-08-17

**spencer_tb** 09:42
PR up for test: https://github.com/ethereum/execution-specs/pull/3382

**spencer_tb** 09:46
This one I think is an ethjs bug, the hash `0x7938...f20dab` is what you get when the slots are sorted numerically,  while `0xccc4...fa93`  looks like it comes from sorting them lexicographically. So I think there is a bug in the slot ordering on the ethjs side

**spencer_tb** 09:50
will dm you later 🙂 !

**holgerd77** 10:59
Yes, we actually *had* a bug, but we have fixed and I have run an AI-simulated integration of your new test PR which got a confirmation. So seems we are on the same page and your new test vector also seems correct!


### 2026-08-18

**shubham_5080** 11:06
hey <@755913785620824175> , started learning eels / eest from the early forks
while reading frontier fork.py i noticed this TODO on get_last_256_block_hashes:
# TODO: This function has not been tested rigorously

from what i can tell it still looks untested as a helper (eest blockhash tests go through t8n, not this function). would it be useful if i added unit tests for the empty / 1 / 255 / 256 / 257 block cases, hash order, and the most recent hash?
just checking before i start so i don't duplicate work


### 2026-08-19

**shubham_5080** 14:11
<@755913785620824175> <@830368514225340436> 
opened a pr for that get_last_256_block_hashes todo: https://github.com/ethereum/execution-specs/pull/3397

**gurukamath** 15:26
Thank you. Will take a look


### 2026-08-26

**spencer_tb** 11:34
🧪  `glamsterdam-devnet@v8.1.2`

EELS branch: [`devnets/glamsterdam/8`](https://github.com/ethereum/execution-specs/tree/devnets/glamsterdam/8)
Release notes: https://github.com/ethereum/execution-specs/releases/tag/tests-glamsterdam-devnet@v8.1.2
Test release tracker: https://github.com/ethereum/execution-specs/issues/3452

**New in v8.1.2:**
- EIP-7610, create collision tests removed, clients can drop the storage collision check.
- Fuzzing finds and tests following <@425274498732916736>, for EIP-8037 and EIP-7928.


### 2026-08-27

**danceratopz** 10:31
🦓 New mainnet test release: `tests@v20.0.2` - https://github.com/ethereum/execution-specs/releases/tag/tests@v20.0.2

**Fusaka only; up to Osaka/BPO2!** This is a [`Z` patch bump](https://steel.ethereum.foundation/docs/execution-specs/running_tests/releases/#versioning-scheme): no consensus changes, one breaking fixture format change.

🚨 Breaking for [`consume-enginex`](https://steel.ethereum.foundation/docs/execution-specs/running_tests/running/#enginex) users ([#3390](https://github.com/ethereum/execution-specs/pull/3390)): Please update framework & fixtures in unison.

🗑️ Removed:
- EIP-7610 create collision tests ([#3417](https://github.com/ethereum/execution-specs/pull/3417)).

🆕 New:
- Dynamic-destination JUMP/JUMPI invalid-target ([#3153](https://github.com/ethereum/execution-specs/pull/3153)), EIP-2681 max-nonce regression ([#3226](https://github.com/ethereum/execution-specs/pull/3226)), and EIP-7702 coverage for precompile calls from delegated frames and authority storage surviving delegation clears ([#3420](https://github.com/ethereum/execution-specs/pull/3420), [#3421](https://github.com/ethereum/execution-specs/pull/3421)) <@425274498732916736>.
- Expanded create collision tests (~2,550 fixtures, [#3425](https://github.com/ethereum/execution-specs/pull/3425)) <@755913785620824175>, <@508125616940515329>, <@547171287831805972>.

🔧 Changed:
- ~2,700 existing fixtures re-fund test accounts with balances capped below `2^128` wei ([#3227](https://github.com/ethereum/execution-specs/pull/3227), [#3230](https://github.com/ethereum/execution-specs/pull/3230)) <@427491045308235776>, and the modified withdrawal/consolidation contract tests now verify requests via the block header ([#3235](https://github.com/ethereum/execution-specs/pull/3235)) <@774033563732541451>.

PTAL at the [v20.0.2 release notes](https://github.com/ethereum/execution-specs/releases/tag/tests@v20.0.2). As always, please ping if there are issues!


### 2026-08-30

**shubham_5080** 14:31
<@755913785620824175><@830368514225340436>  
Hey — opened a PR for the stale coinbase/precompile issue:
#3462 — Frontier test: each enabled precompile as block coinbase / fee recipient, then call that address
Closes #1669 (pattern same as Shanghai test_withdrawing_to_precompiles)
Filled locally: Frontier → Amsterdam, 221 passed
https://github.com/ethereum/execution-specs/pull/3462


### 2026-08-31

**spencer_tb** 18:55
🧪  `glamsterdam-devnet@v8.1.3`: https://github.com/ethereum/execution-specs/releases/tag/tests-glamsterdam-devnet@v8.1.3

**Note:** Coverage and fixture exception mapping fixes only!

EELS branch: [`devnets/glamsterdam/8`](https://github.com/ethereum/execution-specs/tree/devnets/glamsterdam/8)
Release notes: https://github.com/ethereum/execution-specs/releases/tag/tests-glamsterdam-devnet@v8.1.3
Test release tracker: https://github.com/ethereum/execution-specs/issues/3479


### 2026-09-01

**shubham_5080** 12:29
Found a small TODO in eip7928 spec.py — MAX_CODE_SIZE is hardcoded to 24 KiB
but Amsterdam (EIP-7954) is 64 KiB. Constant isn’t used yet.

Worth a cleanup PR, or should I add a BAL + max code size test instead?

**m0_ox** 12:33
Thanks for raising. I'm cleaning up this file as of yesterday and saw this too. A EIP-7954 max code test is a BAL + max code test for Amsterdam so I think we are good. If you see any missing coverage a PR is always welcome though!

**shubham_5080** 12:35
Got it, thanks Felipe! I’ll leave spec.py to you then.

**m0_ox** 12:37
Thanks for flagging 👌🏽


### 2026-09-03

**shubham_5080** 12:03
<@755913785620824175> <@796570016966770688> <@547171287831805972> 
Looking at #3225 scenario 5 (7708 × BAL orthogonality).
We already have test_transfer_logs_and_bal_balance_changes.
Would a follow-up asserting SYSTEM_ADDRESS is absent from BAL
on a plain Transfer log be useful, or is that already covered elsewhere?

**spencer_tb** 15:43
🧪  `glamsterdam-devnet@v8.1.4`: https://github.com/ethereum/execution-specs/releases/tag/tests-glamsterdam-devnet@v8.1.4

**Note:** this release contains a consenus breaking spec change for EIP-8037!

EELS branch: [`devnets/glamsterdam/8`](https://github.com/ethereum/execution-specs/tree/devnets/glamsterdam/8)
Release notes: https://github.com/ethereum/execution-specs/releases/tag/tests-glamsterdam-devnet@v8.1.4
Test release tracker: https://github.com/ethereum/execution-specs/issues/3518

**New in v8.1.4:**
- EIP-8037: successful child merges now use reservoir credit to repay the parent's outstanding state-gas spill into `gas_left`.
- EIP-8037: expanded cross-frame coverage across nested frames, call and create opcodes, delegation spills, funded reservoirs, execution reuse, and settlement.
- Additional EIP-7928, EIP-6110, transaction RLP, precompile coinbase, and withdrawal coverage.

**spencer_tb** 15:50
I think adding `Spec7708.SYSTEM_ADDRESS: None,` to the this test: `test_block_access_lists_eip7708.py` would be the best place 🙂


### 2026-09-05

**shubham_5080** 16:15
Hi <@755913785620824175> — while reading the Amsterdam eip2780_reduce_intrinsic_tx_gas tests I saw several related EIPs involved. Is detailed knowledge of all of them required to contribute well, or is it fine to learn each EIP as needed for the tests/PRs I’m working on?


### 2026-09-08

**shubham_5080** 04:19
https://github.com/ethereum/execution-specs/pull/3545

**shubham_5080** 04:29
Hey — looking at `tests/amsterdam/eip7928_block_level_access_lists/test_block_access_lists_eip7702.py::test_bal_7702_delegated_create`.

It's skipped with:
`TODO[EIP-8037]: Balance calculation needs update for two-dimensional gas`

Quick check: is unskipping this (rewriting Alice's post-gas balance for EIP-8037 / EIP-2780) still wanted, or is it intentionally parked?
Happy to take it if useful — otherwise I'll pick something else.


### 2026-09-10

**spencer_tb** 11:42
Hey, thanks for the contributions so far! I don't really have the bandwidth to communicate here. Please feel free to keep creating PRs and we will review them with feedback if appropriate! Learning about the EIPs before adding tests is definitely recommended, although token maxxing with AI could always find something 😅


### 2026-09-11

**shubham_5080** 08:45
<@755913785620824175> <@796570016966770688> <@547171287831805972> 
There are many TODO's in repo , So i started working on them and open pr's .


### 2026-09-16

**shubham_5080** 07:18
picking up the ported_static EIP-8037 gas-limit TODO (`amsterdam_skip_list` / ~3452 failing cases). starting with `stRefundTest` and shipping in small PRs. lmk if someone’s already on it

**spencer_tb** 11:45
This is already done or we have a PR for it. 🙂


### 2026-09-23

**spencer_tb** 11:37
🐻‍❄️ `tests@v21.0.0`: https://github.com/ethereum/execution-specs/releases/tag/tests@v21.0.0

Our first mainnet fixture release to include Amsterdam, targeting the Glamsterdam upgrade on Sepolia (_6 October 2026 at 13:53:36 UTC_), following our first full in depth review across all 15 Glamsterdam EL EIPs.

Test release tracker: https://github.com/ethereum/execution-specs/issues/3217
We are using this EELS branch for reference: `forks/amsterdam`
PTAL at the release notes and tracker for the full scope!

**What’s included:**
This release contains a net increase of 828 unique parameterised test cases in the Amsterdam suites compared with `v8.1.4`, from 3,996 to 4,824 (about 21% increase). 
- Expanded coverage for gas boundaries, refunds, authorization rollback, contract creation, SELFDESTRUCT, BALs, system contracts and fork transitions.
- All remaining skipped Amsterdam ported static tests are now enabled.
- Fixes BAL test expectations compared to the last glamserdam devnet release.
- EIP-8037 now caps total transaction gas at `2^32 - 1`, including the state gas reservoir.


### 2026-09-24

**m0_ox** 00:19
FOCIL `v0.3.0` release: https://github.com/ethereum/execution-specs/releases/tag/tests-focil-devnet%40v0.3.0.

This includes some fixes from `v0.2.0` but also was rebased on latest `forks/amsterdam` which prompted a small change to a test, hence `v0.3.0` instead of `v0.2.1`.


### 2026-09-26

**shubham_5080** 10:14
hey — opened a small EIP-7928 coverage PR for a gap in the BAL builder checklist:

same-index path where a later unit rewrites an account without changing nonce/code (hits add_nonce_change keep + add_code_change replace)
#3654

happy for any review when you have a moment 🙏


### 2026-10-06

**shubham_5080** 09:16
Thanks Louis for merging #3606! 🙏 I saw the EIP-8279 tracker (#3695) has no testing owner yet. Since I've been working on BAL tests (#3654), I'd love to take ownership of the EIP-8279 test suite, starting with the complexity assessment and test cases. Would that be okay? Happy to work alongside nerolation's spec PR #3351.

**sahil.sojitra** 11:53
block access list not validated in stateless execution


## Thread: @Barnabas @parithosh I would like to


### 2026-04-22

**barnabasbusa** 09:10
all of our nodes timeout right now with this call. <@372731338031366165> can you maybe assist with this?

**barnabasbusa** 09:12
looks like an erpc timeout issue btw, if you are looking

**barnabasbusa** 09:13
so we might need to hit the node directly.

**ahamlat** 09:48
I was expecting that as the output I have with besu is really huge (~643GiB). I would like to understand if it is an issue or other clients have similar output size.

**barnabasbusa** 09:54
oh lmao, 600+ GB as a trace?? 

When I thought big, I thought you meant like 50MB 😂

**barnabasbusa** 09:55
<@84562395988508672> <@181594452228308992> maybe can also help with this one

**savid** 10:03
we got a reth and erigon node might be able to get it off. will have a crack later and let you know

**savid** 10:04
also maybe a geth one

**ahamlat** 10:14
debug_traceBlock is pretty heavy on outputs especially when memory tracing is enabled.

**savid** 10:46
reth no chance it oom's. just trying erigon now

**savid** 11:00
erigon also OOM (these are 128gb ram nodes btw)

**ahamlat** 11:31
Thanks <@181594452228308992>, this confirms what I saw with besu, it was possible to do it with besu because we've implemented streaming debug trace blocks.

**parithosh** 11:41
nice test case for chase <:crazycry:932693133546889216>

**mysticryuujin** 11:49
Chase plans to do nothing, Chase has brought up OOMs in debugs for years lol

Erigon is or was capable of streaming, Nethermind is also capable of streaming, beyond that I can't make 600GB smaller lol

**mysticryuujin** 11:54
Here's a 5 year old geth issue

https://github.com/ethereum/go-ethereum/issues/22244

**ahamlat** 11:56
If erigon supports streaming, there shouldn't be an OOM error on this block

**mysticryuujin** 11:58
I can check on that, but 99.999% of RPC endpoints are not direct connections to nodes, they're some kinda proxy that may or may not also stream.

Erigon used to stream, I know that for sure, I assume it still can if it's direct.

**ahamlat** 12:05
What I'm trying to understand is how big can be an output from debug_traceBlock, and I got lucky with that block as it is really big. With block gas limit increase, this will get even bigger, there some interesting suggestions to reduce the trace size : https://github.com/ethereum/execution-apis/pull/762#discussion_r3043703653
https://github.com/ethereum/execution-apis/pull/762#discussion_r3059867903

**mysticryuujin** 12:10
Erigon may have disabled streaming by default, cuz they used to break and return invalid JSON when there was a panic/crash/whatever

We have acknowledged that the method isn't perfect and there are issues, but these are issues that have existed for like 10 years at this point.

If we have to go completely back to the drawing board and re-architect the opcode tracer then once again perfection will be the enemy of progress, and for the 87th time the effort to standardization of the method will fail.

**mysticryuujin** 12:13
The gas limit isn't even the problem, there are individual transactions, like the one linked in the geth issue that are also ridiculous

https://etherscan.io/tx/0xd80a10106f2a8fb76cf6db6b9f7a64f08257b4952c94c888e1ac41ceb80733c9

**mysticryuujin** 12:33
fwiw I just sat down to check, Erigon does stream `< Transfer-Encoding: chunked` and does not OOM and is documented via the flag `--rpc.streaming.disable`

**mysticryuujin** 12:35
haha it didn't OOM but it did produce invalid JSON:
`jq: parse error: Unfinished JSON term at EOF at line 1, column -1578612014`

**mysticryuujin** 12:37
hmmm maybe it did OOM

**mysticryuujin** 12:37
odd

**mysticryuujin** 12:38
<@745384946310578317> for awareness

**savid** 12:54
i got about 2.5gb output then memory spikes and oom

**mysticryuujin** 13:00
I don't have a Nethermind archive node to test with

**mysticryuujin** 13:00
Reth does not support streaming

**mysticryuujin** 13:02
afaik geth doesn't support streaming either, unless you debug to a file?

**mysticryuujin** 13:03
But geth doesn't OOM, it times out with `execution timeout` at least lol

**ahamlat** 14:19
> But geth doesn't OOM, it times out with execution timeout at least lol
That's interesting, we had to introduce a new timeout defaulted to 10 minutes to address these cases.

**mysticryuujin** 14:21
I could try exporting the geth trace to a file via `debug_standardTraceBlockToFile` would that help with your comparison? I could host it on Google Drive or something lol

**mysticryuujin** 14:22
If you actually need it, and it's not just a curiosity 😆

**mysticryuujin** 14:23
I think the output of that method is slightly different though so it would be hard to compare anyway

**ahamlat** 14:24
I wanted to check if it is not an error from besu side, at least on size output, so I think it will help if you can dump it to disk. Comparing two files of 600 GiB seems not simple so I need to think about it. Maybe first step is just if you can dump it to file

**mysticryuujin** 14:25
Actually, I think I can get a trace from Nethermind from the guys at QuickNode, lemme see if they'll do it lol do you just wanna know its output size?

**ahamlat** 14:25
yes, exactly

**mysticryuujin** 14:27
Ok I'll get back to you as soon as I get a number

**mysticryuujin** 14:58
Nethermind also has an execution timeout, but if we specify timeout value in the request, we also hit their default 20s json-rpc timeout.

The QuickNode team will test again later today with a node with a longer timeout 😂

**mysticryuujin** 15:32
Nethermind also cannot generate the trace, it also will OOM an internal process, the node itself doesn't OOM but it'll return:

```
{"jsonrpc":"2.0","error":{"code":-32603,"message":"Internal error","data":"System.OutOfMemoryException: Exception of type 'System.OutOfMemoryException' was thrown.\n   at Nethermind.Core.Extensions.SpanExtensions.ToHexViaLookup(
...
```

**canepat** 16:48
i've opened this: https://github.com/erigontech/erigon/issues/20738


### 2026-04-23

**racytech** 10:11
did you get this size with memory enabled?

**racytech** 15:25
so I got 644GB file with enabled memory trace on that block with artex... 7GB gap could be explained with format diff... but I'd like to verify it. Is there any way you can share your file so I can compre them? or vice versa?

**mysticryuujin** 17:47
https://github.com/erigontech/erigon/pull/20754
"690GB"


### 2026-04-24

**racytech** 06:57
okay.... sharing file was a very bad idea... may be we can count lines? and then pick 5-10 random lines and verify against each other? if its okay? I have 5270904 lines total

**ahamlat** 07:23
<@372731338031366165> if I understand correctly, you were able to have the size of the output, 690 GiB, correct ?

**ahamlat** 07:24
Ok interesting, so this is a legit use case, which client have you used to get the response ?

**ahamlat** 07:34
I recommend to not use jq as it can affect your testing environment. It gets OOM killed even with smaller json outputs.
```
[214768.325661] Out of memory: Killed process 28957 (jq) total-vm:20703436kB, anon-rss:20430816kB, file-rss:1768kB, shmem-rss:0kB, UID:0 pgtables:40560kB
```

**ahamlat** 07:41
With this block, even with an excellent network throughput, 80 Gbps to simplify (i.e 10 GiB/s), it will take more than 60 seconds to stream the response. This changes the way we design timeouts on RPC load. We had to create a specific timeout for this case (debugTraceBlock)

**racytech** 07:50
there is no client..., I generated that with the execution engine I've been working on https://github.com/racytech/artex... testing it as much as I can... traces on such a big output would help a lot

**racytech** 07:53
those are samples for lines 1317726, 2635452 3953178 and the last line with the state root
[attachment: trace_samples.txt]

**racytech** 07:56
if it's okay would you verify against besu's whenever possible?

**ahamlat** 07:57
very interesting, a lot of padded zeros

**racytech** 07:58
oh shoot

**racytech** 08:15
those are 32byte memory items, shouldn't be they stay as is? or zeros stripped?

**racytech** 08:23
can you share besu's output for the same 3 lines please?

**ahamlat** 08:47
I don't have the file anymore, and I did it on a besu full node, not an archive node. 
There're still some discrepancies in besu compared to the specs, we're in the process of fixing these : https://github.com/besu-eth/besu/issues/10115

**racytech** 08:51
that's sad, was hoping we can compare outputs, but hey thanks anyways!

**ahamlat** 08:52
I guess we can still compare it on a recent block if you want to double check the implementation.

**racytech** 08:58
that would be great! I have blocks from 24.8M to 24.9M, may be we can pick smaller block that does not generate over 600GB file?

**ahamlat** 09:00
I did a lot of testing and that was the only block that has more than 100 GiB. The second biggest block from what I remember was ~75 GiB with memory enabled. 
Besu can debug trace with full mode blocks from chain height to chain height - 512

**racytech** 09:02
I just realized  you got the 650GB with storage enabled as well? so +storage array and +memory array?

**ahamlat** 09:02
Yes, storage + stack + memory

**racytech** 09:05
okay, I had no storages in my previous run... hmm, strange

**racytech** 09:06
do you think we can run again on 24875093 block? seems like small enough?

**ahamlat** 09:08
That block is ~73730 blocks behind current chain height, I don't have an archive node to run debug trace on it

**racytech** 09:13
and I don't have most recent blocks... so yeah we probably will leave that for some other time

**racytech** 14:39
interesting... with leading zeros trimmed for memory items and storage key/values I got 394GB file, this time with "storages enabled" run


## Thread: Deposit testing with higher gas limits


### 2026-05-04

**jtraglia** 08:20
Regarding raising the gas limit, we need to test a block with more than [`MAX_DEPOSIT_REQUESTS_PER_PAYLOAD`](https://ethspec.tools/#specs/nightly/preset_vars-MAX_DEPOSIT_REQUESTS_PER_PAYLOAD) (8192) deposits. This should be possible with ~193M gas. If an EL client provides a CL client with more deposits than the SSZ limit, it will be unable to decode the message and therefore unable to propose. Also, deposit signature verification is fairly expensive and could be a bottleneck. For more information, see [`eip-6110#security-considerations`](https://eips.ethereum.org/EIPS/eip-6110#security-considerations). cc <@&1460290804898861117>.

**barnabasbusa** 08:46
cc <@808969530608451584> we should have an assertoor test for this


### 2026-05-05

**nflaig** 13:16
<@412614104222531604> <@808969530608451584> need to make sure that the tx have highest priority fee and ideally also get sent to the mempool at the same time to be included in a single payload, although you can sent much more than 8192 to make sure we can fill a block, also this requires batching to work with 193M gas

**pk910** 15:19
looks like having 8200 deposits in a single block effectively kills the network right now
[attachment: image.png]

**parithosh** 15:23
what gas limit is this at?

**pk910** 15:23
200M

**pk910** 15:24
410 deposits fit into a 10M gas tx.   scale it up ;

**pk910** 15:26
this is the spamoor config that breaks a 200M network with 8200 deposits / block:
`https://raw.githubusercontent.com/ethpandaops/spamoor/refs/heads/master/spammer-configs/deposit-contract-batch.yaml`
(import via the UI and run either the top up or new deposit spammer,  it's configured to send 20x10M gas txs with 410 deposits each)

**pk910** 15:51
the sweet spot with the batching contract is at ~193.4M

**parithosh** 16:03
can you toss the full config in diamond as a new scenario too please? 😄

**barnabasbusa** 18:14
so 200M gas is effectively unsafe as of now

**barnabasbusa** 18:15
we gonna need to either increase this limit or have a proper error handling somehow to not allow such overflow

**nflaig** 18:29
do you have an error log, I suspect it's failing the ssz serialization?

**pk910** 19:06
lighthouse throws:
```
May 05 17:43:17.600 WARN  Execution engine call failed                  error: BadResponse("Failed to convert json to execution requests: DecodeError(\"Failed to decode DepositRequest from EL: BytesInvalid(\\\"VariableList of 12300 items exceeds maximum of 8192\\\")\")")
May 05 17:43:17.600 WARN  Error processing HTTP API request             elapsed_ms: 298.338394, status: 400 Bad Request, path: /eth/v3/validator/blocks/40, method: GET
```

geth doesn't show a explicit error,  but that'S kinda expected, no?
I think el clients must keep track of the number of deposits when building blocks, so they skip deposits when the limit is reached

**nflaig** 19:45
yes, this breaks liveness, same error will happen with any CL client and the EL is completely unaware and keeps building these invalid payloads, we need to fix this one way or the other, either increase CL limit further or have the EL limit the amount of deposit txs they pack per payload. This is not very likely to happen in practice but a wealthy attacker (eg. nation state) could abuse this. Also worth pointing out we should not rely on builders "to safe us" here because an attacker could also trigger the circuit breaker at the same time.


## Thread: EL benchmarking thread CC OP Labs


### 2026-02-04

**jochembrouwer** 14:55
(please join this thread)

**jochembrouwer** 14:55
Benchmark docs from <@850939574217342978> :
https://github.com/ethereum/execution-specs/blob/forks/amsterdam/docs/writing_tests/benchmarks.md

**joshklop** 14:59
Thanks <@508125616940515329>! Will take a look.

**louistsai0402** 15:02
Please let me know if anything unclear 🙏

**jochembrouwer** 15:02
You can likely directly integrate the tests in the OP stack. I'm not super aware of the EVM changes except that it has some additions (and maybe some removals) so you likely have to end up writing extra benchmarks to cover OP stack also


### 2026-02-05

**wilschmor** 19:40
GM! I work with <@467031582146822144> at OP Labs as a PM, excited to work together more on benchmarking 🤝


## Thread: Possible design on state fields in Receipt


### 2026-05-13

**draganrakita** 08:24
Few things.
* `stateGasRefunded` , `cumulativeStateGasRefunded` doesn't make sense to add, as those are internal
* `stateGasCharged` not sure why it is `Charged` and not `Used`
* `regularGasUsed` can be derived from `stateGasCharged` as `gasUsed- stateGasCharged`
* `cumulativeRegularGasUsed` dont see benefit of adding this one as even old field `cumulativeGasUsed` is strange one.

**draganrakita** 08:24
Possible design on state fields in Receipt

**qu0b** 10:27
> stateGasRefunded , cumulativeStateGasRefunded doesn't make sense to add, as those are internal

Isn't the point of a debug RPC endpoint to expose internal information? I see that one could argue that we should move this to the tracer, but thats even more implementation work I would assume.

> stateGasCharged not sure why it is Charged and not Used

I wanted to separate the terms to make it clear if gas was actually used vs refunded, maybe it makes sense to simplify this, but we need some distiction so that it is easy to consume.

> regularGasUsed can be derived from stateGasCharged as gasUsed- stateGasCharged

From a implementation perspective I agree with you, but from a API consumer perspective I do not, it should be easy for someone to consume and not need this extra context on how to derive each value. 

> cumulativeRegularGasUsed dont see benefit of adding this one as even old field cumulativeGasUsed is strange one.

fine with me to remove the cumulative values

**qu0b** 10:27
I've updated and simplified the PR a bit given your feedback

**qu0b** 10:30
I'm still on the fence with `regularGasUsed` I think we should keep it

**qu0b** 10:39
cc <@372731338031366165>

**draganrakita** 11:01
`stateGasRefunded ` is really fully internal to evm execution, not even sure what should we expose here, and any value would not make sense. It refund stuff that happened in same tx. In comparison regular refund adds additional "free" gas to the execution and in whole make it cheaper.

