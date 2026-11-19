# Bump version to discv5.1

URL: https://github.com/ethereum/consensus-specs/issues/2059
State: closed
Author: djrtwo
Created: 2020-09-14T23:02:55Z
Closed: 2023-12-08T16:07:23Z
PR merged: n/a

## Body

As discussed on last weeks networking call, we decided to bump discovery up to [version 5.1](https://github.com/ethereum/devp2p/pull/157).

What is the state of language implementations? -- Please reply with `not_started`, `in_progress`, `complete` and provide any relevant links to issues/PRs

| Language | Status | Links |
| - | - | - |
| Java | `in_progress` | https://github.com/PegaSysEng/discovery/pull/72 |
| Rust | `complete` (need interop testing) | https://github.com/sigp/lighthouse/issues/1605 |
| Nim | `in_progress` | https://github.com/status-im/nim-beacon-chain/issues/1649  |
| Go | `complete` (reference impl) | https://github.com/ethereum/devp2p/pull/157 |

_Note, this is incompatible with with the current version deployed on Medalla. To be determined if/how we upgrade Medalla, but we intend to use this on mainnet._

## Comments

### ajsutton 2020-09-14T23:22:37Z

Teku: not_started https://github.com/PegaSysEng/teku/issues/2797

### AgeManning 2020-09-15T00:56:02Z

Lighthouse has started. This issue will be marked complete once it's integrated into Lighthouse: https://github.com/sigp/lighthouse/issues/1605

In regards to updating. If we update one of the current bootnodes to 5.1, then 5.1 nodes can bootstrap. And as Lighthouse clients update to 5.1, when they restart they will re-inject past known ENR's into the 5.1 routing table, essentially joining the DHT's, I imagine. 

### kdeme 2020-09-15T10:59:03Z

Nimbus has just started, so in_progress. Tracking issue: https://github.com/status-im/nim-beacon-chain/issues/1649 

### Nashatyrev 2020-09-17T09:34:15Z

Teku has also started: https://github.com/PegaSysEng/discovery/pull/72

### AgeManning 2020-09-22T07:43:06Z

We have finished our implementation, pending some interop testing.

### dapplion 2023-12-08T16:07:23Z

discv5.1 is in prod now, all clients support it
