# Full bodies of selected go-ethereum releases (fetched 2026-11-18)


## v1.3.1 (Arenarius (1.3.1)) published 2015-11-03T11:27:04Z
URL: https://github.com/ethereum/go-ethereum/releases/tag/v1.3.1

This release is a preliminary release to our 2.0 release is already quite packed with new features, optimisations and fixes. For a full list of changes and fixes see the [1.3.0 milestone](https://github.com/ethereum/go-ethereum/issues?q=milestone%3A1.3.0+is%3Aclosed).

This release also marks a new line of release names. We've chosen the list of rodents starting with the [Geomyidae (gophers)](https://en.wikipedia.org/wiki/Gopher).

### Features and improvements
- Light KDF #1940
- Optimised log filtering #1899
- GPU mining #1869
- Ethereum fast sync, eth/63 #1889
- Implemented testnet #1888
- Preliminary ICAP functions #1887

### Bug fixes
- Fixed GPO goroutine leak #1932
- Fixed OOM IPC #1946
- Fixed several console issues #1840 

More information about the next release can be found on the [milestone 1.3.2](https://github.com/ethereum/go-ethereum/milestones/1.3.2) page.



## v1.4.0 (Bursarius (1.4.0)) published 2016-04-20T10:31:06Z
URL: https://github.com/ethereum/go-ethereum/releases/tag/v1.4.0

**Note: all binaries have been cross compiled to the various platforms. If any of the binaries do not work for your platform please [raise an issue](https://github.com/ethereum/go-ethereum/new).**

---

Release 1.4 is a major release in the history of Go Ethereum and brings you about roughly 6 months worth of work. For this release we've planned several RCs (Release Candidates) so we can test the release together with our community and gather feedback for the final release.

If you want to build this release from source, please use the `release/1.4` branch.

``` text
$ git checkout release/1.4
```

This document will describe some of the major features included in this release and list most of the minor features. For a full rundown of features and fixes please refer to the [1.4 milestone](https://github.com/ethereum/go-ethereum/milestones/1.4.0).

#### Event Subscriptions

Over the past months we've significantly overhauled our RPC implementation and added several new capabilities and transport layers. At present `geth` supports the following transport layers:
- WebSockets (available with the `--ws` flag)
- HTTP (available with the `--rpc` flag)
- IPC (available with the `--ipc` flag and enabled by default)

Previously when creating new filters you'd need to poll for them and query to see if there were any pending filter updates. With the new asynchronous implementation we've added an new additional subscription model where, instead of polling, you get notified by the client via pushed updates.

Please refer to the [documentation](https://github.com/ethereum/go-ethereum/wiki/RPC-PUB-SUB) about our new subscription model.

#### Native Go DApp Development

With the introduction of package `accounts/abi` which allowed you to create bindings between Ethereum Contracts and Go we've taken it one step further and developed a new tool which can do all the bindings for you given a ABI json structure. Our `abigen` (which is available in `cmd/abigen`) can create fully automated Go Bindings to any Ethereum contract without the need for manual fiddling. See our [step-by-step](https://github.com/ethereum/go-ethereum/wiki/Native-DApps:-Go bindings-to-Ethereum-contracts) tutorial for more information.

#### Private networks

With the interest of private networking growing we've added some new configuration utilities to `geth` and deprecated some flags that will be removed as of 1.5.

With the coming of Geth 1.4 we've deprecated the `--genesis <json_file>` flag and replaced with a [`geth init <json file>`](https://github.com/ethereum/go-ethereum/wiki/Command-Line-Options#init) sub command. This means that you'll no longer be able to mix the **destructive** `--genesis` flag with other flags.

In addition to the above mentioned `init` subcommand we've added a new field to the genesis file: `config` which allows you to specify configuration options for the chain. At present the only available option is `"homesteadBlock":"0x block_number"` and may be extended with more options as we progress. The configuration option is not yet standardised and may not be implemented in other implementations.

#### Basic build support for iOS and Android platform

Geth should be buildable for iOS and Android platforms. While it's certainly not anywhere near feasible to run Geth in a production environment on an iPhone or on an Android device with the current full node implementation, however this will serve as a foundation for future updates, which will include LES (Light Ethereum Subprotocol) capabilities.

#### Debugging options

We've added several new debugging features that will allow you to get transaction traces and full block traces:
- `traceTransaction( hash )`
- `traceBlockByHash( hash )`
- `traceBlockByNumber( number )`
- `traceBlockByFile( file_with_rlp_encoded_block )`
- `traceBlock( rlp_hex_encoded_string )`

The tracer functions can be found in the `debug` namespace. Please note that these functions are not available within web3 and may only be accessed through either HTTP, IPC, WebSocket RPC and the `geth console`.

### Feature mentions
- New EVM enabled for a few lucky ones
- Node refactoring to allow using Geth as a library
- Fully rewritten RPC layer
- Pending transaction inspection
- Many, many fixes [other](https://github.com/ethereum/go-ethereum/milestones/1.4) fixes
- NTP time check
- General optimisations



## v1.6.0 (Puppeth Master (v1.6.0)) published 2017-04-14T10:54:21Z
URL: https://github.com/ethereum/go-ethereum/releases/tag/v1.6.0

We are delighted to announce the first release in the 1.6 series! Below is a condensed version of everything we've been working on and you can also find a friendly write up [on our blog](https://blog.ethereum.org/2017/04/14/geth-1-6-puppeth-master/)!

## Breaking Changes

 * The `--fast` and `--light` flags are deprecated (**still usable**) in favor of `--syncmode=fast` and `--syncmode=light`.
 * The default sync mode is `--syncmode=fast`, for full sync please use `--syncmode=full`.
 * If `--datadir` is specified in conjunction with `--testnet`, it will no longer create a `testnet` folder within the given data directory, rather will use the one requested directly.

## New Features

* The 'clique' Proof of Authority consensus engine can be used for private networks (#3753).
* The new `puppeth` command can be used to deploy private networks (#13854).
* `geth --config` can be used to configure geth using a TOML file (#13875).
* Swarm manifests can be mounted as a directory through FUSE (#3690, #13872).
* Swarm manifests can be listed using the `swarm ls` command (#3742).
* The `swarm` command accepts file uploads through stdin (#3744).
* The `evm` command can disassemble contracts. This replaces the disasm command (#3729).
* The `evm` command supports creation of contracts written in EVM assembly language (#3686)
* For `geth --dev` chains, Ethereum protocol upgrades (Homestead, etc.) are enabled at block 0 (#3697).
* The new `debug_getBadBlocks` RPC method returns recently seen 'bad blocks'.
* The `geth bug` command can be used to open bug reports (#3684).
* JS tracing can use `contract.caller`, `contract.address`, `contract.value`, `contract.calldata` to inspect the current call context (#14311).
* `rlpdump` can stop decoding after the first value with the `--single` flag (#14320).

## Removed Features

* The `eth_compileSolidity` RPC method is removed (#3740). See ethereum/EIPs#209 for more information.
* cmd/gethrpctest, cmd/ethtest are gone (#3705).
* `geth upgradedb` is gone. It's no longer feasible to reimport all blocks given the length of the mainnet chain. (#3705)

## Internal Improvements

* Building go-ethereum now requires Go 1.7 or later (#3808). This enables use of the standard-library package "context", which is now used instead of "golang.org/x/net/context" (#3809).
* go-ethereum has preliminary support for pluggable consensus engines. (#3817)
* core/vm uses 64bit integers to represent the gas counter and memory size (#3674)
* Fast sync auto-resumes after deep chain reorganisations (#3743)
* Genesis block JSON handling is stricter and safer. Notably, most JSON fields now require the "0x" prefix. (#3794)
* Log messages are enhanced with contextual, machine-readable information (#3696)
* The `newHeads` subscription returns blocks hashes in addition to other header fields (#13868).
* Package trie contains new union and difference iterators (#3637, #14312)
* Package rlp supports the `rlp:"-"` struct tag to skip fields.
* The new swarm/api/client package wraps the Swarm HTTP API (#3742).
* `make devtools` installs commands required for `go generate`
* Package core can be built without cgo (#3680, #3750).
* Ethash verification caches are memory-mapped, improving startup time (#3750).
* Contract calls made through Go bindings can use a custom sender address (#3782).
* The gas price oracle is now less complicated (#13853).

## Squashed Bugs

* Hardware wallet support is improved. Ledger integration should now work on Windows and macOS. (#3681)
* The `logsBloom` field is now set for pending blocks returned through RPC (#3717)
* HTTP CORS check allows arbitrary other headers (#3783)
* The light client answers RPC requests during sync (#3660).
* Light client servers will no longer refuse to talk to other light client servers (#13889).
* `geth --ethstats` plays nicer with some quirks of the ethstats server (#3812, #13856).
* The current head is announced to peers when sync completes (#13883).
* Transactions are accepted as soon as CPU mining starts. This fixes transaction inclusion issues for small private networks (#13882).
* Discovery bootstrap nodes are used as a last-resort dial target (#13874).
* cmd/swarm doesn't crash if `--ethapi` is empty or invalid (#3754).
* The RPC server delivers all pending responses before closing the connection (#3814).

**Binaries and mobile libraries are available on our [download page](https://geth.ethereum.org/downloads/)**.


## v1.7.0 (Megara (v1.7.0)) published 2017-09-14T14:08:00Z
URL: https://github.com/ethereum/go-ethereum/releases/tag/v1.7.0

The Go Ethereum team is proud to announce the next release family of Geth, the first incarnation of which focuses on laying the groundwork for the upcoming Metropolis hard forks (Byzantium and Constantinople) and consists of [125+ code contributions](https://github.com/ethereum/go-ethereum/milestone/47?closed=1) to various parts of the project.

## Byzantium fork

The current incarnation of Geth contains all the Byzantium EIPs implemented and also features the fork block number **1,700,000** for the Ropsten testnet transition. The block numbers for Rinkeby and the main Ethereum network will be finalized when Ropsten is deemed stable.

You can find details about individual protocol updates at the following locations:

* **[EIP 98](https://github.com/ethereum/EIPs/issues/98)**: Removal of intermediate state roots from receipts ([#14750](https://github.com/ethereum/go-ethereum/pull/14750)).
* Expanded by **[EIP 658](https://github.com/ethereum/EIPs/pull/658)**: Embedding transaction return data in receipts ([#15014](https://github.com/ethereum/go-ethereum/pull/15014)).
* **[EIP 100](https://github.com/ethereum/EIPs/issues/100)**: Change difficulty adjustment to target mean block time including uncles ([#14733](https://github.com/ethereum/go-ethereum/pull/14733)).
* **[EIP 198](https://github.com/ethereum/EIPs/issues/198)**, **[EIP 212 (197)](https://github.com/ethereum/EIPs/issues/212)** and **[EIP 213 (196)](https://github.com/ethereum/EIPs/issues/213)**: Precompiled contracts for modular exponentiation; elliptic curve addition, scalar multiplication and pairing ([#14959](https://github.com/ethereum/go-ethereum/pull/14959), [#14993](https://github.com/ethereum/go-ethereum/pull/14993)).
* **[EIP 214 (116)](https://github.com/ethereum/EIPs/pull/214)**: Expanding the EVM with static contract calls ([#14978](https://github.com/ethereum/go-ethereum/pull/14978)).
* **[EIP 211](https://github.com/ethereum/EIPs/pull/211)**: Expanding the EVM with dynamically sized return data ([#14981](https://github.com/ethereum/go-ethereum/pull/14981)).
* **[EIP 206 (140)](https://github.com/ethereum/EIPs/pull/206)**: Expanding the EVM with cheap state revertals ([#14983](https://github.com/ethereum/go-ethereum/pull/14983)).
* **[EIP 649](https://github.com/ethereum/EIPs/pull/669)**: Delaying the difficulty bomb and reducing the block reward ([#15028](https://github.com/ethereum/go-ethereum/pull/15028)).
* **[EIP 684](https://github.com/ethereum/EIPs/issues/684)**: Preventing overwriting contracts (Byzantium prep) ([#15039](https://github.com/ethereum/go-ethereum/pull/15039)).

## Performance optimizations

The 1.7 release series of Geth is aimed to focus primarily on performance improvements (beside the Byzantium hard fork). The first release of the family already packs a heavy punch with two database schema modifications resulting in significant optimizations:

* Transaction and receipt storage was completely reworked, cutting the data storage requirements of a fast synced node in half, from 26.3GB to 14.9GB at the time of the implementation ([#14801](https://github.com/ethereum/go-ethereum/pull/14801)).
* EVM log storage and indexing was completely reworked, cutting the filtering time of the entire chain for contract events by 2-3 orders of magnitude, from minutes to under a second ([#14522](https://github.com/ethereum/go-ethereum/pull/14522), [#14631](https://github.com/ethereum/go-ethereum/pull/14631)).

Some work-in-progress updates that will land in the next releases are:

* Upgrading the base peer-to-peer protocol used by all Ethereum sub-protocols, cutting the bandwidth needed for a fast sync from 33.6GB to 13.5GB ([#15106](https://github.com/ethereum/go-ethereum/pull/15106)). This upgrade will improve the general bandwidth requirement of the network as well as light clients too.
* Introducing a more sophisticated memory caching for state tries, reducing disk IO by a couple orders of magnitude. Exact number are pending a final implementation ([#14952](https://github.com/ethereum/go-ethereum/pull/14952)).

## Trezor wallets

About this time last year we've introduced support for the Ledger hardware wallet. Due to popular demand, we've now expanded on our hardware wallet offering by also rolling out support for the Trezor ([#14885](https://github.com/ethereum/go-ethereum/pull/14885)).

Opposed to the Ledger however, the Trezor is a bit more complicated as it requires a PIN-unlock sent from the communicating machine instead of directly input by the user. As such, when a user plugs in a Trezor, Geth will print:

`New wallet appeared, failed to open url=trezor://0003:0007:00 err="trezor: pin needed"`

The Geth console can be used to unlock the Trezor by invoking `personal.openWallet(url)`, which will request the user to enter the shuffled PIN code and send that over to the Trezor for verification:

```
> personal.openWallet("trezor://0003:0007:00")

Look at the device for number positions

7 | 8 | 9
--+---+--
4 | 5 | 6
--+---+--
1 | 2 | 3

Please enter current PIN:

INFO [08-10|11:58:06] New wallet appeared url=trezor://0003:0007:00 status="Trezor v1.5.0 'Hi' online"
```
For details on how to interact with the Trezor from the JSON-RPC APIs, please consult the [PR description](https://github.com/ethereum/go-ethereum/pull/14885).

## Transaction journal

In the 1.6.x release family of Geth we've introduced a new transaction pool to avoid propagation issues due to minimum gas-price requirements. This new pool accepted all transactions irrelevant of pricing, and always kept the best paying 4K of them, discarding the cheaper ones.

The new pool features a special exemption mechanism for local accounts so that a user's own transactions are always prioritized over remote ones, even if they are under-priced compared to everyone else's. This ensures that cheap transactions don't get flushed out of the network during heavy usage (e.g. ICO) as long as the originating node remains online.

Geth 1.7.0 takes this protective measure a step forward by journaling all locally created transactions to disk, and loading them back up on a node restart. This ensures that even if the originating node goes offline, cheap transactions still have a chance to be included when the node comes back ([#14784](https://github.com/ethereum/go-ethereum/pull/14784)).

The transaction journal can be an enormous help for node operators during software upgrades by not having to worry about local transactions going missing. Furthermore, the journal also acts as a resiliency mechanism against node crashes, ensuring that no transaction data is lost.

## Rinkeby updates

There have been a lot of subtle tunings made to Puppeth and Rinkeby over the course of this release, such as better ethstats logging to detect malicious reporters and IP address blacklisting to deny access for them.

The Rinkeby testnet also proved vital in finding and and fixing a transaction pool event race that caused a lot of headache around lost transactions and/or duplicate nonce assignments. All such known errors have now been fixed ([#15085](https://github.com/ethereum/go-ethereum/pull/15085)).

Lastly we're extremely happy to announce that [Infura became an active player](https://blog.infura.io/infuras-signer-and-bootnode-on-rinkeby-440de6f70961) in the Rinkeby test network by aiding the community both with their own bootnode as well as running an authorized signer node. This should make the Rinkeby network even more robust and resilient.

## Closing remarks

Geth 1.7.0 contains a lot of bug fixes and we consider it our best release until now, however we urge everyone to take care with the upgrade and monitor it closely afterwards as it does contain non-trivial database upgrades.

Furthermore, we'd like to emphasize that **the upgraded database cannot be used by previous versions of Geth**. Our recommendation for production users it to sync from scratch with Geth 1.7.0, and leave the old database backed up until you confirm that the new release works correctly for all your use cases.

For a full rundown of the changes please consult the [Geth 1.7.0 release milestone](https://github.com/ethereum/go-ethereum/pulls?page=1&amp;q=is%3Apr+milestone%3A1.7.0+is%3Aclosed).

**As always, binaries and mobile libraries are available on our [download page](https://geth.ethereum.org/downloads/).**


## v1.8.0 (Iceberg¹ (v1.8.0)) published 2018-02-14T13:23:37Z
URL: https://github.com/ethereum/go-ethereum/releases/tag/v1.8.0

We are delighted to announce the [first release in the 1.8 series](https://blog.ethereum.org/2018/02/14/geth-1-8-iceberg¹), shipping 5 months after v1.7.0 and 10 months after v1.6.0.

### Commands

  - This release includes the devcon3 version of puppeth ([#15390](https://github.com/ethereum/go-ethereum/pull/15390))
  - `geth attach` accepts `--datadir`, `--rinkeby`, `--testnet` as an alternative to supplying the IPC path ([#15597](https://github.com/ethereum/go-ethereum/pull/15597), [#15686](https://github.com/ethereum/go-ethereum/pull/15686), [#15517](https://github.com/ethereum/go-ethereum/pull/15517))
  - The geth console has a new `admin.clearHistory` command ([#15614](https://github.com/ethereum/go-ethereum/pull/15614))
  - `ethkey`, a tool for handling keystore files has been added ([#15438](https://github.com/ethereum/go-ethereum/pull/15438), [#15807](https://github.com/ethereum/go-ethereum/pull/15807))

### ETH Protocol

Note: State pruning is enabled on all `--syncmode` variations (including `--syncmode=full`). If you are running an archive node where you would like to retain all historical data, disable pruning via `--gcmode=archive`.

  - Geth now writes less state to disk, slowing down datadir growth ([#15857](https://github.com/ethereum/go-ethereum/pull/15857))
  - Crashes around ethash cache and dataset handling are fixed ([#15864](https://github.com/ethereum/go-ethereum/pull/15864))
  - Pending state creation is faster if there are many transactions in the pool ([#15883](https://github.com/ethereum/go-ethereum/pull/15883))

### RPC API

The HTTP/WS RPC endpoint was extended with DNS rebind protection. If you are running an RPC endpoint addressed by name rather than IP, run with `--rpcvhosts=your.domain` to continue accepting remote requests.

Tracing and pruning: By default, state for the last 128 blocks kept in memory. Most states are garbage collected. If you are running a block explorer or other service relying on transaction tracing without an archive node (`--gcmode=archive`), you need to trace within this window! Alternatively, specify the `"reexec"` tracer option to allow regenerating historical state; and ideally switch to chain tracing which amortizes overhead across all traced blocks.

  - VM tracing is much improved and supports tracing entire block ranges. We have also added a suite of predefined tracer scripts for common tasks such as extracting all internal transactions. ([#15516](https://github.com/ethereum/go-ethereum/pull/15516))
  - In transaction sending RPC calls, the "input" field can be used instead of "data" ([#15640](https://github.com/ethereum/go-ethereum/pull/15640))
  - The gas price oracle is improved to handle tx price surges better ([#15828](https://github.com/ethereum/go-ethereum/pull/15828))
  - The RPC server now protects against DNS rebinding attacks ([#15962](https://github.com/ethereum/go-ethereum/pull/15962))
  - The new `personal_signTransaction` method signs a transaction without sending it to the network ([#15971](https://github.com/ethereum/go-ethereum/pull/15971))
  - HTTP OPTIONS requests no longer require the Content-Type header ([#15759](https://github.com/ethereum/go-ethereum/pull/15759))
  - `admin_nodeInfo` returns the chain configuration in light client mode ([#15732](https://github.com/ethereum/go-ethereum/pull/15732))
  - `debug_storageRangeAt` returns RLP-decoded values ([#15476](https://github.com/ethereum/go-ethereum/pull/15476))

### Light Client

Note: the experimental peer discovery v5 protocol has changed, breaking backwards compatibility with previous releases. Geth 1.8 will not discover LES servers running geth 1.7.

The peer discovery protocols now share the same UDP port (30303 by default). If you are doing manual peer management and using the light client, you may need to ensure your v1.8 clients are pointed to port 30303 and not 30304 as previously.

  - Several bugs around CHT handling are resolved ([#15692](https://github.com/ethereum/go-ethereum/pull/15692), [#16039](https://github.com/ethereum/go-ethereum/pull/16039))
  - Light client peer count is now properly limited ([#16010](https://github.com/ethereum/go-ethereum/pull/16010))

### Swarm

Most swarm development happens over at [the ethersphere fork](https://github.com/ethersphere/go-ethereum) and only a few changes were merged in this cycle. We're in the process of moving swarm development back to the main repository.

  - The swarm command supports TOML config files like geth ([#15548](https://github.com/ethereum/go-ethereum/pull/15548))
  - The API now supports the `bzz-list`, `bzz-raw` and `bzz-immutable` URL schemes ([#15667](https://github.com/ethereum/go-ethereum/pull/15667))

### Whisper

  - Whisper protocol v6 as described in [EIP-627](https://github.com/ethereum/EIPs/pull/627) is implemented ([#15666](https://github.com/ethereum/go-ethereum/pull/15666), [#15701](https://github.com/ethereum/go-ethereum/pull/15701), [#15802](https://github.com/ethereum/go-ethereum/pull/15802), [#15578](https://github.com/ethereum/go-ethereum/pull/15578), [#15631](https://github.com/ethereum/go-ethereum/pull/15631), [#16046](https://github.com/ethereum/go-ethereum/pull/16046))
  - The `wnode` command speaks Whisper v6 ([#16051](https://github.com/ethereum/go-ethereum/pull/16051))

### Networking

  - The peer discovery protocol removes dead nodes more aggressively ([#16069](https://github.com/ethereum/go-ethereum/pull/16069))
  - Discovery v4 and the experimental discovery v5 protocol now run on the same UDP port ([#15200](https://github.com/ethereum/go-ethereum/pull/15200))
  - Several issues in the experimental discovery v5 protocol are resolved ([#15995](https://github.com/ethereum/go-ethereum/pull/15995), [#16036](https://github.com/ethereum/go-ethereum/pull/16036))
  - We have added more bootstrap nodes for the ropsten testnet, including a few parity nodes ([#16008](https://github.com/ethereum/go-ethereum/pull/16008), [#16029](https://github.com/ethereum/go-ethereum/pull/16029))

### Build

  - The `gosimple` and `goconst` linters are enabled for PR builds ([#15593](https://github.com/ethereum/go-ethereum/pull/15593), [#15566](https://github.com/ethereum/go-ethereum/pull/15566))
  - The Ubuntu Zesty PPA is removed, there is a new PPA for Ubuntu Bionic ([#16063](https://github.com/ethereum/go-ethereum/pull/16063))

### Changes for Go and Mobile App Developers

New features in the contract binding generator rely on modifications to internal go-ethereum types within generated code. If you are using wrappers generated prior to v1.8.0, you will need to regenerate them to be compatible with the new code base.

  - The `GasLimit` and `GasUsed` fields of blocks and transactions have type `uint64` instead of `*big.Int`. **This is a breaking API change.** ([#15466](https://github.com/ethereum/go-ethereum/pull/15466))
  - The abigen tool now supports generating contract event filtering methods ([#15832](https://github.com/ethereum/go-ethereum/pull/15832))
  - Several issues in the ABI decoder are resolved ([#15285](https://github.com/ethereum/go-ethereum/pull/15285), [#15731](https://github.com/ethereum/go-ethereum/pull/15731))
  - In the Android/iOS frameworks, the `BigInt` type has a new `GetSign` method ([#15558](https://github.com/ethereum/go-ethereum/pull/15558))
  - The crypto package now supports public key compression and signature verification ([#15615](https://github.com/ethereum/go-ethereum/pull/15615), [#15626](https://github.com/ethereum/go-ethereum/pull/15626))
  - The new common/fdlimit package can be used to raise file descriptor limits ([#15850](https://github.com/ethereum/go-ethereum/pull/15850))
  - The new p2p/enr package implements [EIP-778](https://github.com/ethereum/EIPs/pull/778) ([#15585](https://github.com/ethereum/go-ethereum/pull/15585))

We have a new [code review policy](https://github.com/ethereum/go-ethereum/wiki/Code-Review-Guidelines) which should speed up the contribution process.

For a full rundown of the changes please consult the [Geth 1.8.0 release milestone](https://github.com/ethereum/go-ethereum/pulls?q=is%3Apr+milestone%3A1.8.0).

**Binaries and mobile libraries are available [on our download page](https://geth.ethereum.org/downloads).**



## v1.8.27 (Punisher (v1.8.27)) published 2019-04-17T12:48:34Z
URL: https://github.com/ethereum/go-ethereum/releases/tag/v1.8.27

Geth v1.8.27 is a hotfix release to counter an active attack on mainnet, mounted against newly joining Geth nodes doing fast sync ([#19473](https://github.com/ethereum/go-ethereum/pull/19473)).

 * If you are already in sync with the network, you **don't** need to update.
 * Archive nodes, light clients and full-sync full nodes **don't** need to update.
 * If you are joining the network with a new node, then you **do need** to update.

## Background

Fast sync is susceptible to a grieving version of an eclipse attack, where a malicious remote node attempts to get a new Geth node to fast sync to some small chain, before a real heavy chain is discovered in the network. This results in Geth falling back to full sync for the main chain, taking too much time.

This attack can only be meaningfully mounted against nodes which are properly exposed on a public IP address (i.e. not firewalled, not NATed). Even then, it's a race against the node finding good peers fast enough, in which case the attack doesn't work any more.

There is no economic advantage in pulling this attack off, only causing sync annoyance. That said, there is currently a number of (at least 4 identified, maybe more) Parity nodes at `207.148.5.229`, which are doing variations of this attack. It might be deliberate, or it might also be leftover nodes from some experiment that only have a few blocks on their chain and subsequently disabled sync. A bit unprobable.

## Solution

This release repurposes the DAO challenge to do a checkpoint challenge based on the recently hard coded CHTs. It also makes the challenge stricter, in that while the node is doing a fast-sync, remote peers are not permitted to be synced below the checkpoint block. This should also help sync the chain faster, getting rid of stalling or useless peers.

---

**Geth binaries and mobile libraries are available on the [Geth download page](https://geth.ethereum.org/downloads).**


## v1.9.0 (Full Biotic Kick (v1.9.0)) published 2019-07-10T09:40:08Z
URL: https://github.com/ethereum/go-ethereum/releases/tag/v1.9.0

After many months of silence, we're proud to announce the v1.9.0 release of Go Ethereum! Although this release has been in the making for a lot longer than we anticipated, we're confident there will be some juicy feature for everyone to enjoy!

Posting a list of changes here wouldn't do this release justice, so we've prepared an entire blog post to walk through all the major features: [Geth v1.9.0 - Six months distilled](https://blog.ethereum.org/2019/07/10/geth-v1-9-0/).

---

As with all our previous releases, you can find the:

- Pre-built binaries for all platforms on our [downloads page](https://geth.ethereum.org/downloads/).
- Docker images published under [`ethereum/client-go`](https://cloud.docker.com/u/ethereum/repository/docker/ethereum/client-go).
- Ubuntu packages in our [Launchpad PPA repository](https://launchpad.net/~ethereum/+archive/ubuntu/ethereum).
- OSX packages in our [Homebrew Tap repository](https://github.com/ethereum/homebrew-ethereum).



## v1.10.4 (Voyager Cluster (v1.10.4)) published 2021-06-17T10:37:35Z
URL: https://github.com/ethereum/go-ethereum/releases/tag/v1.10.4

Geth v1.10.4 is a feature release and adds compatibility with the upcoming London hard fork. For more information about the content and scheduling of the fork, please check the [London specification document].

After a long R&D process, and extensive testing, we are pleased to announce that Geth v1.10.4 enables [snap sync] by default. At the time of this release, geth is able to fully synchronize the Ethereum mainnet in approximately 7 hours (using AWS i3.2xlarge with NVMe SSD).

#### London Fork EIPs

- [EIP-1559]: Fee market change for ETH 1.0 chain ([#22837](https://github.com/ethereum/go-ethereum/pull/22837), [#22888](https://github.com/ethereum/go-ethereum/pull/22888), [#22970](https://github.com/ethereum/go-ethereum/pull/22970))
- [EIP-3198]: BASEFEE opcode (included in EIP-1559 changes)
- [EIP-3529]: Reduction in refunds ([#22733](https://github.com/ethereum/go-ethereum/pull/22733))
- [EIP-3541]: Reject new contracts starting with the 0xEF byte ([#22809](https://github.com/ethereum/go-ethereum/pull/22809))
- [EIP-3554]: Difficulty Bomb Delay to December 1st 2021 ([#22840](https://github.com/ethereum/go-ethereum/pull/22840), [#22870](https://github.com/ethereum/go-ethereum/pull/22870))

#### Additional notes about the London changes

- This release contains testnet activation block numbers for the London hard fork. The numbers are: Ropsten - 10499401, Goerli - 5062605, Rinkeby - 8897988. ([#23041](https://github.com/ethereum/go-ethereum/pull/23041))
- This release does not contain automatic activation of the fork on mainnet. A release containing the mainnet activation block will be provided later, following the ACD decision.
- As with all previous fork-related releases, we have added an override flag which can be used to set the activation block. This flag is temporary and will be removed some time after the fork has successfully activated on mainnet. ([#22822](https://github.com/ethereum/go-ethereum/pull/22822), [#22972](https://github.com/ethereum/go-ethereum/pull/22972))
- The Geth transaction pool has been redesigned in order to handle the new fee market created by EIP-1559. Our new pool design attempts to cater to the demands of users—timely inclusion of transactions—as well as allowing efficient ordering of transactions by their effective mining reward. You can read more about how the new pool functions in the [transaction pool design document]. ([#22898](https://github.com/ethereum/go-ethereum/pull/22898))
- **For miners:** The transaction selection algorithm provided by geth specifically picks transactions with the highest effective reward. If a minimum price is configured using the `--miner.gasprice` command-line flag, transactions providing less fees will not be included in blocks. ([#22896](https://github.com/ethereum/go-ethereum/pull/22896), [#22995](https://github.com/ethereum/go-ethereum/pull/22995))

  EIP-1559 also changes the gas limit voting system. After the London fork, the block gas amount available for transactions is adjusted based on demand. The block capacity is called the *gas target*, and EIP-1559 defines this target as half the gas limit.

  To ensure that the gas available for transactions is the same as before the fork, the gas limit is doubled at the fork block. If you are using the `--miner.gaslimit` flag to participate in voting, you need to double the value of this flag to keep voting for the same value as before.

  Example: You are using `--miner.gaslimit` to vote for a limit of 20M, and the actual block gas limit is 20M. When London activates, the block gas limit will adjust to 40M, but you will still be voting it down towards to 20M if you keep using the same `--miner.gaslimit` setting. So at some point after the fork, you need to double your `--miner.gaslimit` value to ensure the gas limit stays at 40M gas.
- **Note for JSON-RPC users:** `eth_sendTransaction` and `eth_fillTransaction` will create EIP-1559 transactions by default after the fork has activated.
- **Note for users of Go/Java/ObjC contract bindings:** `accounts/abi/bind` will create EIP-1559 transactions automatically after the fork. To take advantage of EIP-1559 in Go applications, please remember to update the go-ethereum module dependency to v1.10.4 in your application's `go.mod` file. ([#23038](https://github.com/ethereum/go-ethereum/pull/23038))
- **Note for users of ethclient:** If you send transactions using the ethclient package and want to take advantage of the new fee model provided by EIP-1559, you must adapt your code to create transactions using `types.NewTx(&types.DynamicFeeTx{...})`. In order to know whether the fork has activated and the new transaction type can be used yet, simply check whether the `BaseFee` field of the latest block header is non-nil.

#### Command changes

- For private networks and future public testnets, the initial EIP-1559 basefee can also be set in genesis.json using the `baseFeePerGas` key. ([#23013](https://github.com/ethereum/go-ethereum/pull/23013), [#23039](https://github.com/ethereum/go-ethereum/pull/23039))
- The Clef tool also supports signing EIP-1559 transactions. ([#22966](https://github.com/ethereum/go-ethereum/pull/22966))
- `geth --dev` no longer allocates excessive amounts of memory on startup. ([#22949](https://github.com/ethereum/go-ethereum/pull/22949))
- The geth `--ethstats` option now supports special characters such as `@` in the node name portion of the URL, specifically so you can put your Twitter handle in there. ([#21640](https://github.com/ethereum/go-ethereum/pull/21640))
- `geth db inspect` now properly counts internal config data stored in leveldb instead of warning about it being 'unaccounted'. ([#22978](https://github.com/ethereum/go-ethereum/pull/22978))
- There is a new `geth snapshot dump` command for debugging purposes. ([#22795](https://github.com/ethereum/go-ethereum/pull/22795))
- Geth can no longer read databases created before April 2019. ([#22852](https://github.com/ethereum/go-ethereum/pull/22852))
- The `--jspath` flag can now expand `~` to the home directory. ([#22900](https://github.com/ethereum/go-ethereum/pull/22900))
- Puppeth can no longer deploy the wallet web page for you. ([#22940](https://github.com/ethereum/go-ethereum/pull/22940))
- The evm tool now exits in error if JSON data provided on stdin is invalid. ([#22871](https://github.com/ethereum/go-ethereum/pull/22871))

#### RPC/GraphQL changes

- JSON-RPC and GraphQL APIs have been extended for EIP-1559, following the [official OpenRPC specification]. ([#22964](https://github.com/ethereum/go-ethereum/pull/22964), [#23010](https://github.com/ethereum/go-ethereum/pull/23010), [#23028](https://github.com/ethereum/go-ethereum/pull/23028), [#23027](https://github.com/ethereum/go-ethereum/pull/23027), [#23050](https://github.com/ethereum/go-ethereum/pull/23050))
- You can now configure the lower bound of gas prices returned by `eth_gasPrice` using the new `--gpo.ignoreprice` command-line flag of geth. ([#22752](https://github.com/ethereum/go-ethereum/pull/22752))
- JS tracing via `debug_traceTransaction` and `debug_traceBlockByNumber` will no longer crash geth if the tracer function result object exceeds duktape's JSON object limits. ([#22857](https://github.com/ethereum/go-ethereum/pull/22857))
- The internal argument object representations of `eth_call`, `eth_sendTransaction`, `eth_estimateGas` have been unified because their fields are very similar. This change should not lead to any differences in behavior, but do let us know via GitHub issues if you find any new argument handling bugs in those methods. ([#22718](https://github.com/ethereum/go-ethereum/pull/22718), [#22942](https://github.com/ethereum/go-ethereum/pull/22942))
- The 'catalyst' API handler now properly reverts the effects of failed transactions when creating a block. ([#22989](https://github.com/ethereum/go-ethereum/pull/22989))

#### Networking

- Snap sync is enabled by default! ([#22973](https://github.com/ethereum/go-ethereum/pull/22973))
- Snap sync now tracks peer latency/capacity and adjusts request sizes accordingly.
  ([#22876](https://github.com/ethereum/go-ethereum/pull/22876), [#22943](https://github.com/ethereum/go-ethereum/pull/22943))
- The RLPx wire protocol implementation has been optimized, reducing memory allocations and system call load. ([#22899](https://github.com/ethereum/go-ethereum/pull/22899))
- The eth protocol cross-client test suite has been further extended and is more reliable. ([#22843](https://github.com/ethereum/go-ethereum/pull/22843), [#22535](https://github.com/ethereum/go-ethereum/pull/22535), [#22957](https://github.com/ethereum/go-ethereum/pull/22957))
- Spurious warning logs about failure to 'unregister' eth peers are gone now. ([#22908](https://github.com/ethereum/go-ethereum/pull/22908))
- DNS discovery no longer crashes when geth is started and immediately shut down again. ([#22906](https://github.com/ethereum/go-ethereum/pull/22906))
- A long-standing issue in the validation of eth/64 fork IDs is resolved. ([#22879](https://github.com/ethereum/go-ethereum/pull/22879))

#### Go library changes

- Package rlp now supports optional struct fields. This feature was added to simplify the EIP-1559 implementation, but is also generally useful in other contexts. ([#22832](https://github.com/ethereum/go-ethereum/pull/22832), [#22842](https://github.com/ethereum/go-ethereum/pull/22842))
- RLP encoding/decoding has been optimized for reduced memory allocations and better performance under high concurrency. ([#22858](https://github.com/ethereum/go-ethereum/pull/22858), [#22902](https://github.com/ethereum/go-ethereum/pull/22902), [#22924](https://github.com/ethereum/go-ethereum/pull/22924), [#22927](https://github.com/ethereum/go-ethereum/pull/22927), [#22841](https://github.com/ethereum/go-ethereum/pull/22841))
- On shutdown, the database now waits for background ancient store writes to finish, fixing database corruption issues related to a gap in the chain between ancients and leveldb. ([#22878](https://github.com/ethereum/go-ethereum/pull/22878))
- The consensus test runner and ethereum/tests submodule reference have been updated for London. ([#22976](https://github.com/ethereum/go-ethereum/pull/22976), [#23047](https://github.com/ethereum/go-ethereum/pull/23047))
- Mining stress tests have been fixed up and extended for EIP-1559. ([#22919](https://github.com/ethereum/go-ethereum/pull/22919), [#22930](https://github.com/ethereum/go-ethereum/pull/22930))
- The `elliptic.Curve` implementation provided by crypto/secp256k1 is now more correct regarding the point at infinity. This change is not relevant for go-ethereum itself because the affected curve operations are not used, but may be an improvement for alternative/experimental uses of the secp256k1 package. ([#22621](https://github.com/ethereum/go-ethereum/pull/22621))
- Users of `SimulatedBackend` in package accounts/abi/bind/backends can now simulate blockchain reorgs using the new `Fork` method. ([#22624](https://github.com/ethereum/go-ethereum/pull/22624))
- A minor correctness issue in transaction pool size accounting is resolved. ([#22933](https://github.com/ethereum/go-ethereum/pull/22933))
- The `Compact` method of database tables created by `rawdb.NewTable` now applies the key prefix of the table correctly. ([#22911](https://github.com/ethereum/go-ethereum/pull/22911))
- `Commit` of `trie.Database` would no longer writes state key preimages twice. ([#23001](https://github.com/ethereum/go-ethereum/pull/23001))
- The clique consensus engine now checks common invariants on block headers, matching ethash engine behavior. ([#22836](https://github.com/ethereum/go-ethereum/pull/22836))
- Errors are now checked when creating the state root of a genesis block. ([#22780](https://github.com/ethereum/go-ethereum/pull/22780))
- The core/asm EVM assembler no longer treats numbers starting with `00` as hexadecimal. ([#22883](https://github.com/ethereum/go-ethereum/pull/22883))

For a full rundown of the changes please consult the Geth 1.10.4 [release milestone](https://github.com/ethereum/go-ethereum/milestone/116?closed=1).

---

As with all our previous releases, you can find the:

- Pre-built binaries for all platforms on our [downloads page](https://geth.ethereum.org/downloads/).
- Docker images published under [`ethereum/client-go`](https://cloud.docker.com/u/ethereum/repository/docker/ethereum/client-go).
- Ubuntu packages in our [Launchpad PPA repository](https://launchpad.net/~ethereum/+archive/ubuntu/ethereum).
- OSX packages in our [Homebrew Tap repository](https://github.com/ethereum/homebrew-ethereum).


[London specification document]: https://github.com/ethereum/eth1.0-specs/blob/master/network-upgrades/mainnet-upgrades/london.md
[snap sync]: https://blog.ethereum.org/2021/03/03/geth-v1-10-0/#snap-sync
[official OpenRPC specification]: https://playground.open-rpc.org/?uiSchema%5BappBar%5D%5Bui:splitView%5D=false&schemaUrl=https://raw.githubusercontent.com/ethereum/eth1.0-specs/master/json-rpc/spec.json&uiSchema%5BappBar%5D%5Bui:input%5D=false
[transaction pool design document]: https://gist.github.com/zsfelfoldi/9607ad248707a925b701f49787904fd6
[EIP-1559]: https://eips.ethereum.org/EIPS/eip-1559
[EIP-3198]: https://eips.ethereum.org/EIPS/eip-3198
[EIP-3529]: https://eips.ethereum.org/EIPS/eip-3529
[EIP-3541]: https://eips.ethereum.org/EIPS/eip-3541
[EIP-3554]: https://eips.ethereum.org/EIPS/eip-3554



## v1.13.6 (Porolan (v1.13.6)) published 2023-12-18T18:09:46Z
URL: https://github.com/ethereum/go-ethereum/releases/tag/v1.13.6

Geth v1.13.6 is a scheduled maintenance release, but it also contains some changes which might affect node operators, concerning logging. 

### Gas estimation changes

The gas estimator was heavily reworked  ([#28600](https://github.com/ethereum/go-ethereum/pull/28600), [#28618](https://github.com/ethereum/go-ethereum/pull/28618)). The new version runs quite a bit faster (normally completing in 7-8 attempts rather than 18-20). However, the results have an error ratio of `1.5%`, and the estimation outcome won't always be deterministic. 

### Logging changes

In the absence of an 'official' Go logging framework, go-ethereum has, for a very long time, used a custom in-house logger.  However, just such an 'official' Go logging framework has now arrived, with the [`slog`](https://go.dev/blog/slog) package. 

As of `v1.13.6` , geth now uses `slog`, which will affect Geth users in different ways. 
    
Main changes are as follows:

* Verbosity level constants are changed to match slog constant values.  Internal translation is done to make this opaque to the user and backwards compatible with existing `--verbosity` and `--vmodule` options.
* `--log.backtraceat` and `--log.debug` are removed.
* Removes interface `log.Format` and the method `log.FormatFunc`,
* Unexports `TerminalHandler.TerminalFormat` formatting methods (renamed to `TerminalHandler.format`)
* Removes the notion of `log.Lazy` values
    
 The external-facing API is largely the same as the existing Geth logger.  Method signatures remain unchanged. A small semantic difference is that a `Handler` can only be set once per `Logger` and not changed dynamically.  This just means that a new logger must be instantiated every time the handler of the root logger is changed.
    
For users of the `github.com/ethereum/go-ethereum/log` package: If you were using this package for your own project, you will need to change the initialization. If you previously did

```go
    log.Root().SetHandler(log.LvlFilterHandler(log.LvlInfo, log.StreamHandler(os.Stderr, log.TerminalFormat(true))))
```

You now instead need to do

```go
    log.SetDefault(log.NewLogger(log.NewTerminalHandlerWithLevel(os.Stderr, log.LevelInfo, true)))
```

The lazy handler was useful in the old log package, since it could defer the evaluation of costly attributes until later in the log pipeline. Thus, if the logging was done at 'Trace', we could skip evaluation if logging only was set to 'Info'. With the move to slog, this way of deferring evaluation is no longer needed, since slog introduced 'Enabled'. Thus the caller can do the evaluate-or-not decision at the callsite, which is much more straight-forward than dealing with lazy reflect-based evaluation.

See more about reasoning here: https://github.com/ethereum/go-ethereum/issues/28558#issuecomment-1820606613

More detailed information can be found in the PRs [#28187](https://github.com/ethereum/go-ethereum/pull/28187), [#28621](https://github.com/ethereum/go-ethereum/pull/28621), [#28622](https://github.com/ethereum/go-ethereum/pull/28622) )

### Other changes

* Fixes a database corruption issue that could occur during state healing ([#28595](https://github.com/ethereum/go-ethereum/pull/28595))
* Fixes an issue where node liveness was not always verified correctly in discv5 ([#28686](https://github.com/ethereum/go-ethereum/pull/28686))
* Fix so state-dump can be performed after test execution ([#28650](https://github.com/ethereum/go-ethereum/pull/28650), [#28504](https://github.com/ethereum/go-ethereum/pull/28504))
* Fix a `ns/µs` mismatch in metrics for rpc-methods ([#28649](https://github.com/ethereum/go-ethereum/pull/28649))
* Fix a bug with wrong priority for `HTTPHost`, `WSHost` flags ([#28669](https://github.com/ethereum/go-ethereum/pull/28669))
* Fix type inconsistencies in tracer framework ([#28488](https://github.com/ethereum/go-ethereum/pull/28488))
* Add contextual information to errors returned by abi unpack ([#28529](https://github.com/ethereum/go-ethereum/pull/28529))
* Make `evm t8n` support custom tracers ([#28557](https://github.com/ethereum/go-ethereum/pull/28557))


For a full rundown of the changes please consult the Geth 1.13.6 [release milestone](https://github.com/ethereum/go-ethereum/milestone/154?closed=1).

---

As with all our previous releases, you can find the:

- Pre-built binaries for all platforms on our [downloads page](https://geth.ethereum.org/downloads/).
- Docker images published under [`ethereum/client-go`](https://cloud.docker.com/u/ethereum/repository/docker/ethereum/client-go).
- Ubuntu packages in our [Launchpad PPA repository](https://launchpad.net/~ethereum/+archive/ubuntu/ethereum).
- OSX packages in our [Homebrew Tap repository](https://github.com/ethereum/homebrew-ethereum).
