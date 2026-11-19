# #fork-config-validation

Eth R&D Discord, category: Execution Layer. Source: github.com/ethereum/eth-rnd-archive.


### 2025-02-27

**_shemnon** 23:48
Moving this discussion off of telegram and onto discord.

**_shemnon** 23:50
This room covers two orthogonal but related issues: how to set EIP and fork related parameters, and how to verify they are set correctly.  Long term this will also serve on bikeshedding which params for each fork need to be set and for client to verify.

**_shemnon** 23:53
But there are some prelimiaries.  First we need to determine which parametes to track, as well as keep an eye on future expansions. Also we should consider if we want to do this exercise for all prior forks or just for future forks, based off of the current config


### 2025-02-28

**jgm** 00:05
We should also have two streams here: one for EL and another for CL.  First step for CL is to standardize the information from the existing config endpoints exposed by the beacon API.

**m.kalinin** 03:59
For CL we already have protocol configuration parameters in a `mainnet.yaml` file in the consensus-specs repo, this file is updated with every EIP.
For other network there are repositories with CL configurations. It workls well because CL config is standardised and all clients support the same format.
Do you think this process should be further improved? What are the ways for improvement?

**_shemnon** 05:58
We should have a config for EL. But I would like a step where clients pull the values out of their active programming and re-compute something like an RLP (or SSZ, but that's a different argument), and then hash the binary form.  JSON or yaml could work, but we would have to have a canonical form of the markup between various languages.

**_shemnon** 06:00
Just because clients are offered a configuration file doesn't preclued them from hard-coding the values. but there is also nothing preventing them from hard coding a hash (once known) and returning that for however it is verified.

**_shemnon** 06:02
What data items should be in?
* Current Blob Params?

**_shemnon** 06:02
* Enumerate precompiles activated?

**_shemnon** 06:02
* Addresses of system contracts the EL is expected to interact with, and their name/EIP?

**_shemnon** 06:03
* Gas Schedule? (probably not, or not yet?)

**m.kalinin** 08:19
got it, so it is basically runtime check whether a client (EL or CL) runs the right configuration

**marekm3498** 10:18
I think list of EIPs + blob params + extra configuration required by EIPs like addresses etc


### 2025-03-04

**robocopsgonemad** 18:16
will there be a timing aspect to it? i.e. we have sys contract addresses at the "root" of our config, not aligned with any particular fork on the schedule

**robocopsgonemad** 18:17
the RLP approach is nice because we can append to it over time


### 2025-03-05

**bridge-bot** 07:56
<pjickling> test

**_shemnon** 08:10
Looking at the various configs the needed data is at multiple levels.  So simply hashing a shared config won't work.  We can either custom specify an RLP or hash a canonical YAML (no standards) or JSON (https://www.rfc-editor.org/rfc/rfc8785)

**robocopsgonemad** 14:40
sounds like we need to add event topics to this as well as contract addresses

**_shemnon** 14:41
Will the topics change?  The current issue sounds more like a spec oversight.

**m.kalinin** 14:47
the event must not change, such deposit contract wouldn't be supported then

**marioevz** 14:47
Yeah for this we could have easily added a test, it was just that we didn’t know it had this special functionality

**robocopsgonemad** 14:47
so even if the contract address/impl changes, the event hash wont?

**_shemnon** 14:48
Correct.  Hash is just a hash of the abi

**_shemnon** 14:49
Related question:  should the config include indication of activated eips that don't have config?  Or do we include an omnibus "fork":"<name>" member?

**robocopsgonemad** 15:39
a fork needs at the very least a forkpoint, but i wouldn't include EIPs that don't require configs. (loosely held)

**robocopsgonemad** 15:41
hmmm. on second thought, listing each EIP regardless is useful for other networks. 🤔 feature flags to activate the eip would be down from that, but it's getting client specific


### 2025-03-07

**_shemnon** 08:47
My current thinking instead of using ForkId is (based on comments in this thread) to expose an RPC, both to the engine ports and regular ports, to get the config parameters.  This will consist of a data object with two parts, (a) an object with the full current config and (b) a list of what params will change, and what will be introduced, at the next transition.  It also includes the activation time.

**_shemnon** 08:47
One question is do we retroactively create a list of historical deltas?

**_shemnon** 08:49
The update object can then be canonized and we can hash that data and get the “did you do it right” number.  Because of the need for canonization the data object will likely be a json object, as there is an RFC on what a canonical document looks like.

**sky.cactus** 09:21
~~`s/for kid/fork id/`?~~

**_shemnon** 09:22
Two things I'm frustrated with (a) iPad spelling corrections I cannot turn off and (b) bumping my yubikiy when I use my laptop on my lap.


### 2025-03-10

**_shemnon** 02:37
Here's a partial red-herring proposal for an `eth_config` JSON-RPC api.  Not ready for publication, but perfect for discussion.

https://hackmd.io/@shemnon/eth_config

**sky.cactus** 05:33
You had me sold at the abstract.  😂

**spencer_tb** 13:01
I'm very much in favour of an `eth_config` RPC call. Could we have the fork as an input?

**_shemnon** 13:02
The intent is to return what the client is actually running right now, and what it is running next.  Clients _will_ be unaware of other networks and may not be able to switch on fork.  We also need to keep in mind L2s will want to use this and they have different fork names too, so "current" and "next" is the most common concerns.

**spencer_tb** 13:06
This call could be added to the `rpc-compat` simulator in hive quite easily so I like it a lot!


### 2025-03-13

**_shemnon** 18:56
Here's a prototype in of my hack-md pre-eip for eth_config - https://github.com/hyperledger/besu/pull/8417
(and the proto-eip - https://hackmd.io/@shemnon/eth_config)

**_shemnon** 18:57
Please review and bikeshed.  I'll post the EIP next week depending on how the reviews/bikeshedding goes.


### 2025-03-14

**_shemnon** 13:44
Note that both the PR and the hack md accept comments from logged in users.


### 2025-03-18

**_shemnon** 16:42
Eth-mag discussion - https://ethereum-magicians.org/t/eth-config-json-rpc-method/23183
PR for EIP - https://github.com/ethereum/EIPs/pull/9493

**_shemnon** 16:43
My proposal is that we keep this channel for future fork config comparisons once teams adopt.  At least for mainnet and testnets, possibly devnets.

**_shemnon** 16:43
If teams do not adopt by the time Osaka deploys on mainnet, then archive this channel.


### 2025-03-19

**_shemnon** 21:28
Here's what I got for Hoodi for the upcoming pectra fork, based on the initial draft of the yet-to-be-numbered eip
Cancun hash: `243c27d1`
Prague hash: `b7e9e63d`
[attachment: hoodi-config.json]


### 2025-03-20

**jochembrouwer** 04:19
This is awesome 🙂 I'm thinking about if we want to expand this also in the devp2p forkhashes? Like this on devnets you can connect to nodes which have the exact same configuration as you (i.e. the correct settings of the fork).

**jochembrouwer** 04:22
In EthJS we have an object called "Common", this object has the methods to figure out what hardfork we are on (hardfork transition), the relevant system parameters (like gas costs, system addresses) and which EIPs are activated. I think if you want to make this general from the start (which is now possible and much harder to do later) then I think we should split EIPs and not just group on "hardfork name". 

Because, if we first have hardfork with config C and now want to do exactly the same hardfork, but with EIP X in it, then the config will thus not change and therefore also not the hash (not nice)

**jochembrouwer** 04:35
I like this approach a lot 😄 I was already working out how this should work for forks in the past, but I think we should not spend time on that. Let's indeed take Cancun as basis (and this thus needs at least the params provided above, maybe there are more?) and spec it for Prague and Osaka 😄

**_shemnon** 14:14
Prague BLS contract names did not match their EIP names.  Here's an updated config.
Hoodi Cancun hash: `243c27d1`
Hoodi Prague hash: ~~`b7e9e63d`~~ `10368496`
[attachment: hoodi-config.json]

**_shemnon** 14:33
My initial idea was to include this in the [forkId EIP](https://eips.ethereum.org/EIPS/eip-2364) but the next config is only the activation time, not anyhing about the configuration.  Adding configuration would add to the wire protocol and I felt that this was too much of a lift when a one-time sanity check would suffice.  2364 was written to quickly dismiss classic nodes, not address config errors.

**jochembrouwer** 20:31
I agree it feels a bit "too much" because then the config forkID EIP is essentially also part of the next fork spec. NVM: this is not true, either use the old forkID (then timestamp is correct) or the config. This is not ideal though and we should not do it because it divides the peers which are (they should be) correct in two pools which don't communicate with each other since they are seen as to be on another network
I'm actually thinking if we would use this configuration + forkID together it means you either connect to the correct nodes if you have the correct hash or the incorrect nodes if you have the (same) incorrect hash. Not sure if this is good or bad. If you can't connect at all to any peer then you can be rather sure you have the wrong config 🤔


### 2025-04-03

**_shemnon** 20:42
Here's what I get for Mainnet Pectra
Mainnet Cancun Hash: `4aa15348`
Mainnet Prague Hash: `f7cd249e`
[attachment: mainnet-pectra.json]


### 2025-05-18

**anderselowsson** 16:44
Maybe this would be a more suitable channel for the question.


### 2025-07-24

**_shemnon** 22:50
Based on the current EIP-7910 spec the prior fork IDs are not valid, because the precompiles were renamed to BN254.  I'm getting `0xc376cf8b`  for mainnet petctra at the moment.
[attachment: scratch_2.json]


### 2025-08-03

**_shemnon** 19:51
<@&595685821026271242> since eth_config has moved to a json diff model without a config hash, should this channel be moved to the graveyard?

