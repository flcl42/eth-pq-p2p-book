# Gossipsub v1.1 new parameters

URL: https://github.com/ethereum/consensus-specs/issues/2009
State: closed
Author: wemeetagain
Created: 2020-08-05T05:53:04Z
Closed: 2025-04-01T19:17:17Z
PR merged: n/a

## Body

Gossipsub v1.1 introduces many new configurable parameters:
https://github.com/libp2p/specs/blob/master/pubsub/gossipsub/gossipsub-v1.1.md#overview-of-new-parameters

Should we standardize on some/all of these values? left to client discretion?
Perhaps this would require further testing for standardization.

In any case, I think it would be helpful to add some clarification to our p2p spec.
Eg:
- Add defaults for non-peer-score params.
- Add an additional sentence for peer score params:
   - Clients MAY enable gossipsub v1.1 peer scoring. Peer scoring parameter values are left up to client discretion.

## Comments

### djrtwo 2020-08-05T19:28:24Z

I'm going to dig into these today and also take a look at the gossipsub v1.1 paper for better clarity and any recs

### blacktemplar 2020-10-19T14:16:41Z

Lighthouse is shortly before enabling gossipsub scores (https://github.com/sigp/lighthouse/pull/1668).

We defined the parameters depending on the number of active validators (since this influences the number of expected messages in the network) via a python script. This script uses constants from the executable spec and hopefully the python script can at some point be used as a standardization of the parameters (maybe we need to simplify it, currently it has some helper functions that compute exact values which could easily also be approximated).

This is the script we are currently using: https://gist.github.com/blacktemplar/5c1862cb3f0e32a1a7fb0b25e79e6e2c#file-generate-scoring-params-py

You can use `print_testground_toml` to print the parameters in a format that is usable by testground or ignore that function and look at `get_scoring_params` if you are only interested in the spec of the parameters.

Basically the python script gives a framework to compute topic parameters based on the expected message flow in the network. This framework is then used in lines 219-239 with concrete values.
