# #node-requirements

Eth R&D Discord, category: Cross-layer. Source: github.com/ethereum/eth-rnd-archive.


### 2025-01-17

**kevaundray** 17:42
👋

**kevaundray** 17:42
Message on bandwidth requirements is here: https://discord.com/channels/595666850260713488/745077610685661265/1329866893791592481

**kevaundray** 17:43
Bandwidth for validators: https://hackmd.io/@kevaundray/S1AjGt241x
Hardware requirements for validators: https://hackmd.io/@kevaundray/S1hUQuV4Jx

**kevaundray** 17:51
Full node hardware requirements

**kevaundray** 18:28
Full node bandwidth requirements

**kevaundray** 19:17
Links in informational EIP


### 2025-01-18

**01ahmad** 00:55
hey <@427491045308235776> 👋

**01ahmad** 00:55
I left you a dm earlier though wanted to drop a line in here to say hi and also check in on how to get involved/help out with this effort. 

I'll start by reviewing all of the existing docs and threads tho am open to hop on a zoom call (etc) to discuss more 🫡


### 2025-01-20

**kevaundray** 14:04
Hey 👋 

Help is very appreciated -- looking over the current documents and providing feedback would be great!

**01ahmad** 16:01
Sounds good <@427491045308235776> - I left a few comments mostly surrounding my lack of understanding as to why more precise and practical data samples aren't being used. 

Of course I'm likely missing some context around all of this since I'm pretty new or late to the game. Thinking this could be related to security or maybe getting users to opt-in concerns though I personally would love to see something like real-time tracking similar to (and perhaps in addition to) the client diversity reporting.

**01ahmad** 16:07
Definitely down to discuss more to get a better understanding of the goals and non-goals here.

**kevaundray** 16:54
More precise and practical data samples


### 2025-01-26

**kevaundray** 22:44
draft EIP is here: <https://github.com/ethereum/EIPs/pull/9270>

Made quite a few changes given the feedback and removed most of the links. 

It does not make mention to FOCIL, however it talks about the ability of a block builder to specify the number of blobs and or gas limit for the block to account for bandwidth constraints which is not currently implemented.


### 2025-01-29

**kevaundray** 19:32
Max blobs flag


### 2025-01-31

**peronosphora** 16:38
Hello <@427491045308235776>, sorry for not knowing the etiquette around here yet. If somebody wants to comment on your EIP, is there a requirement that needs to be met first before doing so?

**kevaundray** 16:52
Hey peronosphora 👋 , no worries — you only need a GitHub account and you can make comments/suggestions etc


### 2025-02-05

**alextes** 19:02
<@427491045308235776> I have a question I’d like to DM you. Sent a friend request.


### 2025-06-13

**abrahem_79** 04:51
<:eth2:595693639913570305>


### 2025-09-01

**greystroke** 03:13
Any information on the node hardware & bandwidth requirements for a post-Fusaka supernode?


### 2025-10-10

**tobiwo** 13:05
This provides some good information: https://ethpandaops.io/posts/fusaka-bandwidth-estimation/


### 2026-01-20

**sky.cactus** 04:24
Are networking charts CL only, or do they include El?  Disk charts obviously are CL only because EL is orders of magnitude more than chart shows, but unclear for the networking charts.  For networking purposes, is the CL and El assumed to be on the same host in all tests?

**stefa2k.eth** 11:32
<@798785877815459891>  <@301186049323958275> 

With StereumLabs we run EL and CL on separate VMs, so EL and CL traffic is explicitly visible and measurable (incl. cross-client communication, different network interfaces in our runs).
We’re running all client combinations (currently 36 EC/CC pairs), which lets us observe bandwidth, disk and resource behavior across releases and configs, both for classic full nodes and supernode setups.
The goal isn’t to recommend clients, but to make the actual requirements and trade-offs measurable instead of theoretical.
If you want to poke around yourselves, there’s a free tier available and documentation around metrics and dashboards. Happy to clarify details here as well.

Links:
- https://stereumlabs.com/
- Docs: https://docs.stereumlabs.com/


### 2026-06-30

**minage_17933** 23:52
[attachment: image.jpeg]
[attachment: image.jpeg]

