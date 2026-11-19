# #eof-testing

Eth R&D Discord, category: Testing. Source: github.com/ethereum/eth-rnd-archive.


### 2024-06-18

**barnabasbusa** 10:41
On the last eof call the consensus was to try to roll out eof devnet on top of pectra. 

Could EL client teams please confirm which branches we should be using to test EOF-devnet-0? 
What would be the way to activate EOF on geth/besu/nethermind?

**barnabasbusa** 11:39
<@827653956955406406> <@403707149043105803> 
<@360491619402776577> 
<@758579010027782144> <@628018527470616606> 
<@877270907314372629> <@519796549279023105>

**closer__** 11:42
cc <@429719902363058177>

**draganrakita** 11:44
Basu and reth and closest to having functional devnet. For other teams this is still wip.

**barnabasbusa** 11:46
reth uses the geth style genesis.json for initalizing a network. What value do you use to trigger EOF ?

**draganrakita** 11:46
It is currently set for Prague, but in next days would introduce PragueEOF to saparate it from devnet-1

**barnabasbusa** 11:46
ok

**barnabasbusa** 11:48
something like this then? 
```
... 
"shanghaiTime": 0,
"cancunTime": 0,
"pragueTime": (infinity),
"pragueEOFTime": <configured>
...
```

**draganrakita** 12:12
In Reth, Enabling PragueEOF will enable Prague and all other EIPs. Linking discussion for making EOF use EIPs on top of devnet-1: https://discord.com/channels/595666850260713488/892088344438255616/1250412102288408577

**parithosh** 12:16
While we have you here, also respond to the prague discussion as well: https://discord.com/channels/595666850260713488/892088344438255616/1252277408044683294

**barnabasbusa** 12:23
so if we wanna enable `pragueEOFTime` then it must match `pragueTime` ?

**barnabasbusa** 12:24
<@360491619402776577> could you add support to the same flag name in geth then ?

**barnabasbusa** 12:24
<@814151075601973278> could you please add support to the same flag in erigon?

**_shemnon** 12:45
Besu doesn't have to have the "PragueTime" entry if the "PragueEOFTime" entry exists.  The presence of the "PragueEOFTime" entry implies that all prior forks not enumerated are enabled at that time, and Prague is prior to PragueEOF.

**barnabasbusa** 12:52
I would like to keep is as uniform as possible, so will most likely use the same format for besu / geth genesis

**barnabasbusa** 12:52
btw when will besu be able ot read geth style genesis.json? 😄

**_shemnon** 13:00
There are differences with Geth style genesis.  We are close, but we haven't taken it as a requirement to read Geth's genesis.

**barnabasbusa** 13:03
its not a requirement, it would be a nice to have going forward

**matt.nelson** 13:25
Noted

**mariusvanderwijden** 14:45
I just realized that we need to upstream a bunch of pectra stuff first, will try to get that done within the next week or so and then provide a version with `pragueEOFTime`

**marekm3498** 15:34
cc: <@1011612262743679036> 😉


### 2024-06-19

**akagi201** 11:49
Is there any existing eof parse tool to parse EOF bytecodes?

**mariusvanderwijden** 11:58
I built eofparse: https://github.com/ethereum/go-ethereum/pull/29518/files#diff-7c19992b09d1bcf0442a05c4c84784ef02f569b26dc897152f99ea157667f0f2R85

**_shemnon** 14:30
Besu has a pretty printer in it's main line - https://github.com/hyperledger/besu -- `evmtool prettyprint <bytecode>`

**_shemnon** 16:13
Here's Besu's PR for `CancunEOFTime` -  https://github.com/hyperledger/besu/pull/7227 - branch is https://github.com/shemnon/besu/tree/eof/cancunEOF-fork

**draganrakita** 16:39
In revm it prints both EOF (if it starts with xEF) or legacy if not. 
It is called from revm repo with `cargo run -p revme bytecode 0xEF00123`


### 2024-06-20

**barnabasbusa** 08:04
<@403707149043105803> would you need prague and praugeEOF be activated at the same time?

**barnabasbusa** 09:39
I thought we discussed yesterday on the call that we not going to pursue `cancunEOFTime`.

**_shemnon** 13:29
PragueEOF can be different.  If we are going Cancun->PragueEOF you can just set those two, but besu supports PragueEOF as a distinct fork.

**_shemnon** 13:31
I thought long term yes, btut short term it was a nice to have?  Either way, CancunEOFTime is cancun+EOF, and would succeed to PragueEOFTime.  With that PR both EOF variants are supported so we can do whatever we need.

**barnabasbusa** 13:34
would nethermind be able to do this kind of trick too?

**barnabasbusa** 13:34
I’m happy to add the cancunEOFTime to our ethereum genesis generator too, as long as we have at least one other EL that will support it.

**barnabasbusa** 13:34
current version of ethereum package now support pragueEOFTime

**draganrakita** 13:46
I would just go with `PragueEOF` and not complicate things

**barnabasbusa** 14:43
One liner to get up and running with eof 

`kurtosis run github.com/ethpandaops/ethereum-package --args-file https://raw.githubusercontent.com/ethpandaops/ethereum-package/main/.github/tests/eof.yaml`

**marioevz** 15:35
<@403707149043105803> <@907931206081990666> <@275684146658148352> <@425274498732916736> PR https://github.com/ethereum/execution-spec-tests/pull/631 is now merged, so no need to use `max_stack_height`  anymore (most of the time).

There's also now a `Container.Code` shortcut to create a container with a single code section, which is what we use most of the time I think.

**marioevz** 22:24
New EIP-7692 execution-spec-tests release: https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692%40v1.0.4


### 2024-06-21

**barnabasbusa** 12:42
https://notes.ethereum.org/@ethpandaops/eof-devnet-0

**_shemnon** 15:07
I was getting formatting errors.  Switching to the raw url launched it for me: 
`kurtosis run github.com/ethpandaops/ethereum-package --args-file https://raw.githubusercontent.com/ethpandaops/ethereum-package/main/.github/tests/eof.yaml`

**barnabasbusa** 15:07
ah indeed its supposed to be the raw url my bad

**barnabasbusa** 15:08
or you can use a local file of course

**_shemnon** 22:06
evmone-eofparse does not have a way to signal that the input is initcode.  Should `eof_test.py` be rewritten to do the testing via a fixture diretly, or should we figure out a way to signal initcode mode to the big-eof era validation fuzzer?

**_shemnon** 22:27
Could we infer it by the first use of EOFCREATE or RETURNCONTRACT?


### 2024-06-24

**mariusvanderwijden** 07:42
I'm getting a bad state root on all tests, even those where no new contract is deployed or anything is sstored. I think it may have something to do with Prague. e.g.
```
{"pc":0,"op":227,"gas":"0x984468","gasCost":"0x5","memSize":0,"stack":[],"depth":1,"refund":0,"opName":"CALLF"}
{"pc":0,"op":229,"gas":"0x984463","gasCost":"0x5","memSize":0,"stack":[],"depth":1,"refund":0,"opName":"JUMPF"}
{"pc":1,"op":0,"gas":"0x98445e","gasCost":"0x0","memSize":0,"stack":[],"depth":1,"refund":0,"opName":"STOP"}
{"output":"","gasUsed":"0xa"}
{"stateRoot": "0x124b6e6d3e1975f17437a976a784640e9ad325ec0ff048942966946745713c3e"}
[
  {
    "name": "tests/prague/eip7692_eof_v1/eip6206_jumpf/test_jumpf_execution.py::test_jumpf_backward[fork_CancunEIP7692-state_test]",
    "pass": false,
    "stateRoot": "0x124b6e6d3e1975f17437a976a784640e9ad325ec0ff048942966946745713c3e",
    "fork": "Prague",
    "error": "post state root mismatch: got 124b6e6d3e1975f17437a976a784640e9ad325ec0ff048942966946745713c3e, want 609970c0fcc7f76a0f97d4e07c6c904896c12e15352c3c46e50bed4ca3a2a3bc"
  }
]
```
I believe we're never calling ProcessParentBlockHash in statetests and I wonder if other clients do it differently? And if so, which value they use

**mariusvanderwijden** 08:33
Are you guys deploying the history storage code in state tests?

**mariusvanderwijden** 08:35
<@425274498732916736>

**mariusvanderwijden** 09:29
This is my state dump
[attachment: message.txt]

**mariusvanderwijden** 09:29
cc <@403707149043105803>

**chfast** 13:56
<@360491619402776577> 

1. I don't know what `ProcessParentBlockHash` is so probably I'm not doing it.
2. Can it be just the gas difference?
3. The same tests should be in Blockchain form where you have the expected post state.

**mariusvanderwijden** 13:57
It writes the parent block hash to the database

**mariusvanderwijden** 13:57
Its https://eips.ethereum.org/EIPS/eip-7709

**chfast** 13:59
Ok, so this may be it. These tests use config "Shanghai+EOF" so no other Prague EIPs.

**mariusvanderwijden** 14:00
Ah the beaconRootsAddress is set in the blockchain tests, but not in my output

**mariusvanderwijden** 14:00
Thanks for the tip with the blockchain tests!

**chfast** 14:03
As I said, we should have single test format 😉

**chfast** 14:05
BTW, the 7709 still (?) don't have the system part... will it get it?

**mariusvanderwijden** 14:18
I really don't understand whats happening. In the blockchain test the following is set: 
```
"0x000f3df6d732807ef1319fb7b8bb8522d0beac02": {
                "nonce": "0x01",
                "balance": "0x00",
                "code": "0x3373fffffffffffffffffffffffffffffffffffffffe14604d57602036146024575f5ffd5b5f35801560495762001fff810690815414603c575f5ffd5b62001fff01545f5260205ff35b5f5ffd5b62001fff42064281555f359062001fff015500",
                "storage": {
                    "0x03e8": "0x03e8"
                }
            },

```

**mariusvanderwijden** 14:18
Which is the 4788 beacon root contract with the correct code, but the storage is set to 1000... why?

**mariusvanderwijden** 14:19
ParentBeaconBlock is 0x0 both for this and the genesis block

**mariusvanderwijden** 14:19
<@892053833121923094>

**mariusvanderwijden** 14:22
When I try to run the blocktest, I error even earlier: 
```
cution/jumpf_backward.json 
INFO [06-24|16:21:25.403] Persisted trie from memory database      nodes=4 size=573.00B time="5.8µs" gcnodes=0 gcsize=0.00B gctime=0s livenodes=0 livesize=0.00B
test tests/prague/eip7692_eof_v1/eip6206_jumpf/test_jumpf_execution.py::test_jumpf_backward[fork_CancunEIP7692-blockchain_test]: genesis block hash doesn't match test: computed=8c2428746f69, test=b58a08819f02
```

**mariusvanderwijden** 14:27
Ahh I think the genesis error is because evmone doesn't have the empty Requests Hash

**marioevz** 14:32
EOF tests are still on top of Cancun

**mariusvanderwijden** 14:34
But that still doesn't explain the weird thing stored in beaconroot contract

**marioevz** 14:34
Although, it would be relatively simple to enable on top of Prague by just adding the empty requests hash on top of  Cancun's output I think

**marioevz** 14:35
Timestamp of the previous block I think, if we don't specify anything to the `parentBeaconBlockRoot` field, it stores zero, but the timestamp is non-zero regardless

**mariusvanderwijden** 14:36
Ahh now I get it

**_shemnon** 15:22
Besu's T8n does in prague, evmone doesn't.  We get different state roots for the state tests, That opens the question, should state-tests's update block hash?  Won't they need a parentHash field in the env section now?  And should we rely on a "standard" parent and beacon root unless we are explicitly testing those features?

**_shemnon** 15:23
The old testing code used the hashes of the block numbers for BLOCKHASH.

**mariusvanderwijden** 15:29
I'm still getting a state root mismatch even though it _looks_ the same too me
[attachment: message.txt]

**mariusvanderwijden** 15:30
It does work with the blockchain tests now

**mariusvanderwijden** 15:30
The state test doesn't work yet for me though

**_shemnon** 15:39
The sate-test is missing the beacon root in it's hash state: 0x609970c0fcc7f76a0f97d4e07c6c904896c12e15352c3c46e50bed4ca3a2a3bc
```
{
 "0x0000000000000000000000000000000000001000": {
  "code": "0xef000101000c020003000a0001000304000000008000020000000000000000e3000261201560015500e4e50001",
  "storage": {
   "0x1": "0x2015"
  },
  "balance": "0x0",
  "nonce": "0x1"
 },
 "0x2adc25665018aa1fe0e6bc666dac8fc2697ff9ba": {
  "balance": "0x1f97d"
 },
 "0xa94f5374fce5edbc8e2a8697c15331677e6ebf0b": {
  "balance": "0x3635c9adc5de996b0a",
  "nonce": "0x1"
 },
}
```

**_shemnon** 15:40
So for cancun state-tests
* Should we add beacon root? (this is after the TX)
and for Prague state-tests
* Should we add block-hash? (this is before the TX, and may impact BLOCKHASH operation)

**_shemnon** 15:41
Or for both, do we do neither operation as state-tests are testing a single sub-block transition.  Blockhash needs to be set up in prestate or the parents are zero, and only changes from the TX are considered.

**_shemnon** 15:42
That cancun tests are not adding beacon root leads me to the "no system tx" path.

**_shemnon** 15:58
<@892053833121923094> ^^^ - What should a T8n and state tests tool that properly handles Prague do?

**chfast** 16:11
<@425343240212971521> has added an option to export evmone's EOF validation tests: https://github.com/ethereum/execution-spec-tests/pull/646

Is this something EEST want's to receive?

**marioevz** 16:30
We need this to generate the blockchain tests, sadly, if we were only generating state tests with t8n then it would be ok, but I think the blockchain tests are just as important.

Ideally we should have two different tools for each operation.

**marioevz** 16:30
If t8n doesn't do both of these operations for us, then all blockchain tests will be incorrect

**marioevz** 16:31
We have no way of appending something into the state before or after execution of the transactions by the t8n

**_shemnon** 16:38
To clarify, state-tests 
* Should or should not process the parent block hash prior to the tx
* Should or should not process the beacon root update after the tx?

**marioevz** 16:40
Ideally they should not, **but** we have no way of doing this now, so for the time being both t8n and the state tests will need to have both operations

**_shemnon** 16:41
Ok, I'll bring Besu's tools in line today.  We may need to re-state state tests for cancun as I don't think they were doing beacon root update (which adds the timestamp even if root hash is zeros)

**marioevz** 16:44
We should aim to have `t8n-blockchain` + `t8n-state` in the long term:
- `t8n-blockchain`: applies multiple transactions and extra block logic including system-txs
- `t8n-state`: applies a single tx and nothing else (might redirect priority fees to a default coinbase)

**_shemnon** 16:46
long term as in when we start flipping prague testnets?  What about devnet-1 and devnet-2?

**marioevz** 16:47
The thing is I don't think there is that much added benefit to have this ready for devnet-1

**gumb00** 18:01
<@892053833121923094> how is `max_stack_height` calculated by `Bytecode` exactly?

**gumb00** 18:01
I think it cannot handle any code with jumps correctly at all?

**gumb00** 18:01
it seems it just assumes that code is linear

**marioevz** 18:04
Yes that is correct, it's calculated when two opcodes are added together with this code:
https://github.com/ethereum/execution-spec-tests/blob/ffdfc6315d7d6fbede06e287ae52877688b0a29d/src/ethereum_test_tools/vm/opcode.py#L155

**gumb00** 18:04
okay

**gumb00** 18:28
I think test fixtures should have an "initcode" flag and eofparse should have an input flag. 
(I don't know much about `eof_test.py` yet)


### 2024-06-25

**marioevz** 00:58
I think it's a good idea, would you like to prototype this in evmone? it's a very simple change in execution-spec-tests

**marioevz** 01:33
Here's the branch that adds this flag: https://github.com/ethereum/execution-spec-tests/tree/eof-test-initcode-flag

You can add it to any `eof_test` as:
```python
def test_eof(eof_test: EOFTestFiller, ...):
    ...
    eof_test(data=container, initcode=True)
```
And in the output JSON you should see the `initcode` field in each vector.

**barnabasbusa** 08:44
<@360491619402776577> how is EOF branch coming?

**mariusvanderwijden** 08:54
The thing is that the test vectors are built on cancun while we aim for prague on the devnet. So I've been trying to make the unit tests pass first (not much sense in starting a devnet that forks almost immediately once anything is deployed).

**gumb00** 10:22
I'm adding a flag to eofparse here https://github.com/ethereum/evmone/pull/934

**gumb00** 10:23
You don't pass the flag to evmone in your branch yet?

**gumb00** 10:23
If you add it I can try with tests in https://github.com/ethereum/execution-spec-tests/pull/647

**racytech** 12:21
Hashes in EOF blocks in `blockchain_tests` were calculated without `requests` correct?

**mariusvanderwijden** 12:55
<@403707149043105803> weird question, but could you trace `fixtures/blockchain_tests/prague/eip7692_eof_v1/eip7069_extcall/returndataload/returndataload_handling.json` for me? My gas calculation is off somewhere, but I don't know where

**mariusvanderwijden** 12:58
My Trace
[attachment: message.txt]

**mariusvanderwijden** 13:00
I'm missing 1900 gas

**marioevz** 13:29
It definitely should, but I can try to debug it today

**barnabasbusa** 13:33
<@892053833121923094> can we get the eof tests on top of prague? I think thats a blocker now in potential future devnet.

**marioevz** 13:34
The only missing thing is the transition tool, we need one that's ready for EOF+EIP-2935, I think besu was ready for this? <@403707149043105803>

**marioevz** 13:44
Support validating initcode containers i...

**_shemnon** 14:14
Besu produces blocks with EIP-2935 when using Prague or PragueEOF for t8n.  I'm about to merge a CancunEOF PR.

**_shemnon** 14:16
So besu can do both.

**marioevz** 14:16
This should be enough I think, I need to finish devnet-1 fixtures with the rest of the EIPs today, but probably these will not have EOF yet because I don't think I'll have the time to set them up, but I can start working on this after today

**_shemnon** 19:30
A couple of tests have orphan containers.  fix here - https://github.com/ethereum/execution-spec-tests/pull/649


### 2024-06-26

**mariusvanderwijden** 08:22
https://github.com/ethereum/execution-spec-tests/blob/main/tests/prague/eip7692_eof_v1/eip7069_extcall/test_address_space_extension.py
This test produces a contract at 0xffffff... which doesn't work for us, since that is the system contract and we nuke the code when setting up the system account. Could we move that?
```
"0xffffffffffffffffffffffffffffffffffffffff": {
                "nonce": "0x00",
                "balance": "0x00",
                "code": "0xef0001010004020001000904000000008000023060005260206000f3",
                "storage": {}
            }
```
Its for example in `tests/prague/eip7692_eof_v1/eip7069_extcall/test_address_space_extension.py::test_address_space_extension[fork_CancunEIP7692-blockchain_test-target_opcode_EXTSTATICCALL-EOFContract-max_20` 

cc <@892053833121923094>

**mariusvanderwijden** 08:24
Ahh I see, you want to test max 20?

**mariusvanderwijden** 08:30
I think if maybe we would set the nonce on the account, we wouldn't clear it

**mariusvanderwijden** 08:34
yep, changing the nonce to 1 works for me

**pdobacz** 11:48
I noticed Op.DATALOADN might have been off when doing sth else, fix here https://github.com/ethereum/execution-spec-tests/pull/650

**marioevz** 14:08
I think we only need to test the specific byte-length, so I think `0xfffffffffffffffffffffffffffffffffffffff0` would work as well

**marioevz** 14:24
Let's follow the conversation here <@508125616940515329> :

Hey <@275684146658148352>, Jochem is currently running this release: https://github.com/ipsilon/execution-spec-tests/releases/tag/eip7692%40v1.0.4%2Bipsilon_bf37249b 

just wanted to check which other breaking changes on top of v1.0.4 does it contain?

**jochembrouwer** 14:25
FYI: I am only running this on top of Cancun, so I am running Cancun + EOF and nothing else

**jochembrouwer** 14:25
I am rather sure I got something wrong in my test setup though 🙂

**marioevz** 14:25
That sounds like the way they should be run, what errors are you having?

**jochembrouwer** 14:26
No tests are passing 😦 I would assume that some simple EOFs would be passing but they do not

**jochembrouwer** 14:26
But let me get a full report before I claim here that I fail all 🙂

**jochembrouwer** 14:27
Do you have a super simple EOF test name? I can test against that name

**marioevz** 14:27
Are you failing the `state_test`s folder tests or the `eof_tests` tests?

**mariusvanderwijden** 14:28
I am also failing all state_tests, but I pass the blockchain_tests (most of them)

**mariusvanderwijden** 14:28
Try the dupn/swapn tests, those are kinda easy to pass

**jochembrouwer** 14:28
Thanks Marius 🙂

**jochembrouwer** 14:28
I am doing the blockchain tests ATM

**marioevz** 14:28
interesting, what error are you getting on these?

**mariusvanderwijden** 14:29
Invalid stateroot, One thing I noticed is that parentBeaconRoot is not defined in the state_tests but the blockchain tests

**marioevz** 14:30
Also try the tests in `eof_tests` they test the EOF container format and nothing else, they are a different fixture format type

**marioevz** 14:31
parent beacon root logic should not execute in the state test, because the contract for that is not included in the state test `pre`

**mariusvanderwijden** 14:32
Thats what I thought, but the stateroot is the same as the blockchain tests, thus we need to deploy the contract

**jochembrouwer** 14:32
Ok at this point, it is in our testing runner, so will try to fix that 🙂 Thanks all 😄

**marioevz** 14:33
Ah, I think then `evmone` is executing the logic regardless of the contract deployment <@275684146658148352>

**marioevz** 14:33
`evmone-t8n`

**marioevz** 14:34
I'll bring this up in the EOF meeting in a bit

**_shemnon** 14:46
I would prefer it stay at `0xffff...ffff` as it is the very end of the range.  Adding nonce is fine as the accounts did have nonce prior to the `pre.deploy_contract` revisions.  Does `pre.deploy_contract` set nonce to 1?  It should as an early forks started requiring that for all contract deployments.

**_shemnon** 14:47
Is the BLOCKHASH being stored in the blockhash contract?  If run with `prague` besu will generate the block hash, but `CancunEOF` won't.  If you run with `--traces` and the traces are identical, then I expect this is the problem

**marioevz** 14:54
It automatically sets it to one, if needed to be zero, we need to mark the test as a special test since it cannot be run on devnets or testnets (because deploy_contract is an actual contract deployment there and the nonce is equal to one)

**_shemnon** 14:58
Not needed as zero.  After the call I can dig in to see what is happening

**marioevz** 15:50
Initcode flag change PR:
https://github.com/ethereum/execution-spec-tests/pull/651

It contains an example of how the output fixtures will change.
<@403707149043105803> can you give me an approval if you deem the changes ok? thanks

**marioevz** 16:23
PRs for geth and execution-spec-tests to include the `isStateTest` into the t8n environment class:
https://github.com/ethereum/go-ethereum/pull/30074
https://github.com/ethereum/execution-spec-tests/pull/652

on geth's side, it inhibits withdrawals, system operations such as the parent beacon block root contract, mining rewards and the DAO fork operation. In prague we should inhibit all system contracts too

**marioevz** 16:24
<@403707149043105803> <@275684146658148352> <@360491619402776577> <@508125616940515329> <@226589605816696832>


### 2024-06-27

**pdobacz** 04:56
>  https://github.com/ipsilon/execution-spec-tests/releases/tag/eip7692%40v1.0.4%2Bipsilon_bf37249b 
> 
> just wanted to check which other breaking changes on top of v1.0.4 does it contain?
CC <@508125616940515329> just to reiterate from the other channel: it's unlikely you need the ipsilon fork release, go for the  https://github.com/ethereum/execution-spec-tests/releases/ ones first. As per Marios question: it contains the [MAX_INITCODE_SIZE change tests] (https://github.com/ipsilon/eof/pull/125)

**mariusvanderwijden** 08:28
Could someone trace this test for me in a non-geth client? `fixtures/blockchain_tests/prague/eip7692_eof_v1/eip3540_eof_v1/calls/eof_calls_eof_mstore.json`

**mariusvanderwijden** 08:29
Banging my head against some gas mismatches
[attachment: message.txt]

**racytech** 10:15
<@892053833121923094>  can we expect EOF tests on top of Prague? I am not able to run `blockchain_tests` for now, since our eof branch is always merged with main, which contains updates for Prague proposals. So it's a bit problematic to undo some updates without braking stuff.

**_shemnon** 14:32
EXT\*CALL has different return values for success and failure.  PC=28 gets a 1 from the EXTCALL, should be a 0 as it was EXT\*CALL success.  So SSTORE price goes up as it's 0->1 storage rather than 0->0.

**_shemnon** 14:34
If you fill from Besu the blockchain tests have Prague and Cancun system transactions executed.

**_shemnon** 14:35
Best to fill from a `main` branch dev build to get all the bug fixes.

**_shemnon** 14:38
`fill --fork=CancunEIP7692 tests/prague/eip7692_eof_v1 --evm-bin <besu-repo>/build/install/besu/bin/evmtool`

**marioevz** 14:47
What config do we need in besu to run Prague+EOF? I could try to add it today to the eest ci to build with this instead

**_shemnon** 14:52
For compatibility with the fill tests, the "Prague" fork in t8n and reference tests maps internally to the "PragueEOF" fork.  You can also use the "CancunEOF" fork in t8n to get the cancun+EOF.  Besu refernece tests don't have a Prague / no EOF mode.  What other info do you need for config?

**marioevz** 14:53
We would be building the t8n server in the ci, so the minimal build steps would be very nice

**_shemnon** 14:53
docker works?

**marioevz** 14:53
I can try to make it work 🙂

**_shemnon** 14:54
Ok, so prefereably not docker.  Got a file to point me to as a template?


### 2024-06-28

**mariusvanderwijden** 07:41
Ah perfect thanks! Just FYI this is not speccd in the mega-eof spec as far as I can tell

**mariusvanderwijden** 11:56
<@403707149043105803> Sorry but I have another one

**mariusvanderwijden** 11:56
[attachment: message.txt]

**mariusvanderwijden** 11:56
Other than this one, only the eofcreates are currently still failing

**draganrakita** 12:14
Here are revm traces. Diff seems to be around `DATACOPY`
[attachment: message.txt]

**draganrakita** 12:19
If it helps, here is code. You have, base+memory_expansion+cost per copies word. https://github.com/bluealloy/revm/blob/b40e4e3df5a72fbc02b730f93aa3dec4b4a2dbd8/crates/interpreter/src/instructions/data.rs#L60-L73

**mariusvanderwijden** 12:21
fixed thanks

**mariusvanderwijden** 12:21
Issue was I was doing offset+ size not memOffset + size

**mariusvanderwijden** 12:21
Wrong stack argument

**mariusvanderwijden** 13:47
Uh I just stumbled upon a thingy. EOFCreate is the only opcode where the gas cost is dependent on the immediate, which makes it a bit of a pain to implement

**_shemnon** 15:18
Is it depending on the immediate or the size of the container referenced by the immediate? But either way you need to know what container you are using.  Create and memory expansion has memory available, correct?

**chfast** 17:14
We merged all EOF changes in evmone. Now only test updates 🙂

**mariusvanderwijden** 19:43
Its dependent on the size of the container referenced by the immediate

**mariusvanderwijden** 19:43
Yes, mem is available, just not the pc


### 2024-06-30

**michaelamadi** 15:22
i think i've seen this before but want to re-ask. Shouldn't this be false? https://github.com/ethereum/tests/blob/e46e1db503ee2711ad02e1f5b3ea45d43e9cd8cb/EOFTests/efExample/validInvalid.json#L22

**michaelamadi** 15:23
given that data is meant to be 4 bytes but what's available after the code section is only 2 bytes

**gurukamath** 15:38
https://github.com/ethereum/EIPs/blob/master/EIPS/eip-3540.md#eof-version-1-validation-rules

**gurukamath** 15:38
“data body length may be shorter than data_size for a not yet deployed container”

**michaelamadi** 16:18
ah i see thanks. so all test bytecodes are assumed to be undeployed containers, right?

**_shemnon** 22:17
I woudn't trust a test that is not in the EEST repository, they haven't been updated since a few critical spec changes have happened.  A container can be truncated only if it is a subcontainer and it is the target of a RETURNCONTRACT operation.  So top level containers must be full length.


### 2024-07-01

**mariusvanderwijden** 13:36
What happens if they are still truncated after RETURNCONTRACT?

**mariusvanderwijden** 13:36
(see evm channel)

**_shemnon** 15:15
Exceptional abort, same if the whole contract overflows the max contract size. (and in the future, if the data section overflows 64k). last bullet point in RETURNCONTRACT section.


### 2024-07-02

**pdobacz** 12:02
I want to contribute some `execution-spec-tests` to fill gaps in coverage (say, DATACOPY oog errors). Any preferred way to coordinate on this (except letting know in the channel here)?

**_shemnon** 13:54
OOG is one under tested area, gas costing is another.  We will need a new strategy since we are banning gas introspection.  My thought was we do a legacy wrapper around 2 contracts, one is the setup and the teardown (no stack pops, usually just STOP), the other is the setup, the opcode under test, and then the same teardown.  The only difference is the opcode under test from those two.  Then we can use legacy to delta.  We may need to run each leg twice to judge warmed vs cold, or parametrize the addresses.

**chfast** 14:46
gas consumption is reflected in the tx gas cost...

**chfast** 14:47
for me it would be fine to just output gas used in the JSON (easier to detect the difference than state hash mismatch)

**chfast** 14:48
Is https://github.com/ethereum/execution-spec-tests/pull/658 same as https://github.com/ethereum/execution-spec-tests/pull/649 ?

**chfast** 14:49
<@275684146658148352> in https://github.com/ethereum/execution-spec-tests/pull/647 I had to add "initcode" container kind. is this expected?

**_shemnon** 14:51
That does work, but moves the validation out from fill time to become cross-client.

**chfast** 14:53
True. How about being able to assert on the tx gas used in Python?

**chfast** 14:54
(legacy wrapper has the same level of granularity)

**jochembrouwer** 14:54
Gas cost is both in the miner cost (state root) and receipt trie for blockchain tests (just chiming in here 🙂 )

**chfast** 14:56
(in evmone I never used `GAS` for this, I just set the expected gas used by a call).

**chfast** 14:57
Correct. However, we want to put the expected value in the Python test source so it fails during test filling (instead of by running JSON tests in other EVM implementation)

**_shemnon** 14:59
So make the test "bingo" on gas and assert success and gas remaining == 0?

**chfast** 15:03
Something like `state_test(..., expected_gas_used=123)` ?

**chfast** 15:04
Or `r = state_test(...); assert r.gas_used == 123`. Not sure what options are API-wise.

**_shemnon** 15:08
How will that work across forks?  Especially with the impending verkle gaspocalypse impacting many non-target gas costs.

**pdobacz** 15:22
Just note, "gas bingo" and `expected_gas_used` work as long as no EXT*CALL is involved. The 63/64 rule and retained gas stuff makes this approach fall apart

**chfast** 15:26
<@907931206081990666> can you rebase or close? https://github.com/ethereum/execution-spec-tests/pull/658#issuecomment-2203481865

**pdobacz** 15:28
doing this rn, I think Mario is right

**marioevz** 15:36
Hey <@425274498732916736> this is in draft, should it be or can I review? https://github.com/ethereum/execution-spec-tests/pull/598

**chfast** 15:39
I think migrating EOF tests is not the top priority right now. We want to have a EOF tests release that evmone can pass. So I put this one on hold. https://github.com/ethereum/execution-spec-tests/pull/598#issuecomment-2163010339

**chfast** 16:37
Does the `Container` now add any default sections?

**marioevz** 18:17
If you do `Container.Code` it's basically a shortcut to `Container(sections=[Section.Code(...`

**marioevz** 18:18
but otherwise it should not

**marioevz** 18:19
Prague+EOF Fixtures

**chfast** 18:47
it's fine. The issue was something else.

**jochembrouwer** 20:59
We are currently passing all EXT*CALL tests

We have currently implemented such that if 9. fails, it will put 1 on the stack, but it does not clear the return buffer. This does not seem correct to me?
[attachment: image.png]

**jochembrouwer** 21:02
Also for EOFCREATE we likely want to add the added address into warm?

**chfast** 21:06
The return buffer should be cleared (by common sense). Where have you deduced it shouldn't from?

**jochembrouwer** 21:07
It was just not in the spec 🤷‍♂️ We also have a weird way to check for the MIN_CALLEE_GAS (this is somewhat hackish) which is why it did not run into the specific code which we would normally execute via calls (and therefore also empty the return buffer)

**jochembrouwer** 21:09
Right sorry I should not bring up obvious points

**chfast** 21:09
Ok, I get it. Can you report it? https://github.com/ipsilon/eof/issues/new

**jochembrouwer** 21:09
Yes I will 🙂

**chfast** 21:11
No, this is absolutely fine. We want to clarify the spec even if may feel redundant by someone. I was just asking if there is a piece of the spec that suggest the buffer should not be cleared or should be cleared after the mentioned checks. But the omission we can also fix.

**jochembrouwer** 21:15
Then for EOFCREATE I think it should be added that the behavior on address collission is the same as CREATE2, and that the created address should be added to warm addresses (I do not see this in the spec). This is also obvious, but it might be forgotten in the first iteration when writing the code down

(maybe there is already a test for this, we currently do not pass any EOFCREATE tests)

**chfast** 21:18
Sure. It also point to good test cases

**jochembrouwer** 21:26
Also implementing EOFCREATE -> I am assuming `salt` gets padded to 32 bytes here too, just like CREATE2?

**chfast** 21:37
yes, always 32 bytes are included.

**chfast** 22:32
<@892053833121923094> the remainings in https://github.com/ethereum/execution-spec-tests/pull/662 looks fine to me.

**chfast** 22:32
Also it would be nice to have EOF tests release.

**marioevz** 22:55
New release for EIP-7692 (EOF) fixtures on top of Cancun: https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692%40v1.0.5


### 2024-07-03

**marioevz** 00:09
New release for EIP-7692 (EOF) fixtures on top of Prague: https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692-prague%40v1.0.5

**jochembrouwer** 08:04
Awesome 😄

**jochembrouwer** 08:04
After we pass 1.0.4 we will see if we pass 1.0.5. (20 tests to go 🙂 )

**jochembrouwer** 08:07
I have a container check which I'm not sure is in the tests, I just thought of this when writing EOF execution

We can have a subcontainer in EOF which is BOTH a valid runtime container AND an initcode container. The only way this is possible if the only terminating instruction in this container is REVERT

When targeted to by EOFCreate, this code is fine (initcode)
When targeted by RETURNCONTRACT, this code is not fine (run time code)

Therfore, this container is invalid

**jochembrouwer** 08:08
I had to give this some thought but I think this scenario is possible, because if the parent container runs in initcode mode it can thus both run RETURNCONTRACT and EOFCREATE, so it can either create a new contract or deploy one

**jochembrouwer** 08:08
So I think this is a valid scenario 😅

**pdobacz** 08:31
IIRC, current spec allows a container which only ever terminates with REVERT (or INVALID!), but it can be pointed to by either RETURNCONTRACT's or EOFCREATE's in the parent, never a mix, respective rules:

> - it is an error for a container to contain both `RETURNCONTRACT` and either of `RETURN` or `STOP`.
> - it is an error for a subcontainer to never be referenced in its parent container
> - it is an error for a given subcontainer to be referenced by both `RETURNCONTRACT` and `EOFCREATE`

**jochembrouwer** 08:34
I somehow missed the third rule - thanks 🙂

**jochembrouwer** 08:34
Ah it's the final rule, now I see

**jochembrouwer** 08:34
Thanks a lot 🙂

**jochembrouwer** 08:45
From the description it seems I need EOF + 2935 + 7685 is that correct?

**jochembrouwer** 08:45
EthJS just passed the 1.0.4 execution tests 😄

**jochembrouwer** 08:46
We fail 10 tests on 1.0.5 (https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692%40v1.0.5)

**pdobacz** 09:40
I only now ported it to EIP-7620, maybe that's why. A branch was lingering without being pushed/merged. Now fixed and should be in sync.

**jochembrouwer** 09:43
Ah yes, I think thats it 🙂 I saw it in the mega EOF spec but indeed my old page of 7620 does not have it

**jochembrouwer** 09:44
Thanks for the merge 🙂

**jochembrouwer** 10:43
Hey all, we also pass 1.0.5 tests now 😄

**jochembrouwer** 11:20
I am now doing EOF header tests

**jochembrouwer** 11:20
This file:

`/fixtures/eof_tests/prague/eip7692_eof_v1/eip7620_eof_create/returncontract/returncontract_valid_index_255.json`

Has num container sections 0x0100 - this should be invalid - right?
By EIP 3540 max container sections is 0x00FF (255)

**jochembrouwer** 11:35
Or well, I guess one could interpret the spec as: the max container sections is 255, but since it has to start at number 1, therefore 255 has to be encoded as 0x0100 🤔

**jochembrouwer** 13:52
But this does not match the 3540 spec:

`[kind_container, num_container_sections, container_size+,]`

Num container sections min/max: `    0x0001-0x00FF`

**chfast** 15:18
I want to confirm that evmone/master is aligned with EOF tests 1.0.5

**_shemnon** 16:09
Besu is also in line with 1.0.5

**pdobacz** 16:32
This indeed is off, `evmone` seems to admit num_container_sections of 0x0100, but spec says it shouldn't.

**jochembrouwer** 16:33
Yes see the <#706868829900505180> channel, we will change the spec 🙂

**jochembrouwer** 16:33
I'm about to open a PR 🙂

**jochembrouwer** 16:33
It does make sense, container size has to be > 1, but if you only allow it to 0xFF you can thus only have (net) 254 containers, and not 255

**jochembrouwer** 16:42
This text is in 3540:

> the number of container sections must not exceed `256`. The number of container sections may not be `0`, if declared in the header

I'll also update the EIP 🙂

**marioevz** 18:28
I'm porting these tests to the correct file and enabling them: https://github.com/ethereum/execution-spec-tests/blob/consume-engine/tests/prague/eip7692_eof_v1/eip3540_eof_v1/code_validation_jump.py

This code is being marked as unreachable code by evmone, but I think it's incorrect?
```
e0 0003 e0 0003 e0 fffa 5b 00
```

**marioevz** 18:28
It's the simplest form of this test: https://github.com/ethereum/execution-spec-tests/blob/cf0e49b7b400c408646c686a6076cbeffaa79d1e/tests/prague/eip7692_eof_v1/eip3540_eof_v1/code_validation_jump.py#L66

**marioevz** 18:30
This fails as well:
```
e0 0003 e0 0003 e0 fffa 00
```

**marioevz** 18:34
Ah wait, "all opcodes have to be forward referenced", forgot about that rule, test is invalid


### 2024-07-04

**pdobacz** 10:28
In the same vein letting know I'm tackling EOF-RETURNDATACOPY memory expansion oog test. Not sure about oog testing strategy. For DATACOPY I borrowed the approach from MCOPY, which was just to have a formula for expected gas cost and use it to trigger oog; I think it's reasonable and non-magical.

**jochembrouwer** 10:32
Hey all! I just realized an interesting test case - which I am not sure if that is already being tested!

A "naive" implementation of CALLF/JUMPF might not do the stack check which is described in the spec. It can thus call into a section where "max stack height" might indicate it overflows. However, since there could also be paths in this code which do not reach this max stack height, it might thus be that when executing this code, we do not run into a stack overflow. We can thus do something "malicious", e.g. store a value somewhere and then return from the function (or just returning directly, because now there is a gas divergence). 

(At EthJS we have the stack check in place)

**pdobacz** 10:34
I've also found that CALLF/JUMPF runtime stack overflow are indeed not covered in EEST or ethereum/tests. I've got it on my todo list

**jochembrouwer** 10:35
Cool 😄

**jochembrouwer** 10:43
I hope to pass the EOF container validation tests today. If wanted, I can create a coverage report from the latest 1.0.5 release to see what is included (test mights be there, but might not be ported to the release / fixtures) 🙂

**jochembrouwer** 11:22
Hey all, small nit on the EOF container validation tests: we now have "initcode" mode. However, there is a special case (tx init code) which has slightly different rules (the data section of the tx type can actually be "longer": the data section which is dangling is now the calldata). So this should also be covered by the container validation tests 🙂

**jochembrouwer** 11:22
EthJS now passes the 1.0.5 container validation tests 😄

**jochembrouwer** 12:34
Hey all, will report some stuff on coverage which is likely not covered by the released EOF container validation 1.0.5 tests. (These lines are not hit in our code)

- **Header validation**
- Container section size 0
- Container sections size > 0x0100
- Container size of a container is 0
- Containers in Tx Init Mode (remaining data is the calldata of the tx init per 7698)

** Container code validation **
- Stack underflow of an arbitrary opcode (simple test: `POP STOP`)
- A code section marked as non-returning (0x80 outputs) contains RETF
- Code section contains an invalid opcode (for instance opcode 0xFD)
- Code section ends with RJUMPV, but only the opcode (so no table size or table)
- CALLF points to a code section which is marked as non-returning (0x80 outputs)
- Stack underflow/overflow condition for CALLF (too low stack before calling the new code section / outputs - inputs might overflow current stack)
- JUMPF stack overflow condition
- RETF stack height does not match the amount of outputs of the code section
- EOFCreate points to a subcontainer which does not exist (> num subcontainers)
- Subcontainer is pointed to by both EOFCREATE and RETURNCONTRACT
- The unstable stack condition (`NOP PUSH1 RJUMPI[-4]`) (backwards jump has different recorded stack heights)
- Stack overflow condition in general (stack height exceeds the max stack height)
- Container has subcontainers which are never targeted by any EOFCREATE / RETURNCONTRACT


Note: these obviously might contain false positives 🙂

**jochembrouwer** 12:34
CC <@892053833121923094> <@907931206081990666>

**marioevz** 14:42
Could you open up an issue in https://github.com/ethereum/execution-spec-tests/issues pls ? 🙏

**jochembrouwer** 14:43
Yes will do after ACD 🙂

**jochembrouwer** 15:25
Have opened 🙂 https://github.com/ethereum/execution-spec-tests/issues/672

**chfast** 17:12
We decided to export evmone's internal tests as JSON in a format matching EEST releases. This is the best effort so use it on your own risk but we may fix some mistakes if reported. https://output.circle-artifacts.com/output/job/81751de6-1061-4a12-a101-6294d4a41a3a/artifacts/0/package/evmone-tests.tar.gz

It contains a lot of EOF tests...

**jochembrouwer** 17:38
I will run it against EthJS 🙂

**jochembrouwer** 17:41
We fail 21/105

**jochembrouwer** 17:41
(of the state tests)

**chfast** 17:54
The tests with "block" are broken

**jochembrouwer** 17:54
Ok first question, we fail EXCHANGE test, this runs `EXCHANGE[0]`. What stack items should `EXCHANGE[0]` exchange?

**jochembrouwer** 17:54
Not the topmost and the one down that one - right? Because thats swap1

**jochembrouwer** 17:59
Ok now I'm confused 😅

**jochembrouwer** 17:59
We fail your exchange test, and I think our exchange implementation is super borked

**jochembrouwer** 17:59
But we pass the execution spec releases 🤔

**chfast** 17:59
According to the spec, it should swap 2nd and 3rd

**jochembrouwer** 17:59
Isn't exchange tested there?

**jochembrouwer** 18:00
Yes exactly I just hardcoded it and now we pass your test 😅

**chfast** 18:03
there seems to be a single positive tests in EEST which executes many/all `EXCHANGE` at once. Maybe it is too clever and the bug cancels out 🙂

**jochembrouwer** 18:03
I think so 😅

**jochembrouwer** 18:03
Because I am using our stack in reverse

**jochembrouwer** 18:03
And it is 0-based not 1-based

**jochembrouwer** 18:03
So I think if you would reverse the entire stack array of that test, it would still pass 😅

**jochembrouwer** 18:04
Well it's great these tests uncover the bugs on our side 🙂

**chfast** 18:05
I guess we need to fix EEST too. Do you want to report an issue there?

**jochembrouwer** 18:05
Yes

**jochembrouwer** 18:05
This simple test should be in there, it is clearly not in there

**chfast** 18:13
all combinations give 256 tests 🙂

**jochembrouwer** 18:14
I just tested, with the one which passes your test we still pass the EOF test

**jochembrouwer** 18:14
I think the problem of that test is, that the stack itself is exactly 256

**jochembrouwer** 18:14
So I think you can indeed "flip" the stack and then it still works

**jochembrouwer** 18:14
Exchange 1 with 0 is the same as exchange 0 with 1

**jochembrouwer** 18:15
Or wait, this argument does not really work

**jochembrouwer** 18:15
Well anyways, it passes on the old and new version

**jochembrouwer** 18:15
Here is the diff 😅 https://github.com/ethereumjs/ethereumjs-monorepo/pull/3440/commits/197c349d040b55f73dc76e180ccd5c03c08bb443

**jochembrouwer** 18:19
Well these internal tests are super interesting because they find a lot of bugs, and it also seems to find some stuff not covered by EELS

**jochembrouwer** 18:33
Ok, we put "2" on stack if the target if EXTCALL reverts, instead of "1" (fixed)

**jochembrouwer** 18:42
What does this test do? `extcall_clears_returndata`

It calls the same contract twice, which put 32 bytes on stack, saves it on memory, and then returns it. Then in the end it SSTOREs RETURNDATASIZE (which should be 32). I don't see anything weird here, but we fail the test

**jochembrouwer** 19:14
O.O

**jochembrouwer** 19:14
Ok I seriously do not understand how we are not failing more EOF tests

**jochembrouwer** 19:14
We have the argument order on all EXT*CALLs in the wrong order 😮

**jochembrouwer** 19:16
Our order: `const [toAddr, value, inOffset, inLength] = runState.stack.popN(4)`
Spec: `(target_address, input_offset, input_size, value)` 😅

**jochembrouwer** 19:32
Hey, I think I might have found a bug

**jochembrouwer** 19:32
Or at least something what might not match the spec

**jochembrouwer** 19:32
This: `creation_tx_initcontainer_return`

**jochembrouwer** 19:32
It tries to deploy (via tx) invalid EOF container. It is an EOF init container which has a RETURN in it (which is invalid in initcontainer context)

**jochembrouwer** 19:34
By EIP 7698 

> If EOF header parsing or full container validation fails, transaction is considered valid and failing. Gas for initcode execution is not consumed, only intrinsic creation transaction costs are charged.

I read this as: if the container is invalid, simply charge the tx just by the data fee + contract creation fee. However EvmOne seems to want to spend all gas?

**jochembrouwer** 19:35
Have those failing tests left

```
Errors thrown in file: state_transition/eof_create/creation_tx_dataloadn_referring_to_auxdata.json test: creation_tx_dataloadn_referring_to_auxdata:
    [ 0.006 secs ] the state roots should match (successful tx run)
Errors thrown in file: state_transition/eof_create/creation_tx_invalid_initcode_header.json test: creation_tx_invalid_initcode_header:
    [ 0.009 secs ] the state roots should match (tx runtime error :err: expected kind types)
Errors thrown in file: state_transition/eof_create/creation_tx_static_auxdata_in_calldata.json test: creation_tx_static_auxdata_in_calldata:
    [ 0.007 secs ] the state roots should match (successful tx run)
Errors thrown in file: state_transition/eof_create/creation_tx_truncated_data_initcode.json test: creation_tx_truncated_data_initcode:
    [ 0.01 secs ] the state roots should match (tx runtime error :Trying to read out of bounds )
```

Will continue on that tomorrow.

So far it has found 3 bugs on our side, and 1 thing which we missed in our implementation 🙂

**_shemnon** 20:01
Do we want 256 individual tests?  May be warranted,

**jochembrouwer** 20:30
So what I think might be happening in the current test which exchanges all and then stores the entire stack in storage, I think the "problem" with the test is that the initial stack length before all exchanges happen is exactly the right size, which means that if you flip the entire stack around, you still get the same results (if you execute these specific exchanges)

**jochembrouwer** 20:30
What one could do is indeed perform all these exchanges, but after each exchange also store the entire stack (or something like that)

**jochembrouwer** 20:31
Or, I think in order to break the test with the inverted stack: ensure the initial stack length is not the stack length which it is currently (to avoid it being "flippable"). Current length is 34

**jochembrouwer** 20:31
I think if you make it 35 with some unique value as initial value it breaks our "wrong" exchange version

**jochembrouwer** 20:31
This is our before and after diff: https://github.com/ethereumjs/ethereumjs-monorepo/pull/3440/commits/197c349d040b55f73dc76e180ccd5c03c08bb443

They both passed that test 😅

**chfast** 20:47
1. We can modify the existing one to be able to detect the bug described.
2. all-pair testing doesn't help, but we can add cases for `[0,1,14,15]x[0,1,14,15]` (16 tests).


### 2024-07-09

**racytech** 13:12
Does anyone have errors with new Prague+EOF fixtures?

**_shemnon** 14:54
Which client?

**racytech** 15:09
I am not able to insert blocks from `blockchain_tests` into the chain and getting FCU errors, so I thought may be other clients getting them as well

**_shemnon** 16:30
Does erigon pass the devnet 1 tests?

**gumb00** 18:09
Does it still make sense to fill Testing Coverage Tracker document or does it not seem useful at this point?

**_shemnon** 20:23
It's getting to the point we could automate it.


### 2024-07-11

**racytech** 11:35
looks like we don't pass 2935 yet


### 2024-07-17

**marioevz** 18:17
New release for EOF tests: https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692%40v1.0.6

**jochembrouwer** 18:32
Hey great! I'll run them through EthJS soon 😄

**jochembrouwer** 20:59
EthJS passes blockchain/state and container validation tests 🙂


### 2024-07-18

**ben_a_adams** 12:30
https://x.com/Demiurgos23/status/1813913948674199621


### 2024-07-19

**racytech** 10:15
Are those based on top of Pectra?

**marioevz** 14:55
Still Cancun, but I'll make another release today and will do Pectra too 👍

**marioevz** 21:34
New Release for EOF tests:
Cancun: https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692%40v1.0.7
Prague: https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692-prague%40v1.0.7

<@814151075601973278>


### 2024-07-22

**jochembrouwer** 12:47
We pass the 1.0.7 tests 😄


### 2024-07-23

**pdobacz** 10:06
I'd like to work on adding EEST tests for EXT*CALL (state tests). Is anyone also working on this and would like to coordinate?

**_shemnon** 13:18
New tests or porting stuff from ethereum/tests?

**pdobacz** 13:36
there are no (comprehensive) tests for EXT*CALL in `ethereum/tests`. So it's going to be new tests and/or porting from evmone state_tests (ones we've published ~3 weeks ago). Actually, there is a test for EXT\*CALL in ethereum/tests, I'll see what it tests exactly and how it composes with the rest.

**_shemnon** 13:45
There are several tests for EXT*CALL here - https://github.com/ethereum/execution-spec-tests/tree/main/tests/prague/eip7692_eof_v1/eip7069_extcall - Before we blindly bring over tests from other clients or the legacy tests we should make sure it's not duplicating coverage.

**_shemnon** 13:45
We also should consider how we want to approach gas testing, since the legacy way of using the GAS opcode is off-limits.  We do get aggregate gas level checking with the fixtures, but we don't have opcode level checks that a single test will highlight.

**_shemnon** 13:47
One idea I have is "differential" testing.  Two short TXes that only differ in the presence/absence of one opcode.  Then diff the gas used.

**_shemnon** 13:48
But to make it one tx we would have to use a legacy launcher to do two short contracts and use the legacy gas to get the diff.

**jochembrouwer** 13:54
Can't we do a structure like this? Have a legacy contract call into the target contract with exactly the amount of gas necessary for the whole operation (so with the opcode) and then exactly the same call, but now with the necessary gas minus 1. Store the call result of both calls into two different storage slots. Then the first will store 1, and the second will store 0?

**pdobacz** 13:54
Yup, I'm aware. Re approach to gas testing, I am initially considering something like MCOPY memory expansion tests use, c.f. https://github.com/ethereum/execution-spec-tests/blob/main/tests/cancun/eip5656_mcopy/test_mcopy_memory_expansion.py . Not ideal, but simple

**pdobacz** 13:55
so more or less this what Jochem describes here

**pdobacz** 14:01
Using GAS [in an auxiliary caller contract] appears (at least theoretically) to go against the notion of at one point disallowing legacy code in one form or another.

Also the new EXT*CALL rules for gas allowance calculation make it hard in general to figure out the gas usage and test it.

**pdobacz** 14:06
This would require explicit support, correct? I.e. a new fixture format extending `state_test`, where the result of the first tx (e.g. gas used) can be used as a variable in the expectations towards the other tx effect...

**_shemnon** 14:10
Yea, it would require harness changes.  That's why the legacy contract calling the eof contract is a better path.

**_shemnon** 14:12
One consideration is also for _trace_ based testing, where some elements of the EIP-3155 trace are part of the fixture.

**pdobacz** 14:12
Was thinking about this exactly now

**_shemnon** 14:12
trace based fuzzing has produced better results than end result based fuzzing.

**pdobacz** 14:18
given the nature of the system under test, I think it is a justified testing via internals. The trace of program A (at least gas decrements it contains) can be seen as something external, because it dictates how A can be modified (or its inputs) and to what effect.

Is it reasonable to think about implementing this though for eof?

**_shemnon** 14:20
3155 traces are how at least Linea does it's ZK prooving, so it feels like it's fair game.  

But then we are only testing a sub-set of possible EOF implementations, and ignoring the ones that re-write static gas charges to only occur once per branch.  So the diff based approach seems better there.

**pdobacz** 14:55
> But then we are only testing a sub-set of possible EOF implementations
I see. Also the question would be how large a trace should go into a fixture and how to express expectations in test generators...

**_shemnon** 15:42
I think a legacy harness is the way to go.  But it gets wonky with warm/cold too.  Perhaps run op/nop/op2?  cold = op-nop warm = op2-nop

**_shemnon** 15:42
(op2 is just op run again)

**jochembrouwer** 16:00
Oh right good point about warm/cold 😅


### 2024-07-24

**marioevz** 22:03
First attempt at introducing fuzzing to EEST: https://github.com/ethereum/execution-spec-tests/pull/709

I think the next steps are:
1) writing a valid/invalid EOF code generator,
2) figure out a way to connect this to goevmlab.

<@403707149043105803> <@907931206081990666>

**chfast** 23:27
Good that more and more people understands fuzz testing. I want to comment and answer some questions related to my work: libfuzzer based EOF validation.

libfuzzer provides coverage-guided (not only) fuzzing. It test an input on given code and collects a coverage "path" of execution. if the "path" is unique the new test is added to "corpus".

I initialized the corpus with evmone's unit tests.

There are 2 additional features in libfuzzer:
1. it can reduce tests: shorter test with the same coverage path replaces the longer one.
2. it can merge multiple dirs of tests: only tests which increase coverage are added.

Considering we have tests in ethereum/tests, EEST and evmone, we can use the fuzzer as the quality tool. Exporting EOF bytecodes from EEST will be handy. The fuzzer expects a file with raw bytecode (no hex) and you can name it as you want, e.g. "eest-test-name".

This way we can check if there are any unique test cases in any of EEST, ethereum/tests, evmone and the fuzzer itself.


### 2024-07-25

**marioevz** 21:48
This sounds amazing, do you have any docs to setup this libfuzzer EOF extension?

**_shemnon** 23:49
Here's the legacy code wrapped gas testing I mentioned earlier, for EXT*CALL - https://github.com/ethereum/execution-spec-tests/pull/713 - let me know in the PR what you think of the wrapper approach.


### 2024-07-26

**chfast** 08:26
Mine is here for now: https://github.com/chfast/fuzzers/
There is also a private one run by the security team.

But I don't think this is something easily movable to EEST. There projects usually have a lot of hacks and shortcuts, require very specific environment (e.g. linux + clang-18).

For EEST something like t8n/statetest based fuzzer may be an option. But such projects exist already:
- https://github.com/holiman/goevmlab
- https://github.com/MariusVanDerWijden/FuzzyVM

**mariusvanderwijden** 13:58
I've built a fuzzer for containers now as well (into fuzzyvm). It creates some valid containers (mostly invalid, will need to tweak). Example: 
```
ef000101000402000100010402f6000080000000602049603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149600060205d603149
```

**mariusvanderwijden** 14:03
(it just executes 0x00) :D

**jochembrouwer** 15:02
For tests, I also think we should do tests against these specific codes to ensure no one has a malformed EOF decoder which tries to decodes these as EOF contracts. And for 7702 likely also what 0xEF format that is going to assume with the delegated code. (From: https://github.com/ethereum/EIPs/blob/master/EIPS/eip-3540.md)
[attachment: image.png]

**jochembrouwer** 15:03
BTW we also have some interplay with 7702 with delegates, if EOF calls into a 7702-delegated EOA with DELEGATECALL, I assume this would thus follow the delegation route: if the delegated target account is legacy, then this is forbidden, if the delegated address is EOF, this is OK


### 2024-07-29

**pdobacz** 18:12
someone can take a look at https://github.com/ethereum/execution-spec-tests/pull/705, please ? just a small addition to 3540 tests


### 2024-07-30

**marioevz** 22:35
Check it out: https://github.com/ethereum/execution-spec-tests/pull/610/files#diff-5696aa881fcd5f3dc4f7861e9207c4fbc8512acd6843e5840cfb9b2f13366f43

Created a marker to produce the same test both in legacy and EOF V1 modes. File linked is an example of a single simple test, and the only modification needed was to add a `STOP` at the end of the bytecode.


### 2024-08-01

**pdobacz** 08:36
I'm trying to use the new flag Mario added ☝️ with the 7702 test `test_eoa_code_txs.py`, and see how far I can get.

**marioevz** 19:00
Hey <@403707149043105803> I'm using the PR above to test EOF+EIP-2537 and, for some reason, `EXTSTATICCALL` is working for the BLS precompiles (only tested G1ADD so far), but failing for `EXTCALL`, with apparently the same inputs, is there anything obvious I might be missing here?

**_shemnon** 19:01
Stack order?  EXTCALL has a value argument and at one point stack was value, offset, len but moved to offset, len, value so that offset and len weree at the same stack depth for all call operations.

**marioevz** 19:04
Seems ok, this is `EXTSTATICCALL`:
```
{"pc":11,"section":0,"op":251,"gas":"0x984229","gasCost":"0x12bb86a","memSize":256,"stack":["0x100","0x0","0xb"],"depth":1,"refund":0,"opName":"EXTSTATICCALL"}
```
And this is `EXTCALL`:
```
{"pc":13,"section":0,"op":248,"gas":"0x984226","gasCost":"0x12bb866","memSize":256,"stack":["0x0","0x100","0x0","0xb"],"depth":1,"refund":0,"opName":"EXTCALL"}
```
Where 0xb is the addres of G1ADD, and 0x100 is the size of the call data

**_shemnon** 19:04
Looks fine in the python code too...

**_shemnon** 19:05
tests/prague/eip2537_bls_12_381_precompiles/test_bls12_g1add.py ?

**marioevz** 19:05
Yes but give me a second and I can upload the branch so you can run the test too

**marioevz** 19:07
This is the branch: https://github.com/ethereum/execution-spec-tests/tree/eof-test-updates

**marioevz** 19:09
Tests are:
- "tests/prague/eip2537_bls_12_381_precompiles/test_bls12_g1add.py::test_call_types[fork_PragueEIP7692-call_opcode_EXTCALL-evm_code_type_EOF_V1-state_test-valid-]"
- "tests/prague/eip2537_bls_12_381_precompiles/test_bls12_g1add.py::test_call_types[fork_PragueEIP7692-call_opcode_EXTSTATICCALL-evm_code_type_EOF_V1-state_test-valid-]"

**marioevz** 19:10
with `--fork=PragueEIP7692` with besu evm tool, not using the latest version btw, might also be that

**_shemnon** 19:12
For me EXTCALL worked but EXTDELEGATECALL failed.

**_shemnon** 19:13
That may be expected, as delegate call to precompiles is not a delegate call to an EOF contract

**marioevz** 19:13
Ah yes that one is expected, but that means that my installed version of besu was failing ?

**marioevz** 19:13
I’m updating right now to retest

**marioevz** 19:14
It's passing now 😄 but that means there was something there a couple of commits ago 👀

**_shemnon** 19:15
what was the older version's hash?  I'd be interested to know what broke.  Was it before July 12 / commit 85d286aa?  Because Besu's EXTCALL was broken before then.

**marioevz** 19:19
It was this commit: https://github.com/hyperledger/besu/commit/c0efeef89a1befb23d53323f38f9c3f8b62ea785

**marioevz** 19:19
TIL you can use `git reflog` to see from which commit you moved from even after `git reset`

**marioevz** 19:24
Interesting that this returns `1` and not `2`

**_shemnon** 19:28
That's what the spec says. https://eips.ethereum.org/EIPS/eip-3540#changes-to-execution-semantics - EXTDELEGATECALL to non-EOF fails as though it's a stack depth failure, https://eips.ethereum.org/EIPS/eip-7069#specification step 10 calls for exit code 1 for a stack depth failire.

**_shemnon** 19:28
VM is refusing the call, the code at the call didn't fail.


### 2024-08-02

**_shemnon** 14:39
I wrote a java fuzzer for EOF layout - https://github.com/shemnon/besu/tree/eof/layout-fuzz
Overnight I had zero divergence between evmone and besu over 2 billion attempts.  I'll report new findings here - https://github.com/ipsilon/eof/issues/146

**pdobacz** 16:33
Hello, looking for reviewers of https://github.com/ethereum/tests/pull/1395, anyone 🙂 ?


### 2024-08-03

**jochembrouwer** 21:22
Hi <@403707149043105803> I am trying to understand how the fuzzer works a bit under the hood, am I correct that I can find it here? https://github.com/shemnon/besu/commit/a052b93b08e0dd5697bad8b2636be9e027137cda#diff-f6732d970ffefce3bc554b4ffab870e4e69ba6cd8072db6859b828c2d346de27


### 2024-08-05

**pdobacz** 15:14
Hello, we're gathering data for a matrix demonstrating which implementations pass which versions of EOF-related tests.

Here's the PR https://github.com/ipsilon/eof/pull/149, please take a look, double-check if (and which) tests of these you're running and passing and let us know in the PR (the PR only has a first guess data for now and some columns missing entirely). <@403707149043105803>  <@583892532644151312> <@508125616940515329> <@360491619402776577> <@226589605816696832>  <@429719902363058177> <@830368514225340436>  

Also, if you can provide us with a link to some CI job or pipeline which runs said tests, we could also link it up in the matrix.

**smartprogrammer** 15:55
<@1011612262743679036>


### 2024-08-06

**yperbasis** 08:08
<@814151075601973278> please do it for Erigon

**pdobacz** 16:15
I'll work on adding EEST tests for EOFCREATE (edge cases like static mode violation and msg depth violation, anything not concerning gas usage until we decide on the approach)


### 2024-08-07

**_shemnon** 04:13
Here is a Kurtosis config that runs an EOF assertoor.  Just Besu for now.
[attachment: kurtosis-eof.yaml]

**racytech** 04:30
Should we modify the file or just let you know which tests we are passing?

**pdobacz** 07:41
However you prefer, you can just let me know which tests/which versions are passing or add suggestions directly to the pr


### 2024-08-08

**chfast** 12:55
The new release of evmone contains "fixture" with state and EOF tests. Happy testing. https://github.com/ethereum/evmone/releases/tag/v0.12.0

**draganrakita** 13:33
Few tests have `Osaka` hardfork (for example `create_nested_in_txcreate`,  `txcreate_auxdata_longer_than_declared`)

**chfast** 13:34
Yes, we moved the `TXCREATE` impl to Osaka :/

**draganrakita** 13:34
Could we for EOF test use `PragueEOF` name? EEST uses `Prague` for eof tests

**_shemnon** 14:09
Prague currently uses `CancunEIP7692`  https://github.com/ethereum/execution-spec-tests/blob/c6152f078c1ec572d488df8558b7ab8b7fdef6b1/tests/prague/eip7692_eof_v1/__init__.py#L5 - I would support both `Prague` or `PragueEIP7692`, but I don't think we want vanilla `Prague` until the next devnet is the one we are adding EOF.

**draganrakita** 15:14
`Prague` and `PragueEIP7692` could work, there was chats before to use `PragueEOF` this is a reason why I mention it.

**parithosh** 15:27
an update from devnet land. We're currently on devnet-2. The plan is to launch devnet-3 soon, once all the 7702 changes are done and implemented, the idea is to focus on testing 7702 for devnet-3. We're aiming for EOF in devnet-4, ideally triggered by  `pragueTime`, as that is what we'd use on mainnet.

**_shemnon** 15:39
Devnet 4 aligns with what we discussed in the implementers call.  What's the timeframe... 2 weeks per devnet?

**parithosh** 15:56
Yeah i'd say that's roughly correct, depends on how long changes take for the client teams of course and if we find major issues we might want to relaunch or re-do a devnet.


### 2024-08-09

**chfast** 10:28
<@393119312350543872> <@892053833121923094> is there still capacity for EOF testing currently? I wanted to finish https://github.com/ethereum/execution-spec-tests/pull/598 but there are still some problems with the coverage report and how to handle duplicated test cases.

**dimitry8570** 12:35
Coverage script report on removed dublicates can be ignored. Or we can add some flag to disable it 

Also which helper functions are irrelevant? I can exclude those files from coverage check

**chfast** 15:01
What do you mean exactly? Ignoring the CI failure?

**chfast** 15:02
You should ignore EVMC subdir

**chfast** 18:39
<@393119312350543872> can we merge https://github.com/ethereum/tests/pull/1395 /

**dimitry8570** 18:50
https://github.com/ethereum/tests/pull/1381 also ready?

**chfast** 19:42
There are some not addressed comments, but generally ready from my side.


### 2024-08-10

**dimitry8570** 07:49
I filtered the evmc folder from coverage script


### 2024-08-15

**ben_a_adams** 13:19
Latest eip7692@v1.0.8 (https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692%40v1.0.8) doesn't include `fixtures_eip7692.tar.gz`?  /cc <@275684146658148352>

**marioevz** 14:18
Yes, build is failing right now, I need to investigate what is happening

**marioevz** 16:19
New EOF tests release: https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692%40v1.0.8

From now on, the releases contain both fixtures_eip7692.tar.gz and fixtures_eip7692-prague.tar.gz files.


### 2024-08-18

**_shemnon** 05:27
Who is the <@&652918665943056397> contact?  I don't think they are testing the EOFTest set of tests from the reference tests.  This is really a requisite for good differential fuzzing.   I also wrote a eofparse fuzeer front end here: https://github.com/shemnon/nethermind/tree/feature/eof/eof-parse-fuzzer

**smartprogrammer** 07:06
<@316280621783580673>  <@1011612262743679036>

**ben_a_adams** 07:09
Are using `eip7692@v1.0.8`  `fixtures/blockchain_tests/prague` and `fixtures/state_tests/prague` this not correct? https://github.com/NethermindEth/nethermind/pull/6896/commits/b5d5dd68afb55495975420c566312c60998b1a6a

**_shemnon** 13:09
Are using `eip7692@v1.0.8`  `fixtures/


### 2024-08-19

**chfast** 09:10
Hey <@393119312350543872> , I'm removing the already migrated EOF tests: https://github.com/ethereum/tests/pull/1397


### 2024-08-22

**_shemnon** 14:53
I think we have a set of test that are impossible to create with "only one error" - here's a PR to add MULTIPLE_EXCEPTIONS as a EOFException that indicates any exception is accepted. https://github.com/ethereum/execution-spec-tests/pull/759
Open to other solutions.  In the edited test Besu and evmone agree the code is invalid, they differ in the exception raised as there are multiple things that are wrong depending on the order you do checks.


### 2024-08-26

**chfast** 17:11
<@393119312350543872> <@892053833121923094> can you also review https://github.com/ethereum/execution-spec-tests/pull/763 ? This one should make ethereum/tests up to date with the EOF spec.

**marioevz** 17:11
I'm on it, thanks


### 2024-08-27

**_shemnon** 20:48
LFR (looking for reviews) - verify EOF opcodes don't function in legacy https://github.com/ethereum/execution-spec-tests/pull/768

**marioevz** 21:41
I'll take a look

**marioevz** 23:25
I started a PR to mark and update the EOF tests tracker, just in case there is anyone already working on this so we don't duplicate efforts


### 2024-08-29

**chfast** 09:56
<@393119312350543872> Can you consider merging:
- https://github.com/ethereum/tests/pull/1399
- https://github.com/ethereum/tests/pull/1400
and making a new ethereum/tests release?


### 2024-08-30

**chfast** 10:42
ping.


### 2024-08-31

**dimitry8570** 08:49
Yes, I am tracking this. Will try to get to it this night

**dimitry8570** 11:00
https://github.com/ethereum/tests/releases/tag/v14.1


### 2024-09-01

**chfast** 12:03
Thank you.


### 2024-09-05

**gurukamath** 14:54
I am trying to run the evmone statetests and some of the json fixtures in the release seem to have non-standard values/missing fields. For example, I saw fixtures with null `prestate`, missing `currentRandom`, some type 3 txs missing accessLists etc. Is this expected and should I make some assumptions about those values while running? Or will it be fixed in an upcoming release?

**pdobacz** 15:24
Hey, I think there may be non-standard stuff in this release. If the test doesn't concern EOF I think this can be ignored (sorry about the noise). That release of extra tests is just to complement EOF testing, while we migrate the coverage to EEST. We'll see about filtering these out. Are there many occurrences of these?

**pdobacz** 15:31
ok, I can see at least where the null prestate is coming from. If you have the non-standard cases listed in some kind of a test run output, pls dm them to me, I'll look into how to best rectify this.

**_shemnon** 22:26
Posted two more fuzz findings for geth - https://github.com/ipsilon/eof/issues/146
Hopefully this PR -  https://github.com/MariusVanDerWijden/go-ethereum/pull/53 - will make Geth EOF format fuzz-proof.  61M iterations so far.


### 2024-09-06

**chfast** 08:09
Oh good job. I can hit it with B iterations.

**ben_a_adams** 09:30
Is Nethermind pariticipating in fuzzing? And if not can someone help walk me through what needs to be done here?

**draganrakita** 10:20
I dont think it is added. Fuzzer calls evm's with cli in continuous loop that prints results. https://github.com/ipsilon/eof/issues/146#issuecomment-2266193196

**marioevz** 14:10
https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692%40v1.0.9

**_shemnon** 16:02
Besu's fuzzer can run nethermind, `./gradlew fuzzNethermind` will fuzz besu and nethermind, if `netheofparse` is in the path. - https://github.com/hyperledger/besu/blob/main/testfuzz/README.md

**_shemnon** 16:02
However The fuzzing corpus is based off of the reference tests.  So any ref tests failures will light the fuzzer up.

**_shemnon** 16:04
Those directions use the old tests, I need to add extracting the EEST fixtures for the seed.  If you unzip and put the eof_test contents from 1.0.9 in the ethereum tests dir it will pick it up.

**marioevz** 17:57
Hey <@403707149043105803> I just went over #789 and I created a PR to your branch with some extra variants to the tests you proposed: https://github.com/shemnon/execution-spec-tests/pull/6

But I'm interested on `test_jumpf_diff_max_stack_height`, it seems to me that it should fail differently, so wanted to see if you and <@275684146658148352>  or <@425274498732916736>  could take a look, there might be something there.

**_shemnon** 18:02
I was debating splitting it into two different tests even though the testing flow is basically the same.

The first three tests are validating this line from EIP-6206 for JUMPF
> stack_height_min and stack_height_max MUST be equal to type[current_section_index].outputs + type[target_section_index].inputs - type[target_section_index].outputs. This means that target section can output less stack elements than the original code section called by the top element on the return stack, if the current code section leaves the delta type[current_section_index].outputs - type[target_section_index].outputs element(s) on the stack.

The last three are testing this line above it for JUMPF
> either type[current_section_index].outputs MUST be greater or equal type[target_section_index].outputs,
(the or about non-returning seems to be covered already)

**_shemnon** 18:03
test case 4 covers a Geth fuzzing find.  So of all the tests in that block it's the only "must keep". Geth differed on it and there were no other tests inducing that behavior.

**marioevz** 21:17
Created another PR, basically the same test again but now min_stack_height is different to the other two tests

**marioevz** 21:17
https://github.com/shemnon/execution-spec-tests/pull/7


### 2024-09-11

**pdobacz** 17:01
Hey, I'm thinking about tackling adding EEST tests for interactions between RJUMPx and CALLF-family of instructions, from the PoV of stack validation mainly. I think we're missing this coverage right now (if I missed it, LMK)

I'm toying with the idea of generating the validated containers automatically from "puzzles" of different code blocks and code sections, calling each other and r-jumping in different constellations. I'm wondering if this is feasible at all (compared to just working interesting edge cases out by hand).

Also, I'm wondering if it would be an option to have generators like `eof_test(no_expectations_on_validity=True)`, whereby the validity/exception is not checked during filling, but rather taken from the fill result? There would then be some (manual or automatic) post-check that some of the codes generated were actually valid. For example, the check could check that for each test parameter value, there would exist at least one test coming out valid, in other words there are no param values which never make sense. Such approach would make it easier to explore exotic codes without reasoning too much about validity of each individual case.

**_shemnon** 18:08
For besu, validation is always part of container parsing, `no_expectations_on_validity=True` would require code changes.  If validation proves to be a measurable performance hit we will split layout parsing from validation, but at curent limits it's not worth the effort.


### 2024-09-12

**pdobacz** 05:56
This doesn't sound like an obstacle to what I'm thinking about. By `no_expectations_on_validity=True` in `eof_test` I mean that code-under-test validity is taken from the client doing the filling, not assumed by the test author.. Filled JSON fixtures would have that information.

**pdobacz** 13:58
<@316280621783580673> Hello, is the https://github.com/ipsilon/eof/edit/main/spec/implementation_matrix.md#testing-readiness-matrix up to date for nethermind?

**ben_a_adams** 16:29
<@403707149043105803> pointed out that we weren't actually asserting some of the test results; and I'm trying to resolve some merge conflicts on the branch atm

But we are failing a couple of the container validation tests


### 2024-09-16

**mariusvanderwijden** 09:41
One thing that recently came up is that we (geth) had a rule that forbids subcontainers to be referenced by two eofcreates. 
We removed that rule, but it seems that (at least in the current testing release) there is no test that actually confirms that a subcontainer can be referenced by two eofcreates.
Did someone add this between the latest release or should I add this?

**chfast** 13:07
You can add this or at least drop a line to https://github.com/ethereum/execution-spec-tests/blob/main/tests/prague/eip7692_eof_v1/tracker.md

**chfast** 13:15
Do you still have the wrong code around?

**_shemnon** 15:17
It's in the main go-ethereum PR, my fixes haven't been merged.

**ben_a_adams** 16:04
Rebased merge conflicts resolved; same number of issues as <@403707149043105803>'s PR revealed.

Am suspicious 😅


### 2024-09-17

**racytech** 11:37
Probably this was mentioned before, I am not sure, but it seems that some of `JUMPF` state tests fail during validation steps. As an example `jumpf_to_nonexistent_section` fails when validating instructions, and other tests fail during stack validation. I am guessing this was intended, since test bytecode is invalid and is never executed, and tests end up failing because of state root mismatch. Is this expected behavior? Anyone else experiencing this?

**racytech** 11:41
```
0xef000101000402000100030400000000800000e50005 - bytecode from jumpf_to_nonexistent_section.json

0x
ef00 - magic
01   - version
01   - kind type
0004 - type sizes (4/4=1 type sections)
02   - kind code
0001 - num code sections
0003 - 1st code section size
04   - kind data
0000 - data size
00   - terminator
00   - inputs 1st code section
80   - outputs 1st (non returning)
0000 - max stack height 1st section
e5   - JUMPF
0005 - function id -> does not exists, fails during validation
```

**pdobacz** 12:02
This is an `EOFStateTest`, which, if configured with an expected error like this one, will generate two tests: an `eof_test` which runs the validation routine and ensure it reports the error, and also a `state_test` (and `blockchain_test` too I guess) to attempt to make an EIP-7698 creation transaction, expecting it to fail too.

I wonder what could be the reason for you for the test to fail.

**pdobacz** 12:05
Refer to [eest](https://github.com/ethereum/execution-spec-tests/blob/main/src/ethereum_test_specs/eof.py#L291) to see how it is filled

**racytech** 12:18
I am trying to pass all the test from `state_tests` v1.0.8 I think, and some of the `jumpf` tests fail because of the post state root mismatch. My guess was that this is happening because of the error being returned during validation step and not proceeding to execution

**pdobacz** 12:21
> not proceeding to execution
This is expected behavior. From EIP-7698 "If EOF header parsing or full container validation fails, transaction is considered valid and failing. Gas for initcode execution is not consumed, only intrinsic creation transaction costs are charged."

**mariusvanderwijden** 12:22
We had a similar issue where we consumed all the gas instead of just consuming the initcode creation costs


### 2024-09-19

**marioevz** 18:42
Hey all, new EOF tests release:
https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692%40v1.1.0

Contains EIP-7702 + EOF tests!
Let me know if you find any issues with them.


### 2024-09-23

**pdobacz** 08:50
☝️ Give a ✅ once you're running and passing EEST `eip7692@v1.1.0`, I'll update the [testing table](https://github.com/ipsilon/eof/blob/main/spec/implementation_matrix.md#testing-readiness-matrix)

**gumb00** 10:26
Release eip7692@v1.1.0 · ethereum/execut...

**_shemnon** 14:43
As mentioned on the testing call, here is a kurtosis assertor for EOF.  It worked on 6 Aug so I don't think there's much change? - https://github.com/shemnon/assertoor-test/tree/eof-tests

**marioevz** 19:30
Another EOF tests release:
https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692%40v1.1.1

Filled using a newer version of Besu which should clear up some issues.

**jochembrouwer** 20:05
This is EOF + Prague (devnet-3) right?

**marioevz** 20:06
Yes that is correct


### 2024-10-01

**pdobacz** 07:48
Please take a look at [the EOF testing matrix](https://github.com/ipsilon/eof/blob/main/spec/implementation_matrix.md#testing-readiness-matrix) and update before the EOF impl call tomorrow. Most recent test releases are EEST v1.1.0 (or v1.1.1, same coverage IIUC), ethereum/tests v14.1 and evmone v0.13.0

**jochembrouwer** 09:55
Small update from EthJS side: we have ran the latest EOF fixtures but these triggered some errors, we will look into this ASAP


### 2024-10-03

**_shemnon** 02:21
Here's a draft PR moving the EOF tests to Osaka. https://github.com/ethereum/execution-spec-tests/pull/870 (I'm sure I missed something).
This is also the Besu draft PR it was validated against - https://github.com/hyperledger/besu/pull/7719


### 2024-10-05

**ben_a_adams** 01:12
<@403707149043105803> 🫡 thank you


### 2024-10-08

**_shemnon** 14:35
How long will it take teams to add "Osaka" to their list of forks and migrate EOF activation to that branch?  This will be a required step for the Osaka-devnet-0 branch, obviously.

**marioevz** 16:40
`Osaka` fork has been merged to EEST main, so we will need support from evmone for the `Osaka` fork (and other T8N tools) to fill the new release.

Also PTAL at the docs that now list EOF as the first EIP under Osaka: https://ethereum.github.io/execution-spec-tests/main/tests/osaka/


### 2024-10-09

**barnabasbusa** 08:46
Do client teams want to trigger eof with `osakaTime` ? 

Could we do something like `eofTime`  - at least until we are not 100% that eof will be in osaka?

**draganrakita** 09:50
We are 100% sure that EOF is going in Osake and that it will be Osaka first EIP. It make sense to use `osakaTime`.

**barnabasbusa** 10:14
Ok we can make adjustments to all our tooling for osakaTime then.

**barnabasbusa** 10:18
<@758579010027782144> and for nethermind it should stick to `eip7692TransitionTimestamp` ?

**barnabasbusa** 10:19
<@360491619402776577> can you pls ensure that geth is modified to be active with osakaTime?

**marekm3498** 10:22
<@316280621783580673> 🙂 but generally, yes - we active all eips in this way

**barnabasbusa** 10:23
Fusaka support for ethereum genesis generator: https://github.com/ethpandaops/ethereum-genesis-generator/pull/152

**barnabasbusa** 11:32
Fusaka support for kurtosis ethereum package: https://github.com/ethpandaops/ethereum-package/pull/798

**barnabasbusa** 11:33
^ pre-requisite is to have a rebase on top of alpha 8 spec - latest [7002 and 7251 contracts](https://github.com/ethpandaops/ethereum-genesis-generator/pull/151)


### 2024-10-11

**barnabasbusa** 08:58
<@429719902363058177> <@316280621783580673> <@403707149043105803>can I test any EL clients with osakaTime already?

**barnabasbusa** 08:58
looks like besu's trigger has been merged into main

**barnabasbusa** 09:25
<@360491619402776577> do you have any eof specific fuzzing available in tx-fuzz?

**mariusvanderwijden** 09:25
No not yet

**barnabasbusa** 09:26
any geth image/branch for eof with osakaTime?

**barnabasbusa** 09:31
we also gonna need at least one CL that supports fulu activation btw.

**barnabasbusa** 09:31
Not sure if any CL devs have looked into this already

**mariusvanderwijden** 09:33
No not yet

**mariusvanderwijden** 09:33
We are kind of swamped with prague work

**ben_a_adams** 13:06
Resolving bad merge with 7702 atm 😦

**ben_a_adams** 13:08
All Eof tests pass 🙂 Other tests fail 😦

**_shemnon** 13:17
https://github.com/hyperledger/besu/pull/7719 was merged into main, so besu/main should be testable.  Pectra-devnet-3 + EOF.

**barnabasbusa** 19:59
We would need to have pectra devnet 4 + eof, as all the fulu changes include latest pectra changes too

**_shemnon** 20:22
When besu is ready for pectra devnet-4 then osaka time will be available on the same commit.


### 2024-10-15

**ben_a_adams** 11:02
Ok, back in the game; are lastest tests v1.1.1 and is there any test targeting next fork yet?

**pdobacz** 14:09
EEST v1.1.1, `ethereum/tests` v14.1, evmone exported tests v0.13.0 :).

**_shemnon** 14:29
EOF has been moved to triggering on Osaka, a release hasn't been done (yet).  Since Nethermind doesn't have t8n yet would a besu filled set of fixtures help getting osaka activation?  Or can that be written and unit tested without the fixtures (aside from EOF code)?

**marioevz** 18:02
I think a Besu filled set of fixtures would be great, is osaka support already on Besu's `main` ? if so, I can tag to see if they get filled alright

**_shemnon** 18:03
Yes, on main

**marioevz** 18:04
Let me tag right now and see how that goes 😄

**marioevz** 20:21
<@403707149043105803> fixture building went fine for `tests/osaka` but then I realised it doesn't make sense to only fill those so I made a PR to add the tests under `tests/prague` to the build too: https://github.com/ethereum/execution-spec-tests/pull/897

**marioevz** 21:35
New EOF tests release which includes `Osaka` fork:
https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692%40v2.0.0

**marioevz** 21:36
Important note is that tests under `prague` have been filled using devnet-3 specification still, not devnet-4.

**_shemnon** 23:00
Is there a way to trigger fills with a one-state-test per file setup?


### 2024-10-16

**pdobacz** 11:06
Thank you. As usual - if any client upgrades testing to this and passses the tests, please let us know or bump in the https://github.com/ipsilon/eof/blob/main/spec/implementation_matrix.md#testing-readiness-matrix


### 2024-10-22

**chfast** 10:00
<@393119312350543872> what is the easiest way to move EOF tests in ethereum/tests from Prague to Osaka?

**dimitry8570** 10:33
The easiest would be just to refill it using Osaka fork. But as far as I remember eof tool had no fork arg back then. 
Also I see many tests are in Copier format which is just a generated test using some other tool.

Ideally the tests must be migrated to .py
But if you want we can refill it using retesteth

**chfast** 10:41
That would be very helpful. But we need to make the change in evmone first.

**dimitry8570** 10:45
Does eof Prague differs from eof Osaka?

Since there no states, no transactions. Its just container code.

**chfast** 11:57
No, they are the same.

**pdobacz** 15:15
Here is the PR, basically a find-replace. The manually modified .JSON files pass with evmone (with EOF moved to Osaka), but I cannot fill it with retesteth https://github.com/ethereum/tests/pull/1408

**pdobacz** 15:16
And here the evmone one https://github.com/ethereum/evmone/pull/1060, if needed to fill.


### 2024-10-23

**pdobacz** 16:18
<@393119312350543872> this is the ethereum/tests PR which needs refilling (which you offered to do IIUC :), for which I'm very thankful). I can also work on resolving the `retesteth` failure (in the PR), but I'd need some pointers.

**dimitry8570** 16:33
Ah no. Blockchain and state tests we can't fill for osaka and prague. Because there is no support for blockheader fields and eips.

Only eof test format we can.

**dimitry8570** 16:34
The state tests / blockchain must be migrated to .py

**dimitry8570** 16:45
Do you also want to support Prague revision?

**chfast** 20:37
Not really, we just need Osaka. We can patch existing JSON by changing Cancun/Prague → Osaka. Migration is also planned. But because EEST uses Osaka for EOF already, your coverage script will not work.

**chfast** 20:39
Also, please consider merging https://github.com/ethereum/tests/pull/1404: some tests less to care about.

**chfast** 20:48
<@393119312350543872> <@907931206081990666> Ok, forget it, execution tests are only 4 files. I will migrate them.

```
115 /home/chfast/proj/tests/src/EIPTestsFiller/StateTests/stEOF/stEIP4750/CALLF_RETF_ExecutionFiller.yml
128 /home/chfast/proj/tests/src/EIPTestsFiller/StateTests/stEOF/stEIP3540/EOF1_ExecutionFiller.yml
91 /home/chfast/proj/tests/src/EIPTestsFiller/StateTests/stEOF/stEIP5450/EOF1_CALLF_ExecutionFiller.yml
449 /home/chfast/proj/tests/src/EIPTestsFiller/StateTests/stEOF/stEIP4200/EOF1_RJUMP_RJUMPI_RJUMPV_ExecutionFiller.yml
```


### 2024-10-24

**dimitry8570** 05:56
We disabled coverage script on >Prague


### 2024-10-28

**pdobacz** 16:43
How does testing with `EEST eip7692@v2.0.0` look like? Mainly for clients slated for devnet-0?

Update in https://github.com/ipsilon/eof/blob/main/spec/implementation_matrix.md#testing-readiness-matrix as usual pls or lmk.


### 2024-10-29

**_shemnon** 06:33
Not EEST 2.0.0, but I've just ran passing local runs of besu, revm, nethermind, and geth against EEST `main` fixtures generated by evmone.
 besu - branch `main`
 revm - branch `release_50`
 nethermind - branch `feature/evm/eof`
 geth - my repo (github shemnon/go-ethereum) branch `eof/extcodecopy-oob`
 evmone - branch `master`


### 2024-10-31

**chfast** 11:46
merge? https://github.com/ethereum/execution-spec-tests/pull/914

**pdobacz** 15:08
I missed this message. Is marking these 4 as ✅ in the testing table warranted then? 🤔 . That's a 2 week newer set of tests than 2.0.0...

**_shemnon** 20:09
Yes, as well as the 2.0.0 (just ran them locally).


### 2024-11-04

**pdobacz** 08:17
I want to tick off geth in the table and also add a link to your fork/branch. Should I use `eof/extcodecopy-oob` though, this sounds temporary? or is there another long-term feature branch you're using there I can use to link?

**_shemnon** 13:47
Lee me make a long term feature branch after I fully wake up.

**_shemnon** 14:10
Use this one https://github.com/shemnon/go-ethereum/tree/osaka-mega-eof - it's Marius' eof-opcodes + tracing changes, osaka activation, the extcopy fix, and a pectra-4 merge

**_shemnon** 14:10
It locally passes the fixtures

**pdobacz** 17:21
great, ~~txs~~ thx 😅 . And thank you for doing the testing...


### 2024-11-29

**pdobacz** 13:24
A new EOF EEST tests release is out https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692%40v2.1.0. Pls upgrade and report if stuff works (or PR directly to [the testing matrix](https://github.com/ipsilon/eof/blob/main/spec/implementation_matrix.md#testing-readiness-matrix)).

**NOTE**: There are now EOF blockchain_tests with coverage not included anywhere else, so be sure to run these too (they're just state tests wrapped in blockchain format for convenience - good portion of legacy EVM coverage from `ethereum/tests` ported over to EOF).


### 2024-12-01

**jochembrouwer** 20:23
If I understand it correctly the blockchain tests have more coverage than the state tests? What coverage is this? I would not know if there is certain EOF logic which can only be tested by the blockchain tests 🤔 

Side-note: I am planning to fix EthereumJS currently not passing the fixtures soon and will likely get started on that this week 🙂


### 2024-12-02

**pdobacz** 08:06
Yes, as of this EOF pre-release 2.1.0, the blockchain tests have more coverage by the "`eofwrap` tests". These are coming from a subset of `ethereum/tests` state tests with legacy code wrapped to become EOF code, wherever that was possible.

More or less they call all legacy EVM opcodes in EOF contexts and check if they behave as expected (or at least do not cause smoke in the EVM). This is a stop gap solution until `ethereum/tests` are migrated over to EEST (which is ongoing)


### 2024-12-03

**_shemnon** 22:58
Here's some missing memory expansion tests for EOF opcodes - https://github.com/ethereum/execution-spec-tests/pull/989


### 2024-12-05

**jochembrouwer** 19:07
Hi all, currently working on fixing our EOF implementation. The test counts seems to have exploded since Iast checked (which is good! 😄 )

I am wondering is there any implementation I can use to cross-reference the tests via a trace? This would be incredibly helpful 🙂

**_shemnon** 20:07
There are ways to get the traces from all clients, if you know the incantation.  Off hand for geth it is `evm --json statetest <state-test.json>` and for besu `evmtool --json state-test <state-test.json>`.  Geth will need to use my fork (https://github.com/shemnon/go-ethereum/tree/osaka-mega-eof) but for besu you can just use the latest release.

**jochembrouwer** 21:03
Oh right, I should have known this (our t8ntool implementation does not have trace support yet). Thanks 😄

**jochembrouwer** 23:04
RETURNDATALOAD, is this also applied in legacy contracts?

**_shemnon** 23:13
No, the old error performs the same in old contracts.

**jochembrouwer** 23:42
Hey all, EthJS just passes the blockchain tests in https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692%40v2.1.0, but only those in `fixtures/blockchain_tests/eip7692_eof_v1`, not those in the `eofwrap` folder (seems to be current tests but now for Osaka (?)) 

The reason is that our Blockchain test runner reports:

`Error: gas limit decreased too much. Gas limit: 68719476736, min gas limit: 99902343750000000 (block header number=1 hash=0xe689ed9c58578625bd227d3a74f1233aab623186d8a137e92613aa8162b65ef9 hf=osaka baseFeePerGas=7)`

If I check a file (for instance `Cancun/stEIP4844-blobtransactions/eof_wrapped_blobhashListBounds3.json`) then genesis block gas limit is `0x016345785d8a0000` but block 1 gas limit is `0x1000000000`, this is not allowed per the max gas limit increase/decrease rule.


### 2024-12-06

**pdobacz** 15:08
thanks for reporting. Possibly this might be some glitch in evmone which "refilled" these tests. However, IIRC Besu passed similar tests when we were experimenting with this, so not sure. I'll look into this more closely next week. If you're curious whether apart from this these tests pass, you can ignore the gas limit change failures, they should be irrelevant to the gist of those tests.

**jochembrouwer** 15:28
Don't you think this might be on the filling side which fills those blocks? I'll summon EEST here as well 🙂 <@892053833121923094> ?

I will disable the gas limit check to see if we pass, if these are indeed refills we should pass them 🙂

**pdobacz** 16:15
First sanity check to check is whether you pass the "source" tests from `ethereum/tests` v14.1 release (`BlockchainTests/GeneralStateTests` IIRC). The main differences from those old ones are (should be): some bytecode is eof-wrapped and test is targetting Osaka. But I'd still suspect evmone refilling is the culprit, which I'll look into soon™️

**jochembrouwer** 16:17
Ahh wait I just realized that the t8ntool also reports the complete blocks (it should of course do so EEST can get relevant info like state root, block hash) so yeah maybe it's something on your side 🙂

Also a check for Besu maybe that in the blockchain test runner the gas limit check is not enforced? 🙂

**jochembrouwer** 17:07
I get additional errors also 

`Invalid block: base fee not correct block header number=1 `

**jochembrouwer** 18:08
Osaka EOFWrap bugs EthJS / Evmone


### 2024-12-09

**jochembrouwer** 12:53
What is meant by the exceptional halt behavior here? I don't see it in our current (legacy) code. EDIT: nvm, we have this in our code + the changed EOF behavior
[attachment: image.png]

**jochembrouwer** 12:53
From: https://github.com/ipsilon/eof/blob/main/spec/eof.md

Is above still a correct source?

**pdobacz** 13:13
Yes, should be correct, and this point is correct. RETURNDATACOPY behavior changes in EOF contexts (no oob failures, pad with 0s instead)

**jochembrouwer** 13:14
Right yes I'm just reading about RETURNDATACOPY but it does not seem we have this OOB behavior. Will re-run tests but this should definitely trigger something (does not have to be Osaka test 😅 )

**jochembrouwer** 13:14
https://eips.ethereum.org/EIPS/eip-211

**jochembrouwer** 13:51
I'm gonna need some help with a EOF container validation test. It is this container:

`0xef0001010004020001000c0300010015040000000080000261201560015560006000ee00ef0001010004020001000104000000008000000099`

This should fail, I do not see why. Here's the test file

```
{
    "tests/osaka/eip7692_eof_v1/eip7620_eof_create/test_subcontainer_validation.py::test_dangling_initcode_subcontainer_bytes[fork_Osaka-eof_test]": {
        "vectors": {
            "0": {
                "code": "0xef0001010004020001000c0300010015040000000080000261201560015560006000ee00ef0001010004020001000104000000008000000099",
                "containerKind": "INITCODE",
                "results": {
                    "Osaka": {
                        "exception": "EOFException.INVALID_SECTION_BODIES_SIZE",
                        "result": false
                    }
                }
            }
        },
        "_info": {
            "hash": "0xa51fefb40c233fcad35308aa2a73e6e8001e0b8847343a9fe56e5f272cf0e769",
            "comment": "`execution-spec-tests` generated test",
            "filling-transition-tool": "evmone-t8n 0.13.0+commit.2f79e0dc",
            "description": "Test function documentation:\nInitcode mode EOF Subcontainer test with subcontainer containing dangling bytes.",
            "url": "https://github.com/ethereum/execution-spec-tests/blob/eip7692@v2.1.0/tests/osaka/eip7692_eof_v1/eip7620_eof_create/test_subcontainer_validation.py#L794",
            "reference-spec": "https://github.com/ethereum/EIPs/blob/master/EIPS/eip-7620.md",
            "reference-spec-version": "52ddbcdddcf72dd72427c319f2beddeb468e1737"
        }
    }
}
```

**jochembrouwer** 13:51
Test says subcontainer has dangling bytes, I do not get these dangling bytes, the subcontainer looks valid to me.

**jochembrouwer** 14:02
Whoops, it has a data section of 1 where it should have a data section of 0

**_shemnon** 14:21
For a subcontainer all of the bytes should be part of the container in each body section, "dangling bytes" means there are unused bytes (as you discovered from the data section size issue)

**jochembrouwer** 16:01
Yup, thanks, for some reason thought that data section size was 1 and not 0 😅 

Have only 20 tests failing now related to RJUMP targets, so close to passing all container tests 😄

**jochembrouwer** 16:08
Ok, this might  be somewhat alarming, we had the rules for "intermediate bytes" and valid jump targets set over the entire code container, not per code section, this only resulted in 20 tests failing. I would have expected more. 

So if there are two code sections, and section 1 has a RJUMP[0], this will mark in section 2 bytes 1 and 2 thus also as intermediate bytes 😅

**jochembrouwer** 16:10
Anyways, we pass all now 😄

**jochembrouwer** 16:10
(plus the exec tests in blockchain / state tests 😄 )

**pdobacz** 16:13
interesting, which tests triggered that? we recently added some RJUMP/code-section interactions, I'm curious if we should torture this subject a bit more 🙂

**jochembrouwer** 16:17
Here are all tests failing from latest release with this intermediates/jump targets on the entire code instead of per-section
[attachment: message.txt]

**jochembrouwer** 16:17
The unknown error is "invalid RJUMP target" in all cases (changed the error msg to output the validator input so I could isolate them)

**jochembrouwer** 16:18
https://github.com/ethereumjs/ethereumjs-monorepo/pull/3568 Here are all fixes we had to do in order to pass all exec+validation tests

**jochembrouwer** 16:21
I also have another question, are there container test swith Tx initcode mode instead of Initcode mode? There is this extra rule for Tx initcode that the data section should be fully defined IIRC (which is a different rule than "normal" initcode (EOFCREATE) where data section can expand)

**jochembrouwer** 16:22
I think we could also move the eof container tests into blockchain tests, this should work there (also for the tx initcode validation)

**jochembrouwer** 16:23
Here is a simple test regarding the RJUMP one which failed: 

0xef000101000c020003000400060002040000000080000101800001018000015fe50001e00000e500025000

Has RJUMP[0] in the second section, but we marked those bytes as intermediates in the first section 😅

**pdobacz** 16:25
Thanks a lot for this, this is helpful!

**pdobacz** 16:26
to your point
> test swith Tx initcode mode instead of Initcode mode? There is this extra rule for Tx initcode that the data section should be fully defined IIRC (which is a different rule than "normal" initcode (EOFCREATE) where data section can expand)
This doesn't sound right. Initcode should have fully defined data section in both cases (tx or EOFCREATE). Only code pointed to by RETURNCONTRACT (aka deploy code) can have truncated data section, to be appended by aux_data supplied in RETURNCONTRACT

**jochembrouwer** 16:28
Sorry - I meant RETURNCONTRACT here

**jochembrouwer** 16:28
Let me revisit the spec, I might have missed something and overcomplicated my code though

**pdobacz** 16:31
OK, and to answer your question - since there is no distinction between tx and non-tx initcode mode, there are only common container tests for initcode mode in that aspect.

**pdobacz** 16:32
so short answer - yes, there are such tests 🙂

**jochembrouwer** 16:43
Revisited the spec, not sure where my idea of extra tx initcode rules came from. But now it's clear - thanks 😄


### 2024-12-10

**dimitry8570** 11:45
is there a branch where 7702 and eof are activated under prague ?

**pdobacz** 12:32
branch of what repo 🙂 ? you mean any EVM/t8n?

**dimitry8570** 12:33
evmone? but yes at least some t8n

**pdobacz** 12:35
<@275684146658148352> ? I'm not exactly sure how is the 7702 branch on evmone, eof is surely there, just in Osaka, but there are no other Osaka changes there

**dimitry8570** 12:36
ah its in Osaka ?

**pdobacz** 12:36
eof, yes

**gumb00** 14:10
yes, 7702 branch is https://github.com/ethereum/evmone/tree/eip-7702-extcode, EOF is in Osaka there


### 2024-12-11

**marioevz** 14:28
I have a conflicting meeting today but I could join the EOF meeting past the half-hour 👍

**_shemnon** 14:39
Sounds good, I'll hold off on my fuzzing show and tell until 30 unless the meeting runs short


### 2025-01-14

**chfast** 08:43
Hey testing, I see a lot of pydantic validation errors in EOF tests. Anything I can do about it?


### 2025-01-20

**jochembrouwer** 20:32
There is a list somewhere of accounts on mainnet having code starting with 0xEF but I can't find it, does anyone have it?

**pietjepuk** 20:43
https://notes.ethereum.org/@ipsilon/eof-prefix-selection ?

**jochembrouwer** 20:44
Yup that's the one, thanks 😄


### 2025-01-27

**jochembrouwer** 14:43
<@403707149043105803> I did not get the part on todays call regarding EOF + EthJS, are we failing EOF fixtures did I get that correctly?

**_shemnon** 15:04
I don't know he status of EthereumJS, Erigon, or Nimbus-eth as they are not on my testing rig.  Nethermind needs to merge their EOF branch with their pecta work and they had some larger scale changes that are larger than I want to spend time merging and testing.

**jochembrouwer** 15:39
What do you need from us to get us added?

**jochembrouwer** 15:40
I'll first ensure we do pass the latest EOF fixtures (we did last time we checked), but EOF is in our master branch currently. And it can be activated using the Osaka fork (thus runs on top of Prague/Pectra)

**_shemnon** 15:44
100% on fixtures is essnetial for fuzzing

**_shemnon** 15:44
and you consume state tests and activate on Osaka, that is the current requirements.

**_shemnon** 15:45
My fuzzing seeds off of the EEST tests, so a failed EEST is an instant consensus break.

**jochembrouwer** 15:53
Alright I will re-check if we 100% fixtures and if/when that's the case will report back 🙂


### 2025-01-28

**ben_a_adams** 01:23
larger scale than I was expecting 😢  Most of the way through though

**_shemnon** 01:24
Yea, I started and some of those merges looked like I lacked proper context to merge.

**jochembrouwer** 01:39
EthJS passes the state tests here on our `master` branch: https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692%40v2.1.0

We don't pass blockchain tests, but I'm rather sure this will have to do (with most of the cases) with Pectra-updates

**jochembrouwer** 01:41
Actually I just found a PR: https://github.com/ethereumjs/ethereumjs-monorepo/pull/3568

We pass blockchain/state tests here 🙂 https://github.com/ethereumjs/ethereumjs-monorepo/pull/3568#issuecomment-2528744545

**jochembrouwer** 01:43
We don't pass the blockchain tests most likely because of Pectra updates. But we pass EEST on the PR above.

**jochembrouwer** 01:43
How should I proceed? Should I await a new EEST release for EOF on top of "new" Prague?

**pdobacz** 08:30
in order to pass blockchain tests - yes, since the latest EOF EEST release didn't have up-to-date Prague support. Evmone will I think soonbe in a state where we can make such a release.

**ben_a_adams** 16:51
Rebased on devnet-6; updated tests to eip7692@v2.1.0

Pass OsakaEofTests
Fails on some OsakaBlockChainTests, OsakaStateTests (devnet6 issue?)


### 2025-01-30

**_shemnon** 01:34
After adding a couple of tracing fields (https://github.com/NethermindEth/nethermind/pull/8127) I have nethermind fuzzing for a couple of hours so far.  No issues relating to consensus found so far.

**ben_a_adams** 01:56
Merged


### 2025-01-31

**marioevz** 23:20
With the EOF devnet just around the corner I wanted to revive this PR: https://github.com/ethereum/execution-spec-tests/pull/783

Basically with this change we can produce state tests from every `eof_test` by using a single contract deploy transaction and the test container wrapped in an init-container.

The nice thing is that now all `eof_test` would be compatible with `uv run execute` that <@808969530608451584> has been using to crash the past two devnets, so we can run all EOF tests in this mode and wait for the catastrophe 😄

We have 96 tests that fail in state test mode, and it's basically tests that use large containers, and when wrapped in an initcontainer, it's simply not possible to send the transaction. It should be an easy fix to mark these to skip the state test mode altogether, or maybe some other workaround.


### 2025-02-01

**_shemnon** 03:53
Skipping the tests that won't wrap in an initcontainer is fine.  But I think we should throw all other invalid containers individually to each tx pool with a very high priority fee to see which clients attempt to include them.  We should also have some 64k+ initcontainers too (multiple 64k sub-containers)

**_shemnon** 03:55
This will be good as it flexes the txpool and blockbuilding, which we cannot do in reference tests.

**ben_a_adams** 17:27
<@403707149043105803> I've done some heavy refactoring of Nethermind, it passes all Eof tests; but I have a little worry I may have broke some tracing used in fuzzing (as don't think is test coverage there?). So let me know if so

**_shemnon** 18:08
Fuzzing is fine, but one deep fuzzing test broke instantly. I'll need to spend some time reducing it but I'll DM you the raw failed test.

**_shemnon** 23:35
Fuzzing is fixed.  A real interesting test case was discovered.


### 2025-02-02

**ben_a_adams** 19:03
Having issue with 56 of the state tests that should be failing and correctly fail; however end up with a different state root 🤔

Are the state tests on recent devnet? Specifically include the calldata change (EIP-7623)?


### 2025-02-03

**gurukamath** 10:49
In version `eip7692@v2.1.0` of the tests, the following test seems to be implying that there is a `value` that the `EXTDELEGATECALL` call sends which I think is not possible as per EIP-7069. Not sure if I have misunderstood something here but the EELS implementation is failing the test for this reason. Appreciate the help!

**gurukamath** 10:49
```
{
        'test_file': 'blockchain_tests/eip7692_eof_v1/eip7069_extcall/calls/callee_context.json',
        'test_key': 'tests/osaka/eip7692_eof_v1/eip7069_extcall/test_calls.py::test_callee_context[fork_Osaka-evm_code_type_EOF_V1-blockchain_test-extdelegatecall_call_value]'
    }
```

**jochembrouwer** 10:55
I just checked, but the "call_value" here is actually checking what the `CALLVALUE` is in the test. (the opcode `CALLVALUE`)

```python
@pytest.mark.parametrize(
    ["opcode", "destination_code", "expected_result"],
    [
        pytest.param(Op.EXTCALL, Op.ADDRESS, "destination", id="extcall_address"),
        pytest.param(Op.EXTDELEGATECALL, Op.ADDRESS, "caller", id="extdelegatecall_address"),
        pytest.param(Op.EXTSTATICCALL, Op.ADDRESS, "destination", id="extstaticcall_address"),
        pytest.param(Op.EXTCALL, Op.CALLER, "caller", id="extcall_caller"),
        pytest.param(Op.EXTDELEGATECALL, Op.CALLER, "sender", id="extdelegatecall_caller"),
        pytest.param(Op.EXTSTATICCALL, Op.CALLER, "caller", id="extstaticcall_caller"),
        pytest.param(Op.EXTCALL, Op.CALLVALUE, 0, id="extcall_call_value"),
        pytest.param(
            Op.EXTDELEGATECALL, Op.CALLVALUE, "tx_value", id="extdelegatecall_call_value"
        ),
        pytest.param(Op.EXTSTATICCALL, Op.CALLVALUE, 0, id="extstaticcall_call_value"),
        pytest.param(Op.EXTCALL, Op.ORIGIN, "sender", id="extcall_origin"),
        pytest.param(Op.EXTDELEGATECALL, Op.ORIGIN, "sender", id="extdelegatecall_origin"),
        pytest.param(Op.EXTSTATICCALL, Op.ORIGIN, "sender", id="extstaticcall_origin"),
    ],
)
``` (in `tests/osaka/eip7692_eof_v1/eip7069_extcall/test_calls.py` line 582, the `test_callee_context`)

It should check that the callvalue in the initial frame (which executes EXTDELEGATECALL) is propagated to the delegate call frame

**jochembrouwer** 10:59
(So the opcode `CALLVALUE` should be put the `tx.value` on stack, just like in legacy `DELEGATECALL`)

**gurukamath** 11:05
Ah. Right!! Thanks

**jochembrouwer** 11:09
If you want a trace of a specific test let me know, we pass the state tests 🙂

**gurukamath** 11:10
Will do! Thanks. 🙏

**ben_a_adams** 16:08
Could you do me a trace of one of the non returning jumpf tests where the input is larger than stack height? 

e.g. test_jumpf_stack_non_returning_rules 
fork_Osaka-state_test-h-2-ti-4

Not sure why we are calculating state root wrong; I assume mispriced gas somewhere

**jochembrouwer** 16:14
[attachment: alloc.json]
[attachment: result.json]

**jochembrouwer** 16:35
If you need any further info let me know. Not sure what this test does, in the end it only pays the miner, so no contract is being created

**ben_a_adams** 16:37
it fails initcode validation, so doesn't really do much; but we are calculating wrong root which suggests are charging wrong gas for the tx

**ben_a_adams** 16:37
But I also wasn't sure that was the reason 🙂

**jochembrouwer** 16:38
This runs on top of Prague so maybe the calldata stuff has to do with it? I can check if you want

**ben_a_adams** 16:39
Yeah we are running on top of devnet-6; but had lots of merge conflicts bringing it up to date; so think something got lost. Just need to find it now 🙂

**ben_a_adams** 16:53
You spend 53604 gas, we spend 22500 gas 🤔

**jochembrouwer** 16:53
That sounds very wrong, because you need to charge the create contract gas of 32k

**ben_a_adams** 16:54
ball park of how much we are off by

**jochembrouwer** 16:54
So if tx creates a contract then the intrinsic base cost immediately goes up from 21k to 21k+32k

**ben_a_adams** 16:55
oh that is kinda weird

**jochembrouwer** 16:56
Also wonder where the 22.5k - 21k = 1500 gas comes from, oddly specific 😅

**ben_a_adams** 16:57
using floor cost not intrinsic cost; looks like EIP-7623 merge issue

**jochembrouwer** 17:01
Nethermind EOF fixtures thread

**ben_a_adams** 22:27
Ok all state tests passing; thank you <@508125616940515329>


### 2025-02-04

**chfast** 08:49
Should we add any new test cases?

**ben_a_adams** 12:42
Was reverting state changes on deploy fail; was our error (I think).

Does make me wonder what happens (and what should happen) if you send value to the expected contract address and the deploy fails due to invalid code; should you get the value back or is it potentially lost? 🤔

**ben_a_adams** 12:43
Oh, perhaps you can't send as no To address

**ben_a_adams** 12:47
So no; no new cases

**jochembrouwer** 13:04
The tx call frame itself will end once you deploy the code. So if that fails, there is no "call frame" available to perform any other operations (such as interacting with the contract / sending value) 🙂

**gurukamath** 13:08
Have all of the `evmone` tests mentioned in the implementation matrix been ported over to EEST?

**chfast** 13:10
<@425343240212971521> is still working on porting them. But they are still available in the evmone's releases.

**_shemnon** 15:16
The value in a contract creation account is the "stipend" and is set as the account's initial balance.  But if the EOF is invalid then the account is not generated, and hence no value is transferred in.

**ben_a_adams** 16:07
Might need a test for this then if isn't one? 🤔


### 2025-02-05

**_shemnon** 16:10
EOF Osaka Testnet Plan - https://notes.ethereum.org/@ipsilon/eof-testnets-plan

**_shemnon** 16:10
<@&595685821026271242> can I get ^^ pinned?


### 2025-02-06

**draganrakita** 21:23
<@403707149043105803> can you add a readiness list with the client that are good to go for Osaka-0.

**draganrakita** 21:23
Reth is ready, code is on main

**draganrakita** 21:24
Nethermind is ready and rebased, besu etc.

**gakonst** 22:05
Would love if we can get a live long-running devnet up ASAP, after a Kurtosis one locally

**ben_a_adams** 22:47
What if we went with PeerDAS enabled and just picked 1 CL; would that make it easier to setup up?

**_shemnon** 23:07
Kurtosis has issues, the package is only set up to produce Pectra or Fulu, not a hybrid Electra/Osaka.  So any kurtosis network will need to decide if we want the PeerDAS or FOCIL protoypes alingside it, addin un-needed complexity.

**_shemnon** 23:08
Which single CL would be the most stable?  I'm unfamiliar with their current dev processes.


### 2025-02-07

**ben_a_adams** 01:21
I assume PeerDAS as that seems to be the given for Fusaka; and FOCIL is a maybe?

**_shemnon** 01:22
TBD, but that's the startig position for Fulu negotiations.

**_shemnon** 01:22
I'd say FOCIL starts in Glamsterdam.

**ben_a_adams** 01:23
<@755590043632140352> what PeerDAS CLs would you recommend as most stable; for EOF devnet? (since active on x)

**ben_a_adams** 01:25
Also asked in https://discord.com/channels/595666850260713488/598292067260825641/1337232496017936437

**potuz** 01:27
I only know Prysm is stable, not long ago they were the only client in the devnet. But I think lighthouse is now fully featured? And all other clients are about to? At least they all claimed in the last call that they were devnet4 ready

**potuz** 01:29
That would be my first recommendation for you cause then you don't need to worry about client key allocation. Just start with a single CL and you can add keys as needed later

**ben_a_adams** 01:30
We only need 1 CL type at this point; as not trying to test CLs in this devnet would be noise; so Prysm sounds like the one if have been running stable for a while

**potuz** 01:32
Yeah just start and get the devnet rolling, clients can jump in. I think what we want is to have this rolling now so that if it's stable quickly we can just cut a new fork soon, and if it's not we can always add features we're coding in parallel to it

**parithosh** 02:43
So the initial plan was to just use older versions of the CL for EOF testing so they ignore FULU (this is the approach we use in PeerDAS, just in reverse). However, when i tried this with a few clients i got FCU errors (e.g: `"forkchoiceUpdatedV3 must only be called for cancun payloads"`). 
e.g of this config, which recognizes FULU but has little peerDAS logic (so technically should work):
```
participants:
  - el_type: geth
    el_image: ethpandaops/geth:osaka-mega-eof
    cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:unstable
    count: 2
global_log_level: info
network_params:
  electra_fork_epoch: 1
  fulu_fork_epoch: 2
  seconds_per_slot: 4
additional_services:
  - dora
snooper_enabled: true
```
`kurtosis run github.com/ethpandaops/ethereum-package --args-file=./<file> --image-download always`
1. Use PeerDAS branches for EOF testnets: I really dislike this approach, we're still launching peerdas-devnet-4 and it makes co-ordinating changes a lot harder. Irrelevant bugs could pop up and just waste time debugging it. cc prysm/lighthouse, when i tried the `ethpandaops/prysm-beacon-chain:peerDAS-01705d1` or `ethpandaops/lighthouse:peerdas-devnet-4` branches, I still got `"forkchoiceUpdatedV3 must only be called for cancun payloads"` even though Fulu was clearly enabled `[cl-2-prysm-geth] time="2025-02-07 02:24:46" level=info msg="Upgraded state to" prefix=state version=fulu`.
e.g of this config (that should also theoretically work):
```
participants:
  - el_type: geth
    el_image: ethpandaops/geth:osaka-mega-eof
    cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:peerDAS-01705d1
    count: 2
global_log_level: info
network_params:
  electra_fork_epoch: 1
  fulu_fork_epoch: 2
  seconds_per_slot: 4
additional_services:
  - dora
snooper_enabled: true
```
`kurtosis run github.com/ethpandaops/ethereum-package --args-file=./<file> --image-download always`

**parithosh** 02:43
2. I modify our genesis generation tool to set Osaka_Time but not FULU_EPOCH. This would just live in a eof fork, i can consume the fork in kurtosis and in our devnet tooling. Eventually when we merge the two features, i can get rid of this. I pushed the changes for this in a branch, so if you use the config with `ethpandaops/lighthouse:unstable`(first one), then run kurtosis with `kurtosis run github.com/ethpandaops/ethereum-package@try-eof-only --args-file=./<file> --image-download always` then you get a genesis in which FULU_FORK_EPOCH is just hardcoded to 9999999, but osakaTime happens as expected (i.e EOF without PeerDAS). This however led to the same `error: ServerMessage { code: -38005, message: "Unsupported fork" }, service: exec` bug as before.

**parithosh** 02:44
I'd need some help at this point to figure out if its the EL or the CL causing the forkchoiceUpdatedV3 issue. I would assume its the CL, but in option 2. the CL doesn't even have a fork change from electra.

**parithosh** 02:45
Note: All my testing for the EL was on geth, this is mainly due to geth printing out all the genesis info it reads in the logs (so its easier for me to validate changes). I can retry it with nethermind/besu in a few hours in case someone else doesn't do it first. There was also an electra issue when i was trying nethermind + geth, so i reckon there's some spec difference in electra that's on the eof branches that might be adding some issues, but we can get around that by using a single client config for now and deal with it one bug at a time.

**potuz** 03:05
I really think you'll be better off with Osaka+Fulu and if you're scared of stability of peer DAS just use a single CL

**potuz** 03:06
Having a mixed fork can lead to unforseen debugging that may be subtler than just a straight out CL bug.

**parithosh** 03:09
Yeah but I tried all approaches and they all fail. There's a bug that needs fixing.

Option 1. And it's example is what you state should work(and I agree, it should in theory). And it doesn't right now :/

**nishant0** 03:29
Whats the bug with prysm <@199561711278227457> , We can't start up ?

**nishant0** 03:30
<@&595685821026271242> ^

**nishant0** 03:30
I see this:
> forkchoiceUpdatedV3 must only be called for cancun payloads

**parithosh** 03:31
It's not at startup, so prysm forks through fine until fulu. Once fulu is activated, it fails with the fcu issue.

**nishant0** 03:31
ah, ok i see this in geth

**parithosh** 03:32
This is after me using a peerdas branch, in which fulu should activate peerdas and theoretically be compatible with eof

**nishant0** 03:32
```go
        if api.eth.BlockChain().Config().LatestFork(params.Timestamp) != forks.Cancun && api.eth.BlockChain().Config().LatestFork(params.Timestamp) != forks.Prague {
            return engine.STATUS_INVALID, engine.UnsupportedFork.With(errors.New("forkchoiceUpdatedV3 must only be called for cancun payloads"))
        }
```

**nishant0** 03:32
Basically the EL realises its not cancun or prague and complains

**parithosh** 03:33
Got it. So Osaka Time isn't configured in geth even though it spits it out as a configured fork in the startup logs?

**nishant0** 03:33
well, geth needs to add in an exception in its FCUv3 method

**nishant0** 03:33
for osaka

**parithosh** 03:33
I haven't tried nethermind, yet, but then it should work?
 
```
  - el_type: nethermind
    el_image: ethpandaops/nethermind:feature-evm-eof
```

**parithosh** 03:34
Thanks!

**nishant0** 03:34
yeah, I think nethermind should work if they have the osaka exception

**parithosh** 06:31
okie this works ❤️ 
May the EOF devnet cycle commence! (thank you for the bug find Nishant!)

```
participants:
  - el_type: nethermind
    el_image: ethpandaops/nethermind:feature-evm-eof
    cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:develop-557c5be
  - el_type: reth
    el_image: ethpandaops/reth:main
    cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:develop-557c5be
  - el_type: besu
    el_image: ethpandaops/besu:main
    cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:develop-557c5be
global_log_level: info
network_params:
  electra_fork_epoch: 1
  fulu_fork_epoch: 2
  seconds_per_slot: 4
additional_services:
  - dora
snooper_enabled: true
```

To run it: `kurtosis run  github.com/ethpandaops/ethereum-package --args-file=./<file> --image-download always`

What you get:
- Local devnet with 3 clients, It uses regular electra for the CL and enables EOF for the EL. There is no major PeerDAS component involved, so bugs found should be mostly EOF related. 
- You can add a tx spammer, blob spammer via the `additional_services`
- If you have external tests/tooling/fuzzers, you can point it to the RPC kurtosis gives you to add a load. You can use the `static_ports` feature if you want to pre-code in endpoints for tests
- Assertoor can fire off certain EEST tests against a running devnet, have a look at how we do it in pectra. We would need a folder here for EOF-tests (https://github.com/ethpandaops/assertoor/tree/master/playbooks), Have a `all.yaml` test that runs every EOF test and then have a bunch of scenario specific EOF tests separately so we can choose if we want to trigger one scenario or all. Example pectra EEST that needs modifying for EOF: https://github.com/ethpandaops/assertoor/blob/master/playbooks/pectra-dev/execution-spec-tests.yaml . **PRs welcome!** Or we'll try to get to it once pectra stuff subsides.

**parithosh** 06:31
and geth is missing due to the bug Nishant mentioned, once they are fixed we can add it to the matrix

**_shemnon** 16:46
Looks like only Nethermind is building blocks and forking to Osaka, Besu and Reth aren't recognizing the config.  So there is some non-EOF plumbing we need to fix in at least these two.  Another quirk is that Besu won't build cancun or prague blocks because of the EngineForkChoiceUpdated version being called pre-cancun. Once we get a clean kurtosis run we can run the devnet.

**_shemnon** 19:55
Update: my besu and reth "main" images were very out of data.  Two "docker pull"s later and 100% attestations.


### 2025-02-08

**_shemnon** 03:45
🚨  Minimal Viable Kurtosis achieved: https://gist.github.com/shemnon/3854a75448dff222b04a09909ad1394c

**_shemnon** 03:48
However... EEST execute causes Nethermind to fork off.  Not sure why yet.
```
uv run execute remote \
  --fork=Osaka \
  --rpc-endpoint=http://<kurtosis-json-rpc>/ \
  --rpc-seed-key 04b9f63ecf84210c5366c66d68fa1f5da1fa4f634fad6dfc86178e4d79ff9e59 \
  --rpc-chain-id 3151908 \
    tests/osaka/eip7692_eof_v1/eip3540_eof_v1/test_execution_function.py
```

**_shemnon** 03:49
EEST tests are also not all execute friendly.  From not deploying test contracts to transaction gas limits, we will need to do some cleanup before we can turn it into a spammor.

**_shemnon** 03:49
(I cannot get blockscout to work in the MVK, so debugging it is a bit hard)

**_shemnon** 21:38
I just realized why EEST execute is having so many failures... all of the deploy contract wrappers are all in legacy mode.  So if a pre-positioned contract needs to be an EOF contract it's not getting deployed properly.


### 2025-02-11

**_shemnon** 15:03
EEST execute isn't going as smoothly as I hoped.  So I'm going to switch tracks, I'll write assertors for things I know have forked the fuzzer.  My working kurtosis already forks out nethermind because of legacy initcode creating EOF in contract creation processes, for example: https://gist.github.com/shemnon/3854a75448dff222b04a09909ad1394c/ - This jibes with Assertor's purpose to quickly shake out known bugs.

**parithosh** 15:16
If these are longer term tests, could you add it here under a folder called eof-dev? https://github.com/ethpandaops/assertoor/tree/master/playbooks

we can then also have an `all.yaml` under eof and calling that will call all the underlying tests

**_shemnon** 15:20
After osaka-devnet-1 I'll start doing that.  We still have some incompatible changes in the pipeline over the next month.

**_shemnon** 15:21
(specifically, the EOF containers/opcodes may be different for devnet-1, but then we will start locking down non-security related breaking changes to most areas at that point)

**_shemnon** 22:58
Do we want to spin another release of the EIP7692 EEST tests or is the 2.1.0 release from november sufficient?


### 2025-02-12

**ben_a_adams** 09:28
Reason Nethermind was forking should be fixed

**parithosh** 10:25
fix is in the same branch?

**ben_a_adams** 10:45
Yep `feature/evm/eof`

**_shemnon** 17:57
In getting the testnet prepared we discovered (different) bugs in Geth and Nethermind around EIP-7698, the contract creation EIP.  In a great twist of irony this is one feature that the road map has us removing in testnet-2.

What are peoples opinions in moving TXCREATE from testnet-2 into testnet-1, and dropping EIP-7698?

**_shemnon** 17:58
That would move all breaking changes into the next testnet and make testnet-2 + into feature add only testnets.

**_shemnon** 17:59
Basically the argument is why fix and test code that we already plan to delete?

**_shemnon** 20:51
🔗 devnet 0 - https://eof-devnet-0.ethpandaops.io/

**_shemnon** 20:52
Also, I pushed a geth nonce fix for EIP-7698, can we get the geth nodes refreshed?

**racytech** 21:58
I am not sure if 2.1.0 tests are Pectra "aware", so I guess we want another fresh release

**_shemnon** 23:28
Also, I pushed a geth nonce fix for EIP-


### 2025-02-13

**_shemnon** 20:20
faucet is down - https://faucet.eof-devnet-0.ethpandaops.io/ - any workarounds?

**_shemnon** 21:39
Also, same with blockscout block explorer


### 2025-02-14

**parithosh** 02:59
i would assume the same RPC error is affecting both, any idea what changes in the RPC with EOF?

**parithosh** 03:00
ah the RPC node backing both is down

**parithosh** 03:00
checking as to why

**pk910** 11:47
tooling node is up now, so all services depending on it should work too 🙂
(faucet, blockscout, ...)

**_shemnon** 21:08
the rpc node and bootnode fell behnid again.  Can those be put onto geth 82db28ab or 8b82cf4b, both of which seems to be holding up?

**_shemnon** 21:09
They tagged a bad block, and are on the version without my nonce fix for EIP-7698

**_shemnon** 23:04
Nethermind forked off at block 17804.  This is a known failure and is expected as I'm throwing the EEST tests at the chain. A new test was added prior to the devnet launch, this is a EIP-7698 related failure. https://github.com/ethereum/execution-spec-tests/pull/1211/files#diff-eda6fa2d6c5e6be140d2bd956385690ffd64d12ae4b4085c2adf691aeb8dbdf4R258


### 2025-02-15

**ben_a_adams** 07:17
Could we get a new version of the eip7692 test releases with the latest changes? (e.g. > eip7692@v2.1.0)


### 2025-02-16

**_shemnon** 04:29
<@808969530608451584> can we add the latest nethermind to the list of fleet upgrades too? ethpandaops/nethermind:feature-evm-eof-6350b85 - that should bring things back to 100% participation and no bad blocks.

**pk910** 14:02
updated 👍

**_shemnon** 14:15
Nethermind is catching up, but the rpc and bootnode are still on broken versions.  eof-devnet-0-8b82cf4 and osaka-mega-eof-82db28a both appear to be working versions.

**pk910** 14:28
rpc and bootnode should be geth nodes.
I'm checking why they're not progressing

**pk910** 14:31
Oh, I see, I missed updating them for a previous geth image bump 🙂

**pk910** 15:49
bootnode & rpc are up again too 🙂

**_shemnon** 17:54
Prysm reth 2 looks to have crashed.  Reth 1 is fine so it's not a consensus failure.

**_shemnon** 17:55
But block explorer and rpc look to be up to date.


### 2025-02-17

**ben_a_adams** 01:49
Did a fix for Nethermind and EthStats (as we were sending hex values), same branch 0258716; isn't urgent

**_shemnon** 03:08
new package built - ethpandaops/nethermind:feature-evm-eof-0258716

**parithosh** 05:41
<@814151075601973278> mentioned that erigon now has an EOF branch they want to test. Could you test `eof-devnet-0` locally <@403707149043105803> and once you give the go-ahead, we can add erigon to the live devnet

**parithosh** 06:13
Also prysm-reth-2 seems down, while prysm-reth-1 is up. So likely some node specific issue, in case someone from reth can investigate.

**racytech** 08:12
Currently not all the tests are passing, still have few failing

**closer__** 14:28
Also prysm-reth-2 seems down, while

**_shemnon** 14:42
@racytech mentioned that erigon now has


### 2025-02-24

**chfast** 14:48
We didn't deploy EEST on the eof-devnet-0, did we?

**marioevz** 15:25
I don't think so, I think <@403707149043105803> was running `uv run execute` in a local devnet but not the actual devnet-0, but please correct me if I'm wrong

**_shemnon** 15:26
the only success I was having with run execute was deploying the contracts.  There were TX issues relating to upfront cost that kept the executions from happening.  But all the initcode was fine.

**marioevz** 15:27
For the Devnet-0 release from EEST of EOF, I'd like to merge Pawel's PR before tagging, I'm currently reviewing 👍

**chfast** 16:53
There are still some gaps in the test coverage we know about

**pdobacz** 18:20
On that topic: I just checked `eofwrap` locally with `master` evmone - seems to be working fine. It seems 7623 has taken down some more tests from the 1559 bunch (intrinsic gas changes), but we can live without these. All the legacy opcodes we intended to test in EOF are still covered 👌 .

Since `eofwrap` has never been disabled for EOF test releases, it doesn't need to be reenabled. The next EOF release should include it (which I'll test on the ipsilon fork in a second, just to be sure)

**racytech** 22:59
I am a bit confused with the error returned from `eof_tests/eof_create/subcontainer_validation/container_both_kinds_same_sub`. from the description `Test subcontainer conflicts (both EOFCREATE and RETURNCONTRACT Reference)`. this test expects `INCOMPATIBLE_CONTAINER_KIND` error, but evmone seems to return `AMBIGUOUS_CONTAINER_KIND` when both instructions refer to the same subcontainer. Not much of a difference,  but still would be good to know what kind of error it should return

**_shemnon** 23:06
That it fails is what is important.  The specific failure is advisory.  Perhaps we should update the test.

**racytech** 23:13
Just want to make sure I am hitting the right error, when it expects me to do so

**_shemnon** 23:14
The issue we have is that the parsers sometimes go about valiation in different orders, so when there are multiple failures we cannot say "must fail with this code".  However, this appears to be the case of a client updating their error message and the test harness not being updated to reflect the new name is the same failure category as the old one.

**_shemnon** 23:15
Just focus on pass/fail, the error codes give you signal as to why it should be failing, in the event the validator claims it passes.

**racytech** 23:15
got it, thanks!


### 2025-02-25

**pdobacz** 18:29
Pleased to announce EOF EEST release v.2.2.0 https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692%40v2.2.0. There's a lot of new tests and changes (notably, being based on top of proper pectra-devnet-6 spec). Pls report back with whether your client passes the tests (state, blockchain & eof) here or at https://github.com/ipsilon/eof/blob/main/spec/implementation_matrix.md#testing-readiness-matrix


### 2025-03-07

**ben_a_adams** 10:43
Nethermind fails 2 test_rjumpi_max_bytecode_size state tests (bug fixed ✅); have more Blockchain tests (SStore combos and TransactionInit), but first time have run them so checking running correctly

**pdobacz** 16:06
just to be confirm - passing state and eof tests, but bc tests not sure yet, for that v2.2.0 release?

**ben_a_adams** 16:09
Yes passing state and eof for v2.2.0; but not all bc tests (failing 5583 of 16185). Looking into it


### 2025-03-08

**ben_a_adams** 08:13
Was another silly bug  (both prior and this were off by 1 in validation size checks); all 16k new Blockchain tests passing too ✅   

https://github.com/ipsilon/eof/pull/183

**pdobacz** 08:55
when you have a moment can you point to the bugfix and also a specific example of a bc test which triggered the failure? It seems like we only have that bit of coverage in the new blockchain tests, which actually might be ones be coming from an "auxiliary" filling tool. So maybe there's a test to add to the main EEST test set, in order to cover this more properly.

**ben_a_adams** 21:56
<@403707149043105803> were we to tag as `eof-devnet-0`?
[attachment: image.png]


### 2025-03-13

**parithosh** 10:12
Is the doc [here](https://notes.ethereum.org/@ethpandaops/eof-devnet-0) up to date? Specifically, the exec spec test release?

TLDR: PeerDAS is starting to incorporate changes that need the EL, so its easier for us to build on top of a "snapshot" of the EL that's considered stable. 

So i'd like to propose all ELs build on top of exec spec tests eip7692@2.1.0 (if thats latest), that way we can proceed with blob increase testing (gas schedule needs fulu on the EL side) as well as cell proof computation changes without needing to keep up with EOF. Once eof-devnet-1 is done and feature frozen, we can bump the EL peerDAS branch again and eventually discuss merging everything in.

**pdobacz** 10:52
There's a newer release https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692%40v2.2.0.  Otherwise up-to-date for eof-devnet-0. eof-devnet-1 is planned have a bunch of updates on top

**parithosh** 10:57
updated 🙂

**louistsai0402** 13:06
Hello <@547171287831805972>  I would like to know if I could contribute these two issues, thank you!
https://github.com/ethereum/execution-spec-tests/issues/695
https://github.com/ethereum/execution-spec-tests/issues/1005

**danceratopz** 13:07
Thanks for reaching out Louis! <@425274498732916736> could you please check the status of these issues - Louis would love to contribute to an EOF-related test!

**racytech** 19:58
sorry <@403707149043105803>, I think you saw what I wrote, turns out I was comparing valid_index with invalid_index, thinking that both were valid_index tests in `eofcreate/returncontract`, but there is still weird thing that, for some reason only valid_255 doest not pass, anyways looking into that


### 2025-03-18

**racytech** 14:23
Do we need to pass `blockchain_tests_engine` as well?

**pdobacz** 14:29
As far as I can tell, the extra coverage from running `blockchain_tests_engine` is fairly orthogonal to EOF. I remember this has been discussed somewhere but can't remember the details - can someone from STEEL definitely say if and when we'll encourage or require running `blockchain_tests_engine` as well?

So for now we always were tracking passing of `state_tests`, `eof_tests` and `blockchain_tests` only

**racytech** 14:39
I just noticed that there is no `blockchain_tests_engine` row, probably something extra to make sure everything works right I guess

**chfast** 16:28
Hi <@850939574217342978>,

Sorry for being late to the party, welcome.

I will try to check ASAP if these issues are up to date, but I think you are good to go.

For EOF tests overview we also have this tracker and you are free to pick anything not done there. Before adding new tests though, try to find if such tests don't exist already (this is usually the same work as figuring out where to physically put new tests). Finally, ping us that you started working on something.

GLHF


### 2025-03-19

**louistsai0402** 13:07
Thank you so much! I will review the issues.

**louistsai0402** 13:18
However I might not be able to get started until April (preparing for the upcoming ETH Taipei！).

I’ll let the team know when I begin working on some issue.

**chfast** 15:31
<@892053833121923094> These are all tests from ethereum/tests (in pytest format already). We are regularly reviewing these tests and submit PRs to EEST with cleanup tests. So this PR is good tracker what is left to migrate / review. Line count / file count should only go down 🙂 https://github.com/ethereum/execution-spec-tests/pull/1169

**chfast** 15:34
This is evmone coverage for EEST@EOF tests: https://app.codecov.io/gh/ethereum/evmone/tree/master/lib%2Fevmone?flags%5B0%5D=eof_execution_spec_tests

**marioevz** 15:50
shared with eest team, thanks so much 👍

**parithosh** 16:45
Could we have a list of client devs working on eof for each client team? We're making a new role per person, this role gets tagged on the devnet-alert chat here ⁠https://discord.com/channels/595666850260713488/1340943817653616742 so that everyone involved knows there's a bug in the client and gets daily hive updates.

**pdobacz** 21:47
oh, I was expecting it to be even more 100%-ish. Some lines missed are unreachable, or irrelevant plumbing or unused "advanced/JITing" mode, but there are some gaps to identify and fill here and there. So my info on the call was not up-to-date. (note however, that you get a few % more if you turn `ethereum_tests` flag on as well). I also have a feeling some gaps are due to [7702-EXT*CALL interaction PR](https://github.com/ethereum/execution-spec-tests/pull/1309) not in the 2.2.0 release yet.

Should I write down some explainer to help navigate this report?


### 2025-03-20

**pdobacz** 06:44
yeah, was thinking about gas fraction too, but didn't have yet time to analyze all the use cases people posted recently

But maybe let's have this discussion in <#706868829900505180>  to not hijack the testing channel

**jochembrouwer** 06:47
Oh sorry, good point, that would be a better spot

**jochembrouwer** 06:47
Will re-post it there -> Done

**chfast** 09:09
Well, there is a lot of details here. You need to know where to look. We can try to filter out unrelated code, but for now it looks the owners of the code should report what's missing.

**pdobacz** 09:14
I don't know codecov well - filtering happens on the source code level or can do in the GUI?

**chfast** 09:16
You can filter in the config file, but there is a lot to explain https://github.com/ethereum/evmone/blob/master/codecov.yml

**pdobacz** 09:23
ah no, I don't think that'll work in practice. I'll write an explainer for now, since we shared the report, but medium-term probably better to invest in EELS coverage

**chfast** 09:30
I can make better report with clang tools, but this is a bit of work

**pdobacz** 09:50
Here's the quick explainer https://notes.ethereum.org/@ipsilon/evmone-eof-codecov-explainer if anyone wants to dig deeper<@892053833121923094> <@425274498732916736>

**chfast** 10:32
Nice.

**jochembrouwer** 11:51
Could I get access to this one? EthJS wants to do stuff with coverage as well, but in the first place still for Pectra 🙂 (And then EOF)

**pdobacz** 12:26
ah, sorry, I forgot to open to reading. Try now.

**jochembrouwer** 12:28
Yes works, thanks 😄

**jochembrouwer** 13:01
Cool this is basically what EthJS also wants to do (for Prague, but also for EOF). 
Did you run the codecov reporter with any fancy flags? https://app.codecov.io/gh/ethereum/evmone/commit/26cdd854106cbcbb4d817cfd5e0d2b1ee41bcd21/tree/lib/evmone?flags%5B0%5D=eof_execution_spec_tests&flags%5B1%5D=ethereum_tests&dropdown=coverage (can I see this somewhere?)

**jochembrouwer** 13:04
I'm mainly interested in things like branching factor and how this is being reported (I'm not sure if I'm using the correct term here). So for instance if you have `if (a or b)` then this would "branch" on a=true and b arbitrary but also b=true and a arbitrary. And if some of this is not hit, then it would flag it as not completely covered (might also be called something different than branching factor, should study coverage terms)

**pdobacz** 13:12
https://github.com/ethereum/evmone/blob/master/circle.yml and https://github.com/ethereum/evmone/blob/master/codecov.yml, but maybe there's more config going on somewhere

**jochembrouwer** 13:13
Great, thanks 😄 👍

**chfast** 13:35
Yes, we use these flags (https://github.com/ethereum/evmone/blob/master/circle.yml#L230). Separately for ethereum/tests, EEST, EEST EOF, and internal tests.


### 2025-03-24

**racytech** 11:57
<@403707149043105803> can you please test my branch on your machine? I have no issues passing all  EEST EOF tests, kurtosis with your config also seems have no issues except that for some reason with the `el_forkmon` enabled kurtosis wont run. This is the branch https://github.com/racytech/erigon/tree/v3.0.0-eof


### 2025-03-25

**racytech** 21:09
hey <@403707149043105803> any updates on this?


### 2025-03-27

**_shemnon** 00:04
For a good fuzz you need to implement the fields in https://eips.ethereum.org/EIPS/eip-7756 - at least `functionDepth` and `section`

**_shemnon** 00:11
Also, note that PC=0 is the beginning of the container for tracing, not the start of the code section or the first code section.  So the first PC of an EOF container will typically be pc=19 or some other number in the teens

**_shemnon** 00:11
(sorry for the delay, been chasing other dragons)

**racytech** 09:21
added, should be ready

**jochembrouwer** 18:15
I think I missed a lot of EOF updates lately. Is there a central source somewhere about the devnets? Am I correct that eof-devnet-0 is not yet up? And eof-devnet-1 expands eof-devnet-0 with "new" EOF EIPs? And devnet-2 adds even more? Are these supposed to be launched X weeks after the other network launched, or all at the same time? I listened to ACD but I think I am not yet getting the point of these 3 devnets 😅  

I also have a PR for the InitcodeTransaction https://github.com/ethereum/EIPs/pull/9561
We cannot use 0x05 for tx type since this is used in 7702 authority signing

**jochembrouwer** 18:15
If there is a doc somewhere regarding the devnet testing plan (and also EEST tests for these devnets) please link me to that, I'd gladly study it 😄

**jochembrouwer** 18:52
Nvm, found it https://notes.ethereum.org/@ipsilon/eof-testnets-plan

**_shemnon** 18:56
It's up - https://eof-devnet-0.ethpandaops.io/

**jochembrouwer** 18:56
Yup thanks, I saw in the docs also 🙂

**jochembrouwer** 18:58
I'm trying to figure out the reason why we need InitcodeTransaction. I believe the reason is code introspection. But in https://eips.ethereum.org/EIPS/eip-7698 the only way to create the first EOF contract is to have `to: null` and calldata which marks it as EOF container. How can we then still do code introspection? Or is there another reason why we need the initcode transaction? I can't seem to find this out 😅


### 2025-03-28

**chfast** 13:29
This is not about code introspection, but about being able to have factory contacts: a contract which is able to deploy new previously unseen contracts.

**jochembrouwer** 13:31
Ahhhh gotcha! With the older version supplying the containers to the factory contract was not possible, and with this EIP it is. Had not though about it that way 🙂 Yup makes sense, thanks! 😄


### 2025-04-02

**ben_a_adams** 16:00
Nethermind code coverage https://github.com/NethermindEth/nethermind/actions/runs/14223770958/artifacts/2868645209

Having issues opening it, is very large; many tests 😅

**ben_a_adams** 16:04
Will see if can change to easier format

**pdobacz** 16:32
re-posting what evmone does - I indeed have posted it here earlier, but still could be a suggestion on what can we use to report coverage from CI https://notes.ethereum.org/@ipsilon/evmone-eof-codecov-explainer (link inside)


### 2025-04-03

**jochembrouwer** 16:36
For the fuzz trace-based testing, what components of the JSON trace do we need to support? Are there any sample test vectors to ensure that our JSON traces are formatted correctly (and report the correct data)? To ensure that if a divergence is found, it is in the EOF implementation, and not in the trace specification

**_shemnon** 20:37
EIP-7756 is the tracing spec that we are using for EOF.  Essential fields for fuzzing are:
* `depth`
* `pc` (zero is container start, across all sections)
* `section` (for all contracts in an EOF container, even if section=0)
* `functionDepth` (for all lines covering code in an EOF container, even if depth=1)
* `gas` (this is gas remaining)
* `op`
* `opName`
* `stack` (at least 7 entries deep)

**_shemnon** 20:39
I would like to add memorySize to the list, but there are some outstanding issues with how Nethermind calculates it's memory expansion that are blocking that.

**jochembrouwer** 21:54
Yes we also have problems with memorySize but we can get around it by caching the value before calculating the gas

**jochembrouwer** 21:54
Alright thanks a lot. <@403636673914863626> here are the fields 🙂

**jochembrouwer** 21:55
I see `gasCost` is not part of this?

**_shemnon** 21:56
No, what is consensus critical is how much gas there is to spend.  The same issues around memory size also impact gas cost.

**jochembrouwer** 22:01
Call depth starts at 1?

**jochembrouwer** 22:02
And `pc` thus does not start at 0, but at something like 20 (first op in first code section)

**_shemnon** 22:02
Yes, as does function depth.  and yes, section zero tends to be around 20 or so.  Depending on the contract


### 2025-04-07

**pdobacz** 16:43
There is a new release of EOF EEST tests - v2.3.0. This is planned to be the last eof-devnet-0 release, from now on we will be moving forward with merging the changes for eof-devnet-1 spec

https://github.com/ethereum/execution-spec-tests/releases/tag/eip7692%40v2.3.0

We encourage teams to still update to this release before working on devnet-1, as it features a lot of new coverage, which would be good to be green before introducing the breaking devnet-1 changes :).

Pls report passing of the tests as usual

**acolytec3** 19:32
Is there a specific fuzzer application (or flag in the EEST framework) that I can try running our t8n implementation against?  I've got a draft of the EIP-7756 tracing ready to go and I am getting seemingly good results from the traces produced when running EOF tests

**_shemnon** 19:33
My fuzzer uses the outputs of EEST, not t8n.

**acolytec3** 19:38
ah, ok, so is it something that normies can run off the output from `--traces` in EEST?  I mainly just want to see if we're formatting the trace fields correctly, etc.

**_shemnon** 19:46
Yes, that's typically how I develop tests.

**_shemnon** 19:49
my typical test shell script for test development
```
rm -rf debug/besu_dev
mkdir debug/besu_dev

if [[ $1 =~ 'tests/' ]]
then
  TESTS=${1}
  shift
else
  TESTS=tests/osaka/eip7692_eof_v1/
fi

uv run fill \
  --fork=Osaka \
  --t8n-dump-dir  debug/besu_dev \
  -v \
  $TESTS \
  --evm-bin $HOME/git/shemnon/besu/build/install/besu/bin/evmtool  \
  --evm-dump-dir  debug/besu_dev \
  -traces \
  --html=debug/besu_dev/report-osaka.html \
  > debug/besu_dev/res.txt \
  2> debug/besu_dev/err.txt
```


### 2025-04-12

**ben_a_adams** 17:40
Nethermind failed the new ambiguous tests; now fixed, looking to merge EOF-devnet-0 to master next week (had many internal reviews)


### 2025-04-15

**draganrakita** 10:58
Have failed test for extdelegatecall on EIP7702 account, fixing it soon.

**draganrakita** 11:10
Have failed test for extdelegatecall on


### 2025-04-16

**racytech** 11:08
I am a bit confused with 4-byte long container size. Should we expect it to be greater then `max_initcode_size`?

**chfast** 11:56
We expect the limits to increase over 64KB.

**racytech** 12:31
Still a bit confused, but makes more sense now. I just don't get... if we increase container size, shouldn't we change `max_initcode_size` as well?

**racytech** 12:33
or does it only happen when we append data to data section or something like that?

**_shemnon** 14:09
max_initcode_size will need to increase as well.  This is a missing detail in the current leading container size increase EIP (because it depended on another EIP that uncapped initcode size, which was rejected for security reasons)

**racytech** 14:37
Okay, I think I understood, but it’s just me thinking that I understood 😉


### 2025-04-17

**jochembrouwer** 02:58
I have some questions: 

(1) This container size massive increase, does this mean it is expected that it is somewhat expected we get a massive account of possible containers stored as raw bytecode in acounts?
(2) If this is the case (massive amounts of stored containers) what would be the use-case for this? I'm trying to think of contracts which would need more than 10 different sub-containers. For other purposes we could EXTDELEGATECALL into some other EOF contract and use that contract to deploy those containers. 
(3) Can we also somehow think about TXCREATE here to ship containers from outside (so as tx "eof creation data" (or what term we use to call this new TxCreate field of eof containers))? I'm not really seeing the reason why we need these massive container sizes currently (also not for deeply-nested containers, can likely get around this with EXTDELEGATECALL?). Also note that if we want this, we can make this part of EOFv2 where we increase the container size limit

I'm sure I'm missing some obvious point here though why this container size increase is necessary?


### 2025-04-20

**lu_pinto** 23:00
I integrated these tests directly with Besu CI now. Danno mentioned there was a bug in the gas schedule of EXTCALL while halting. Fixed here: https://github.com/hyperledger/besu/pull/8569

I noticed a huge number of failures in EOF container validation all because in our test framework we are asserting for exception messages present in the fixtures. Does it make sense to have all clients matching messages? I guess that doesn't get in the way of consensus, so probably we should not assert it? Can this be leaked in logs? What do folks think?

**jochembrouwer** 23:54
Note that the error messagse are client specific. Think of a situation where the consensus rule is: check A and B. If your client checks B first and then A (and both are in a test case "wrong"), then your client will report B but other clients might report A

**lu_pinto** 23:55
Well depends, there's also a sense of computing all the gas cost you can in advance to avoid DOS problems as much as you can

**jochembrouwer** 23:58
I don't think we should enforce error messages. If a certain order or priority of checks will be (somewhat) part of consensus then this implicitly means we limit clients the freedom for their own optimizations (since there now is this order of error checks)

**jochembrouwer** 23:58
However, the fixtures having error messages is really handy and it is also a good idea to check them sometimes, to see if the test which you just passed threw a logical error message and not something completely unrelated (because that signals that there's something wrong somewhere)


### 2025-04-21

**racytech** 13:32
Imho I don't think messages are important, we can report numbers instead of messages and this still be a valid. what I think does matter is the order of errors, in the context of container validation

**_shemnon** 13:36
Fixing an order of errors could preclude certain optiimzations, such as parallel section validation.  One section could have an invalid opcode while a second could have invalid stack validaion, an efficient algo would bail at the first detected opcode, and requireing them to report the first error in the firs section encodes into the protocol iniefficincy.  The only thing consensus requires is an assertion that it is valid or invalid, no why.

**racytech** 13:43
This makes sense, wasn't looking at it from parallel section validation agnle


### 2025-04-22

**lu_pinto** 09:33
not sure if the parallel section validation is a valid argument. You can always do parallel sections and then orderly join errors at the end by section number. A bit more complex but it's a valid implementation. Unless you are doing a fail fast approach, which I also prefer, but might also be doable.

Since validation messages don't get leaked on the chain then I agree that it doesn't matter. They could possibly show up in tracing and we would have to decode each of the clients to be sure one is halting for the right reasons, but I'm not convinced this is an enough constraint.

**lu_pinto** 09:54
But we should keep in mind that depending on which client fills in the tests, you would get slightly different fixtures, which is annoying.

**racytech** 18:44
I've run some initial benchmarks with parallel validation and results wasn't reasonable. Even thought go's goroutines shouldn't have taken much of resources the benchmarks showed that parallel execution for a relatively small data actually takes up more memory and overall execution time is slower for about  8-10 times

**_shemnon** 19:00
Even if parallel is not viable, we should be able to handle variable ordering of code section validations. For example, if a client chooses to do sections in reverse or forward order (skipping the work list approach) or even variations in the topoligical sort that section discovery may present.


### 2025-04-25

**_shemnon** 15:27
I have my fuzzer runnng Geth and Besu eof-devnet-1 overnight and no divergences have been found.  Let me know when other clients are ready for fuzzing eof-devne-1

**chfast** 15:35
I may update my validation fuzzer tonight


### 2025-05-10

**parithosh** 08:08
any objections to us taking down eof-devnet-0?


### 2025-08-03

**_shemnon** 19:50
<@&595685821026271242> should this channel go to the graveyard? (probably should be the policy of any feature testing channel not working towards mainne)


### 2025-08-26

**trent_vanepps** 19:08
archived, thanks for the ping

