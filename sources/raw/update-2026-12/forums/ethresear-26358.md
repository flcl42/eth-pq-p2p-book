VanshSahay | 2026-12-06 23:30:04 UTC | #1

**TL;DR**

- If a quantum-vulnerable account migrates by getting code (EIP-7702-style delegation, `SETCODEFROM`, or a successor-code scheme), its old ECDSA key keeps working inside any contract that calls `ecrecover` without checking for code. I tested which contracts do.
- Of 406 permit-capable tokens among the 3,000 most active, 359 accept a valid ECDSA signature from an account with code. That is $96.2B of $103.5B market cap once USDC is set aside (93%). Only 21 refuse, and USDC is $45.8B of that.
- Seaport 1.5 and 1.6 and Safe 1.3.0 and 1.4.1 accept it too. Permit2 refuses.
- The value is concentrated. Among the top-100 holders of 99 honoring tokens, plain accounts with an exposed key hold about $31.6B, and the top 1,000 of them hold 95% of that.
- I could not find a published measurement of this, so I ran one. The probe is a short script included below, so the numbers can be spot-checked without anything from me.

## Why measure this

Several threads here and in the EIP process point at `ecrecover` as a migration hotspot: [Migration Strategies for EOAs under the Quantum Threat](https://ethresear.ch/t/migration-strategies-for-eoas-under-the-quantum-threat-breakages-and-open-questions/23864) (which asks for measurements of permit and `ecrecover` usage), [EIP-8151](https://eips.ethereum.org/EIPS/eip-8151) (restrict `ecrecover` by account code), and the registry-based design in [arXiv 2611.25663](https://arxiv.org/abs/2611.25663). What I did not find is a count of how many deployed contracts actually keep trusting the old key, or how much value sits behind them. This post is a first attempt at both.

## Method

Reading bytecode for `ecrecover` calls turned out to be unreliable. Older compilers push the precompile address earlier and shuffle it into place, so a local pattern missed DAI, UNI and USDC. BigQuery's trace tables also do not contain precompile calls. So I test behavior instead.

For each contract I build a valid signature from a fresh throwaway key and send it through `eth_call` with state overrides on the signer's address:

1. **Control:** the signer's code is overridden to empty. The call must succeed, or the probe is invalid.
2. **Test:** the signer's code is overridden to a one-byte `STOP`. If the call still succeeds, the contract accepts ECDSA from an account with code. If it fails, it is code-aware (it routes to ERC-1271 or refuses).
3. **Negative control:** a corrupted signature must be rejected in both cases, otherwise a "success" could mean the contract never checks. This was applied to every token reported as honoring, and to Seaport, Safe and Permit2.

Two practical notes. The public anvil test key's address carries an EIP-7702 delegation on mainnet (its code starts `0xef0100…`), so it is not a plain account there, and using it makes code-aware tokens like USDC fail the control. Use a fresh key. And tokens without a `DOMAIN_SEPARATOR()` getter (UNI is the big one) cannot be probed this way, so they are reported as inconclusive.

The full probe script is in Appendix A. Token population: the 3,000 tokens with the most transfers over 30 days (BigQuery `token_transfers`), priced with DeFiLlama. 845 have prices. 406 expose a permit selector (EIP-2612 `d505accf` or DAI-style `8fcbaf0c`) in their code or proxy implementation. "Market cap" below is supply times price, so it is an upper bound on what is reachable, not a measure of it.

## Results

### Tokens

| | Tokens | Market cap | Share |
|---|---|---|---|
| Accept ECDSA from accounts with code | 359 | $96.2B | 64.4% (93.0% excluding USDC) |
| Refuse (code-aware) | 21 | $48.7B | 32.6% (2.8% excluding USDC) |
| Inconclusive | 26 | $4.4B | 2.9% (4.2% excluding USDC) |

USDC ($45.8B, upgradeable) is most of the refusing share. The other refusers include crvUSD ($2.1B, immutable) and EURC. Among the 248 permit tokens with no proxy found, 215 honor ($34.4B), 12 refuse ($2.4B) and 21 are inconclusive. The largest honoring tokens are wstETH ($6.7B, immutable), wBETH, USDe (immutable), DAI (immutable), USDS and eETH.

Token permits need no prior approval, so revoking allowances does not help: a forged permit creates the allowance itself.

### Other surfaces

| Surface | Valid ECDSA, signer has code | Corrupted signature |
|---|---|---|
| Permit2 | rejected | rejected |
| Seaport 1.5, 1.6 (`validate`) | accepted | rejected |
| Safe 1.3.0, 1.4.1, L1 and L2 (`checkSignatures`) | accepted | rejected (`GS026`) |

For Safe I tested the singleton contracts with owner and threshold storage set through overrides, which is the same code a proxy runs but is not a real proxy. For Seaport I tested `validate`, which runs the signature check, not a full fill. A Seaport forgery would also need standing approvals to the conduit, which are revocable. CoW Protocol and ERC-4337 accounts are untested.

### Who holds it

For the 99 largest honoring tokens (cap $91.9B, 96.5% of the cap of all 176 honoring tokens above $20M), I took each token's top 100 holders from Ethplorer and classified them by code and nonce. Those holders hold $82.5B (90%):

| Holder type | Value | Share |
|---|---|---|
| Contracts and EIP-7702 accounts | about $46.9B | 57% |
| Plain accounts, nonce > 0 (key exposed) | $31.6B | 38.3% |
| Plain accounts, nonce 0 | $4.0B | 4.9% |

Restricted to tokens with no proxy found, the top-100 value is $28.9B and $6.3B (21.7%) is in exposed plain accounts. The exposed value is concentrated: 5,001 such accounts appear, the top 10 hold $11.6B, the top 160 hold $23.7B and the top 1,000 hold $30.2B. If one machine needs about 9 minutes per key (the figure from Google's resource estimate, used in 2611.25663), that is roughly 160 keys a day, so the top 160 is about one day of work and the top 1,000 about a week.

I cannot label these accounts. Many of the largest are probably exchange, custodian or treasury wallets. They are real exposure, but their migration timing and key custody differ from an individual's.

### "Exposed means nonce above zero" is not a clean boundary

An ECDSA signature anywhere on chain reveals the signer's key. In 30 days, EIP-3009 and Permit2 flows alone gave 109,113 distinct signers. In a sample of 3,000, 24% of the plain-account signers (675 of 2,811) have never sent a transaction. In a separate slice (26,814 n-of-n Safes set up and executed in a 60-day window, all owners plain accounts), 93% of 3,000 sampled owners had nonce 0.

The value in these slices was small: about $21k in USDC across the 675 nonce-0 signers, and $5.4M across those Safes (median $0). Both slices are biased toward young or programmatic accounts and exclude older Safes and any threshold below n, so I read them as a floor. The count result says the heuristic undercounts; I did not find a large value hiding behind it.

## What this means for the migration options

This is where I would like discussion, so I will only state what the numbers say.

- **Restrict `ecrecover` for accounts with code (EIP-8151).** It closes all of the above in one place, including immutable contracts. The cost: only 15 of the 359 honoring tokens (about $3.9B) contain an ERC-1271 selector. For the other 344 ($92.3B), a migrated account could not use permit at all, only an `approve` transaction. Seaport, Safe and Permit2 have contract-signature paths, so they would keep working with a new key.
- **A registry-based rule independent of code.** I have only read its summary, so I will not characterize it beyond that it addresses the same flows without relying on the account having code.
- **Do nothing at the protocol level and rely on users.** Then in-place migration is not enough. Holders would need to move assets to a fresh account, and Safe owners would need to rotate through `swapOwner`. Token permits cannot be mitigated by revocation. Seaport conduit approvals can.

A thousand accounts is a tiny fraction of the 4.45M-account populations modeled in 2611.25663, where block space sets the duration, so for this value the ordering of who migrates first looks more important than total capacity.

## Limitations

- Market cap is not exposure. The real number is what exposed accounts hold, and I only have it for top holders of the largest tokens at one point in time. It excludes ETH and untested tokens.
- 7702 accounts are counted as contracts in the holder split, so the exposed plain-account figure is slightly low.
- Only EIP-2612 and DAI-style permits are probed, and tokens without a `DOMAIN_SEPARATOR()` getter are inconclusive.
- The ERC-1271 count is "selector present in code", not a behavioral test.
- The hidden-exposure slices are biased as described above.
- All data is a snapshot from 6 and 7 December 2026: balances, prices, nonces and holder lists will have moved.
- No quantum computer exists today. This is exposure analysis, not loss.

## Questions

- Does anyone have address labels for the top holders, so custodians can be separated from individuals?
- Are the EIP-8151 authors aware of the permit numbers above? 344 tokens with no contract-signature path is the part I would most like checked.
- Is anyone already probing CoW Protocol, ERC-4337 account implementations or other signature-verifying contracts the same way?

## Reproducing

You need a node that supports `eth_call` state overrides (a public RPC like PublicNode works, though it throttles), `cast` from Foundry, and Python 3. The pieces:

1. **Token list.** BigQuery, about a 7 GB scan:

```sql
SELECT token_address, COUNT(*) AS transfers_30d
FROM `bigquery-public-data.crypto_ethereum.token_transfers`
WHERE block_timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY token_address ORDER BY transfers_30d DESC LIMIT 3000
```

2. **Code and proxies.** `eth_getCode` for each token. Resolve proxies through the EIP-1967 implementation slot `0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc`, the ZeppelinOS slot `0x7050c9e0f4ca769c69bd3a8ef740bc37934f8e2c036e5a723fd8ee048ed3f8c3`, and EIP-1167 clones. I call a token "upgradeable" if it is a proxy of the first two kinds. In the implementation's code, look for the permit selectors `d505accf` and `8fcbaf0c`, and for `1626ba7e` (`isValidSignature`) as the ERC-1271 marker.
3. **Prices and supply.** DeFiLlama `https://coins.llama.fi/prices/current/ethereum:<addr>,...` for price and decimals, and `totalSupply()` (`0x18160ddd`) over RPC.
4. **Probe** each permit-capable token with Appendix A.
5. **Holders.** For the largest honoring tokens: Ethplorer `getTopTokenHolders/<token>?apiKey=freekey&limit=100`, then `eth_getCode` and `eth_getTransactionCount` for each holder. Code other than `0x` means contract (this includes EIP-7702 delegations); empty code with nonce above zero means an exposed plain account. The free Ethplorer key throttles hard after about a hundred calls.

## Appendix A: the probe

Usage: `python3 probe.py <rpc-url> <token> [dai]`. A token honors ECDSA for accounts with code when the first two lines say `accepted` and both corrupted lines say `rejected`. If the first line says `rejected`, the probe is invalid for that token (unusual typehash, extra checks) and it is inconclusive.

```python
import json, secrets, subprocess, sys, urllib.request

RPC, TOKEN = sys.argv[1], sys.argv[2]
STYLE = sys.argv[3] if len(sys.argv) > 3 else "eip2612"     # or "dai"
sh = lambda *a: subprocess.check_output(["cast", *a], text=True).strip()
key = "0x" + secrets.token_hex(32)                            # fresh key: never used, no code
owner = sh("wallet", "address", "--private-key", key).lower()
w = lambda x: format(x, "064x")
a32 = lambda a: a[2:].lower().rjust(64, "0")

def rpc(method, *params):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": list(params)}).encode()
    req = urllib.request.Request(RPC, body, {"content-type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=30))

def call(data, override=None):
    return rpc("eth_call", {"to": TOKEN, "data": data}, "latest", *([override] if override else []))

r = call("0x3644e515")                                         # DOMAIN_SEPARATOR()
ds = r.get("result")
if not ds or len(ds) != 66:
    sys.exit(f"DOMAIN_SEPARATOR() failed ({r.get('error')}): no getter, or a flaky RPC; retry before calling it inconclusive")
nonce = int(call("0x7ecebe00" + a32(owner))["result"], 16)    # nonces(owner)
spender, value, deadline = "0x000000000000000000000000000000000000dead", 1, 2**256 - 1

if STYLE == "dai":
    th = sh("keccak", "Permit(address holder,address spender,uint256 nonce,uint256 expiry,bool allowed)")
    struct = sh("keccak", "0x" + th[2:] + a32(owner) + a32(spender) + w(nonce) + w(deadline) + w(1))
else:
    th = sh("keccak", "Permit(address owner,address spender,uint256 value,uint256 nonce,uint256 deadline)")
    struct = sh("keccak", "0x" + th[2:] + a32(owner) + a32(spender) + w(value) + w(nonce) + w(deadline))
sig = sh("wallet", "sign", "--private-key", key, "--no-hash", sh("keccak", "0x1901" + ds[2:] + struct[2:]))

def permit_calldata(sig):
    r, s, v = sig[2:66], sig[66:130], int(sig[130:132], 16)
    if STYLE == "dai":
        return "0x8fcbaf0c" + a32(owner) + a32(spender) + w(nonce) + w(deadline) + w(1) + w(v) + r + s
    return "0xd505accf" + a32(owner) + a32(spender) + w(value) + w(deadline) + w(v) + r + s

corrupted = sig[:10] + ("0" if sig[10] != "0" else "1") + sig[11:]
for label, sg in (("valid    ", sig), ("corrupted", corrupted)):
    for code in ("0x", "0x00"):                                # empty code vs a one-byte STOP
        r = call(permit_calldata(sg), {owner: {"code": code}})
        print(label, "signature, owner code", code.ljust(4), "->", "rejected" if "error" in r else "accepted")
```

On mainnet today it prints `accepted, accepted, rejected, rejected` for wstETH and DAI (with `dai`), and `accepted, rejected, rejected, rejected` for USDC.

## Appendix B: the other surfaces

The same fresh key, the same empty-code control, the same code-bearing test and the same corrupted-signature control apply. Encode calls with `cast calldata`.

**Permit2** (`0x000000000022D473030F116dDEE9F6B43aC78BA3`): `permit(address,((address,uint160,uint48,uint48),address,uint256),bytes)`. Digest is `keccak(0x1901 || DOMAIN_SEPARATOR() || structHash)` with `structHash = keccak(PERMIT_SINGLE_TYPEHASH || keccak(PERMIT_DETAILS_TYPEHASH || token || amount || expiration || nonce) || spender || sigDeadline)`. The type strings are `PermitDetails(address token,uint160 amount,uint48 expiration,uint48 nonce)` and `PermitSingle(PermitDetails details,address spender,uint256 sigDeadline)PermitDetails(address token,uint160 amount,uint48 expiration,uint48 nonce)`. Any token address works, since `permit` only records an allowance.

**Seaport** 1.6 (`0x0000000000000068F116a894984e2DB1123eB395`) and 1.5 (`0x00000000000000ADc04C56Bf30aC9d3c0aAF14dC`): read the domain separator from `information()(string,bytes32,address)`. Build an order with empty `offer` and `consideration`, zero `zone`, `orderType` 0, `startTime` 0, a far-future `endTime`, zero `zoneHash` and `conduitKey`, and `counter` 0. Get its hash from `getOrderHash(OrderComponents)`, sign `keccak(0x1901 || domainSeparator || orderHash)`, and call `validate((OrderParameters,bytes)[])` from an address other than the offerer, since the offerer can skip the signature check. `validate` verifies the signature without needing real assets.

**Safe** singletons: 1.3.0 L1 `0xd9Db270c1B5E3Bd161E8c8503c55cEABeE709552`, 1.3.0 L2 `0x3E5c63644E683549055b9Be8653de26E0B4CD36E`, 1.4.1 L1 `0x41675C099F32341bf84BFc5382aF534df5C7461a`, 1.4.1 L2 `0x29fcB43b46531BcA003ddC8FCB67FFE91900C762`. Use `stateDiff` overrides on the singleton to make one owner: `owners` is the mapping at slot 2, so set `owners[0x1] = owner` and `owners[owner] = 0x1` (slot `keccak(pad32(key) || pad32(2))`), `ownerCount` (slot 3) to 1 and `threshold` (slot 4) to 1. Sign an arbitrary 32-byte `dataHash` with `--no-hash` and call `checkSignatures(bytes32,bytes,bytes)` with `(dataHash, 0x, r || s || v)`. A valid signature returns, a corrupted one reverts with `GS026`. The two-argument `checkSignatures(bytes32,bytes)` selector does not exist and reaches Safe's fallback, which succeeds for anything, so it must not be used.

## Appendix C: the largest tokens

Market cap is supply times DeFiLlama price, as of 6 and 7 December 2026.

| Token | Address | Cap ($B) | Code | Accepts ECDSA from account with code? |
|---|---|---|---|---|
| wstETH | `0x7f39c581f595b53c5cb19bd0b3f8da6c935e2ca0` | 6.69 | immutable | yes |
| wBETH | `0xa2e3356610840701bdf5611a53974510ae27e2e1` | 5.29 | upgradeable | yes |
| USDe | `0x4c9edd5852cd905f086c759e8383e09bff1e68b3` | 4.62 | immutable | yes |
| DAI | `0x6b175474e89094c44da98b954eedeac495271d0f` | 4.24 | immutable | yes |
| USDS | `0xdc035d45d973e3ec169d2276ddab16f1e407384f` | 3.96 | upgradeable | yes |
| eETH | `0x35fa164735182de50811e8e2e824cfb9b6118ac2` | 3.39 | upgradeable | yes |
| weETH | `0xcd5fe23c85820f7b72d0926fc9b05b43e359b7ee` | 3.24 | upgradeable | yes |
| xaut | `0x68749665ff8d2d112fa859aa293f07a622782f38` | 3.11 | upgradeable | yes |
| aEthUSDC | `0x98c23e9d8f34fefb1b7bd6a91b7ff122f4e16f5c` | 3.06 | upgradeable | yes |
| aEthWETH | `0x4d5f47fa6a74757f35c14fd3a6ef8e3c9bc514e8` | 2.99 | upgradeable | yes |
| sUSDS | `0xa3931d71877c0e7a3148cb7eb4463524fec27fbd` | 2.69 | upgradeable | yes |
| cbBTC | `0xcbb7c0000ab88b473b1f5afd9ef808440eed33bf` | 2.57 | upgradeable | yes |
| USDC | `0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48` | 45.79 | upgradeable | no (code-aware) |
| crvUSD | `0xf939e0a03fb07f59a73314e73794be0e57ac1b4e` | 2.12 | immutable | no (code-aware) |
| EURC | `0x1abaea1f7c830bd89acc67ec4af516284b1bc33c` | 0.34 | upgradeable | no (code-aware) |
| ASSET | `0x99e980265bf36516c442be982df1772a6ccb3233` | 0.13 | immutable | no (code-aware) |
| UNI | `0x1f9840a85d5af5bf1d1762f925bdaddc4201f984` | 4.03 | immutable | inconclusive |
| GRT | `0xc944e90c64b2c07662a292be6244bdf05cda44a7` | 0.16 | immutable | inconclusive |

## Appendix D: the hidden-exposure slices

- **Permit2 and EIP-3009 signers.** From `logs` over 30 days: topic0 `0x98de503528ee59b575ef0c0a2576a82497bfc029a5685b209e9ec333479b10a5` (`AuthorizationUsed(address,bytes32)`, any emitter) and topic0 `0xc6a377bfc4eb120024a8ac08eef205be16b817020812c73223e81d1bdb9708ec` (Permit2's `Permit(address,address,address,uint160,uint48,uint48)`, emitted only by the Permit2 address). The signer is `topics[1]`. Then `eth_getCode`, `eth_getTransactionCount` and `balanceOf` over RPC for a random sample.
- **n-of-n Safes.** `SafeSetup(address,address[],uint256,address,address)` has topic0 `0x141df868a6331af528e38c83b7aa03edc19be66e37ae67f9285bf4f8e3c6a1a8`; the owners array and threshold are in its data. `ExecutionSuccess(bytes32,uint256)` has topic0 `0x442e715f626346e8c54381002da614f62bee8d27386535b2521ec8540898556e`. A Safe whose threshold equals its owner count and that has at least one `ExecutionSuccess` must have had every owner sign, so every owner's key is recoverable from calldata. I kept 2 to 20 owners, required all owners to be plain accounts, and priced ETH, WETH, USDC and USDT.

-------------------------

