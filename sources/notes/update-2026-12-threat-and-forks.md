# Update note: the threat picture and Ethereum's fork plan, 16 November to 7 December 2026

## 1. Scope

What changed between the book's last update (written from records of about 1 December 2026, edited 2026-12-03)
and 2026-12-07 in (a) the public threat picture for elliptic curves and lattices, and (b) Ethereum's fork plan
(Hegotá, Glamsterdam, the post-quantum consensus devnets), with exact quotations and who said what, when. Researched
2026-12-07 from the `ethereum/pm` clone (tags `upd-old` = 1 December, `upd-new` = 7 December), the
`ethereum/forkcast` clone (same tags), and public pages read the same day. This is an UPDATE note: it does not repeat
what the topic notes already hold. Chapter authors should be able to update the book from it alone.

**The one rule for authors.** No attack on elliptic curves has been published. Every statement about one is a claim
by a named person or body on a named day, and none names an algorithm, a runtime or (except Justin Drake's post and
the BN254 warning) a curve. Write "X said on D that ..." and never "elliptic curves are broken".

Labels used below: **primary read** = I read the primary page or record myself on 2026-12-07; **primary via
mirror** = primary text read through a public mirror; **secondary only** = only news reports or search snippets
were readable; **machine summary** = the ACDbot `tldr.json`, used as a lead only, never quoted as a source.

Call records are cited as `<series>/<date>_<number>` under `.github/ACDbot/artifacts/` in `sources/_clones/pm`
(read with `git -C sources/_clones/pm show upd-new:<path>`). Timestamps are those of `transcript_corrected.vtt`
(time since the recording started); chat times are those of `chat.txt`. Speaker names are given as the record
shows them, with `[sic]` where the corrected transcript still garbles a word.

## 2. Timeline

| Date (2026) | Event | Source | Label |
|---|---|---|---|
| 28 Jul | Anthropic, "Discovering cryptographic weaknesses with Claude": improved key recovery on HAWK (HAWK-256 from 2^64 to 2^38), improved attack on 7-round AES-128 ("200-800×"); smaller improvements (<10×) on Salsa20, Poseidon, SHA-1 | https://www.anthropic.com/research/discovering-cryptographic-weaknesses | primary read |
| 29 Jul | HAWK team withdraws HAWK from NIST's additional-signatures process | search snippets (The Hacker News, SC World, Security Affairs) | secondary only |
| 16 Oct | Anthropic, "Designing efficient quantum circuits": a new elliptic-curve point-addition circuit ("12% more qubits but 17x fewer gates" than the smallest previous design) | https://www.anthropic.com/research/designing-efficient-quantum-circuits | primary read |
| 12 Nov | Date reported for an internal OpenAI message restricting cryptanalysis research | search snippet (fourweekmba) | secondary only, conflicting |
| 16 Nov | Members of a new 21-member "Cryptography Incident Review Group" (CIRG) "saw the results" of Anthropic's lattice work | Bankless, https://www.bankless.com/read/news/anthropic-releases-its-long-rumored-lattice-attack.md | secondary only |
| 17 Nov - 1 Dec | PQ-CL breakouts #1 to #6 | pm `pqcl/2026-11-17_001` ... `2026-12-01_006` | primary (already used by the book) |
| 19 Nov | ACDE #249: option "drop frames, enshrine PQ directly" has no support; EIP-8151 "flagged as high-risk" | pm `acde/2026-11-19_249/tldr.json` | machine summary; transcript not read; **not cited in the book** |
| 23 Nov | ACDT #104: no spec change to EIP-8037; bogota-devnet-3 no-go that week | pm `acdt/2026-11-23_104/tldr.json` | machine summary; **not cited in the book** |
| 23 Nov | EF blog "PQAI #0: Preparing Ethereum for a post-quantum, post-AI world" (Kev Wedderburn) | https://blog.ethereum.org/2026/11/23/pqai-0 ; copy `sources/raw/update-2026-12/threat/ef-2026-11-23-pqai-0.md` | primary read |
| 24 Nov | EF blog "PQAI #1: One hash to rule them all — Keccak-256 for Ethereum's post-quantum, post-AI era" (Kev Wedderburn) | https://blog.ethereum.org/2026/11/24/pqai-1 ; copy `.../ef-2026-11-24-pqai-1-keccak.md` | primary read |
| 24 Nov, 1 Dec | FOCIL breakouts #47 and #48 | pm `focil/2026-11-24_047`, `focil/2026-12-01_048` | not read; **not cited in the book** |
| 26 Nov | ACDC #192 decides Glamsterdam goes to Hoodi without protocol changes | EF blog of 1 Dec (below) | primary read |
| 30 Nov | Anthropic publishes four lattice papers with a Lean 4 formalisation | https://github.com/anthropics/formal-math/tree/main/lattices (README) | primary read |
| 30 Nov | Anthropic's own announcement (post on X, https://x.com/AnthropicAI/status/2127538548119339339) | via Bankless | secondary only |
| 30 Nov | The Information reports that OpenAI restricted internal research on factoring, discrete logarithms, lattices, Boolean satisfiability | crypto.news, https://crypto.news/openai-restricts-cryptography-research-as-ai-raises-concerns-over-crypto-security/ | secondary only (paywalled original not read) |
| 1 Dec | Cloudflare, "Post-quantum cryptography is still safe" (Aumasson, Galicer, Patton, Westerbaan); update dated 3 Dec | https://blog.cloudflare.com/pq-is-still-safe/ | primary read |
| 1 Dec | EF blog "Glamsterdam Hoodi Testnet Reschedule": Hoodi at epoch 143,616 on 15 Dec 2026 19:12:24 UTC; mainnet TBD | https://blog.ethereum.org/2026/12/01/glamsterdam-hoodi-reschedule ; copy `.../ef-2026-12-01-glamsterdam-hoodi-reschedule.md` | primary read |
| 1-2 Dec | NSA Cybersecurity Advisory "Immediate Actions to Push Toward Post-Quantum" (PDF path `/2026/Dec/01/`) and NSA press release | https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF (403); quotations via Valsorda | secondary only (Valsorda quotes) |
| 2 Dec | Joint statement of ONCD, NSA and CISA | https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities ; copy `.../cisa-2026-12-02-joint-statement-oncd-nsa-cisa.md` | primary read |
| 2 Dec | Joint statement of Amazon, Anthropic, Apple, Cloudflare, Google, Meta, Microsoft, OpenAI, Oracle | https://www.anthropic.com/news/joint-statement-post-quantum-cryptography | primary read |
| 2 Dec | Filippo Valsorda, "What to Make of the NSA Advisory" | https://words.filippo.io/nsa-advisory/ | primary read |
| 2 Dec | P2P Networking call #12 | pm `p2pnetworking/2026-12-02_012` | primary read |
| 3 Dec | ACDE #250 (FOCIL withdrawn as headliner by its champions; Drake on a classical attack) | pm `acde/2026-12-03_250` | primary read |
| 3 Dec, 17:43 UTC | Justin Drake's post on X ("cryptographic war mode") | https://x.com/drakefjustin/status/2128545577956782355, read through https://api.fxtwitter.com/drakefjustin/status/2128545577956782355 | primary via mirror |
| 3 Dec | Cloudflare adds: timeline "to be fully post-quantum" accelerated "from 2029 to 2027" | Cloudflare post (update line) | primary read |
| 4 Dec | PQ-CL Breakout #7 (single-layer XMSS; leaf checks removed; registrations into Hegotá) | pm `pqcl/2026-12-04_007` | primary read |
| 4 Dec | CoinDesk, "Ethereum puts quantum security first, shelves centerpiece of its 2027 upgrade" (Shaurya Malwa) | https://www.coindesk.com/tech/2026/12/04/... (HTTP 429 to curl; read with WebFetch) | secondary (news) |
| 4 Dec | forkcast "whether report" and new PQAI page | `sources/_clones/ethereum_forkcast` `src/data/whether-report.ts`, `src/data/pqai.ts` | primary read |
| 5 Dec | Joint statement from Anthropic and OpenAI on recent advances in cryptography | https://www.anthropic.com/news/joint-statement-cryptography | primary read |
| 5 Dec | leanVM: leanXMSS becomes one tree of height 32 | `sources/notes/update-2026-12-leanxmss.md` | primary (other note) |
| 6 Dec | EF blog "A security warning about the BN254 curve" (Justin Drake, Antonio Sanso) | https://blog.ethereum.org/2026/12/06/bn254-security-warning ; copy `.../ef-2026-12-06-bn254-security-warning.md` | primary read |
| 7 Dec | consensus-specs `pq` branch: `XMSS_SIGNATURE_SIZE` 2404 -> 1556 | `sources/notes/update-2026-12-leanxmss.md` | primary (other note) |
| 7 Dec | No later EF blog post exists; the newest entry on https://blog.ethereum.org/ is the BN254 warning of 6 Dec. No EF post describes the elliptic-curve attack | EF blog index, read 2026-12-07 | primary read |

Scheduled (from pm `meeting_topic_mapping.json` at `upd-new` unless noted):

| Date | Event |
|---|---|
| 8 Dec, 14:00 UTC | PQ-EL Breakout #1 (pm issue #2334, new series `pqel`, 120 min) and PQ-CL Breakout #8 (#2335); FOCIL Breakout #49 at 13:00 UTC (#2329) |
| 8 Dec | pq-devnet-2 launch "with 65,000 validators" (forkcast whether report of 4 Dec). The PQ-CL #7 machine summary says "Tuesday, December 9" — wrong: 8 December 2026 is the Tuesday |
| 10 Dec, 14:00 UTC | ACDC #193 (#2322): formal FOCIL decision and CL scope |
| 15 Dec, 19:12:24 UTC | Glamsterdam on Hoodi, epoch 143,616, slot 4,595,712; Hoodi gas limit to 200M |
| 17 Dec, 14:00 UTC | ACDE #251 (#2336): "final Hegotá scope" |
| January 2027 | EF "timeline review" (PQAI #0); PQ-Gasper vs PQ-DC choice "somewhere in January" (Kamil, P2P #12, 01:35:00); "end of January" (Justin Traglia, PQ-CL #6, already in the book) |
| 26 Jan 2027 | Glamsterdam mainnet pencilled, epoch 505600 (ACDE #250) |

## 3. What was said (exact quotations)

### 3.1 ACDE #250, 3 December 2026 (`acde/2026-12-03_250`)

**FOCIL withdrawn as headliner (soispoke, 00:15:00 - 00:19:05).** The speaker label is `soispoke`; Ansgar Dietrichs
answers "Thank you very much, Tomar" (00:19:15), i.e. Thomas Thiery, FOCIL co-champion with Jihoon Song.

> "Today we have decided to withdraw our support for FOCIL as a headliner for Hegota. <00:15:35> By we, I mean
> Jihoon and I. <00:15:38> And of course, like, it's… it's support, it's… it's not, like, an ACD decision by any
> means" (00:15:28 - 00:15:46)

Reasons given:

> "But given the recent announcements. <00:16:07> from, you know, the NSA and sort of, like, the joint statement
> for… from major U.S. companies, I'm pretty convinced we have reached it." (00:16:04)

> "AI solving crazy math, did not move the needle, or even, like, the sort of, like, more theoretical lattice-based
> attack, was not enough to really convince me. <00:17:03> I'm also extremely annoyed by all the vague posting these
> days, but I'm very convinced today that, you know, there are some <00:17:12> more concrete threats and classical
> attacks to cryptography from the Frontier AI labs, and that it's a risk we can't afford to take anymore."
> (00:16:52 - 00:17:22)

> "I will say I'm, like, more in the other camp now of, like, trying to ship a minimal variable [sic] PQ ASAP.
> <00:17:42> And if, you know, that's the case, we cannot focus on anything else." (00:17:34)

He had believed until then that, with "this sort of, like, target of, like, PQ AI in 2028, there was still a very
concrete path for… for FOCIL to be shipped" (00:16:26). Other client reasons: Andrew Ashikhmin (Erigon), "there are
still design questions with it ... it is a massive change, and it will be a big distraction of R&D resources"
(00:30:34 - 00:31:15); Ben Adams (Nethermind), "the complexity is too high at this stage" (00:33:36).

**The client round on FOCIL (00:33:14 - 00:35:43).** Geth (Marius Van Der Wijden): "I think we said that it's
removed. <00:33:21> And we would like to see it come back". Nethermind (Ben Adams): see above. Besu (Justin
Florentine): "We are sad and, not going to contest this." Erigon: remove. ethrex (Iván): "We are okay with the removal
of FOCIL as a headliner, given the circumstances." Reth (draganrakita): "We are aligned to not include… do not include
fossil [sic] inside Silva [sic]." Ansgar Dietrichs: "Okay, so then we have 6 of 6" (00:35:43), and: "my understanding
would be that a final decision on removing fossil [sic] from Hegota would be made next week on ACDC, just because it
is a CL-side decision" (00:32:13). Andrew Ashikhmin objected to the layer split: "this division of Ethereum between…
into EL and DL [sic] is just… stops making sense" (00:34:15).

**Justin Drake on the attack (00:20:36 - 00:22:09), the exact words:**

> "Yeah, happy to give a very quick update. Yeah, thank you, Tomar. <00:20:43> In terms of, you know, the
> cryptographic situation, it does seem like we do have something real on our hands. We're looking at classical
> attack, so no quantum computer required on elliptic curves. <00:21:02> We don't yet know exactly the details of
> the attack, but we may have more information in the next few hours, so… <00:21:13> There's going to be an
> announcement from myself and from the Foundation and various other entities in the coming hours, so stay tuned."

> "if we can, you know, dramatically lower the coordination overhead to ship PQ AI, then I think we do have an
> opportunity to move extremely fast over the coming months." (00:21:39)

He named no curve and no runtime on the call. In the chat, Dustin wrote: "Yeah so, will see if Justin Drake's
suitably vague but ominous warning plays out in a few hours. But every warning so far has been overhyped" (00:53:09),
and earlier, about Ansgar's slide of events, "in that slide only one concrete event occurred ... the galactic
algorithm ... and the galactic algorithm doesn't really matter either" (00:23:36 - 00:23:59).

**Ansgar's framing (00:22:52):** "First, the rumors, then the actual topic [sic] result, then the NSA and AI labs, and
now it kind of the clear implication here that <00:23:05> more practical impact on classical cryptography is very
plausible."

**Timelines, as said.** Ben Adams: "if we're aiming for, like, end of Q1, then, yeah, we should do a massively
reduced fork" (00:47:57). Ansgar: "You said now end of first quarter, I think that would be a reasonable, optimistic
target. Maybe it would be April, but basically something in that, or something around that, March, April"
(00:48:56). lightclient: "May, June is a pretty reasonable response time" (00:50:04); and at 00:45:47: "If the
timeline is ASAP, and we're talking, like, March, April, then ... Remove Transaction Assertions, remove recent routes
... have the dormant key nonce field ... But if we're talking June, July. <00:46:17> Probably feels okay to include".
Andrew Ashikhmin: "something like May and June sounds reasonable" (00:51:44). Iván (ethrex): "I think Q… Q1 is fine
... I think we just need 3 EIPs, which are frames that call from [sic], and… <00:52:47> the partially restriction of
VC Recover [sic]" (00:52:35). Chat: Barnabé Monnot, "imo we should aim for late Q1 early Q2 for an EL fork" (00:46:27,
the source of the machine summary's "late Q1/early Q2"); Barnabas, "shipping in march is impossible. / shipping in
late april is a strech / shipping in may is doable / shipping in june is possible" (01:10:24); Parithosh Jayanthi,
"Aim for q1, ship by may?" (00:51:07). No date was decided.

**Scope under discussion.** Ansgar's proposed path: "the core frames bundle ... use Hegota DevNet 3 as the core. ...
there is the CRP [sic] registration missing from it as the main thing" (00:24:23 - 00:24:48); the SELFDESTRUCT removal
EIP is "the most likely removal candidate" unless TCREATE ships too (00:24:48 - 00:25:25); the three frame companion
EIPs (transaction assertions, recent roots, keyed nonces) to be postponed if they hold up the fork (00:25:41).
Kevaundray Wedderburn: "the core should just be the minimal PQ stuff, and everything else that's on top of it should
be criticized" (00:46:59). Chat proposal by Fredrik (00:27:02): "EL: EIP-8141: Frame Transaction / EIP-8298:
SETCODEFROM Code Reuse Instruction / CL: EIP-8365: Disallow new 0x00 validators / EIP-8483: Post-Quantum Material
Registration / DFI (postpone) everything else". Ryan McPeck (MetaMask) asked for "a new transaction type that uses
SPHINCS" (01:09:36); Felix (Geth) answered that "frames is strictly better" because a SPHINCS-only type would have to
be redone "if there turns out to be some kind of problem with SPHINCS later" (01:11:24 - 01:12:01). Potuz: "the
bottleneck is not EIPs, the bottleneck is LeanVM" (01:12:47); lightclient: "LeanVM is not part of a GoTo [sic] by
default" (01:13:13).

**EIP-8151 (account-code-restricted ecRecover).** CPerezz: "There's, like. <00:57:02> thousands and thousands of ETH
that will be locked in contracts if we disable ECT recover [sic]. ... So, I would argue 8151 should be left out of any
fork, unless we have certainty that elliptic curves are fully broken" (00:56:51 - 00:57:32). Nico: "if we have
thousands of Easter [sic] Potentially at risk ... we should <00:59:21> Be sending very strong signal to the ecosystem
that this migration should happen" (00:58:59). Maria Silva: "if the timeline is March, to me, this is a bit last
minute" (00:59:38); in chat: "If we are targeting march, there is no way we can ship EIP-8151. The impact on the app
layer is too severe for the ecosystem to be ready in march" (00:52:46). lightclient: "it's an opt-in, the user has to
call setCodeFrom to potentially brick funds" (01:05:27). Kevaundray (chat): "I think 8151 is blocked on outreach,
which should start now" (00:58:01). No decision.

**EIP-8298 (SETCODEFROM) versus EIP-7851.** Toni Wahrstaetter: "What we need for PQ is we need to deactivate ...
ECDSA. <01:29:15> And setCodeFrom is one way to do so, but ... this mechanism where you can now copy code from one
account to your own account ... comes with some complexity attached that is not necessarily needed for PQ" (01:29:09 -
01:29:41). CPerezz: "When we looked at 7851, though, I think maybe it's slightly simpler, because it tries to do less
stuff ... Plus, it will change what code hash means again" (01:30:29 - 01:30:59); SETCODEFROM needs a Snap change so
that orphaned bytecode can be fetched from peers (01:33:57 - 01:35:05). lightclient (chat): "This is the simpler
approach if we want to skip 8151: https://eips.ethereum.org/EIPS/eip-7851" (00:59:45). Ansgar: "said code from [sic],
or an alternative, is the single biggest open question for the minimal Hegota scope" (01:31:45). Decision for the
devnet only (01:35:05 - 01:35:45): "we keep setcode from in the DevNet3 scope. ... this is not a decision at all about
its fate for the fork".

**leanSPHINCS parameters.** Marius: "we've been two weeks out of… from freezing the SPHINCS back [sic] for the last…
<01:17:02> 6 to 8 weeks" (01:16:51). George Kadianakis: "I think most of the parameters are frozen at this point, but
... There is a few that could be considered to be kind of open yet. ... zkas [sic, Zcash] froze their signature
scheme today or yesterday ... they chose some parameters different from the defaults ... there is also a bunch of
<01:18:12> Open questions on the quantum side of things" (01:17:31 - 01:18:22), and "on the networking side, I think
we're still lacking a bit of context on what certain signature sizes imply about transactions per second ... I will
have a much better view of the situation next week" (01:19:28). Nico: Zcash goes "To a way smaller lifetime than the
one we chose ... a slightly bigger hash output ... the pruning technique" (01:22:53 - 01:23:17); he has deployed
"about 500. <01:24:06> different shape of the signature" verifiers (01:23:59). Kevaundray: "A lot of the decisions to
do with Lean Spinx [sic] is also less cryptography and more user-slash-product" (01:24:51).

**Glamsterdam.** Ansgar: "The decision was made that Hoodi will go ahead this year ... And the Hoodi Fog [sic] is
scheduled for December 15th" (00:09:54 - 00:10:14). The speaker labelled `jochem-brouwer (bk)` (addressed as
"Barnabas"): "I would like to propose that, we pencil in a day for mainnet in the end of January, specifically on the
26th of January, for epoch 505600" (00:10:57); chat at 00:14:42 by the same label: "26/01/2027 epoch 505600". Ansgar:
"assuming Hoodi goes well, we will do the Glamsterdam mainnet fork on January 20. <01:03> 6 next year" (00:12:48 -
00:13:03), after "if anyone wants to speak up against penciling in this now, please do so right now" and no
objection. **Status: pencilled, confirmed only after a clean Hoodi fork.** Our arithmetic: epoch 505600 =
1606824023 + 505600 × 384 s = 2027-01-26 14:40:23 UTC (beacon genesis time 1606824023 taken from general knowledge,
not from a local source; verify).

**Next steps and dates.** Ben Edgington: "we're reopening the HESA [sic] scoping discussion for the consensus layer
... we have 8 EIPs, including FOCIL. <00:14:18> And I want to decide on next week's call for all of them, whether
they are in or out" (00:13:53 - 00:14:18). Ansgar: "I would propose that we have a parallel breakout, maybe parallel
to the PQCL, that's just going to be basically a PQEL breakout" (01:07:29); "a two-week sprint, and make a final
Hegota scope decision in exactly two weeks from now" (01:39:15). Chat, Ansgar (01:06:47): "concrete proposal: /
breakout call next Tuesday / consider having ACDC be an exceptional merged layers call / another breakout call the
week after / so we iterate on decision and arrive next ACDE with a full plan".

**Merging ACDE and ACDC (chat only).** marc | wolovim: "Will proposed calling every Thursday call an ACDE+ACDC call"
(01:04:26); Potuz: "Yes! Lets go back to ACD" (01:04:44); Justin Traglia: "Yeah we need to be able to make decisions
faster." (01:04:50); Greg K | Lido: "I guess at least for next week we can agree this is needed." (01:05:03); Ansgar:
"how about ACDT?"; Potuz: "That can be kept" (01:05:13 - 01:05:24). Not decided on the call; Ansgar's spoken proposal
was only an "exceptionally cross-layer" ACDC on 10 December (01:07:47).

**Other items.** Toni Wahrstaetter and Mark (wolovim) join Ansgar as ACDE facilitators (00:09:01 - 00:09:35). Three
EIPs from the Glamsterdam invariant review (a call-status opcode, a reservoir opcode, a strict call) PFI'd for Hegotá
(01:35:48 - 01:38:02; numbers only in the machine summary: EIP-8456, EIP-1930). Antonio Sanso: "keep only for Agotta
[sic], only <00:42:18> EIP that are post-quantum PQ AI scoped ... Postpond arrest [sic] is really about survival"
(00:41:44 - 00:42:23). Greg Colvin: "We cannot make a rational decision without actual project management analyis"
(chat 01:08:51).

### 3.2 PQ-CL Breakout #7, 4 December 2026 (`pqcl/2026-12-04_007`)

**Speaker identity.** The record labels the main cryptography speaker `Tom Wambsgans`, but Justin Traglia introduces
the item as "Kev and Emil, I think you guys wanted to talk about DVT again?" (00:41:12), Mikhail Kalinin asks "Emil,
could you please repeat the gains" (00:46:19), Kevaundray says "I think Emil said it was 1500" (01:49:22) and Justin
thanks "Emil" (01:52:00). The chat, under `Tom Wambsgans`, answers "1450 bytes" (01:49:58). Quote as the record shows
("Tom Wambsgans"), and note that participants address him as "Emil" (presumably Emile, whom PQAI #1 thanks; not
verified).

**The single-layer proposal, with the numbers (00:41:22 - 00:42:52):**

> "Because, just to give you some numbers, if we go to single-layer XMSS, <00:41:39> What we can get is the
> following. <00:41:41> either we get sub-emptu [sic, sub-MTU] signature, like, the signature is 1,200 bytes, and 25%
> <00:41:51> faster aggregation of the XMSS. Or, we have a slightly bigger than MTU, like, I don't know, 1,500 bytes
> signature. <00:42:03> And… the aggregation throughput is almost 2x faster for XMSS."

> "if we don't want to do the non-trivial, which is not that complicated, but still non-trivial way of pre-gossiping
> and pre-aggregating the top part of the two-layer XMSS, <00:42:26> then, going to single layer, gives, very good
> performance gains."

Restated (00:46:30): "if you don't care about MTU, like, you just do single-layer XMSS with the current watts [sic,
WOTS] parameters, you get almost 2x aggregation improvement for XMSS. Like, it's almost 2x faster." And (01:19:08 -
01:20:11): "do you prefer sub-MTU at 25% faster gradient [sic], or slightly above MTU, but… <01:19:31> almost 2x
faster aggregation. <01:19:34> So, the question is, are we more, network bottlenecked or compute bottlenecked? ... if
you are slightly above MTU, it will be almost 2x faster aggregation. <01:20:11> So, 50% improvement, and if you are
below MTU, it will be only 25% faster aggregation." Barnabé Monnot's chat summary (00:47:05): "1) single layer / 1a)
sub-MTU => 25% faster aggregation / 1b) sup-MTU => 50% faster agg / 2) double layer". Note "almost 2x faster" and
"50% improvement" are used for the same option.

**The 1 KB option.** Two different "1 KB" figures appear: (a) Mikhail Kalinin on caching the top layer of the
two-layer scheme: the naive way lets signatures "sometimes be, like. <00:47:35> 2 kilobytes with this… coming with
this top layer ... Doing it in the right way ... will be, like, around 1KB, not 2 kilobyte per signature ...
Requires some ... additional work" (00:47:11 - 00:48:24). (b) A smaller single-layer signature: "let's say you say,
I want the signature to be 1,000 bytes, it's possible, but I expect it to be quite slower to aggregate, and, yeah,
that's kind of a sweet spot at 1,200 bytes" (Tom Wambsgans, 01:23:58 - 01:24:18); "what I can do is to provide, I
don't know, 3 classes, 1000 bytes, 1,200 bytes, and 1,000, I don't know, 500 bytes [sic, 1,500], and give the
aggregation performance, and people will select" (01:25:41). Parameters are not continuous: "there is this hash
chance [sic, chains] in XMSS where it has to be a power of 2 ... like, 2, 4, 8, 16" (01:51:33). Size of the
above-MTU option: "a little bit below $1,500 [sic]" (01:49:34) and chat "1450 bytes" (01:49:58). **The spec that
followed (leanVM `2af6d8f4`, 5 December) has 1,556 bytes, above both numbers named on the call** (see
`update-2026-12-leanxmss.md`).

**The MTU argument.** Potuz: "there's other stuff in the TCP packet that, that might affect, actually, how much you
can fit in one NTU [sic]. <00:43:18> So if we are just below 1MTU, it might be that we're not really under 1MTU"
(00:43:01). Csaba: "MTU is not a fixed number on the internet ... the old way of doing it was staying below 500 bytes
... It's not bad not to stay below empty [sic], or then it's two packets" (00:43:36 - 00:44:17). Kamil Salakhiev: "if
we send 8 signatures ... if you know, like, how quick works, yeah, the booffer [sic] doesn't care ... In total, we
will send basically around 9 packets. ... Where it matters is if we, for example, want to use things like, quick
datagrams" (00:44:38 - 00:45:14); "I think the signature size for one layer ... is… <01:21:55> 1,200 bytes, and then
on top we have an overhead for, like, attestation message ... approximately 300 bytes, and then it's already 1.5
kilobyte, and then we have, like, some quick overhead. ... it might actually go above MCU [sic] anyways" (01:21:49 -
01:22:20). Tom: "it's, like, 1,200 bytes or something. Like, it's… there is 80 bytes of room for putting crap, as you
said. I don't know if it's enough" (01:20:37). Potuz: "it's not a continuous function. Like, if we are already at the
limit, and we cross to two MTUs, then we can make the attestation much larger to get much better" (01:24:46). Csaba:
"neither on the CPU nor on the networking, we can be so much at the limit that these things make or break. If we
are, then we're already doomed" (01:24:21); MTU "Yes, yes, this was stable" (01:34:12, to the question "do we expect
MTU to stay stable over time, like, at 1500?"). Chat: Anton Nashatyrev, "My agent says that crossing 1MTU boundary
would cost us roughly 7% in terms of throughput efficiency" (01:41:14); Oisin Kyne, "ipv6 defines 1260 bytes as the
minimum mtu size. in practice its 1400-1500 bytes, can go up to i think 9kb" (01:48:48) [the IPv6 minimum MTU figure
was not checked here]; owen, "If we can't guarantee it will be 1 MTU then it's not worth giving up the massive cpu
gain." (01:21:51). Potuz on the long term: "once we fix the signature size, the signature size is going to stay like
this forever" (01:39:41). Mikhail: for PQ-Gasper "shorter aggregation time ... is more critical than saving on the
bandwidths ... with PQDC ... we could save on the bandwidth" (01:41:07 - 01:41:44).

**Who decided, and how.** Tom Wambsgans: "I was initially in favor of double-layer XMSS because I wanted it to be as
friendly as possible to all the users. But ... it seems that the pros and cons are in favor, in my opinion, of
single-layer XMSs" (01:02:22 - 01:02:40). Barnabé Monnot: "I'm sold on this" (01:00:18), with the one blocker
"not having good protocol facility to rekey" (01:00:53). Oisin Kyne (Obol): "I'm inclined to think it's survivable"
(01:02:51); "it's not like life or death for us, to go one layer" (01:05:41). Kevaundray Wedderburn: "it seems like
everyone is fine with the single layer and moving to the single layer tree. <01:14:32> And also adding re-keying"
(01:14:16); Potuz: "I don't think we need drinking [sic, rekeying] on the first fork" (01:14:41). Kevaundray: "So that
means we'll probably ship a new version with the single layer, XMSS tree. <01:17:49> with… still with 2 to the
Friday 2 [sic, thirty-two] lifetime" (01:17:39). Kevaundray: "we'll just go with slightly above MTU for now as the
default one for DevNet Free [sic, 3], and then we'll have the numbers for aggregation for 1 kilobyte, or whatever
everyone else wants" (01:33:41); and: "take the one that's above 1MTU, <01:47:49> And move forward with that, because
if we had gone for the XXMSS tree, we would have been at, like, 2.4 kilobytes anyways" (01:47:44). Justin Traglia:
not on devnet 2 ("0% chance", 01:18:28), "It would be easier to do it in DevNet 3" (01:18:41).

**Devnet 3 contents.** Kevaundray (chat 01:35:27): "So devnet 3 will have: / Single layer XMSS tree with 2^32
lifetime / WOOF v1 (which implies having waggle v1) / Remove slot-indexed leaves"; spoken at 01:38:04. Justin:
"We're not gonna add an execution layer request for key exchange. <01:38:41> Or, sorry, key changes" (01:38:33).
Kamil: an attestation protocol on top of Waggle is being worked on "maybe not for the third DevNet, maybe fourth ...
because currently it just uses gossip-sub" (01:38:51 - 01:39:08).

**Leaf checks removed (01:11:28 - 01:14:21).** Potuz: "we currently have a default specification of what clients
would do, but we're not enforcing the lead [sic, leaf]" (01:11:42). Justin Traglia: "for, like, signing voluntary
exits, for example, we do check that the leave is in the reserved range. <01:12:23> I'm unsure if we check, like,
attestation ring [sic]" (01:12:13). Potuz: "We shouldn't check even for voluntary access [sic, exits], we shouldn't
check ever." Justin: "We can remove it." Kevaundray gave the reason it had been added: "if you enforce Leaf Index 0
only for slot 0, then they can only sign for slot 0 ... So if we remove it, then we just lose that, feature"
(01:12:36 - 01:13:02). Tom: "I'm afraid that we pick some rules that we think are good, and it makes DVT harder in
practice ... for attestation, I believe we shouldn't enforce the index" (01:13:45 - 01:14:08). Kevaundray: "Yeah, I
think then we should just remove it" (01:14:16). The DVT background: Oisin Kyne on "dense, leaves, meaning that ...
you have as many leaves as you have duties, makes a big difference" instead of "a leaf for every single slot"
(00:49:42 - 00:50:23); Potuz: "The protocol should be completely agnostic as to how validators choose to use their
leaves" (00:53:04); chat link https://github.com/ObolNetwork/pqdv#7-what-we-ask-of-ethereum (00:43:22).

**Registration EIP.** Before the agenda, Oisin Kyne: "One is 8450, which is the, like, BLS hotkeys doing it, and the
other is… 8483 by Potuz, which is the withdrawal keys doing it" (00:04:41); Justin Traglia: "I'm pretty sure we're
gonna go with Potuz' approach of the execution requests. Yeah, that's pretty easy" (00:05:12). On the agenda, Justin:
"we're gonna remove FOCIL from Hegota, we're going to add the PQ registrations. <00:20:32> feature to Hegota in
preparation for next Thursday" (00:20:21); "the PQ specs are made up of 3 different EIPs. The, <00:20:54>
Preregistrations, the signature changes, and the, execution Request, voluntary exits" (00:20:45). Potuz proposed that
the Hegotá branch be "registrations, ETH1 data, perhaps 00 Validators" and the I-star PQ material go under
`specs/_features/<EIP>` on master (00:19:24 - 00:20:17). Chat link for the signature EIP:
https://ethereum-magicians.org/t/eip-8530-post-quantum-consensus-signatures/30592/2 (00:27:11; EIP-8530 is not in the
book).

**Signature scheme final within a week, and why.** Potuz: "for the next week, we need to have already the signature
scheme decided. Like, this… this decision affects the contract that we're gonna deploy, which needs to be audited,
and we're talking about, like, deploying that contract very, very soon, especially if we're gonna go with Hegota,
soon. We need this contract before. <01:47:13> Before Hegota. ... I think for next ACDT, we should already have this.
... It doesn't matter if we're not getting the optimal parameters" (01:46:48 - 01:47:29). Kevaundray: the one
remaining question "is more about getting confidence in this notion of bits of security ... once you go to, like,
quantum adversaries, the notion of security is a bit different" (01:52:20 - 01:53:10).

**Key rotation and its cost.** Oisin Kyne: 0x02 consolidations saw slow uptake "because people had to sacrifice
<01:14> 0.3%. They had to sacrifice a day of rewards" (00:51:14); "if we have to eat that 27 hours plus <00:51:36>
whatever ... the activation queue ... is at any point in time for 1 64th of your stake"; egress for key generation
"in the region of, I think, 6-10% of what a operator is making" (00:51:52); "to rekey with consolidations, you have to
put a new 32E [sic] through the activation queue ... For a Lido-sized operator, that's something in the region of 22
ETH in sacrifice on a 10-day queue. Grain of salt, that math is, you know, could be wrong" (01:15:30 - 01:16:12).
Potuz: "key rotation is very simple" (01:07:28); "a trivial change with a new execution request ... we track two
keys, the active one and the next one" (01:08:10 - 01:08:21); "I'm arguing against it in the… in the iFork"
(01:17:10). Key-generation times given by Tom Wambsgans (inconsistent within the call): "To attest for one, year, you
need… Roughly, let's say, 5 days of… KeyGen ... 3 years ... 15 days of key gen at 50 megabits per link" (00:55:11 -
00:55:35); at 1 Gbit and 100 keys "it would take about a month" (00:57:12 - 00:57:28); "for 10 years, I believe it
was 2 days of key gen at 50 megabits. For one key" (00:59:32); "Three years was the example I gave to where Key
Jaining [sic] one DVT key takes approximately one day" (01:15:00). These are MPC (distributed) key-generation figures
for DVT, not solo key generation.

**Fork on finality (idea).** Potuz: "make the fork to be the first epoch after this number, in which the finalized
checkpoint is at least this number minus 2" (00:34:14); reason: reorgs across the fork boundary "might be a
nightmare" and surround votes signed with two schemes (00:31:53 - 00:34:06); risk: "if, I don't know, Kraken decides
to delay the fork ... until they can get a hold of a good computer, a quantum computer, to crack all keys, they
could" (00:37:24). Mikhail Kalinin: "that's a great idea" (00:34:26); "If they will lose finality, then the
inactivity leak will… Help" (00:37:41). "Maybe we should discuss this more offline" (00:38:35). Justin Traglia raised
gossip validation across the boundary: the state used for checks "has BLS keys in it, but we're… <00:40:07> Using
that to check a post-PQ message, which is probably signed with XMSS keys" (00:39:50).

**Devnets and telemetry.** Justin: "Ensure everyone's ready for PQ. <00:06:45> DevNet 2. And we can talk about,
Barnabas' other idea of having 3 DevNets on Tuesday to test, Waggle" (00:06:35). Kamil: the two Waggle devnets "share
the same codebase, it's just a different parameter set, because in Waggle, yeah, if we just set push window to 0
milliseconds, it's essentially… <00:17:19> Segmented announcement full [sic, announce-and-pull] protocol" (00:17:03);
"I freezed the commit for the Waggle. <00:15:02> Which is basically Waggle proofs" (00:14:59). ethDreamer (Mark,
Lighthouse): measurement spec — "They just need to upgrade the spec version to 0.6" (00:09:34); chat (vlad): "0.6
OTEL metrics ?" (01:49:15); Mark on the first committee configuration: "it's possible that if that overwhelms Gossip
Sub, like, we might not finalize for the first 8 epochs" (01:42:44 - 01:43:15). The ordering is a config change
(01:43:49 - 01:43:57). Committee ordering must change "before generating Genesis" (01:53:28).

### 3.3 P2P Networking #12, 2 December 2026 (`p2pnetworking/2026-12-02_012`)

**Proofs do not travel on gossipsub.** Kamil Salakhiev: "I think we kind of have the consensus that we don't want to
use gossip-sub. <01:23:20> Correct me if I'm wrong. <01:23:23> Okay. <01:23:26> No one disagreeing, that's good.
<01:23:28> I think we also had an agreement, at least in Mumbai, that, yeah, we want to build new protocols on top of
Wago [sic, Waggle]. <01:23:38> Anyone is against that? <01:23:45> Okay" (01:23:00 - 01:23:45). Felix (Geth): "this
name, Wolf [sic] is literally… the point of this name is to say that, like, this is the protocol for proofs"
(01:28:16). Kamil: "It's not for Minnet [sic], definitely" (01:34:13); Csaba: "Don't call it final" (01:34:15);
Kamil: "let's say it's final for the DevNet, for the upcoming DevNet" (01:34:24). Techniques of version 1 were left
to a call on 3 December and the PQ-CL breakout of 4 December (01:33:34 - 01:34:08). On 4 December Kevaundray's devnet
3 list says "WOOF v1 (which implies having waggle v1)"; Kamil had frozen the Waggle commit (§3.2).

**WOOF as presented (Kamil, 00:41:39 - 00:45:47).** "we can just split the proof message into 64 chunks, and then,
yeah, CANA [sic] for 11 style, we just build the Mercury [sic, Merkle] root on top"; the aggregator "just signs this
Merco root, so no need to sign all the chunks"; "each chunk would be approximately of size 3 kilobytes ... the Linux
MSA [sic, leanXMSS] signature itself is 2.4 kilobytes"; a peer that misses every chunk gets "first chunk with ... the
signature itself ... all the rest ... without the signature"; "once we, as a peer, receive a chunk, we basically send
this chunk to <00:44:26> Two peers that we know Doesn't hold this chunk ... we're only pushing during first 250
milliseconds"; "we're announcing basically every 50 milliseconds ... to every peers subscribed to the… this topic";
pull "the rarest chunks first"; "if someone is not responding within 500 milliseconds, then yeah, we… Request some…
from someone else." Push targets are "not really random, but beers [sic] with the shortest <00:53:48> Sand [sic]
buffer" (00:53:41). No mesh (00:53:57). The pipeline numbers he assumed: signature 2.4 KB, aggregate "approximately
250 kilobytes", target aggregation rate "Assuming no GPUs, is, like, 1000 signatures per second", recursion "16 to 1",
"each subnet is <00:24:24> 2K validators ... that would allow us to get 32K validators" (00:23:10 - 00:24:33); "16
committees ... 4 aggregators in every committee ... a proof of size approximately <00:26:43> 200 kilobytes ... we
need to propagate these 64 proofs as fast as possible" (00:26:30); staggering, "whoever is in the position 0, they
propagate. <00:28:11> 7.2 seconds into the slot, and then others ... with 0.6 seconds delta later" (00:27:54).

**Simulation claims.** "here I was simulating, like, four… <01:04> Thousand peers with this, Holding, like, 32K
validators, basically simulating one slot" (00:49:04); "I did 50 connections" (00:54:55); "surprisingly, actually,
with an onset pool [sic, announce and pull], results were not much worse" (00:46:57); "announcement pool was not ...
obviously it was consuming much less bandwidth" (00:49:18 - 00:49:27); "doing just chunking. <01:50:01> It's not as
beneficial, at least in my simulations. <00:50:04> Than just doing an out-of-pull [sic]" (00:49:57); "here it's only,
like, happy-day scenario, like, every peer just follow the protocol" (00:59:02). Not run: announce-and-pull with
segmentation (01:24:30 - 01:24:39). Csaba: "We don't have numbers withholders [sic], for example" (01:26:54). Felix:
compare "in some kind of degraded network state" (00:58:15). vlad: on devnets "You basically end up with one proof
per… Subnet, not four" because gossipsub drops proofs that add no votes (00:27:22 - 00:27:28).

**Silver's own stack (vlad, 00:04:22 - 00:21:50).** "in the Silver Consensus client. <00:04:52> We didn't use, the
existing lib P2P libraries, we wrote our own"; reasons: "we don't use async Rust", control of "allocations, data
copies, the socket implementation"; architecture of single-threaded "tiles" ("the term tile comes from Saldana [sic]
Fire Dancer"); "we do use <00:06:34> Quinn, but only the quick protocol stack ... quinn-proto"; stall detection on
inbound streams (00:13:34 - 00:13:55); gossipsub scoring "isn't very well specced, and clients make their own
choices" (00:15:48); "it's a bit cursed, actually, gossip's thing of having… <00:17:36> compressed SSZ inside
protobuf. It kind of pushes you in the direction of having a triple decode of every message" (00:17:33); the main
performance difference: "send multi-message, like, we send 128 grams [sic, datagrams] per system call" against one
datagram per call in Quinn's UDP socket (00:21:31 - 00:21:50). Doc: https://github.com/gattaca-com/silver/blob/main/docs/p2p-gossip.md
(chat 00:04:44). Silver appears among Hoodi consensus clients in the EF Glamsterdam post ("Silver v0.1.0-alpha.25").

**Layering complaint.** jxs: "one of the problems that I've been seeing on the Consensus PQ discussion calls is that
I think we're leaking a lot of unneeded details ... if we want segmentation, then speaking about gossip no longer
makes sense" (01:03:28 - 01:04:39). Felix: "Waggle is not a full <01:12:24> broadcasting protocol, it is more like a
piece of infrastructure that we can use to implement our broadcasting scheme" (01:12:15); "our plan is to put zkastt
[sic, SEACAST] <01:17:48> On top of Waggle" (01:17:28). The corrected transcript writes "zkastt" for SEACAST
throughout; the chat writes "Seacast" (00:43:01, 00:51:47).

**What the book already has (chapters 34, 36, 37, also 33, 35, 43).** The book used the forkcast copy of this call
(`ethereum/forkcast` `public/artifacts/p2p/2026-12-02_012`, copies in `sources/raw/broadcast-choice/calls/p2p-012/`).
Already present: the no-gossipsub consensus and the Waggle base with Kamil's words (36:1639-1645), the WOOF name and
"not for mainnet ... final for the upcoming devnet" (36:1639-1645, 34:2058-2063), the announce-and-pull result "not
much worse" (36:1401-1404), the option list (a)-(e) and Csaba's withholding remark (34:1970-1985), the machine
summary's dates of 3 and 4 December (34:1984-1985, 37:134), SEACAST described as a superset (35:1680-1683), the
agenda line naming "Silver p2p (Vlad)" (43:829). **Missing:** the WOOF parameters (64 chunks of ~3 KB, signature only
with the first chunk, push to 2 peers with the shortest send buffer for 250 ms, announce every 50 ms, rarest-first
pull, 500 ms timeout), the simulation scale (4,000 peers, 32K validators, 50 connections), vlad's devnet observation
of one proof per subnet, Silver's stack (no libp2p, quinn-proto, sendmmsg with 128 datagrams per call), and the
follow-up: on 4 December devnet 3 takes "WOOF v1 (which implies having waggle v1)" (chat 01:35:27), while attestations
still use gossipsub. All "re-check after 2 December" warnings in 34 and 36 can now be resolved.

### 3.4 Public statements

**Anthropic, 28 July 2026** (primary read): Mythos "was able to improve the best-known attack on it [HAWK] in just 60
hours of work—effectively cutting its key strength in half"; "the expected cost of a full key recovery attack
against the small HAWK-256 size was thought to be 2^64 but was demonstrated by Mythos to be 2^38"; "It is specific to
HAWK and does not impact other NIST post-quantum signature candidates or lattice-based cryptography in general." On
AES: "Our attack works only on a modified version of the cipher that has 7 out of the full 10 rounds ... between 200
and 800 times faster"; it assumes "2^105 chosen plaintexts". Also: "additional, fairly limited improvements (that
offer <10× gains) on attacks against the Salsa20 stream cipher, the Poseidon hash function, and the SHA-1 hash
function". **Book and notes:** HAWK does not occur in `book/`; in `sources/notes/` only in
`stateless-hash-signatures.md` line 880 (a list of schemes evaluated by Lie and Marsh). The AES and Poseidon results
are in neither.

**Anthropic, lattice papers, 30 November** (primary read: README of `anthropics/formal-math/lattices`). Titles:
(1) "Galactic quasi-polynomial quantum algorithms for integral and module lattices"; (2) "Approximate search SVP
reduces to SIS and SIVP and, quantumly, to LWE and GapSVP"; (3) "A converse of the dual attack, and a quantum
equivalence of SIVP and LWE at small noise rates"; (4) "Public-key encryption from GapSVP within Õ(n), classically:
an adaptive reduction to decision LWE in dimension kn with exponential modulus". "The results were discovered by an
internal research Claude model. The formalization was written by AI models." Main result as stated: "one quantum
program solves search Module-LWE in quasi-polynomial time, for every fixed rank, all large degrees, moduli above a
polynomial bound and almost all square matrices" (Lean statement with `time := 2 ^ (c * rank ^ 8 * n.log2 ^ 2)`).
"The results are asymptotic, and the algorithms are not practical for the parameter sets of ML-KEM and ML-DSA."
132 main statements and 190 further statements are machine-checked. Anthropic's statement about confidence
("lower our long-term confidence in structured lattices", and raised confidence in unstructured lattices) was made
on X and is **secondary only** here (Bankless quotes the phrase; other reports paraphrase).

**Cloudflare, 1 December** (primary read): "This research is purely theoretical, and does not impact the security of
deployed cryptosystems"; "The algorithms require a quantum computer of humongous size, with at least billions of
logical quantum bits"; "This is known as a galactic algorithm. ... It isn't even really quasi-polynomial, but
exponential, when scaling up the security level of ML-KEM and ML-DSA"; "the actual complexity to attack ML-DSA would
be of the order of 2^x, for values of x greater than a thousand, whereas the target security level is 2^128 for the
smaller ML-DSA instance"; "Anthropic's research comes amidst a flurry of rumors around the reliability of virtually
all cryptography we depend on, from RSA to elliptic curve cryptography to lattices. However, nothing indicates a
practical threat." Update line: "Dec. 3, 2026: Based on our own risk analysis and the NSA's joint statement, we have
accelerated our timeline to be fully post-quantum from 2029 to 2027. The results we discuss below are still
accurate." Also: "73% of human traffic to Cloudflare is post-quantum encrypted."

**NSA advisory, 1-2 December** (not readable: media.defense.gov and nsa.gov answered 403 to one attempt each on
2026-12-07). Quotations as given by Valsorda (secondary): "NSA advises National Security Systems (NSS) owners,
operators, and vendors to immediately accelerate the transition to post-quantum cryptography (PQC)."; "Frontier SI
companies have engaged with the U.S. government to responsibly disclose recent discoveries that impact the security
of some cryptographic systems currently in use."; "Record which algorithms each system uses for key establishment,
signatures, and certificates, particularly checking for algorithms not approved in CNSA 2.0 or CNSA 1.0 (e.g., DSA,
elliptic curves other than P-384 or P-521 for ECDH or ECDSA, EdDSA, deprecated Diffie-Hellman groups, pairing-based
cryptography)."; "If needing a hybrid key exchange, configure according to IETF RFC 10024 specifications."; "Verify the
use of RSA 3K³ or P-384 as the base size for roots when updating infrastructure." (footnote "2K may be required for
legacy support in certain instances"). Targets: Valsorda writes that "CNSA 2.0 specifically requires the largest
parameters, ML-DSA-87 and ML-KEM-1024" and that the advisory relegates CNSA 2.0 to a footnote.

**ONCD, NSA, CISA joint statement, 2 December** (primary read, copy saved): "The latest generation of SI models—so-
called “frontier” models—developed by U.S. companies has demonstrated the capability to solve some of the most complex
and previously unsolved problems in the field of mathematics."; "Recently, American SI companies have disclosed
discoveries that impact the security of some cryptography currently in use. Our current assessment, in consultation
with these technology companies, is that recent SI advances do not present an immediate and widespread threat to
that cryptography."; it cites "Executive Order 14412 (“Securing the Nation Against Advanced Cryptographic Attacks”)"
of June. No algorithm or curve is named.

**Industry joint statement, 2 December** (primary read). Signatories as the page gives them: "Amazon, Anthropic,
Apple, Cloudflare, Google, Meta, Microsoft, OpenAI, and Oracle". Text: "We strongly support the guidance issued by
the U.S. government urging organizations to move to the algorithms in the National Institute of Standards and
Technology (NIST) Post-Quantum Cryptography (PQC) standards and to accelerate the migration as soon as possible."

**Filippo Valsorda, 2 December** (primary read). His reading, explicitly "reading between the lines": "256-bit
elliptic curves (P-256 and Curve25519/X25519/Ed25519) are likely broken or significantly weaker than we thought";
"RSA and P-384 might be fine as an interim solution"; "ML-DSA and ML-KEM are doing fine". On the inventory list: "They
are explicitly calling out the P-256 elliptic curve (by exclusion), and Ed25519 ... This implicates
X25519/Curve25519/Ed25519 along with P-256. They are not calling out RSA."; "“Pairing-based cryptography” is
preponderantly done over curves with ~256-bit prime subgroup order, so it's another hint we lost 256-bit ECC
specifically. (Don't be confused by BLS12-381's name, its group order is 255 bits.)"; on the hybrid clause: "you can
use the X25519MLKEM768 hybrid key exchange since it's the most widely available solution"; on the classical nature:
"This, to me, says this is a classical attack, because no quantum algorithm would “present a significant threat to
cryptographic systems” without also a big progress in CRQC development, which is not mentioned anywhere." On the
lattice paper: "that result is completely theoretical and should not have gotten as much attention as it did." His
Bluesky post of 4 December, shown on the page: "I am being asked if I stand by my interpretation of the NSA advisory.
... Yes. Completely.", quoting "As of March 15, 2027, Chrome intends to stop trusting Certification Authority (CA)
keys using ECDSA P-256 (secp256r1)" (the Google post itself not read).

**Justin Drake on X, 3 December 17:43 UTC** (primary via mirror):

> "Recent developments must be taken extremely seriously. Extremely seriously. The industry's cherished secp256k1
> can no longer be considered unconditionally safe. Frontier mathematical superintelligence has found an improved
> classical attack on elliptic curve discrete log. No quantum computer required. BLS12-381 and BN254, with their
> additional pairing structure, are even more exposed."

> "Unfortunately the attack runtime is not public. Full disclosure: this paragraph is me making speculative best
> guesses. It could be a 2^{n/3} attack, a weak L_{1/2} subexponential attack, or something else entirely. secp256k1
> has no security margin beyond 128 bits, so even a 2^{n/3} attack could degrade security to ~85 bits. I believe we
> are facing a significant hit, though not necessarily an existential one."

> "If you hold less than $10M in assets, no action is currently required."; "If you are a custodian, I urge you to
> put your cold storage in "bunker mode" ... shielding your ECDSA public keys from public view by rotating to a fresh
> address with every spend."; "Open-weight models trail unreleased frontier models by months, so the window is
> measured in months at most. ... I'd advocate migrating within weeks, e.g. 8-12 weeks."; "To Ethereum L1 researchers
> and devs, exclusive focus on PQAI is now IMO warranted."; "Ethereum will be PQAI in months, stronger than ever."

**News context** (secondary): CoinDesk, 4 December (Shaurya Malwa), quotes Drake's sentence "frontier mathematical
superintelligence has found an improved classical attack on elliptic curve discrete log" and reports that Jonas Nick
(Blockstream) called the evidence that today's curves are broken "very thin"; Unchained (3 December) reports the same
remark and quotes Matthew Prince (Cloudflare): "Yes, we were briefed on something. Yes, it's a big deal." Neither
remark was read at its origin.

**Anthropic and OpenAI joint statement, 5 December** (primary read):

> "In recent months, while testing unreleased models, researchers at Anthropic and OpenAI separately found
> weaknesses in some of the cryptography that protects the internet. The weaknesses are in the underlying
> mathematics and have always existed. These findings do not affect NIST's post-quantum standards and they aren't an
> immediate threat to the public."

> "The government referred to these discoveries in its December 2 announcement."; "the new standards rely on
> different math principles that do not share the same weaknesses. These weaknesses are also unrelated to
> Anthropic's recent papers on lattice cryptography."; "Anthropic and OpenAI are aggressively bringing forward the
> migration of our own systems from several years out to the first half of 2027, with critical systems finishing
> migration earlier."; "We have restricted access to these findings, tightened security around our most capable
> models, and are not publishing our methods or exact discovery timelines."

**OpenAI restriction, 30 November** (secondary only, crypto.news): "According to a Nov. 30 report from The
Information, OpenAI Chief Research Officer Mark Chen instructed researchers to stop using the company's AI models to
investigate certain mathematical and algorithmic problems that could lead to breakthroughs in cryptanalysis. Among
the research areas identified by Chen were integer factorization, discrete logarithms, lattice problems and Boolean
satisfiability"; "An OpenAI spokesperson declined to comment on the directive." Other outlets date the report 2
December and the internal message 12 November.

**EF, PQAI #0, 23 November** (primary read): "The EF has been planning mitigations to the threat posed by quantum
computers to Ethereum's cryptography for several years, but recently AI emerged as a more urgent risk."; "Consensus:
Validators sign with hash-based keys, so finality no longer depends on elliptic curves / User accounts: Wallets give
users a straightforward way to move to hash-based signatures / Data: Blobs switch to hash-based commitments"; "This
does not immediately imply that AI can or will break the hardness assumptions that our cryptography relies on";
"the EF has doubled the size of its protocol security team"; **"At Devcon, Justin Drake put forward December 2028 as
a target, with 2029 still the EF's internal deadline with a timeline review planned for January. Ethlabs published
pqai27 and pulled its own Quick Slots proposal out of Hegotá to free up engineering time"**; "Next we will have the
remaining ACD calls this year to discuss the additional features we may want to remove from the fork"; "Thanks to
Ethlabs for coining pqai, which inspired the name of this series."

**EF, PQAI #1, 24 November** (primary read): "We recommend Keccak-256 as the hash function for Ethereum's hash-based
cryptography."; family "Keccak-256 for standard hashing, Keccak-duplex as the sponge object for Fiat-Shamir
transformations, and SHAKE256 for pseudorandom bit generation and key derivations"; aggregation target "proving ~500K
hashes per second, mapping to ~1K attestations per second ... on EIP-7870 equivalent hardware"; "LeanVM proves above
500K keccak-f/s on EIP-7870 hardware"; candidates "Poseidon/Poseidon2, BLAKE3, BLAKE2, SHA2-256 and Keccak-256";
"CL clients: Keccak-256 is already used (discv5 node IDs use it). In the long term, we recommend moving SSZ
merkleisation from SHA2-256 to Keccak-256." The book already describes the Keccak choice (Chapters 26, 39) but does
not cite this post ("PQAI #" does not occur in `book/`).

**EF, Glamsterdam Hoodi reschedule, 1 December** (primary read): "core developers decided on ACDC #192 to proceed with
the upgrade without any protocol changes"; "scheduled to activate on Hoodi at epoch 143,616, slot 4,595,712 (December
15, 2026, 19:12:24 UTC). At the same epoch, Hoodi's gas limit will be raised to 200M"; "The mainnet activation date
has not yet been decided." Table: Sepolia epoch 353,024, 2026-10-06 13:53:36; Hoodi 143,616, 2026-12-15 19:12:24;
Mainnet TBD.

**EF, BN254 warning, 6 December** (primary read, full text saved): "This is a security warning about BN254, a curve
relied upon by Tornado Cash and other SNARK-based systems across Ethereum and other networks. BN254 should now be
treated as insecure, including against classical, non-quantum attackers. / Ethereum L1 is not at risk. ETH and tokens
held in ordinary wallets are not affected and need no action."; "Other privacy solutions, such as RAILGUN and Privacy
Pools, also depend on BN254."; "Rollups, bridges and applications using BN254 proofs, on any chain, should re-examine
their defence in depth. Most Ethereum applications remain unaffected." It gives no reason and names no attack.

## 4. What it does and does not establish

**Established (primary sources):**

- Two AI companies (Anthropic, OpenAI) say they found "weaknesses in some of the cryptography that protects the
  internet", reported them to the US government, and that the weaknesses do not affect NIST's post-quantum standards
  (5 December). The US government says the disclosed "discoveries ... impact the security of some cryptography
  currently in use" and do "not present an immediate and widespread threat" (2 December).
- Anthropic published a quantum, asymptotic, impractical-at-real-parameters algorithm for search Module-LWE at fixed
  rank with a Lean formalisation (30 November); Anthropic and OpenAI say the weaknesses of 5 December are unrelated to
  those papers.
- An EF researcher (Drake) said on ACDE #250 that "we do have something real on our hands. We're looking at classical
  attack, so no quantum computer required on elliptic curves", and on X that secp256k1 "can no longer be considered
  unconditionally safe" and BLS12-381 and BN254 are "even more exposed", with explicitly "speculative" guesses about
  runtime.
- The EF (blog, Drake and Sanso) says BN254 "should now be treated as insecure, including against classical,
  non-quantum attackers", and "Ethereum L1 is not at risk."
- Ethereum's fork process reacted: FOCIL's champions withdrew it as headliner; the EL clients agreed 6 of 6; Hegotá is
  being cut to a minimal post-quantum scope, with a final scope due 17 December.

**Not established:**

- No paper, algorithm, runtime, curve list or reproducible result for a classical elliptic-curve attack has been
  published by anyone. Drake: "the attack runtime is not public". The AI companies: "not publishing our methods".
- No primary source says any specific curve is broken. The NSA list (as quoted by Valsorda) asks for an inventory of
  algorithms "not approved in CNSA 2.0 or CNSA 1.0", which by its wording includes every curve except P-384 and P-521,
  EdDSA, and pairing-based cryptography; it does not say they are broken. "Likely broken" for 256-bit curves is
  Valsorda's interpretation. secp256k1 was never approved by CNSA; its presence in the list is a reading of the
  wording, not a statement about it.
- The BN254 warning gives no reason. Whether it rests on the new disclosures or on other results is not stated.
- The NSA advisory text itself could not be read; all quotations of it are second-hand.

**What each statement says about the curves of Ethereum's networks.** Which curves Ethereum uses where (from the book,
which cites the specifications): secp256k1 for transactions (ECDSA), RLPx (ECIES/ECDH, Chapter 9), discv4 and discv5
and ENR identities (Chapter 8), and the consensus layer's libp2p identity ("Noise ... with `secp256k1` identities",
Chapter 17 lines 139, 198-201); X25519 for the ephemeral Diffie-Hellman of Noise and the TLS 1.3 key exchange on QUIC,
including the classical half of X25519MLKEM768 (Chapters 6, 17, 38); P-256 for libp2p TLS certificate keys ("for
example a P-256 ECDSA", 17:749; "The certificate key (usually P-256) signs the handshake transcript", 38:825); Ed25519
only as libp2p's default identity type, not used by Ethereum's consensus layer (17:281-292); BLS12-381 for consensus
signatures and KZG commitments; BN254 for the precompiles and SNARK verifiers.

| Curve | Ethereum network use | Drake (ACDE, 3 Dec) | Drake (X, 3 Dec) | NSA list (via Valsorda) | Valsorda's reading | CISA / AI labs | EF blog |
|---|---|---|---|---|---|---|---|
| secp256k1 | tx, RLPx, discv4/5, ENR, CL libp2p identity | "elliptic curves" (none named) | "can no longer be considered unconditionally safe"; guess "~85 bits" | covered by "elliptic curves other than P-384 or P-521" (wording) | not discussed ("256-bit elliptic curves") | no curve named | BN254 post: "Ethereum L1 is not at risk" |
| X25519 / Curve25519 | Noise DH, TLS key exchange, half of the hybrid | none named | not named | covered by the same wording; EdDSA named | "likely broken or significantly weaker" | no curve named | - |
| P-256 | libp2p TLS certificate keys | none named | not named | "by exclusion" (Valsorda) | "likely broken or significantly weaker" | no curve named | - |
| Ed25519 | not used for Ethereum CL identity | none named | not named | "EdDSA" named | implicated | no curve named | - |
| BLS12-381 | consensus signatures, KZG | none named | "even more exposed" | "pairing-based cryptography" named | "another hint" (group order 255 bits) | no curve named | - |
| BN254 | precompiles, SNARK verifiers | none named | "even more exposed" | "pairing-based cryptography" named | - | no curve named | "should now be treated as insecure, including against classical, non-quantum attackers" |

For the network chapters this means: the book may say that on 3 December an EF researcher stated a classical
elliptic-curve attack exists, that he named secp256k1, BLS12-381 and BN254, that the US government and two AI labs
confirmed undisclosed weaknesses in "some cryptography currently in use", and that the EF told users to treat BN254
as insecure. It may not say that RLPx, discv5, Noise or TLS sessions are broken or readable.

## 5. Fork plan and schedule (old -> new)

| Item | Book (about 1 December) | Now (7 December) | Source |
|---|---|---|---|
| FOCIL (EIP-7805) | Scheduled for Hegotá; "contested" (ACDC #191/#192) | Champions withdrew support as headliner (3 Dec); EL clients 6 of 6 for removal; formal decision at ACDC #193 (10 Dec); PQ-CL #7: "we're gonna remove FOCIL from Hegota" in the spec branch | ACDE #250 00:15:28, 00:35:43; PQ-CL #7 00:20:21 |
| Hegotá scope | FOCIL + frame transactions SFI; registrations proposed | Minimal PQ fork under discussion: core = bogota-devnet-3 bundle (EIP-8141 frames; EIP-8298 or EIP-7851; EIP-8151 contested; frame companions likely out unless timeline is mid-year); CL = PQ registrations (EIP-8483), possibly eth1-data removal and EIP-8365. Nothing decided | ACDE #250; forkcast `pqai.ts` |
| Hegotá date | "no date; strawmap says 2027"; forkcast projection 2027-06-16 | Not decided; views from "March, April" to "May, June", "June, July"; a fork "limited to post-quantum work"; forkcast still shows 2027-06-16 and the stale tagline "FOCIL and Frame Tx SFI'd" | ACDE #250; forkcast `upgrades.ts` at `upd-new` |
| Hegotá decision dates | ACDC #193 10 Dec | PQ-EL #1 and PQ-CL #8 on 8 Dec; ACDC #193 10 Dec (CL, perhaps cross-layer); ACDE #251 17 Dec: final scope | pm mapping |
| Registration EIP | EIP-8483 and EIP-8450 both drafts | EIP-8483 (execution requests) "pretty sure"; registrations to be added to the Hegotá spec | PQ-CL #7 00:05:12, 00:20:21 |
| Signature scheme for validators | two-layer leanXMSS, 2,404 B | single tree of height 32 (decided 4 Dec for devnet 3 and after; leanVM 5 Dec; `pq` branch 1,556 B on 7 Dec); must be final "for the next week" because of the deposit-contract audit | PQ-CL #7; `update-2026-12-leanxmss.md` |
| Transaction scheme | leanSPHINCS, parameters not frozen | same; "most of the parameters are frozen"; Zcash's different choices being considered | ACDE #250 01:17:31 |
| PQ consensus devnets | pq-devnet-1 (27 Nov) | pq-devnet-2 on 8 Dec (65,000 validators per forkcast) plus Waggle devnets (same code, push window parameter); devnet 3: single-layer XMSS, WOOF v1 / Waggle v1, no slot-indexed leaf checks | PQ-CL #7; forkcast whether report |
| Glamsterdam Hoodi | postponed (22 Oct); "week of Dec 14" pencilled (ACDE #249 summary) | 15 Dec 2026 19:12:24 UTC, epoch 143,616 | EF blog 1 Dec |
| Glamsterdam mainnet | "targeting January 2027" (ACDT #103) | pencilled 26 Jan 2027, epoch 505600, locked only after Hoodi | ACDE #250 00:10:57 - 00:13:03 |
| PQ timeline | "EF target moved from 2029 to 2028" (pqai27 post) | EF's own words: Drake "put forward December 2028 as a target, with 2029 still the EF's internal deadline with a timeline review planned for January" (23 Nov); Drake on 3 Dec: "Ethereum will be PQAI in months" | PQAI #0; X post |
| Process | ACDE / ACDC / ACDT | new PQ-EL breakout series (weekly, 2 h); proposal in chat to merge ACDE and ACDC into one Thursday call, not decided | pm config; ACDE #250 chat |

## 6. Decision records

### 6.1 FOCIL out of Hegotá

- *Decision*: remove FOCIL (EIP-7805) from Hegotá. Champions' recommendation and EL-side consensus on 3 December;
  formal decision for ACDC #193 on 10 December. The consensus-specs editor prepares Hegotá without FOCIL (PQ-CL #7,
  00:20:21).
- *Options considered*: keep FOCIL as headliner; a "minimal FOCIL" alongside PQ work (forkcast whether report of 29
  November: "its champions argue a minimal FOCIL fits alongside it"); remove it and ship a minimal PQ fork.
- *Why*: soispoke: "given the recent announcements ... from, you know, the NSA and ... the joint statement ... from
  major U.S. companies", "more concrete threats and classical attacks to cryptography from the Frontier AI labs";
  Erigon: open design questions and "a big distraction of R&D resources"; Nethermind: "the complexity is too high at
  this stage". FOCIL is cross-layer and so couples the EL fork to the CL (Ben Adams, 00:28:36; pqai27's argument,
  already in Chapter 41).
- *Consequences*: Hegotá loses its CL headliner; the EL can ship frames without waiting for the CL; the slot schedule
  of Chapter 16 (Heze with inclusion lists, `INCLUSION_LIST_DUE_BPS`, `inclusion_lists_by_indices/1`) becomes a
  description of a deferred design. soispoke: "I definitely don't think all this work goes to waste ... when we come
  back to it after we transition to PQ" (00:18:32). Barnabé Monnot in PQ-CL #7 chat: "especially without focil 🙂"
  (01:41:15).
- *Status*: Proposed for removal; EL consensus recorded; CL decision 10 December.

### 6.2 Single-layer XMSS

- *Decision*: validators' leanXMSS becomes one Merkle tree of height 32 (2^32 lifetime) instead of two layers of
  height 16; for devnet 3 and after. Default: the "slightly above MTU" parameter set.
- *Options considered*: (1a) single layer, about 1,200 B, "25% faster aggregation", fits one MTU only if the message
  overhead fits the remaining room; (1b) single layer, about 1,450 to 1,500 B (spec: 1,556 B), "almost 2x faster"
  aggregation; (1c) about 1,000 B, "quite slower to aggregate"; (2) keep two layers (2,404 B), possibly with cached
  top layers averaging "around 1KB" on the wire but needing pre-gossip, pre-aggregation and peer-scoring rules.
- *Why*: aggregation throughput (Tom Wambsgans, 00:41:22, 00:46:30); networking speakers said one versus two packets
  matters little on QUIC streams (Kamil 00:44:26, Csaba 01:25:54), so the compute gain wins (owen, chat 01:21:51);
  DVT key generation remains "close to being practical" (01:00:01) if leaves are dense and leaf indices are free.
- *Consequences*: key generation rises to about 2^39.9 permutations (leanxmss note); DVT operators need pruned keys or
  long MPC key generation; rekeying without reward loss is "the only thing that's blocking this" (Barnabé, 01:00:53);
  the size is fixed "forever" (Potuz, 01:39:41). Aggregate proof size does not change with the choice (Tom, 01:37:37).
- *Status*: Specified (leanVM main 5 Dec; `pq` branch 7 Dec); "not the definitive parameter set" (leanVM README);
  final parameters requested within about a week.

### 6.3 Slot-indexed leaf checks removed

- *Decision*: the consensus protocol does not enforce that leaf index i is used only for slot i (attestations, and per
  Potuz also voluntary exits); clients keep a default counter, DVTs may use any leaf.
- *Options considered*: keep the enforcement (limits a compromised leaf to its own slot, Kevaundray 01:12:36); remove
  it.
- *Why*: DVT freedom ("dense" leaves, Oisin; "I'm afraid that we pick some rules ... and it makes DVT harder", Tom);
  "The protocol should be completely agnostic" (Potuz).
- *Consequences*: a leaked leaf can sign for any slot; fewer wasted leaves; a smaller tree lifetime suffices for DVTs.
- *Status*: agreed for devnet 3; spec change by Justin Traglia ("remove the leaf checks", 01:18:41).

### 6.4 Registration EIP: EIP-8483 over EIP-8450

- *Decision*: post-quantum key registration through execution requests signed by withdrawal credentials (EIP-8483,
  Potuz), not BLS-hot-key-signed messages (EIP-8450); registrations go into Hegotá.
- *Options considered*: EIP-8450 ("BLS hotkeys doing it"), EIP-8483 ("the withdrawal keys doing it").
- *Why*: "Potuz' approach of the execution requests. Yeah, that's pretty easy" (Justin Traglia, 00:05:12). A record
  of further reasons was not found in this call.
- *Consequences*: the registration contract must be deployed and audited before Hegotá, which forces the signature
  scheme freeze (Potuz, 01:46:48).
- *Status*: direction stated before the agenda began and in the spec plan (00:20:21); formal Hegotá inclusion pending
  ACDC #193.

### 6.5 Proofs off gossipsub

- *Decision*: post-quantum aggregate proofs get their own protocol on Waggle (WOOF), not gossipsub; version 1 for the
  devnet, not mainnet. On 4 December devnet 3 takes "WOOF v1 (which implies having waggle v1)".
- *Options considered*: whole proofs on gossipsub; announce and pull of whole proofs; segmented push and pull (WOOF as
  drafted); announce and pull with segmentation (push window 0 ms); SEACAST (erasure coded).
- *Why*: gossipsub's duplicate copies of 200-300 kB proofs; Kamil's simulation: announce and pull "not much worse" and
  far less bandwidth; Waggle lets a peer decide what to send each neighbour (00:43:52 - 00:44:11).
- *Consequences*: CL clients implement Waggle; adversarial (withholding) behaviour is untested (Csaba 01:26:54);
  attestations stay on gossipsub for now (Kamil, PQ-CL #7 01:39:02).
- *Status*: Agreed for devnets (no objection recorded, 2 December); technique set for v1 decided after the call (the
  3 December follow-up was not recorded in pm).

## 7. Numbers worth quoting

| Number | Context | Source |
|---|---|---|
| 1,200 B, "25% faster aggregation" | single-layer sub-MTU option | PQ-CL #7 00:41:41 |
| "1,500 bytes", "almost 2x faster" / "50% improvement" | single-layer above-MTU option | PQ-CL #7 00:41:51, 01:20:01 |
| "1450 bytes" | size of the above-MTU option (chat) | PQ-CL #7 chat 01:49:58 |
| 1,556 B | the single-tree signature as specified 5-7 Dec | leanxmss note |
| ~300 B | attestation message overhead on top of the signature | Kamil, PQ-CL #7 01:21:49; chat 01:21:00 |
| "80 bytes of room" | below MTU with 1,200 B (Tom) | 01:20:37 |
| "roughly 7%" | throughput cost of crossing one MTU ("My agent says") | Anton Nashatyrev, chat 01:41:14 |
| 2^32 | single-tree lifetime | Kevaundray, chat 01:35:27 |
| 22 ETH, 10-day queue, 27 h of rewards | rekeying by consolidation, Lido-sized operator ("Grain of salt") | Oisin Kyne 01:15:30 |
| 6-10% | operator revenue spent on egress for MPC key generation | Oisin Kyne 00:51:52 |
| 5 days per year of attestation at 50 Mbit/s (one DVT key) | Tom, inconsistent with later "one day" for 3 years | 00:55:11, 01:15:00 |
| 65,000 validators | pq-devnet-2 | forkcast whether report, 4 Dec |
| 64 chunks × ~3 KB; push 2 peers / 250 ms; announce every 50 ms; 500 ms timeout | WOOF draft | P2P #12 00:42:31 - 00:45:42 |
| 4,000 peers, 32K validators, 50 connections, one slot | Kamil's simulation | P2P #12 00:49:04, 00:54:55 |
| 7.2 s, +0.6 s | aggregator staggering | P2P #12 00:28:11 |
| 128 datagrams per system call | Silver's sendmmsg | P2P #12 00:21:44 |
| epoch 505600, 26 Jan 2027 | Glamsterdam mainnet, pencilled | ACDE #250 00:10:57 |
| epoch 143,616, slot 4,595,712, 15 Dec 2026 19:12:24 UTC; gas limit 200M | Glamsterdam on Hoodi | EF blog 1 Dec |
| 2^64 -> 2^38 | HAWK-256 key recovery | Anthropic 28 Jul |
| 200-800×, 2^105 chosen plaintexts | 7-round AES-128 attack | Anthropic 28 Jul |
| ~85 bits | Drake's "speculative" guess for secp256k1 under a 2^{n/3} attack | X post 3 Dec |
| 2^x, x > 1,000 vs 2^128 | Anthropic's quantum lattice attack on ML-DSA vs target (Cloudflare's reading) | Cloudflare 1 Dec |
| 73% | human traffic to Cloudflare that is post-quantum encrypted | Cloudflare 1 Dec |
| 2029 -> 2027 | Cloudflare fully post-quantum | Cloudflare update 3 Dec |
| first half of 2027 | Anthropic and OpenAI internal migration | joint statement 5 Dec |
| ~500K hashes/s ≈ ~1K attestations/s | aggregation target, EIP-7870 hardware | PQAI #1 |
| 12% more qubits, 17x fewer gates | Anthropic's EC point-addition circuit vs smallest previous design | Anthropic 16 Oct |

## 8. Stale statements in the book

Hand-written files only (`book/[0-9][0-9]-*.md` except 42, and `B-timeline.md`). Line numbers at 2026-12-07.

### 8.1 Classical security of elliptic curves stated without qualification

| File:line | Stale statement (short) | What it must say now | Source |
|---|---|---|---|
| 02:243-245 | "best known classical attacks need about 2¹²⁸ curve operations" | "best publicly known"; add that on 3 Dec 2026 an EF researcher said an improved classical attack exists, unpublished, runtime unknown; the US government and two AI labs confirmed undisclosed weaknesses in "some cryptography currently in use" | ACDE #250 00:20:43; X post; CISA; Anthropic/OpenAI 5 Dec |
| 02:780-791 | Table 2.7: secp256k1, X25519/Ed25519, BLS12-381 "about 128 bits"; "almost everything sits at 128 bits" | footnote: classical figures as of Nov 2026; Drake guesses ~85 bits for secp256k1 as "speculative"; BLS12-381 "even more exposed" (Drake); BN254 "insecure" (EF) | X post; EF BN254 |
| 25:86-92 | ECDLP "about 2¹²⁸ curve operations ... far beyond any classical computer" | same qualification | same |
| 25:277-279 | "the same as the classical security of secp256k1 today" | "as was believed until December 2026" or remove the comparison | same |
| 25:118-123 | BN254 listed only as a Shor target | add: the EF says BN254 "should now be treated as insecure, including against classical, non-quantum attackers" (6 Dec), no reason given | EF BN254 |
| 09:248, 09:1125 | RLPx forward secrecy holds "against a classical attacker" | holds only as long as secp256k1 ECDH is classically hard, which an EF researcher publicly doubted on 3 Dec; no published attack | X post |
| 25:1054-1056 (answer 9) | "classical authentication is acceptable until close to Q-day" | depends on classical hardness; with a classical attack, forging identities becomes a cost question before Q-day (Drake: "cryptographic safety has degraded to cryptoeconomic safety" as an assumption) | X post |
| 25:345-350 | libp2p proposal keeps classical authentication because it "cannot be broken retroactively" | keep the quote; add that this assumed classical hardness of secp256k1/Ed25519 | X post; Valsorda |

### 8.2 Hybrid key exchange: X25519 as the safe half

| File:line | Stale statement | What it must say now | Source |
|---|---|---|---|
| 38:201-203 | "ML-KEM is young compared with elliptic curves. If a classical attack on it appeared, a pure ML-KEM handshake would be weaker" | the direction of doubt reversed in Dec 2026: the classical half (X25519) is the one publicly questioned (Valsorda's reading of the NSA advisory; Drake on elliptic curves), while ML-KEM is called "doing fine" (Valsorda) and unaffected (Anthropic/OpenAI). Hybrid still holds if either part holds; the NSA advisory (as quoted) now permits hybrids per "IETF RFC 10024" | Valsorda; Anthropic/OpenAI 5 Dec |
| 38:217-232 (design box) | case for (b) rests on protecting against a break of ML-KEM | add the new risk direction; option (a) pure ML-KEM gains an argument; keep the hybrid as defence in depth | same |
| 06:944-945, 06:1129; 25:563-564; 25:1106-1107 | hybrid "stays secure if either part holds" | still true as a property; must not imply X25519 is the dependable half | same |
| 02:819-826; 17:1105-1111; 41:186-188 | "about 80 %" of CL QUIC uses X25519MLKEM768 (as a protection) | add: the TLS certificate key (P-256) and the secp256k1 identity are not hybrid; Valsorda names P-256 and X25519 | Valsorda; 17:749, 38:825 |

### 8.3 Lattice maturity

| File:line | Stale statement | What it must say now | Source |
|---|---|---|---|
| 25:290-295 | lattice schemes "believed to be secure, but the belief rests on newer and less studied assumptions" | add: 30 Nov 2026 Anthropic papers: a quantum quasi-polynomial ("galactic") algorithm for search Module-LWE at fixed rank, Lean-checked, "not practical for the parameter sets of ML-KEM and ML-DSA"; Cloudflare: attack on ML-DSA costs 2^x with x > 1,000; Anthropic/OpenAI: their other findings "do not affect NIST's post-quantum standards"; HAWK (lattice-isomorphism based) key strength halved in July and HAWK withdrawn | formal-math README; Cloudflare; Anthropic 28 Jul |
| 25:1108-1109 (glossary) | lattices: "no Shor-like quantum algorithm is known" | "no practical quantum algorithm is known; an asymptotic quasi-polynomial one for Module-LWE at fixed rank was published on 30 November 2026" | formal-math README |
| 39:164-170 | ML-DSA option: "younger assumptions" | still fair; add the December statements in one sentence | same |

### 8.4 FOCIL / EIP-7805 as part of Hegotá

| File:line | Stale statement | Now |
|---|---|---|
| 01:362 | "FOCIL and frame transactions Scheduled for it" | FOCIL withdrawn as headliner 3 Dec, removal pending ACDC #193 |
| 11:40, 11:66, 11:809 | FOCIL "scheduled for the Hegotá fork" / "contested in November 2026" | as above |
| 13:273 | Bogota `getInclusionListV1` "Specified (draft for Hegotá)" | spec exists; FOCIL leaving Hegotá |
| 16:1, 16:6, 16:605-611, 16:1041 | Hegotá "(Heze, with FOCIL)"; FOCIL "scheduled as the consensus-layer" headliner | describe as a deferred design (removal 3-10 Dec) |
| 22:406 | `inclusion_lists_by_indices/1` "Heze (specified)" | specified, likely leaving Heze |
| 25:773 | "FOCIL's place in Hegotá was contested" | withdrawn 3 Dec |
| 39:885 | FOCIL "the headliner of Hegotá on the consensus side" | was; withdrawn |
| 41:648-653 | "As of 18 November 2026 it is a proposal; FOCIL is still Scheduled for Hegotá" | the pqai27 split has effectively happened: FOCIL out, EL fork may ship first |
| 43:249, 43:1007 | "FOCIL in Hegotá ... Scheduled ... contested" | resolved toward removal |
| B:57, B:211 | Hegotá row "FOCIL ... Scheduled"; EIP-7805 "later the Hegotá consensus headliner" | add 3 Dec / 10 Dec events |

Source for all: ACDE #250 00:15:28 - 00:35:43; PQ-CL #7 00:20:21; forkcast whether report 4 Dec.

### 8.5 Hegotá scope and dates

| File:line | Stale | Now |
|---|---|---|
| 25:729 (gantt), 25:813 (table) | Hegotá "2027"; contents per strawmap | target discussed: March-June 2027, minimal PQ scope; final scope 17 Dec |
| B:57, B:69 | "no date"; forkcast projection 2027-06-16 | still no date; projection unchanged on forkcast but scope text there is stale |
| 01:362 | "not announced"; "scope still changing" | add the 17 Dec decision date and the minimal-PQ direction |
| 33:1063, 33:1118, 34:657-658, 34:2201, 37:130 | "scope ... revisited at ACDC #193 (10 Dec)" | ACDC #193 for CL; ACDE #251 (17 Dec) for the final scope; PQ-EL breakouts weekly |

### 8.6 Glamsterdam dates

| File:line | Stale | Now |
|---|---|---|
| 01:361 | "expected about January 2027 ... not yet scheduled on mainnet" | Hoodi 15 Dec 2026 19:12:24 UTC (epoch 143,616); mainnet pencilled 26 Jan 2027 (epoch 505600) |
| B:56, B:69, B:72-76, B:278, B:292, B:343 | Hoodi postponed; "targeting January 2027"; forkcast 2026-12-02 | as above; forkcast projection 2027-01-26 |
| 09:787; 10:818; 10:899; 16:563; 23:1039 | "its Hoodi fork was postponed" | rescheduled for 15 Dec 2026 |
| 43:37, 43:902 | mainnet decision "expected at the" next call; forkcast 2026-12-02 | pencilled 26 Jan 2027 |

Sources: EF blog 1 Dec; ACDE #250 00:10:57 - 00:13:03; forkcast `upgrades.ts` diff.

### 8.7 Post-quantum timeline (2028, 2029)

| File:line | Stale | Now |
|---|---|---|
| 25:695, 25:702, 25:730 | "The EF's own target for Ethereum moved from 2029 to 2028, according to the pqai27 post" | EF's own words (PQAI #0, 23 Nov): Drake "put forward December 2028 as a target, with 2029 still the EF's internal deadline with a timeline review planned for January"; since 3 Dec Drake says "Ethereum will be PQAI in months"; a minimal EL PQ fork is targeted for spring 2027 |
| 01:363, B:58-59, 25:814-817, 31:249, 40:708, 40:751 | strawmap I* 2028, J* 2028-29 for PQ consensus and leanXMSS attestations | the CL PQ switch ("I-star", "full transition") is now planned soon after Hegotá (Potuz, ACDE #250 chat 00:26:07; PQ-CL #7 00:19:09); the strawmap dates are superseded in practice but no new date is set |
| 25:691 | pq.ethereum.org "L1 protocol upgrades could be completed by 2029" | keep as historical; add Dec statements |

### 8.8 EIP-8151, EIP-8298, EIP-7851

| File:line | Stale | Now |
|---|---|---|
| 39:299-302; 39:1042; 41:627-629; 41:792 | 8151 + 8298 "Considered for Inclusion ... PQ EOA migration path"; 7851 "declined for Hegotá" | 8298 on bogota-devnet-3 "for practical reasons, not as a decision for the fork"; 7851 raised again at ACDE #250 as the simpler alternative (forkcast: "declined, raised again at ACDE #250"); 8151 contested ("thousands and thousands of ETH ... locked"; "no way we can ship EIP-8151" in March); decisions at PQ-EL breakouts and ACDE #251 |
| 25:390, 25:411 | 8151 as the mitigation for 7702 delegations | add contested status |

### 8.9 BN254

| File:line | Stale | Now |
|---|---|---|
| 25:121-123 | BN254 only under Shor | EF 6 Dec: "should now be treated as insecure, including against classical, non-quantum attackers"; "Ethereum L1 is not at risk"; Drake: "even more exposed" |

### 8.10 Other items the book does not have

- No chapter mentions AI-found cryptanalysis (Anthropic July results, the lattice papers, the 2 and 5 December
  statements, OpenAI's restriction). Chapter 25's "plan as of November 2026" (25.10) and its decision box on starting
  now (25:765-782) need a December paragraph.
- Leaf-index enforcement, Obol/DVT constraints, rekeying cost, fork-on-finality, the PQ-fork gossip-state problem:
  none in the book (grep "Obol", "dense", "telemetry" find nothing).
- Calls between 18 November and 1 December that the book does not cite: ACDE #249 (19 Nov), ACDT #104 (23 Nov),
  FOCIL breakouts #47 (24 Nov) and #48 (1 Dec). Cited: ACDC #192, ACDT #105, PQ-CL #2-#6, P2P #11, PQTS #19.

## 9. Open questions

- What attack did the AI labs find, on which curves, at what cost? No source says. Will the EF publish the
  "announcement ... from the Foundation" Drake promised on 3 December (only the BN254 warning appeared by 7 Dec)?
- Why exactly is BN254 "insecure"? The post gives no reason.
- Does the threat change the networking plan (RLPx, discv5, Noise identities on secp256k1)? None of the calls
  discussed transport or discovery keys; Chapter 38's ENR-size problem becomes more urgent if classical attacks are
  real.
- Hegotá: SETCODEFROM or EIP-7851; whether EIP-8151 ships; whether the frame companions stay; the date (March to
  July). Decision 17 December.
- Final leanXMSS parameter set (1,000 / 1,200 / ~1,500 classes promised by Tom Wambsgans; the spec chose 1,556 B);
  "bits of security" against quantum adversaries (Kevaundray, 01:52:20).
- Rekeying in protocol (an execution request tracking two keys) for PQ-DC, not the first PQ fork.
- Fork on finality: adopt or not; how to validate gossip across the boundary.
- WOOF v1 techniques (segmentation or not); results of pq-devnet-2 and the Waggle devnets; PQ-Gasper vs PQ-DC in
  January.
- Merging ACDE and ACDC into one weekly call.

## 10. Terms (new ones only)

- **PQAI** - "post-quantum, post-AI": Ethlabs' coinage, adopted by the EF for its blog series and by forkcast for its
  transition page; making the protocol's cryptography resilient to quantum computers and to (AI-assisted)
  mathematical breakthroughs.
- **Galactic algorithm** - an algorithm asymptotically faster than alternatives but slower for every input size of
  practical interest (Cloudflare's term for Anthropic's lattice algorithm).
- **Search Module-LWE** - recovering the secret of a Module Learning-With-Errors instance, the problem under ML-KEM
  and (with Module-SIS) ML-DSA.
- **CNSA 2.0** - the NSA's Commercial National Security Algorithm Suite 2.0, which for general use allows only ML-KEM
  and ML-DSA (largest parameters).
- **Bunker mode** - Drake's term for keeping ECDSA public keys unpublished by rotating to a fresh address on every
  spend.
- **Single-layer (one-tree) XMSS** - leanXMSS as one Merkle tree of height 32 over all one-time keys, replacing the
  two-layer design.
- **Slot-indexed leaves** - the rule that leaf index i of a validator's XMSS key may sign only in slot i; removed for
  devnet 3.
- **Dense leaves** - a DVT key layout with one leaf per actual duty instead of one per slot.
- **Fork on finality** - activating a fork at the first epoch after a set epoch in which finality is recent, instead
  of at a fixed epoch.
- **WOOF** - the working name of the proof-broadcast protocol on Waggle (version 1 for devnets).
- **PQ-EL breakout** - new weekly 2-hour call series (from 8 December) for execution-layer post-quantum scope.
- **Tile (Silver)** - a single-threaded component owning its own state and communicating by message queues.
- **CIRG** - a 21-member Cryptography Incident Review Group of academic cryptographers that reviewed Anthropic's
  lattice work (secondary sources only).

## 11. Sources

**Call records (ethereum/pm clone, tag `upd-new`; `.github/ACDbot/artifacts/`):**
- `acde/2026-12-03_250/` - ACDE #250; `transcript_corrected.vtt`, `chat.txt`; pm issue #2316.
- `pqcl/2026-12-04_007/` - PQ-CL Breakout #7.
- `p2pnetworking/2026-12-02_012/` - P2P Networking #12; pm issue #2326.
- `acde/2026-11-19_249/tldr.json`, `acdt/2026-11-23_104/tldr.json` - machine summaries only.
- `.github/ACDbot/meeting_topic_mapping.json`, `call_series_config.yml`, `Breakout-Room-Meetings/active-breakout-series.md` - upcoming calls, the new `pqel` series.
- Records at `upd-new` (series: dates_numbers): acdc 2026-02-05_174 ... 2026-11-26_192; acde 2026-02-12_230 ...
  2026-12-03_250; acdt 2026-02-02_068 ... 2026-11-30_105; pqcl 2026-11-17_001, 11-18_002, 11-20_003, 11-24_004,
  11-27_005, 12-01_006, 12-04_007; p2pnetworking 2026-05-20_001 ... 2026-11-18_011, 12-02_012; pqtransactionsignatures
  2026-02-04_001 ... 2026-11-25_019; focil ... 2026-11-17_046, 11-24_047, 12-01_048. New since `upd-old`: only the three
  December records above.

**forkcast (ethereum/forkcast clone, `git diff upd-old upd-new`):** `src/data/upgrades.ts` (Glamsterdam projected
2027-01-27 -> 2027-01-26), `src/data/whether-report.ts` (date 2026-11-29 -> 2026-12-04; "FOCIL is out, pending a
sign-off from CL teams on ACDC #193"; pq-devnet-2 on 8 Dec with 65,000 validators; "needs the signature scheme final
within about a week so the PQ deposit contract can be audited"), `src/data/pqai.ts` (new: decisions and open items,
wallet view; leanSPHINCS "about 7.7 KB" per transaction; EIP-7851 "declined, raised again at ACDE #250").

**Ethereum Foundation (copies in `sources/raw/update-2026-12/threat/`):**
- PQAI #0, Kev Wedderburn, 23 Nov 2026, https://blog.ethereum.org/2026/11/23/pqai-0 - the EF's framing and the
  2028/2029 targets.
- PQAI #1, Kev Wedderburn, 24 Nov 2026, https://blog.ethereum.org/2026/11/24/pqai-1 - Keccak-256 choice.
- Glamsterdam Hoodi Testnet Reschedule, EF Protocol Cluster, 1 Dec 2026, https://blog.ethereum.org/2026/12/01/glamsterdam-hoodi-reschedule - Hoodi epoch, EIP list, client releases.
- A security warning about the BN254 curve, Justin Drake and Antonio Sanso, 6 Dec 2026, https://blog.ethereum.org/2026/12/06/bn254-security-warning.
- Blog index https://blog.ethereum.org/ (read 7 Dec; newest entry 6 Dec).

**Government:**
- ONCD, NSA, CISA joint statement, 2 Dec 2026, https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities (copy saved).
- NSA advisory PDF and press releases (403, not read): https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF ; https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/ ; .../4662453/.

**Companies (read 7 Dec, not saved):**
- Anthropic, Discovering cryptographic weaknesses with Claude, 28 Jul 2026, https://www.anthropic.com/research/discovering-cryptographic-weaknesses.
- Anthropic, Designing efficient quantum circuits, 16 Oct 2026, https://www.anthropic.com/research/designing-efficient-quantum-circuits.
- anthropics/formal-math `lattices/` README, https://github.com/anthropics/formal-math/tree/main/lattices (papers in `lattices/papers/`, not read).
- Joint statement on transition to PQC (nine companies), 2 Dec 2026, https://www.anthropic.com/news/joint-statement-post-quantum-cryptography.
- Joint statement from Anthropic and OpenAI, 5 Dec 2026, https://www.anthropic.com/news/joint-statement-cryptography.
- Cloudflare, Post-quantum cryptography is still safe, 1 Dec 2026 (update 3 Dec), https://blog.cloudflare.com/pq-is-still-safe/.

**Individuals:**
- Filippo Valsorda, What to Make of the NSA Advisory, 2 Dec 2026, https://words.filippo.io/nsa-advisory/.
- Justin Drake, post on X, 3 Dec 2026 17:43 UTC, https://x.com/drakefjustin/status/2128545577956782355 (read via https://api.fxtwitter.com/drakefjustin/status/2128545577956782355).
- Silver P2P doc (vlad), https://github.com/gattaca-com/silver/blob/main/docs/p2p-gossip.md (link from chat; not read).
- Obol, https://github.com/ObolNetwork/pqdv (link from chat; not read).

**News (context only):** CoinDesk 4 Dec 2026 (Shaurya Malwa), https://www.coindesk.com/tech/2026/12/04/ethereum-puts-quantum-security-first-shelves-centerpiece-of-its-2027-upgrade ; Unchained 3 Dec 2026, https://unchainedcrypto.com/?p=52541 ; crypto.news, https://crypto.news/openai-restricts-cryptography-research-as-ai-raises-concerns-over-crypto-security/ ; Bankless, https://www.bankless.com/read/news/anthropic-releases-its-long-rumored-lattice-attack.md ; Bloomberg Law 1 Dec (paywalled, headline only).

## 12. Not verified

- **NSA advisory**: text not read (403 once each for the PDF and two nsa.gov pages). All quotations, the ML-KEM-1024 /
  ML-DSA-87 target and "RFC 10024" rest on Valsorda's post. The advisory's exact date (PDF path says 1 Dec; Valsorda
  says "just published" on 2 Dec) is not settled.
- **Anthropic's confidence statement on structured lattices** ("lower our long-term confidence"): on X, read only via
  Bankless and search snippets.
- **16 November**: that CIRG members saw Anthropic's results then rests on Bankless; that Anthropic shared them with
  the US government is stated generally by Anthropic (July post: "shared advance copies with US government"; 5 Dec:
  "We promptly reported these weaknesses") without dates.
- **OpenAI restriction**: The Information not read; crypto.news says 30 Nov, others 2 Dec, one 12 Nov for the internal
  message.
- **HAWK withdrawal (29 Jul)**: search snippets only; NIST page not read.
- **Jonas Nick's "very thin"** and Matthew Prince's remark: news reports only.
- **Drake's X post**: read through a third-party mirror API, not on x.com.
- **Speaker "Tom Wambsgans" vs "Emil"** in PQ-CL #7: the record's label and the names used by participants differ.
- **The 4 December numbers** "1,500" / "1450" vs the specified 1,556 B: the call's figures were approximate; the spec
  differs. "Almost 2x faster" and "50% improvement" describe the same option.
- **Key-generation times** given by Tom Wambsgans differ by a factor of about five between statements.
- **Epoch 505600 = 2027-01-26 14:40:23 UTC** is our arithmetic with a genesis time not checked against a local file.
- **pq-devnet-2 date**: forkcast says 8 Dec (Tuesday); the PQ-CL #7 machine summary says "Tuesday, December 9" (8 Dec
  2026 is the Tuesday). The P2P #12 machine summary also misdates the PQ-CL call as "Friday, December 5" (it was
  Friday 4 Dec) and adds "~12.8 MB" per slot, a number not said on the call.
- **EIP numbers** 8456 and 1930 for the PFI'd opcodes come only from the ACDE #250 machine summary.
- **The 3 December WOOF follow-up call** and its technique decision: no record in pm.
- **Which curve Ed25519 status matters**: Ethereum's CL uses secp256k1 identities per the book (Chapter 17); Ed25519
  appears only as libp2p's default, so Valsorda's Ed25519 remark does not apply to Ethereum identities directly.
