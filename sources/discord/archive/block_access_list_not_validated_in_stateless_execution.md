# #block_access_list_not_validated_in_stateless_execution

Eth R&D Discord, category: Testing. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-06

**sahil.sojitra** 11:53
hey, <@&688090867927482525>  Noticed geth's stateless block execution doesn't validate the block access list (EIP-7928) - the BAL hash in the header isn't checked on the stateless path, so a wrong/mismatched BAL would slip through there. Wanted to flag it in case it's useful. Thanks!

**mariusvanderwijden** 12:03
yes, I think there is an open issue about it already iirc

**sahil.sojitra** 12:26
https://github.com/ethereum/go-ethereum/pull/35850

**louistsai0402** 12:50
<@1376526321169207296> Toni is working on the issue tracker and already has a PR

