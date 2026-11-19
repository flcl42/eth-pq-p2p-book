# Allow Only Snappy-Compressed Encoding

URL: https://github.com/ethereum/consensus-specs/issues/1931
State: closed
Author: rauljordan
Created: 2020-06-24T21:33:33Z
Closed: 2020-07-23T16:24:36Z
PR merged: n/a

## Body

Hi all,

Currently Prysm allows for both snappy compressed and regular ssz encoded messages via p2p. Our security audit concluded allowing these two options is a security risk that can result in a network partition of someone operates nodes without snappy and others operate nodes with snappy enabled. Is there still a need for non-snappy encoded messages in the networking spec, or should the spec enforce snappy-compressed only?

## Comments

### protolambda 2020-06-25T13:46:33Z

We can discuss this during the implementers call today: https://github.com/ethereum/eth2.0-pm/issues/162#issuecomment-649079956

### djrtwo 2020-06-25T13:50:58Z

So we certainly shouldn't have non-snappy in gossip.
We have in currently in the req/resp which shouldn't be a security risk, but I don't see a particular use case for this

### djrtwo 2020-07-08T23:35:53Z

Thinking we remove this in the v0.12.2 release unless anyone is relying upon it and with good reason to continue to support

### djrtwo 2020-07-23T16:24:36Z

closed via #1982
