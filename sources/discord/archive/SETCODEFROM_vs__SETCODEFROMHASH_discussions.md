# #SETCODEFROM_vs__SETCODEFROMHASH_discussions

Eth R&D Discord, category: general. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-05

**matkt0** 05:12
I'd prefer SETCODEFROM. SETCODEFROMHASH has too many edge cases: dangling code from SELFDESTRUCT, reverts and reorgs, etc. 
Also, I don't really see why it would be worse with PBT. It's just one extra account read as today with PMT.

**cperezz.eth** 10:19
I mostly say this because we have the opportunity to do things right now. Specially if we plan to move code to the trie via PBT.

Code will be part of the state. And will grow overtime. We have a way to delete unreferenced code if we do refcounting or similar. And will be much harder to do in the future than now


### 2026-10-07

**cperezz.eth** 10:37
https://cperezz.github.io/articles/setcodefrom-dangling-code/

This hsould clarify the situation.

Though after discussing with Vitalik, seems we can just accept dangling code and should not harm us. Same after our discussions with other PBT teams

Forwarding JIC someone wants to read it

