# #ai-workflows

Eth R&D Discord, category: general. Source: github.com/ethereum/eth-rnd-archive.


### 2026-02-23

**ralexstokes** 19:15
g(ai)m


### 2026-02-24

**abcoathup** 01:08
Would love to see EIP/ERC numbering automated by AI.

**draganrakita** 12:35
Before every devnet, do deep code comparison review between clients, this should flush out some bugs out there

**poojaranjan** 15:44
`Review Assistant` will be a nice addition to triage PRs to be reviewed by Editors.

**spencer_tb** 17:16
This is something I want... When an EIP is CFI'd, an EELS specs PR is automatically drafted. Underspecification is becomes clear. If specified clearly, the EELS specs is used to fill for all existing tests to determine incompatibilities with other EIPs. Testing complexity can then be AI augmented here. If it is underspecified, an issue could be drafted stating what is underspecified. I imagine a similar approach can be done on the CL.

Having this would allow us to know, a) how underspecified an EIP is and b) how complex the testing will be, considerably faster than what we do currently. Allowing us to make more targeted decisions.

**sky.cactus** 17:34
I want to see a fully vibe coded client (maybe even ralphed) so we can show people how valuable having human core devs is.  ...and when the ralphed client is better than all of the other clients, we know it is time to fire all of the core devs.  😬

**m0_ox** 17:45
An entire collaborative AI team, with different models represented, that maintains a client - reviews, agrees on, and merges each others' PRs, submits updates to the spec repo if necessary.

**m0_ox** 17:47
^ getting into EIP-8004 territory

**dionysuzx** 19:31
Would love to see EIP/ERC numbering

**abcoathup** 23:28
Vibe coded clients


### 2026-02-25

**potuz** 00:33
Community maintained CLAUDE.md and similar for each client. This doesn't need to be vetted by the clients themselves as it can be outside the repo. Best additions will make it upstream eventually

**greystroke** 13:12
Someone vibe coded an entire client?
https://x.com/i/status/2026252944639934778


### 2026-02-27

**cperezz.eth** 14:00
It says it uses Verkle-IPA.. And that is definitely not in the 2030 roadmap. And there's no reason whatsoever to use it. 

So I'd take this post with humor. An expensive way to throw credits to the bin almost..

Vibehouse on the other side seems a more curated thing. You can take a look to it from <@688748669268132001>

**tersec** 14:02
also https://github.com/jiayaoqijia/eth2030?tab=readme-ov-file#features
> Full EVM execution -- 164+ opcodes, 24 precompiles, EOF container support, go-ethereum v1.17.0 backend
> 100% EF conformance -- 36,126/36,126 Ethereum Foundation state tests passing via go-ethereum v1.17.0 backend
> 58+ EIPs supported -- Covering Frontier through Prague and beyond (native + go-ethereum backend)

it's geth + stuff

**tersec** 14:03
of course it has full EVM execution and EF conformance, that part is literally geth

**tersec** 14:28
https://github.com/jiayaoqijia/eth2030?tab=readme-ov-file#native-vs-delegated-architecture the zk stuff also isn't real because "production ZK backend integration pending"

**catwith1hat** 17:40
That would great. I am happy to contribute my existing CLAUDE.md/AGENTS.md.


### 2026-03-04

**asc3nd3r** 10:36
Built an open source attestation layer for AI agents.

Problem: When agents call other agents, there is no standard way to verify identity, check permissions, or prove compliance.

Attestix solves this with W3C DIDs, Verifiable Credentials, UCAN delegation chains, and automated EU AI Act compliance. Works as an MCP server with 47 tools.

https://github.com/VibeTensor/attestix
pip install attestix

Apache 2.0. Feedback and contributions welcome.


### 2026-03-17

**holgerd77** 09:29
Hi hi, just also announced on <#745077610685661265>, I am thinking for some time now how one can harness all the thoughts and basically intellectual work one is having during protocol implementation and will now do a vibe-coding experiment where I will basically live-generate "docs out of thoughts" along the way (so: along implementation".

I'll use **EIP-8141 Frame Transactions** as a playing ground, so will do a vibe-coded implementation (in TypeScript) here https://github.com/feelyourprotocol/ethereumjs-monorepo/pull/1 and generate structured docs along the way which will update on each PR (automatically):
https://eip-8141-docs.feelyourprotocol.org/

Happy for feedback, excited how this will be going! 😃


### 2026-03-25

**matthewkeil** 09:33
Had an amazing AI related meeting last week and would love to share it with the group.  We will be doing these on a regular cadence and will start to cross post meeting invites here if in case anyone else is interested in joining.  Had a good cross-team representation on the last call and it was an honor to host everyone.  Anyone in the community is welcome to join future sessions.  Please stay tuned.

In the mean time you can find info from the last one below.

Meeting Agenda:
https://github.com/ChainSafe/lodestar/discussions/9062

Meeting Minutes:
https://docs.google.com/document/d/1yPfRqMOHXPvCywkgE9MVCXxGyITgR43GffdK2iAH5QE/edit?usp=sharing

Recording:
https://drive.google.com/file/d/1cvQFbSttWVgMo9YhibRXiYZKYeH5GwR7/view?usp=sharing

Full Transcript:
https://docs.google.com/document/d/1yPfRqMOHXPvCywkgE9MVCXxGyITgR43GffdK2iAH5QE/edit?usp=sharing


### 2026-03-26

**realbarnakiss** 17:41
Hey everyone

I have implemented zk-autoresearch (based on Karpathy's autoresearch) to target Plonky3 

Still prelim results, and I am planning to run 1 more full experiment (100 iterations) before I will publish the full results and details. 
We are in progress with Plonky3 team to check each optimization it found for soundness. 

I hope you also find this interesting 

https://x.com/realbarnakiss/status/2037120329131147430

EDIT: A recurring question - Yes I will open source the full setup soon


### 2026-03-30

**realbarnakiss** 20:36
Going to plug here the 2nd post (will stop after this, not to spam too much), with more details, + OS repo link + link to PRs made on agent optimization 

Short tldr

- Had a runaway agent instance farming more Sonnet tokens on one of the iterations
- Starting to cover the key security improvements needed so that the tool becomes more resilient, received 14 issues over the weekend to the repo
- Clearly seeing why this implementation of autoresearch is different from Karpathy's solution
- Open source repo is live, if anyone wants to contribute its open for it

https://x.com/realbarnakiss/status/2038712933924921491


### 2026-03-31

**catwith1hat** 19:19
Given Anthropic's talk last week, I think that seems worthwhile to try vulnerability research as an experiment. My first target would be a the SAFE wallet solidity code. Has anyone tried something similar?


### 2026-04-01

**realbarnakiss** 13:05
I haven't tried this myself, but with the autoresearch idea I have been thinking about this angle. I think it could work well to shorten context and discovery for each agent. 

I know of many people that have been using them, and I used a simple setup in internal audits before. Haven't found anything major, compared to some findings I was able to spot manually by knowing where to look though


### 2026-04-09

**robocopsgonemad** 01:08
has anyone used multiple LiteLLM instances chained together? the expectation being that if an agent requests use of a model from the first, and it is unavailable, it will proxy that upstream to the next one in the chain. transparently.

**robocopsgonemad** 01:08
they have a notion of "pass thru llms" but those require a different proxy endpoint, and so the agent needs to be aware of the setup.

**robocopsgonemad** 01:09
i.e. this https://docs.litellm.ai/docs/proxy/pass_through but more transparent. and assuming credential alignment is taken care of.


### 2026-06-08

**sky.cactus** 09:18
Is anyone aware of open source tools that would be good at doing deep security audits of Solidity contracts?

**sky.cactus** 09:18
I feel like we should be trying to get out in front of the hackers, but at the moment it feels like the hackers have better tools.


### 2026-06-14

**catwith1hat** 08:05
Frankly, Claude Opus is your best shot. I have somewhere on my todo to point Claude to the SAFE github repos.

Not open source, I know, but realistically everything else is a waste of your time if you want results. If you want to try something open, maybe Qwen 3.6 27B is something you could try. https://www.transilience.ai/blog/how-is-qwen3-6-for-automated-pentesting has some benchmarks for it in the security area. Not super impressive, but also not bad given that Qwen runs on a 3090.

**sky.cactus** 08:07
Opus definitely doesn't meet the requirements for "open source tools".  I'm familiar with all of the open source models, what I'm looking for is a good harness/orchestrator.  Kimi K2.7, GLM 5.2, and Minimax M3 are all quite competent models, but still benefit from a good harness/orchestrator specific to security auditing.

**catwith1hat** 08:07
https://swival.dev/ , an open source harness, added an /audit skill recently, if I recall correctly.

**catwith1hat** 08:07
Ah there we go https://swival.dev/pages/audit.html

**catwith1hat** 08:10
<@301186049323958275>  Maybe that's a skill you can try https://github.com/sanbir/solidity-auditor-skills ? It's a bit hard to judge whether all this prompting makes a difference. It probably does but it's just so hard to quantify.

**sky.cactus** 08:21
Looks like that only works on closed source harnesses.  Also, I was hoping for a full self contained auditing tool, not a general purpose tool with a couple custom prompts tacked on.  Good chance that what I want doesn't exist yet.

**catwith1hat** 09:50
Are you sure that swival can't load those skills? There is nothing codex/claude specific in the solidity-auditor-skills repo that I linked.

**sky.cactus** 09:50
I am not sure, I am basing that on the list of "Supported AI Platforms" at the top of the readme.

**catwith1hat** 09:51
In the worst case, you can hook up Claude (the harness) to a model of your choice. Not 100% what you are asking for, but 100% local if you need it to be.

**catwith1hat** 09:52
I saw that too and was skeptical. Searching for `codex` gives no hit in the code base other than the README.md

**sky.cactus** 09:52
What I'm looking for: Trying to figure out if there is a fully open source tool that one can point at a set of Solidity contracts and it will do a pretty good security audit of them using open weight models under the hood (no tight coupling with closed source or closed weight stuff).

**sky.cactus** 09:53
My guess is the answer is no, because everyone seems to like building around Claude/ChatGPT.

**catwith1hat** 09:54
Yeah, that feels similar to the first mover advantage of Nvidia. Everyone tests their codebase with Nvidia first. Same here for Claude it seems.


### 2026-07-14

**greystroke** 16:18
https://substack.com/@opinionai/note/c-283292537?r=bzcnt

Seems helpful


### 2026-08-28

**ogurec14** 17:13
Building an x402-scheme-conformant, ERC-8004-integrated design where payment for an AI inference request only finalizes atomically with a ZK proof (EZKL/Halo2) that the computation matches a pinned circuit. Tested end-to-end on Base Sepolia testnet (real open()/settle() transactions, self-attestation bound to an ERC-8004-style Validation registry). Open reference design: https://ethresear.ch/t/atomic-zk-proof-gated-settlement-for-x402-agent-payments-a-measured-reference-design/25660

Currently on the model-provenance layer: proving a deployed verifying key actually corresponds to published model weights, rather than trusting self-attestation. Published a small, independently-verifiable bundle for a real deployed circuit — reproducible bit-exact against the on-chain VK hash, verified both natively and in Docker: https://github.com/achemperety/exactzk-mnistmlp-provenance-demo

Looking for a small number (3-5) of independent people/orgs willing to be named reproducers for the production deployment — about a 10 minute exercise if anyone's curious. Also happy to talk through the design more broadly if useful to this group.


### 2026-09-25

**trent_vanepps** 16:05
https://x.com/trent_vanepps/status/2103509775593963870?s=20


### 2026-10-08

**holgerd77** 16:53
https://x.com/FeelEthereum/status/2107839782525325437


## Thread: Vibe coded clients


### 2026-02-24

**abcoathup** 23:28
<@412614104222531604>  consensoor (Python CL client): https://github.com/ethpandaops/consensoor#readme

<@688748669268132001> vibehouse (CL client - Lighthouse fork): 
https://github.com/dapplion/vibehouse#readme

fucory XVI (EL clients - Zig & Effect-TS):
https://github.com/evmts/xvi#readme


### 2026-02-25

**potuz** 00:32
I'll come knocking your door looking for a job 😂

**funnygiulio** 00:35
not even him will have a job

**potuz** 00:36
I feel rather safe given that it takes many orders of magnitude more to review code than to write it now.

**funnygiulio** 00:56
anyways I think vibe coded clients are not a good allocation of time. building tooling is 100x better imo. if the objective is "replacing core devs", I would spend my time writing tooling for existing software as you will have to write that same tooling for vibecoded software anyways

**siladu** 01:24
both clients + complete roadmap 😁  https://github.com/jiayaoqijia/eth2030

**sky.cactus** 05:22
I'm working on this problem now.  I realized the same thing and that the number one bottleneck is review, not authoring.  Figuring out how to orchestrate agents to automate review in a way that doesn't miss problems, and can autonomously identify and deal with false positives.  I'm optimistic this is a solvable problem with sufficient engineering.

**sky.cactus** 05:23
I hope you like herding goats!  That is my backup plan.

**siladu** 05:32
~~digital~~ nomad

**potuz** 09:21
I am getting into book binding, of course for a book that was AI generated


## Thread: Would love to see EIP_ERC numbering


### 2026-02-24

**dionysuzx** 19:31
hi <@365300888354422794> taking a look at this request. i'm a bit unfamiliar with the process, so i'm learning about it now. few questions:

- can you expand on what you'd like to see done? for example do you want a number assigned when the PR is opened, or perhaps an eip editor adds a comment `@eth-bot assign-number`, or something else?
- how are numbers picked today, my AI says at some point there was a google spreadsheet, is that still used?
- is AI necessary or do you mean just an automation that coordinates the EIP number assignment across the various repos (EIPs, ERCs, and RIPs)

i may have gotten some stuff wrong. still learning about this process.

**dionysuzx** 19:31
any nuance / additional context on this would be super helpful! sounds like a good feature 🙂

**abcoathup** 23:23
Current manual process:
* Check for PRs in the EIP/RIP/ERC repo
* Check if they are for a new EIP/RIP/ERC (EIP & ERC repos use the c-new label, but this isn't perfect)
* Check if the draft has a non-trivial spec and is mostly in the correct format
* In a shared spreadsheet add the PR to the next available number.
* Suggest the assigned number in the PR.  Also ask them to update the filename
* Update Eth Magicians discussions topic (if there is one already) with the number and suggest this new URL.

**abcoathup** 23:24
IMHO numbers should be assigned as quickly as possible.  (Waiting for editors to review could take days/weeks)

Number sniping is not allowed.

**abcoathup** 23:29
I currently do this manually on weekdays.  
The only AI task is checking for a non-trivial spec.


### 2026-02-26

**dionysuzx** 13:51
can you explain how the c-new label works and how it’s imperfect? is it a manual assignment and sometimes it’s missed?


### 2026-02-27

**abcoathup** 00:13
I haven't had time to look into how it works.  

I've just focused on doing the numbering manually that I haven't got to look at how to automate.

The following PR wasn't labeled.  https://github.com/ethereum/EIPs/pull/11353

**dionysuzx** 00:36
got it. working on the automated numbering. thank you abcoathup


### 2026-04-07

**dionysuzx** 18:43
hi <@365300888354422794> i sent u a friend request, but basically we had a call and want to share some notes to get your feedback.

