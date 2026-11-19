# #formal-methods

Eth R&D Discord, category: Consensus R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2021-01-12

**hudsonjameson** 04:15
This formal-methods channel is now bridged between Gitter (https://gitter.im/ethereum/formal-methods) and the Eth R&D Discord server under the `ETH2-RESEARCH` section. Enjoy!

**jc6763** 05:54
Great thx Hudson!

**jc6763** 05:58
Discord link for others https://discord.gg/N8szq4J8Gt


### 2021-04-08

**arseniy.eth** 23:42
Is this a good place to ask questions about using the SMTChecker in Solidity 0.8.3?


### 2021-04-09

**sky.cactus** 04:32
https://forum.soliditylang.org/ would probably be a better place to go for that.


### 2021-04-13

**bridge-bot** 09:16
<leonardoalt> @adklempner (hope I tagged the right person) here's ok if you wanna have a sync chat, but the forum is also fine!


### 2021-09-03

**wolflo_** 18:07
I'm curious to know a bit about how the new Act release, and specifically the Haskell backend, compares to the original approach of translation to K. Have any old Act specs been proven using the new backend? Are K-style lemmas still supported or necessary?

**d.x.o** 18:41
Hey 🙂

The new hevm backend is still in quite of a proof of concept state atm. There is a mismatch between the act level and hevm level encodings (Integers vs Bitcectors) that makes life very hard for the solvers and means that we currently can’t prove e.g. safeMath down to the bytecode.

**d.x.o** 18:42
The old act language admitted arbitrary inline K expressions and so both k-dss and k-uniswap-v2 are currently not compatible with the new language (which is a lot more principled).

**d.x.o** 18:45
In the future as we expand the hevm backend, we may add something like k style lemmas, or at least some way for users to define trusted simplifications over an act AST, but right now nothing like that is in place.

**d.x.o** 18:45
It would be nice if we could perhaps be a bit stricter than K is with user supplied lemmas, and require some form of proof to be attached before they are admitted.

**d.x.o** 18:47
I wrote a little bit about our future plans for the hevm backend in the blog post as well: 

https://fv.ethereum.org/2021/08/31/act-0.1/#automated-spec-generation

**d.x.o** 18:49
Basically we would want to be able to decompile the EVM representation into an Act AST (or perhaps some intermediate form), where we can apply a bunch of simplification / normalisation steps before attempting to prove equivalence with the user defined specification.

**wolflo_** 18:57
Interesting, thanks. I didn't fully understand this section actually. But basically you are saying that the bytecode itself defines a specification in relation to the rules of the evm, and you could automatically generate from this an AST that allows you to bring the bytecode "up" a level as opposed to further refining the Act specification down to the bytecode level?

**wolflo_** 18:58
Would this generation be possible for arbitrary bytecode?

**d.x.o** 19:00
yeah this section could have been a little clearer maybe, but perhaps its because these plans are not completely fully formed yet hehe

**d.x.o** 19:01
I’m not sure what you mean by a “specification in relation to the rules of the EVM”?

**wolflo_** 19:02
I think what I'm getting at is that you are just trying to prove that two specifications are equivalent, and you can do that either by refining one or by going in the opposite direction

**d.x.o** 19:02
ah yes

**d.x.o** 19:03
I think in the end we would try to bring both the user written and machine generated specs as close as possible by running them through the same normalisation stages

**d.x.o** 19:04
but I’m just guessing, none of this exists yet

**d.x.o** 19:04
or well, only in a very rudimentary form

**d.x.o** 19:05
we already have an AST representation of the currently executed EVM in hevm that we use to perform some simplifications related to overflow checking.

**d.x.o** 19:05
https://github.com/dapphub/dapptools/blob/master/src/hevm/src/EVM/Types.hs#L201

**d.x.o** 19:06
and we simplify here: 

https://github.com/dapphub/dapptools/blob/master/src/hevm/src/EVM/Symbolic.hs#L271

**wolflo_** 19:11
I'm curious also about the Economic Analysis mentioned. I'm not very familiar with agent-based modelling frameworks, but it seems like you could use this to translate the possible states that you would consider system failures but are forced to accept in the bytecode proof, and use a model to show that these states are either impossible or unlikely under reasonable economic assumptions.

**d.x.o** 19:14
Yes that would be very nice

**d.x.o** 19:14
I’m also not very familiar with agent based simulation frameworks

**d.x.o** 19:15
but it’s one of the potential applications of act that I’m most excited about 😅

**d.x.o** 19:15
There’s just a lot of work to do before we can start working on that I think 😕

**wolflo_** 19:24
I'd imagine so. It's quite the ambitious project. Would be really cool to be able to tie all of these things together with a common language though

**d.x.o** 19:29
yes ☺️


### 2022-01-12

**ehildenb** 17:33
Hi!

**leonardoalt** 17:34
Hey!

**ehildenb** 17:35
👋 getting some more people in here soon, there is the 10 minute wait period for posting on this channel.

**ehildenb** 17:35
Thanks again for the talk Leo!

**leonardoalt** 17:36
ah right, nice!

**leonardoalt** 17:36
of course, thanks for the great questions!


### 2022-01-13

**ehildenb** 02:49
<@!430748255807078400> you mentioned a conference in Amsterdam coming up. Can you link me to it? I think Silvia is probably already aware of it, but just want to make sure.

**leonardoalt** 13:57
<@!822908652116639806> https://devconnect.org/

**_dawit** 14:41
<@!430748255807078400> Hi Leo, this is David from RV. I really want to start playing around with SMTChecker and was wondering if you could post a link to the slides from your presentation yesterday (really interesting presentation btw!)

**leonardoalt** 14:56
<@!378165835488821251> thanks! Here's the presentation: https://github.com/leonardoalt/text/blob/master/chc.pdf

**leonardoalt** 14:57
<@!378165835488821251> I'd also strongly recommend reading this: https://docs.soliditylang.org/en/v0.8.11/smtchecker.html and running the tutorial examples and options

**juan_runtime** 15:02
<@!430748255807078400> Hi! This is Juan, from RV as well. Thanks for sharing this material! I'll be paying with SMTChecker and try to apply it to some real use cases. Nice presentation you gave yesterday!

**leonardoalt** 15:31
Nice, thanks! Actually I need to show you two how to use Eldarica as well, the Horn solver that does *not* come by default

**leonardoalt** 15:34
you'll need that for more complex cases

**juan_runtime** 16:49
Great! Looking forward to it. I'll try to go over the links you sent and get back when I'm able to deal with more complex cases

**_dawit** 16:51
<@!430748255807078400> Thanks for the resources! Regarding using Eldarica: If I understand correctly, one would basically need to run the compiler with `settings.modelChecker.solvers=smtlib2` and provide a `smtSolver` callback that executes Eldarica (this callback will probably look very similar to the default one provided here https://github.com/ethereum/solc-js/blob/master/smtsolver.js). Would this be the way to do it?

**leonardoalt** 16:57
exactly!

**leonardoalt** 16:57
if you use this solc-js branch: https://github.com/ethereum/solc-js/tree/smt_proper_tests

**leonardoalt** 16:58
https://gist.github.com/leonardoalt/0348b759856b7ce38fd8a98fa2ebff04
and run this script with node inside the solc-js dir

**leonardoalt** 16:58
with `a.sol` also in that dir

**leonardoalt** 16:58
and have `eld` in your PATH

**leonardoalt** 16:58
it should do the whole thing using Eldarica

**leonardoalt** 16:59
which you can get here: https://github.com/uuverifiers/eldarica/
(i usually just download the latest nightly)

**leonardoalt** 17:01
the JSON input spec is here:
https://docs.soliditylang.org/en/v0.8.11/using-the-compiler.html#compiler-input-and-output-json-description

**leonardoalt** 17:02
from that point you can also just change the JSON input to bigger contracts, change model checker options, eldarica options, etc etc

**leonardoalt** 17:03
that solc-js branch is a bit of a mess but makes it a lot easier to run Eldarica

**leonardoalt** 17:03
hopefully it will get into master soon

**_dawit** 17:12
Awesome, thank you for the detailed information! definitely gonna try this out

**leonardoalt** 17:14
no worries, lmk if you run into any trouble


### 2022-01-18

**_dawit** 11:52
I just went through the above steps to use solc with Eldarica and it works!

**_dawit** 11:53
I only had to change the version of solc in package.json to a more recent one

**leonardoalt** 11:54
awesome!

**leonardoalt** 11:54
I wonder why, I usually don't have to do that

**leonardoalt** 11:54
ah you mean so it downloads a newer soljson?

**_dawit** 11:56
It was complaining about the options `divModNoSlacks` and `invariants` being unknown. Once I updated from 0.8.4 to 0.8.11 it worked

**leonardoalt** 11:56
ah right, yes

**ehildenb** 15:51
Can the Solidity compiler output information about loop-heads? EVM bytecode doesn't have structured loops and detecting them at the bytecode level I'm pretty sure is impossible in general. So I think I need some hints from the compiler about "this JUMPI instruction is corresponding to a loop head or not".

**ehildenb** 15:54
Basically, every way I've come up with for detecting loop-heads at the bytecode level, I've been able to come up with counterexamples (where the detection reports that it's a loop head, even if it's not).

**ehildenb** 15:55
I'm working with limited knowledge, since I don't have the entire execution trace in-hand, I only have the branch points (which is when there is a JUMPI instruction). So it's possible that by storing more information during execution I can make the detection possible, I haven't considered that yet.

**leonardoalt** 15:55
I guess looking at bytecode level only you'll always have false positives because of implicit things that become loops, like allocating a new array, ABI decoding/encoding, deleting an array, etc

**ehildenb** 15:55
Yeah exactly, I have some examples of dynamic inputs, etc... that trigger it falsely sometimes.

**ehildenb** 15:57
For example, if you have a function signature `twoAddress(address a1, address a2)`, the compiler will factor out the code that computes `x == (x & ((2 ^ 256) - 1))`, and `JUMP` to it for each argument. This looks a lot like a loop, in fact when you jump to it the _only_ differences each time you jump are some elements on teh wordstack (and the gas consumed), which looks _a lot_ like a loop.

**ehildenb** 15:57
The other heuristic I've looked at is "make sure that any elements which are on the wordstack and _are_ valid jump destinations don't change between supposed loop iterations"

**ehildenb** 15:57
But this is easy to write solidity code that tricks this heuristic (though the code itself is pathological)

**leonardoalt** 15:58
I guess it shouldn't be hard to add info about loop heads. Is there an issue about that already?

**ehildenb** 15:59
I don't see one.

**ehildenb** 15:59
Want me to make one?

**leonardoalt** 16:00
yea that'd be cool

**leonardoalt** 16:04
but here there's no jump back, right?

**leonardoalt** 16:09
even if those annotations exist, another problem is keeping them across optimizations

**ehildenb** 16:42
Hmmmm, let me see if the direction we're jumping can be used as a heuristic.

**ehildenb** 16:42
But my guess is no that it can't be.

**ehildenb** 16:43
Because in the example above (the twoAddress function), the compiler can choose to put the code for checking the arguments before or after the main code path that we're in.

**leonardoalt** 16:53
but does it become a loop in the cfg?

**ehildenb** 17:20
Yes, with naive loop detection it odes.

**ehildenb** 17:21
And I'm not sure there is a more clever way to do it.

**ehildenb** 17:21
Because it basically jumps to the same code twice, and the only difference is that we're looking at a different offset in the `<callData>`

**ehildenb** 17:21
But otherwise the states are structurally identical, so it looks like a loop.

**ehildenb** 17:22
But like I said, I'm only storing the branch points, so it may bethat if I store more information from betwene branch points, I can infer that this isn't a loop.

**ehildenb** 18:37
Actually, thinking about this more, I think I'll go with a different more user-oriented approach anyway.Basically we can provide hints about what we _think_ are loops, and in cases we're 100% sure about loop-identification then we can do the loop folding, but otherwise we leave it to the user to identify loops for us.

**ehildenb** 18:38
Would be a lot easier if there was a distinction between branches and loops in EVM bytecode.

**leonardoalt** 20:02
ah I see

**leonardoalt** 20:07
<@!822908652116639806> if I compile this contract with `--asm`:
```
contract L {
    function f(uint x) public pure {
        uint y;
        for (y = 0; y < x; ++y) {
        }
        assert(x == y);
    }
}
```
I see
```
/* "loop.sol":59:88  for (y = 0; y < x; ++y) {... */
    tag_9:
...
/* "loop.sol":59:88  for (y = 0; y < x; ++y) {... */
      jump(tag_9)
```

**leonardoalt** 20:08
I haven't looked into the srcmap, but now I'm wondering if it's not there

**leonardoalt** 20:11
Also, in
```
contract L {
    function f(uint[20] memory a) public pure {
        uint s;
        for (uint i = 0; i < 20; ++i) {
            s += a[i];
        }
    }
}
```
if you compile with `--ir` you will see two loops, but with in `--asm` you can see that one is annotated with the `for` loop, and the other is annotated with `utility.yul`, denoting that it's from a compiler routine (here it's abi decoding)

**ehildenb** 20:27
Huh, TIL, that will likely help a lot.

**ehildenb** 20:27
So it looks like compiler already puts in the information.

**ehildenb** 20:27
Thank you!

**ehildenb** 20:29
I am going to have a heuristic that will only attempt to fold a loop if no items on the wordstack are valid jump destinations which change between loop iterations, basically. This should be _safe_ in the sense that we won't detect loops which aren't actually loops (loop abstraction results in loss of control flow precision, so we want to do it as little as possible), but also give the user or external tool the option to explicitely specify where the loops are.

**ehildenb** 20:29
So that we can work on _most_ bytecode anyway, but if you provide hints (like the above, we'll be able to work on your code too).

**ehildenb** 20:31
I'm also realizing it's important to make it possible to manually identify loops externally because we want this tool to work with any semantics.

**ehildenb** 20:36
But I think the heuristic of "wordstack contains no items which change between loop iteration 1 and loop iteration 2 where both the pre and post are valid jump destinations" should work most of the time, unless the code does something really silly like store the jump-back destination in the local memory....

**ehildenb** 20:37
maybe it's better to instead calculate the state delta, and make sure that _nowhere_ in the state do you have a change from one integer to another where both integers are valid jump destinations. Then you know for sure that your jump structure must be the same. Still would rule out automatic detection of loops where every iteration of the loop changes something in the state from one valid jump destination to another, but is not using that part of the state for actual control flow. Kinda a hacky heuristic.

**leonardoalt** 21:09
yea I think that makes sense

**leonardoalt** 21:12
why no changes?

**ehildenb** 21:13
When the compiler factors out a piece of code to be reused (but it's not a loop, it's just re-used in a bunch of places, eg. internal functions or argument processing routines), it stores the location to jump back to on the wordstack.

**ehildenb** 21:14
So in the twoAddress example above (which actually comes from a transferFrom example), the CFG builder sees "hey, I've seen this state before", because everything is identical except for (i) the argument it's processing (so the offset into th ecalldata that shows up on the wordstack), and (ii) the argument on the wordstack representing the location to jump back to.

**ehildenb** 21:15
Specifically, here is what the state delta looks like:
[attachment: message.txt]

**ehildenb** 21:15
If you look closely, you'll see the only change in pre and post state are on the `<gas>` cell, and the `<wordStack>` cell.

**ehildenb** 21:15
The `<gas>` cell change is expected.

**ehildenb** 21:16
Here we're trying to decide "is this a loop or not?" My old heuristic was "<k>, <pc>, and <callData>" cells are the same, so it returned "true, this is a loop", even though its not, it's just two jumps to the same piece of code which process the `address` arguments.

**ehildenb** 21:16
So I'm trying to come up with a better heuristic.

**ehildenb** 21:17
And the only telling thing that this _isn't_ a loop is that the 6th argument on the `<wordStack>` goes from `306 => 323`, and that is the argument that is used as the "jump-back" destination after the argument processing.

**ehildenb** 21:17
For a loop, that "jump-back" argument, if it's present (depending on how the loop is structured), should always be the same, so there shouldn't be a state delta.

**ehildenb** 21:19
I'd rather error on the side of assuming things _aren't_ loops. So in this case, I basically decided that if the state-delta contains a rewrite anywhere from one valid jump destination (`306`) to another different one (`323`) (and we already have the valid jump destinations computed in the `<jumpDests>` cell), then do not consider the two states in looping relation.

**ehildenb** 21:22
So you can trick the tool into thinking things aren't loops by writing pathalogical code (think something that every iteration of a loop wrote a different valid jump destination to storage slot 0 and did nothing with it), but in that case you just lose out on automatic loop detection.

**ehildenb** 21:27
Not sure if the above makes sense, but this new heuristic:

```
def kevmShouldSubsume(constrainedTerm1, constrainedTerm2):
    if all([getCell(constrainedTerm1, cn) == getCell(constrainedTerm2, cn) for cn in ['PC_CELL', 'K_CELL', 'CALLDATA_CELL', 'PROGRAM_CELL', 'JUMPDESTS_CELL']]):
        jumpDests   = [ i['args'][0] for i in flattenLabel('_Set_', getCell(constrainedTerm1, 'JUMPDESTS_CELL')) ]
        (state1, _) = splitConfigAndConstraints(constrainedTerm1)
        (state2, _) = splitConfigAndConstraints(constrainedTerm2)
        stateDelta  = pushDownRewrites(KRewrite(state1, state2))
        rewrites    = []
        def _collectRewrites(_k):
            if isKRewrite(_k) and isKToken(_k['lhs']) and isKToken(_k['rhs']):
                rewrites.append((_k['lhs'], _k['rhs']))
            return _k
        traverseBottomUp(stateDelta, _collectRewrites)
        return not any([(i != j) and (i in jumpDests) and (j in jumpDests) for (i, j) in rewrites])
    return False
```

checks that:

- All of the `<pc>`, `<k>`, `<callData>`, `<program>`, and `<jumpDests>` cells are identical (could probably also add `<callDepth>` to this one)
- There are no deltas in the state between two integers that are valid jump destinations.

This correctly identifies the loop in this code:

```
    function sum(uint n) external pure returns (uint s) {
        s = 0;
        uint i = n;
        while (0 < i) {
            s = s + i;
            i = i - 1;
        }
        return s;
    }
```

while correctly not identifying a loop in this code:

```
    function twoAddress(address a1, address a2) public pure returns (uint256) {
        if (a1 == a2) {
            return 0;
        }
        return 1;
    }
```


### 2022-01-19

**leonardoalt** 11:59
ah ok yes, I see now

**leonardoalt** 11:59
how about actual loops that are internally generated, like abi decoding? What does the new heuristic do?

**ehildenb** 13:46
I'm testing it out. In this example:

```
contract LoopInput {
    uint x = 0;

    function addLoop(uint256[] memory intArr) public {
        uint256 tmpSum = 0;
        uint256 i      = 0;
        for (i = 0; i < intArr.length; i++) {
            tmpSum += intArr[i];
        }
        x = tmpSum;
    }
}
```

It seems to correctly detect the loop, but loses too much information during loop abstraction and has messy control-flow afterward.

**ehildenb** 13:46
It also takes several iterations of the loop to abstract it properly. Not sure if the loop is from the actual for loop I write or from abi decoding.

**ehildenb** 13:47
Haven't looked closely enough.

**ehildenb** 13:48
So it detects a loop (purple node), and looks like it's beginning to detect some loops later (blue nodes with self-edges).
[attachment: Screenshot_from_2022-01-19_06-47-24.png]

**leonardoalt** 15:20
but there should be two actual loops

**leonardoalt** 15:21
yours and the decoding one

**ehildenb** 15:21
Yeah, I think so.

**ehildenb** 15:21
Just need to wait, it's very slow.

**leonardoalt** 16:04
btw POPL22 is live with streams:
https://popl22.sigplan.org/program/program-POPL-2022/?date=Wed%2019%20Jan%202022&past=Show%20upcoming%20events%20only

**ehildenb** 23:47
Well gosh darn, it worked! It shows the second loop (the actual for-loop I wrote) 3 times because it took two iterations of the first loop (the abi decoding) to find out that it was indeed a loop. So the first copy of the last loop is "if there were no iterations of the first loop", the second one is "if there was one iteration of the first loop", and the last one is "if there were N>1 iterations of the first loop".
[attachment: Screenshot_from_2022-01-19_16-45-02.png]

**ehildenb** 23:47
So that's all redundant work, but I'm pretty stoked this one worked! Did not expect that.


### 2022-01-20

**leonardoalt** 10:29
ah nice!


### 2022-01-24

**juan_runtime** 08:59
Hi! I'm creating a Docker image to use the SMTChecker with Eldarica so that more people can try this configuration without having to go through the modification steps. Currently I'm downloading the `run_small.js` script from github and modifying it while building the image. I wanted to ask you if it was okay to include this file (via download or just the plain file) in the image repo

**leonardoalt** 12:52
<@!931197475870629939>  Yea sure!

**leonardoalt** 12:52
imo the main annoying part is that we still need the custom solc-js branch to access the solver callback and eldarica properly. Hopefully we'll merge the PR today though, so you only need solc-js master branch

**leonardoalt** 12:56
also currently the eldarica set up does not output counterexamples/invariants, only the result. Those 2 are under development,  I have a branch with some code for that but not ready yet

**Deleted User** 13:06
oooh, been wanting to try this out. Drop the link if you don't mind once it is rdy 🙂

**leonardoalt** 20:25
<@!931197475870629939> oh actually I told you the wrong solc-js branch

**leonardoalt** 20:31
we got the eldarica PR merged, so you can actually use solc-js' master branch!

**leonardoalt** 20:32
+ the js script that I pasted (gist), modified to filtering `smtsolver.availableSolvers` to eldarica (or whichever solver you want) + modified settings

**leonardoalt** 20:32
+ a recent soljson.js release


### 2022-01-25

**juan_runtime** 17:02
<@!430748255807078400> great! I'll refactor the image to track the master branch and so on, thanks for the info!

**juan_runtime** 17:02
Sure! I'll be sure to ping you when it's ready 😁


### 2022-01-30

**leonardoalt** 18:48
<@!822908652116639806> <@!931197475870629939> <@456226577798135808> and others:
We're inviting tooling authors first to register:
https://forms.gle/3hKAxYuQSVGeoX7s5


### 2022-02-04

**ehildenb** 21:14
<@!430748255807078400> I filled out the above form, is that all I need to do to register? Or do I need to register for Eth DevConnect as well?

**ehildenb** 21:14
Either way I'll make my way to Amsterdam, and I'm sure we'll all run into each other!

**ehildenb** 21:14
Also, if anyone here is going to Eth Denver, I live 1.5 hours from there, would be down to meet up!

**leonardoalt** 21:29
<@!822908652116639806> yep, that's all! devconnect won't have a central registration, every event has their own.
Nice! Looking forward to meeting everyone


### 2022-03-24

**ehildenb** 21:30
<@!430748255807078400> can you provide instructions for <@!383326920353251338> to build your experimental version?

**leonardoalt** 21:58
<@!822908652116639806> <@!383326920353251338> I need to rebase the main branch on that one and it's getting late, will send tomorrow 🙂


### 2022-03-30

**leonardoalt** 18:57
<@!822908652116639806> <@!383326920353251338> sorry for the delay, but here it is:
https://output.circle-artifacts.com/output/job/f0d73a61-d44a-4070-84a1-d1229293600f/artifacts/0/soljson.js
you can try to run Eldarica with this soljson, it has some support to counterexamples and invariants from Eldarica.
Please let me know if it works!


### 2022-04-01

**Deleted User** 01:59
putting together a collection of examples of programming proofs, proof procedures, etc. Dropping here in case it is interesting to anyone https://github.com/WilfredTA/proof-programming


### 2022-04-04

**ehildenb** 11:34
Thank you! We will take a look and let you know 🙂


### 2022-04-06

**d.x.o** 12:33
<@822908652116639806> how does k deal with bitshifting ints at the smt level? Do you use `int_to_bv` and `bv_to_int`?

**d.x.o** 12:33
I see this: https://github.com/runtimeverification/k/blob/master/k-distribution/include/kframework/builtin/domains.md#integer-arithmetic

**d.x.o** 12:34
which seems to suggest that `>>Int` is translated to `shrInt` in smt, but I can't find a definition of `shrInt` anywhere?


### 2022-04-16

**ehildenb** 18:58
<@711259089560272966> sorry for the much delayed response!

**ehildenb** 18:58
For the most part, we try do deal with any bitwise operations via algebraic reasoning (rewrites over expressions), rather than some bit-blasting approach or something.

**ehildenb** 18:58
And I think it's the correct way to do it.

**ehildenb** 18:59
Bit-blasting I think makes very little sense for software verification honestly. Most software is not doing bit-level manipulations.

**ehildenb** 18:59
And EVM bytecode that comes from the Solidity compiler (and likely other compilers) have very regular structure.

**ehildenb** 18:59
So bit-level operations on words are to project out chunks of bits for packed storage slots for the most part.

**ehildenb** 19:00
Which can be represented algebraically much cleaner.

**ehildenb** 19:00
For example, something like `maxUInt48 &Int (X >>Int 48)` means "give me the second lowest 48 bits"

**ehildenb** 19:00
And if that's what you want, then you can just have a rule like `rule maxUInt48 &Int (X >>Int 48) => projectSecondLowest48(X)`

**ehildenb** 19:01
Then axiomatize `projectSecondLowest48` directly.

**ehildenb** 19:01
Or you can have more generic `project...` functions which can be used.

**ehildenb** 19:01
But the point is to take advantage of the structure that the compiler introduces. It's not like it will introduce _arbitrary_ bitwise operation, but highly structured ones. bit-blasting gives up completing on understanding that structure.

**ehildenb** 19:02
Here, for example, is the algerbraic presentation of the needed packing/unpacking lemmas for multi-collateral dai: https://github.com/runtimeverification/evm-semantics/blob/master/tests/specs/mcd/word-pack.k

**ehildenb** 19:03
So the short answer is "we don't deal with things like shifts directly, we try to handle it at a higher-level, in a Solidity-specific or even contract-specific way"


### 2022-04-18

**anvacaru** 13:33
<@430748255807078400> I've changed the `Dockerfile-eldarica` to use your suggested soljson file. When an assertion violation happens I get a large output which starts with
```
{
  auxiliaryInputRequested: {
    smtlib2queries: {
      '0x5e7df8f9c2da419124ac9c1918697f4d25bea8f5918512e44855c3ee108eb46f': '(set-logic HORN)\n' +
        '\n' +
        '(declare-datatypes ((|state_type| 0)) (((|state_type| (|balances| (Array Int Int))))))\n' +
```
.

I did not get any counter examples. Instead, I get a message at the end saying that there were no Horn solvers available.
```
    {
      component: 'general',
      errorCode: '3996',
      formattedMessage: 'Warning: CHC analysis was not possible. No Horn solver was available. None of the installed solvers was enabled.\n' +
        '\n',
      message: 'CHC analysis was not possible. No Horn solver was available. None of the installed solvers was enabled.',
      severity: 'warning',
      type: 'Warning'
    }
  ],
```


### 2022-04-19

**leonardoalt** 09:59
<@383326920353251338> in that case it looks like it's not finding the solver at all

**leonardoalt** 10:00
which is very weird if the script didn't change

**anvacaru** 10:12
I only ran `make build` in order to build the tool. Was I supposed to do any additional steps to install the solver?

**bridge-bot** 15:11
<leonardoalt:matrix.org> Wait, make build for which tool?

**anvacaru** 16:57
`make build`  for the SMT Checker, which would build the docker images.

**leonardoalt** 17:25
hmm not sure I get it. The soljson.js file is already the compiler binary with smtchecker

**leonardoalt** 17:25
so the only thing you need to do is change the .ts script to enable `-cex` and `-ssol` for Eldarica, and copy the new soljson  I sent into the docker image instead of the old one


### 2022-05-03

**Deleted User** 03:38
https://github.com/WilfredTA/athena

**samajammin** 08:55
Hey folks! Curious what people think about this & if anyone would be interested in helping 🙂

https://github.com/ethereum/ethereum-org-website/issues/6194


### 2022-05-20

**Deleted User** 11:12
For anyone interested, this morning I've cut the very first open sourced release of Athena (for those who are unfamiliar, Athena is a natural-deduction based language and proof development framework).

In the coming months, Athena will be used for:
1. Constructing abstract models of some key DeFi protocols
2. Verifying specifications about EVM code
3. An open sourced curriculum for learning formal verification to a professional level

**Deleted User** 11:12
https://github.com/AthenaFoundation/athena/releases/tag/v1.4.1

**bridge-bot** 11:21
<xvwx:matrix.dapp.org.uk> congrats!

**samajammin** 18:00
Hey folks - a community member has submitted a PR 🤩 !

Appreciate if anyone could review this for correctness & overall quality: https://github.com/ethereum/ethereum-org-website/pull/6394

Please & thanks 🙏


### 2022-08-31

**mengwong** 03:40
greetings fellow humans! I am a functional programmer and language designer developing specification languages to represent laws and (non-smart) contracts, now considering transpilation to Solidity through refinement & extraction methods. One approach we are considering is to reduce the amount of rope that developers seem to be currently using to hang themselves, by creating a higher-level DSL that restricts expressivity to what is both idiomatic and verifiable. I know there has been some work done in formal verification for crypto; I am now looking into the history of languages that target Solidity, similar to how many web dev languages target JS coming from a much terser syntax, or from a different paradigm,  e.g. Elm, Coffeescript.

**sky.cactus** 07:00
I would love to see a *Design by Contract* language that compiles to Yul or EVM bytecode.

**sky.cactus** 07:01
Such languages make formal verification a whole lot easier, and allow the author to express their intentions much more clearly than other languages.

**mengwong** 09:54
I suppose we _could_ generate bytecode directly, but i know there are a handful of verifiers for Solidity which I expect would be valuable as backends, as they do some of the heavy lifting.

**mengwong** 10:25
What would a very-high-level representation of intent look like? For, say, three of the most common genres.

**bridge-bot** 13:28
<xvwx:matrix.dapp.org.uk> I'm not sure how much work there has been on languages that compile directly to solidity

**bridge-bot** 13:29
<xvwx:matrix.dapp.org.uk> I know there is a project that has been working on a Coq -> Solidity extraction pipeline, I don't have links to hand right now

**bridge-bot** 13:30
<xvwx:matrix.dapp.org.uk> There is a very nice overview of the fv ecosystem for smart contracts here: https://github.com/leonardoalt/ethereum_formal_verification_overviewd

**bridge-bot** 13:31
<xvwx:matrix.dapp.org.uk> In general the biggest / most polished tooling right now is Certora, they have a specification language and can verify properties in this language directly against bytecode. It's used by a lot (even most?) of the major projects on Ethereum atm.

**bridge-bot** 13:34
<xvwx:matrix.dapp.org.uk> I think most of the solidity level verifiers only support outdated solidity versions (except solcmc, which is built directly into the solc compiler). How are you planning to make use of the solidity level verifiers in your extraction pipeline?

**bridge-bot** 13:40
<xvwx:matrix.dapp.org.uk> Or no I was mistaken. The project I had in mind has extract pipelines from Coq to [liquity](https://liquidity-lang.org/doc/index.html). Still this might be interesting for you: https://github.com/AU-COBRA/ConCert

**mengwong** 13:57
hey, thanks for all that, that's very helpful. I'll look through all that together with my team and see how we can contribute.


### 2022-09-01

**3xmd1559sporebraytondingo** 06:45
I'm keen to move/continue discussion elsewhere (would prefer DMs to diluting R&D channels).

On the point of "designing specification languages to represent laws and (non-smart) contracts, you might find it interesting to check out Gödel's Loophole and Nick Szabo's earlier thoughts on Smart Contracts (if you haven't already).

Three resources that aren't spot-on individually come to mind:

[1] daml: https://blog.digitalasset.com/developers/the-world-of-smart-contracts-using-daml-solidity

[2] OpenLaw: https://www.youtube.com/watch?v=ySIsxEl5yME

[3] EtherScripter: https://etherscripter.com/0-5-1/


### 2022-11-21

**bridge-bot** 14:08
<nattawatx86_gitlab> Hi. I am trying to create a tool to detect a vulnerability such as reentrancy for my master degree thesis. Now I am looking for an online course for that. Do you have some links I can begin with ? Thank you.

**sa3083** 22:38
Hi guys, i'm preety new to formal verification, and i might come with some dumb questions, i checked out certora and it looks preety impresive in terms of user experience (how easy it is to write the rules), what would be the most appropiate open source version of certora ?


### 2022-11-22

**62theories** 08:48
<@218839977818062849> I am new to formal verification too (I am nattawatx86_gitlab). but it seems like Certora is only available on their website, isn't it ?

**bridge-bot** 08:53
<xvwx:matrix.dapp.org.uk> Regarding static analysis to detect issues due to reentrancy, I think the following papers may be interesting:

- https://arxiv.org/pdf/1801.04032.pdf
- https://link.springer.com/chapter/10.1007/978-3-031-10769-6_1

They both discuss the notion of effective callback freedom (i.e. that executions with callbacks cannot result in new states that are not reachable by callback free executions).

I

**bridge-bot** 09:01
<xvwx:matrix.dapp.org.uk> Certora is a great tool and very powerful. I think it's probably more capable than the currently available open source tooling. There is a nice overview of the currently available tooling and research here:

https://github.com/leonardoalt/ethereum_formal_verification_overview

I think the highlights would be:

- SolcMC: CHC based verification of solidity programs (built into the solc compiler): https://docs.soliditylang.org/en/v0.8.17/smtchecker.html
- KEVM: A symbolic execution engine for the EVM built on top of the K framework. This can be used to symbolically execute foundry tests: https://jellopaper.org/foundry/
- hevm: A symbolic execution engine for the EVM implemented in haskell: https://fv.ethereum.org/2020/07/28/symbolic-hevm-release/

Over the longer term, we (the EF) are working on [act](https://github.com/ethereum/act), which would be more similar to certora (i.e. a specification language with automated invariant checking), but it's still a way off from being ready for serious production usage.


### 2022-12-15

**bridge-bot** 03:29
<minhhn2910> hi guys, is this the right place to ask about https://github.com/ethereum/hevm ?

**bridge-bot** 11:08
<xvwx:matrix.dapp.org.uk> hey

**bridge-bot** 11:08
<xvwx:matrix.dapp.org.uk> sure this is an ok place to ask

**bridge-bot** 11:08
<xvwx:matrix.dapp.org.uk> we also have our own channel for hevm here: https://matrix.to/#/!xwFjsWobKyQMEThogz:matrix.org?via=matrix.org


### 2022-12-16

**bridge-bot** 06:38
<minhhn2910> Thanks :) 
When I try to run `nix profile install github:ethereum/hevm`.  I always get the err msg below. I tried both on ubuntu & NixOs 
```
error: builder for '/nix/store/azhxxmjq083wpw82b6pc290vs86lwai5-hevm-0.50.0.drv' failed with exit code 1;
       last 10 log lines:
       >     eq-sol-exp-cex:                                  Equivalence checking 11 combinations
       > OK (0.09s)
       >     eq-all-yul-optimization-tests:                   FAIL
       >       Exception: solidity/test/libyul/yulOptimizerTests: getDirectoryContents:openDirStream: does not exist (No such file or directory)
       >       Use -p '/eq-all-yul-optimization-tests/' to rerun this test only.
       >
       > 1 out of 137 tests failed (434.31s)
       > Test suite test: FAIL
       > Test suite logged to: dist/test/hevm-0.50.0-test.log
       > 0 of 1 test suites (0 of 1 test cases) passed.
```

**bridge-bot** 06:41
<minhhn2910> I resolved it by running make directly in src/hevm and not using the command in Readme. Is it only me having this or it's a bug needs openning issue

**bridge-bot** 06:44
<minhhn2910> Also, I wonder why we dont have prebuilt binaries for releases? it's easier for me as a user try to test, I only need binary file.

**bridge-bot** 06:44
<minhhn2910> I'm new to this btw, thanks :)

**bridge-bot** 06:51
<minhhn2910> One more question, is there any alternatives similar to hevm? I'm interested in the `--get-models` option where you give example input for each path.

**bridge-bot** 11:57
<xvwx:matrix.dapp.org.uk> this is a bug

**bridge-bot** 11:57
<xvwx:matrix.dapp.org.uk> an issue would be awesome

**bridge-bot** 11:58
<xvwx:matrix.dapp.org.uk> will fix asap

**bridge-bot** 12:00
<xvwx:matrix.dapp.org.uk> yeah totally, we have static binaries for linux set up, we just need to hook them up to the release pipeline

**bridge-bot** 12:00
<xvwx:matrix.dapp.org.uk> we still need to do a bit more work to get static binaries in ci for macos

**bridge-bot** 12:00
<xvwx:matrix.dapp.org.uk> we definitely want to do it though

**bridge-bot** 12:01
<xvwx:matrix.dapp.org.uk> I think kevm would be the other open source symbolic execution engine for evm

**bridge-bot** 12:01
<xvwx:matrix.dapp.org.uk> I'm not sure how to use it to generate test cases though

**bridge-bot** 12:01
<xvwx:matrix.dapp.org.uk> https://jellopaper.org/

**bridge-bot** 12:19
<xvwx:matrix.dapp.org.uk> we still have a bit of work to do on the counterexample generation for `--get-models`. Right now we don't produce models for storage, and some of the calldata counterexamples aren't representable. Longer term we would ideally just produce a foundry test contract that exercises every branch in the input contract

**bridge-bot** 12:53
<minhhn2910> I opened the issue:  https://github.com/ethereum/hevm/issues/128

**bridge-bot** 12:56
<minhhn2910> thanks for the pointers, I will read more and ask question after I understand more about this.

**bridge-bot** 12:56
<xvwx:matrix.dapp.org.uk> please do

**bridge-bot** 12:56
<xvwx:matrix.dapp.org.uk> v happy to answer all questions :)


### 2022-12-19

**bridge-bot** 08:55
<minhhn2910> Yep, storage modelling is nice to test cross-function relationship. btw, what do you mean by "aren't representable" ?

**bridge-bot** 09:01
<minhhn2910> I tried to use --get-models for a contract like this: 
```
```

**bridge-bot** 09:02
<minhhn2910> I tried to use for a contract like this : 
```
pragma solidity ^0.8.0;
contract Branching {
    function test(uint input) public payable{
        require (input*2 == 8888888888 && msg.value  == 12345);
        payable(msg.sender).transfer(1 ether);
    }
}
```

**bridge-bot** 09:06
<minhhn2910> after I filtered out some of the input data (about 3 of them) that cannot be decoded using ABI, the generated examples are nice:
('test', input: [57896051520404547748118623579231443086240510726840930619147342726630526207752], value: 0)
('test', input: [4444444444], value: 0)
('test', input: [4444444444], value: 12345)
('test', input: [4444444572], value: 0)

**bridge-bot** 09:19
<minhhn2910> Ok, one more question :) . What is the recommended number for `--max-iterations`? 
I tried `--get-models` on one complex contract. If I dont set `--max-iterations`: the tool freezes if I use 'cvc4' regardless of smttimeout: i set `--smttimeout 1 `
Looks like the `--smttimeout` doesnt work on `cvc4` ?

**bridge-bot** 09:21
<minhhn2910> the `z3` solver works ok with timeout: 
```hevm symbolic --code 0x608060405234801561001057600080fd5b506004361061004c5760003560e01c80632a8853cd1461005157806332a8f30f146100d45780636bf4329614610108578063c30a0f2514610130575b600080fd5b610059610174565b6040518080602001828103825283818151815260200191508051906020019080838360005b8381101561009957808201518184015260208101905061007e565b50505050905090810190601f1680156100c65780820380516001836020036101000a031916815260200191505b509250505060405180910390f35b6100dc610212565b604051808273ffffffffffffffffffffffffffffffffffffffff16815260200191505060405180910390f35b610110610236565b604051808267ffffffffffffffff16815260200191505060405180910390f35b61015c6004803603602081101561014657600080fd5b8101908080359060200190929190505050610250565b60405180821515815260200191505060405180910390f35b60018054600181600116156101000203166002900480601f01602080910402602001604051908101604052809291908181526020018280546001816001161561010002031660029004801561020a5780601f106101df5761010080835404028352916020019161020a565b820191906000526020600020905b8154815290600101906020018083116101ed57829003601f168201915b505050505081565b60008054906101000a900473ffffffffffffffffffffffffffffffffffffffff1681565b600260009054906101000a900467ffffffffffffffff1681565b60036020528060005260406000206000915054906101000a900460ff168156fea2646970667358221220adb2b3566a50ebc7cf5c5f95a5ef6c9439dfe49bc56a83437b8308d83e6a7a0964736f6c634300060c0033 --get-models --solver z3 --smttimeout 1
hevm: 
*** Data.SBV: Unexpected response from the solver, context: push:
***
***    Sent      : (push 1)
***    Expected  : success
***    Received  : (error "line 310 column 7: push canceled")
***
***    Executable: /nix/store/gckxrwrq6rfnib7j62m3mmn09d3qskqg-z3-4.8.10/bin/z3
***    Options   : -nw -in -smt2
```
But the cvc4 solver freeze unless i set `--max-iterations` to something small like 100

**bridge-bot** 09:41
<minhhn2910> Oh, I used hevm-0.48 btw

**bridge-bot** 12:28
<xvwx:matrix.dapp.org.uk> you will need `--max-iterations` for anything that loops

**bridge-bot** 12:28
<xvwx:matrix.dapp.org.uk> or loops in an unbounded way

**bridge-bot** 12:29
<xvwx:matrix.dapp.org.uk> this can include very simple stuff (e.g. solidity will insert loops if you read a string from storage)

**bridge-bot** 12:29
<xvwx:matrix.dapp.org.uk> These are the main issues we have right now:

https://github.com/ethereum/hevm/issues/105
https://github.com/ethereum/hevm/issues/112

**bridge-bot** 12:36
<minhhn2910> I just faced another error when trying both hevm version. the version 0.48 doesn't have this problem. but 0.50 has it. The bytecode is from solc-v0.8.0 --bin-runtime of the Branching contract above: 
```
hevm symbolic --code 0x60806040526004361061001e5760003560e01c806329e99f0714610023575b600080fd5b61003d600480360381019061003891906100d0565b61003f565b005b640211d1ae3860028261005291906100f9565b148015610060575061303934145b61006957600080fd5b3373ffffffffffffffffffffffffffffffffffffffff166108fc670de0b6b3a76400009081150290604051600060405180830381858888f193505050501580156100b7573d6000803e3d6000fd5b5050565b6000813590506100ca8161018c565b92915050565b6000602082840312156100e257600080fd5b60006100f0848285016100bb565b91505092915050565b600061010482610153565b915061010f83610153565b9250817fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff04831182151516156101485761014761015d565b5b828202905092915050565b6000819050919050565b7f4e487b7100000000000000000000000000000000000000000000000000000000600052601160045260246000fd5b61019581610153565b81146101a057600080fd5b5056fea2646970667358221220beda54481fd74ab8985de2ba16205888ed0d8015f70eded76b7d5a8565affbf264736f6c63430008000033 --get-models
Exploring contract
Simplifying expression
Explored contract (8 branches)
hevm: UnexpectedSymbolicArg 161 "cannot delegateCall with symbolic target or context" [And (Lit 0xffffffffffffffffffffffffffffffffffffffff) (Caller 0),And (Lit 0xffffffffffffffffffffffffffffffffffffffff) (Caller 0)]
CallStack (from HasCallStack):
  error, called at src/EVM/SymExec.hs:363:21 in hevm-0.50.0-inplace:EVM.SymExec
```

**bridge-bot** 13:17
<xvwx:matrix.dapp.org.uk> oh interesting

**bridge-bot** 13:17
<xvwx:matrix.dapp.org.uk> can you open an issue for this, will investigate

**bridge-bot** 13:17
<xvwx:matrix.dapp.org.uk> installation via `nix profile` should be fixed now btw

**bridge-bot** 13:18
<xvwx:matrix.dapp.org.uk> planning on cutting a new release today

**bridge-bot** 14:38
<minhhn2910> Ok I opened here https://github.com/ethereum/hevm/issues/136

**bridge-bot** 14:39
<minhhn2910> looking forward for the release :) it has been a year since last release 0.48


### 2022-12-20

**bridge-bot** 14:06
<minhhn2910> thanks for the comment on  https://github.com/ethereum/hevm/issues/136 . I think i will stick with hevm-0.48 for my use case right now. Because I use these examples to support other analyses, any sample is better than no samples. 
Or maybe it's better to try both versions, which one gives example then I take :D


### 2023-05-12

**ioana2515** 21:18
Do you have any clue what’s the remedy in case of disputes?


### 2023-10-19

**62theories** 08:33
Hello, is anyone here working on ERC4337 formal verification ?


### 2023-11-09

**sproul** 02:21
New post about formally verifying optimisations to the consensus spec: <https://ethresear.ch/t/formally-verified-optimised-epoch-processing/17359>

**m.kalinin** 15:10
This is super cool! Usage of Isabelle/HOL is much appreciated


### 2024-12-20

**timbeiko** 18:00
<@425572898787426305> <@602753420033785856> do we still need this channel or can we move it to the graveyard?

**m.kalinin** 18:22
Can we raise it from the grave if it becomes needed?

**m.kalinin** 18:34
I'd keep this room if possible, no convos here doesn't mean we don't use formal methods in Ethereum protocol development


### 2025-01-06

**timbeiko** 16:09
Ok, let's keep it around, then 🙂

**timbeiko** 16:09
If no one posts in the next year, I'll move it, though 🪦


### 2025-03-28

**alexanderlhicks** 21:19
Just wanted to add a quick comment here: there have been (brief) discussions about how to set up a nice formal methods / formal verification discussion channel. Right now the verified-zkevm telegram channel (~200 members) has some discussion related to that topic (alongside many parallel, less public, groups) and I don't think there are any other similar reasonably big discussion groups for smart contract verification and other topics that aren't in the scope of verified-zkevm. 
We've thought about setting up a zulip but without much urgency since moving people across platforms/channels is always difficult. I would say that this channel (or any single channel format) might not be great because the application of formal methods (let alone formal verification) to different parts of the Ethereum stack condensed into a single channel could make it too messy to follow if it was active (this was already an issue within the subset of things covered by verified-zkevm).


### 2025-05-08

**gcolvin** 05:53
A lot of developers on this discord would love to know more about formal verification of EVM code.


### 2025-05-10

**alexanderlhicks** 00:29
With respect to https://verified-zkevm.org/ the main focus is on making sure that if you run the EVM (in practice revm as zkVMs support Rust for now) as guest program on a zkVM (interpreting EVM bytecode) you get the same behaviour as you'd expect from a formal specification of the EVM. Runtime Verification is working on this right now as part of a grant, using their KEVM and KRISC-V specifications, aiming to establish a bisimulation for every opcode. By doing the proofs after compilation we're also aiming to avoid the possibility of compiler bugs but this has been a bit trickier than expected in places. This also will not cover precompiles for now (but we'll get to this later). (Another annoyance is that different zkVMs use different compile targets so the proofs won't necessarily carry over to all zkVMs.) Runtime Verification are also showing equivalence between KEVM and Nethermind's EVM specification in Lean via a new Lean backend for K (which will also have other uses e.g. to use the strengths of each spec/language/tooling for other tasks).
There is a recording of an update on this work from March here: https://www.youtube.com/watch?v=op9LYW9083w. It's covers the state of EVM specifications more generally, but I will be writing up some blog posts about the progress on the whole project soon (I should already have done so) that will take less time to parse.


### 2026-06-24

**sky.cactus** 08:14
There is talk about moving away from multi-client and towards formal proofs.  I don't think this change is bad on its own, but I want to make sure it is being framed correctly.  The reason that 3 independently developed clients is good is because you have 3 independent agents (humans historically) interpreting the spec and translating that to a more formal language (code).  You then run these 3 clients against each other and make sure they all produce the same output.

Those 3 independent agents generating 3 codifications of a specification is the important part here, not that this step occurs in client code or somewhere else.  You can achieve similar results by having one independent agent writing tests and the other writing code and then anytime there is disagreement the two agents discuss and figure out who is correct.  With formal proofs, you have a 3rd place where you can have some agent turn spec into something more formal, so you can achieve the same security guarantees as 3 independent clients by having 1 formal proof writing agent, 1 test writing agent, 1 client writing agent.

What I worry about though, and what I would like to make sure we avoid, is that we move to a model where one agent (human or AI) turns a spec into a formal proof and then we *blindly* implement clients and tests against that formal proof.  For this "3 independent agents" thing to work, it is absolutely critical that none of the 3 are authoritative.  When there is disagreement between the 3 things it **MUST** be resolved via collaboration among authors to determine which is correct.

**sky.cactus** 08:14
I can totally see a future where all 3 of these implementers are AI agents, but as with humans, they must have independent/different contexts!  You do not gain the robustness of 3 independent implementations by having one person implement something 3 times, because they are very likely to make the same mistake 3 times.


### 2026-06-25

**gcolvin** 02:06
Subroutines for the EVM Breakout #1
https://github.com/ethereum/pm/issues/2135

