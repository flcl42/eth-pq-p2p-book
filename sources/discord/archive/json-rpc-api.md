# #json-rpc-api

Eth R&D Discord, category: Execution Layer. Source: github.com/ethereum/eth-rnd-archive.


### 2021-01-27

**sky.cactus** 16:29
Should this EIP be pushed through the EIP process?  https://eips.ethereum.org/EIPS/eip-1474

**sky.cactus** 16:29
It has been stagnant for a while I believe.

**tkstanczak** 16:47
I think it will be updated soon and we can use it for the current process?

**tkstanczak** 16:47
Or you prefer to separate them?

**tkstanczak** 16:47
Or simply move the process into the stage at which is in Draft?

**tkstanczak** 16:47
https://github.com/ethereum-oasis/eth1.x-JSON-RPC-API-standard

**tkstanczak** 16:48
can we pin the OASIS link?

**sky.cactus** 17:37
I'm not a huge fan of doing a huge amount of rapid iteration of formalizing existing specifications in EIPs.

**sky.cactus** 17:38
I would *rather* see us start and iterate somewhere else that is a bit easier to iterate and then once it is all done use the EIP process to introduce changes going forward.

**sky.cactus** 17:38
Kind of like how the yellowpaper was the initial spec for Ethereum, and then changes went through the EIP process.

**sky.cactus** 17:39
We didn't try to spec out all of Ethereum in EIPs up front.  Same with ETH2.

**mysticryuujin** 19:44
I'd love it if *something* could be done about `debug_traceTransaction` and how ridiculous it can get in size...compression? idk but it's nearly impossible to trace some transactions because they're so large...

Case in point: `0xd80a10106f2a8fb76cf6db6b9f7a64f08257b4952c94c888e1ac41ceb80733c9` will pretty much cause any Geth or Turbo-Geth instance to crash and burn. Nethermind has a timeout to protect it at least. But even Nethermind can't return debugs over 2GB.

**lightclient** 19:46
<@!372731338031366165> would pagination of responses help?

**mysticryuujin** 19:49
Maybe? Geth and TG's rpcdaemon are killed by the OS from OOM before they even generate a reply

**mysticryuujin** 19:49
If the reply was chunked and streamed back during processing to reduce the memory footprint, maybe, but that does nothing for the total size of the reply

**lightclient** 19:51
ah okay got it

**tkstanczak** 20:28
you can include the optional parameters that disable the stack and memory tracing

**_shemnon** 20:31
What <@!489256758989029405> said,  The bloat in debug transaction comes from the duplication of unchanged stack and memory across each VM invocation.  Parity's format only puts the changes in each VM trace line, for example.

**tkstanczak** 20:33
hi <@!485238712415027221>

**samajammin** 20:33
👋 hey folks

**samajammin** 20:33
Appreciate any input re: documenting the JSON-RPC API: https://github.com/ethereum-oasis/eth1.x-JSON-RPC-API-standard/issues/8

**samajammin** 20:34
The short gist is: we've gotten a lot of feedback that the current eth.wiki page is suboptimal & my team (ethereum.org) is looking to help make improvements


### 2021-01-29

**vorot93** 15:21
at this point I'm highly against standardizing JSONRPC - I believe we should focus on making a new gRPC-based API instead

**vorot93** 15:21
I'm working on one as we speak

**pipermerriam** 18:39
<@!329594653097721856> I think you'll have a very difficult time deposing JSON-RPC.  It's a very widely adopted standard at this stage being used by pretty much any piece of software that interacts with the chain, with tons of well established client libraries that have broad adoption.

**vorot93** 19:56
Doesn't mean we shouldn't try

**pipermerriam** 19:57
Do you have an "elevator pitch" for why gRPC-based API would be better?

**pipermerriam** 19:58
It seems like a marginal improvement to an API that seems to do it's job adequately but that's not based on any firm definition of what you're proposing.

**jgm** 20:01
May be worth pointing out that the same conversation was had for the ETH2 API a few months back, and even with no pre-existing tools or similar GRPC lost out to a REST-based API (to be fair, JSON-RPC was not accepted either).  Some reasons included the simplicity of having an API that connected easily for every programming language, availability to use from directly in a web browser,  requests and results easy to pass around in text-based messages, and familiarity of both implementers and users with the general methods to build and use such an API.

**raulj** 20:02
Adding on to that as a proponent of gRPC for ETH2, we are still able to use gRPC to its full capability in our client while being able to transcode it into JSON normally to align with the REST API standard

**raulj** 20:03
So to interact with our software, you can use the REST API standard for eth2 or use gRPC with all the protobuf jazz

**raulj** 20:03
but REST was the decided standard


### 2021-01-30

**vorot93** 00:19
For one, autogen being available for just about any language out there. By contrast, I found working with existing web3 libs terrible.

**vorot93** 00:20
You can use gRPC from web browser today, there are clients out there.

**sky.cactus** 02:23
You can make a gRPC call directly from an address bar or browser debugger edit-and-send feature?

**raulj** 02:42
Grpc web is still not great for production. The best way is to use a grpc gateway to transcode to a json api

**raulj** 02:42
<@329594653097721856>

**paulhauner** 05:03
Cross-language support was another big issue for Eth2 APIs. gRPC is great if you’re in Go, but the experience lessens as you diverge from langs used by Google. Rust was very average back in 2019. 

On the other hand, JSON parsers and HTTP impls are a likely contender for the most prolific and widely used libraries ever.

**vorot93** 18:08
You can't make POST requests from address bar either

**vorot93** 18:08
Did you use Tonic, Tokio's gRPC implementation?

**raulj** 22:14
<@329594653097721856> we had this long discussion for eth2 and decided that grpc should be an implementation detail and not enshrined in the api standard. Since you can transcode grpc to json easily with a gateway, it becomes a client implementation choice and not a standard for everyone

**raulj** 22:14
And that ended up being a wise decision

**raulj** 22:14
We get to use grpc 100% while other teams can choose to do whatever suits them best, while keeping a json REST standard

**tkstanczak** 22:23
<@!329594653097721856> do you think you can provide the transcoder guildelines and some standardization how gRPC can coexist with JSON RPC and what the best route for existing clients and libs would be?


### 2021-01-31

**sky.cactus** 00:30
True, but you can use built in browser tools (edit and resend in network tab) to do it.  You can also use something like curl for one-off testing or data gathering.

**tkstanczak** 12:52
Please add any spec known to you here: https://github.com/ethereum-oasis/eth1.x-JSON-RPC-API-standard/issues/4

**vorot93** 16:33
With transcoder you still pay the price of having to manually implement JSONRPC server.

**vorot93** 16:34
The best route is to bury JSONRPC and write the API spec in gRPC protobuf


### 2021-02-02

**tkstanczak** 17:01
Topic: ETH 1.x JSON RPC API Standard Meetings
Date: Jan 27, 2021 01:57 PM London

Meeting Recording:
https://zoom.us/rec/share/3H4tbt-nA4WqoNHrOtcDO3mxluFhl1YBLHZOKfbZgFfLO1siBhgy8Pd4NwZV4Xq2.SONIP1WGguBZtEe1


### 2021-02-03

**holiman** 12:11
Regarding GPRC vs JSON vs REST: Peter chimed in here: https://github.com/ethereum/eth2.0-specs/issues/1012#issuecomment-489660765 , and I chimed in here: https://github.com/ethereum/eth2.0-specs/issues/1012#issuecomment-489682674 . Throwing out json-rpc in favour of gPRC doesn't make any sense at all, IMO, it's just changing the wireformat. However, throwing out a peer-to-peer-dialogue-protocol (jsonrpc/grpc) in favour of a client-server protocol (rest) _would_ make sense

**vorot93** 19:25
gRPC has codegen in many languages, JSONRPC does not

**vorot93** 19:26
Both REST and JSONRPC mean huge JSON overhead that I saw while profiling Sentry, gRPC does not.


### 2021-02-04

**superfreek** 01:28
OpenRPC has language generators for JSON-RPC

**superfreek** 01:33
if perf is an issue you can cut down on overhead with things like messagepack.

**superfreek** 01:33
but by-position vs by-name already cuts down on a lot over the wire

**vorot93** 03:08
so with messagepack we eliminate readability argument

**vorot93** 03:08
it does not for Rust, not a modern, working one at least

**vorot93** 03:08
by contrast, Tokio project maintains its own gRPC implementation

**vorot93** 03:09
most importantly, we at turbo-geth have been extremely successful at breaking up the client into microservices connected through gRPC, so some positive experience right there

**superfreek** 03:23
it has a rust generator, if there’s any bugs could you submit an issue?

**vorot93** 03:54
last I looked it was a JS script that manually wrote out Rust code. Not only this is wrong - all Rust code should be generated using Rust macros - but it is also horribly outdated, outputting sync I/O code.

**vorot93** 03:55
so, in a sense, this generator is one giant bug and should be rewritten from scratch

**vorot93** 03:56
I did set out to do it half a year ago, but OE and later turbo-geth consumed my resources completely

**sky.cactus** 03:57
> all Rust code should be generated using Rust macros
Why?

**vorot93** 03:57
Because it's how it should be done

**sky.cactus** 03:57
That feels overly prescriptive to me.

**vorot93** 03:57
do you write Rust?

**sky.cactus** 03:57
I do not, which is why I wan to better understand the advantages of using Rust macros here.

**vorot93** 03:58
because Rust macros are part of Rust for starters

**vorot93** 03:58
Cargo integrates with them

**vorot93** 03:58
so if you edit the macro, it will autogen everything for you

**sky.cactus** 03:59
There is certainly something to be said for not needing multiple toolsets.  I definitely hate it when people write native code for node and then require Python and C++ build tools in order to install a JS dependency.

**vorot93** 03:59
I don't think I have seen ***anyone*** generate Rust code using external tooling

**vorot93** 04:00
(well, except for OpenRPC)

**vorot93** 04:00
and I've been writing Rust for full 5 years now

**sky.cactus** 04:00
If you already have a tool that does 90% of the work, it may make more sense (from a maintainability standpoint) to just add a Rust output to that code rather than rewriting (and maintaining) the whole tool in another language.

**vorot93** 04:01
no

**sky.cactus** 04:01
I don't know if this is the case for OpenRPC or not, but I can totally imaging that making the most sense (one tool to output to 5 languages, rather than 5 tools).

**vorot93** 04:01
again, no

**vorot93** 04:02
I'm not adding node to the build requirements of my openrpc-dependent lib if I ever get to write one

**vorot93** 04:02
we have cargo, it handles everything

**vorot93** 04:03
most importantly, build scripts

**sky.cactus** 04:03
I think the hope would be that the wire protocol specification would live in a repository somewhere and spit out modules for each of the targeted languages.  So you would just pull down a Rust dependency (via cargo), you wouldn't (ideally) need to have the generator as part of your code.

**vorot93** 04:03
we do make exception for cmake and autotools, for C dependencies, but slowly weed them out as the Rust ecosystem matures

**sky.cactus** 04:04
I generally agree with you that having multiple build systems for a single project is a pain and I similarly discourage it.

**vorot93** 04:05
again, to me personally, OpenRPC is in the wrong era - it should have been 10 years ago

**vorot93** 04:05
today we have gRPC

**sky.cactus** 04:06
I don't think the era of easy-for-humans wire protocols is over, or likely to be over anytime soon.

**vorot93** 04:06
and REST should do just that - rest in peace

who even thought it was a good idea to mix HTTP internals with business logic, anyway?

**sky.cactus** 04:06
I think there is space for both easy-for-humans and easy-for-computers and space-conserving all to live side by side (right tool for the job).

**vorot93** 04:07
gah

**vorot93** 04:07
I think we just need Postman for gRPC

**superfreek** 04:13
JSON-RPC isn’t going away, the entire ecosystem is built on it. OpenRPC is a specification that gets us modern tooling for JSON-RPC, improving what’s already there.

**vorot93** 04:16
eth1 isn't going away, the entire ecosystem is built on it. eth1x is a project that gets us scalability upgrade for eth1, improving what's already there.

extending your logic: why bother with eth2 then?

**vorot93** 04:19
and FWIW, "ecosystem" is using Infura, not real clients, so the point is mostly moot anyway

**superfreek** 04:35
I don’t think eth2 should break userland either fwiw

**superfreek** 04:35
to help with the upgrade path

**holiman** 06:31
<@329594653097721856> you're just hammering on how great grpc is, and how bad everything else is. What about the points raised be Peter and me?

The encoding overhead is tiny, compared to all the actual work the node performs to answer the query and process blocks.

**belfordz** 06:38
<@!329594653097721856> FWIW, the intent was never to provide *THE* rust client generator, but rather to provide something that works within a grander abstraction, allowing for multi language (including documentation and other generated artifacts) generation. 

I really hope that someone will put in the time to make a rust macro based generator. Until then, rust users can use the node cli to generate rust clients. In fact, if you are willing, we have an open collective that I've donated to already, and would be happy to award a bounty for such a rust client.

**sky.cactus** 06:46
Did ETH2 end up going with REST in the end (from that issue, it looks like it)?

**sky.cactus** 06:48
The arguments made by Peter and Martin in that thread are basically much more elquent versions of my argument.  REST over HTTP has incredibly broad tooling support and human readability (when the query/response are something like JSON or query string).

**sky.cactus** 06:49
I really liked the statements about things like infrastructure components (edge servers/services, pipelining services, reverse proxies, TOR, etc.) all supporting REST *extremely* well (zero integration work).

**holiman** 07:50
... And in that context -- pursuing 50 or even let's say 100% improvements in the encoding-step, is really nothing compared to if you can let the surrounding infrastructure handle 99% of all the load.

**vorot93** 08:52
yeah, why bother when everyone uses Infura, right?

**sky.cactus** 08:54
In a past life, a common meme at the office was that engineers are far more expensive than hardware.

**jgm** 09:32
Yes.  Very roughly summarising, proponents of gRPC (of which I was one) preferred the compactness of the format, the low overhead, and the strong typing (bytes are bytes, integers are integers, etc.).  Proponents of REST preferred the simplicity of human-legible input and output, the statelessness, and the additional features that came from existing infrastructure (caches, reverse proxies, etc.).  We ended up with the position that if this the interactions were designed for pure computer-to-computer interaction then the benefits of gRPC may have swung it, but given that users would be directly involved in crafting, sending and receiving requests and responses the friendliness of REST won out.

Is it inefficient compared to gRPC?  Yes, but not noticeably in terms of overall work involved.  Are there potential confusions by having only a single number type, and one with limitations at that?  Yes, but that was addressed by defining standards for the information.

Ultimately there is no single correct choice (although there can, of course, be incorrect choices).  And having written a few tools that use the API I have to say that it does its job in easing interaction with the chain data.

**vorot93** 09:49
It's easier to keep small typed snippet of code than manage huge Postman collections.


### 2021-02-05

**0x6e69636f** 11:58
From a docOps perspective, it's far easier for me when I work on ETH2 REST API than on the ETH1 JSON-RPC one...
ETH1 API is now 6yo and we learned how to deal with it without a clear spec, most of the tools now know how to get around the few issues and the libraries are stable... and ETH2 is coming with a REST API that we document and spec using OpenAPI 3.
Is it worth putting a lot of energy in a spec for RPC?
Shouldn’t we spec a REST API for ETH1 instead?
That would make it consistent with ETH2 so that when ETH1 and ETH2 will work together (I don’t know, in the sharding phase for example), it will help to have a unified interface? And even if they don’t work together, it would enable devs and users to only handle one kind of API.
The effort required to update spec and all RPC implementations is probably close to implementing the same endpoint using REST.
The effort required to update client applications would also be optional and would minimize the impact of the spec as apps could continue to use the current JSON-RPC API if it’s enough for them. They could switch to the REST/OpenAPI as needed, later.
The effort required for new client projects would be smaller if they directly implement REST/OpenAPI because it is easier than JSON-RPC. 
We already did this when we implemented GraphQL, same sources, different APIs, “just” an overlay change in the code. Having a REST api alongside RPC (for backward compatibility of course) would not be a very different effort on the node developers side and would prepare for the future, give more choice to users, help using well known and user friendly documentation and code generation tools… and it would make my days a lot better I admit 😉

**jgm** 12:20
For what it's worth, JSON-RPC has always felt to me like the worst of all worlds.

One thing I'm not sure is present for any ETH1 API proposal is a list of the requirements.  We spent more time going back and forth on them than picking the particular transport/protocol.


### 2021-02-08

**th4s_** 08:44
Hi, I just saw that the next meeting is scheduled for 10th of February. Are these meetings public? Can I attend (just listening)?


### 2021-02-09

**sky.cactus** 06:37
Are people in Asia/Pacific allowed to attend the EU/East Coast meeting?  😬  22:00 is way easier for me than 06:00.

**tkstanczak** 16:14
yes, of course, you can attend both 🙂

**tkstanczak** 16:15
<@!532525420264947714> please DM me with your email address so I can add you

**tkstanczak** 16:20
https://github.com/ethereum-oasis/eth1.x-JSON-RPC-API-standard/issues/9

**tkstanczak** 16:20
Please have a look at the new resource in GitHub issues

**tkstanczak** 16:20
And there is also the previous recording available in the repo README

**tkstanczak** 16:23
which timezone are you in Micah?

**sky.cactus** 16:23
00:30 right now.  Singapore/Hong Kong

**tkstanczak** 16:23
+8

**tkstanczak** 16:23
maybe I should book for midnight UTC?

**tkstanczak** 16:23
not sure why I picked 10pm hmmm

**tkstanczak** 16:24
I needed Australia, Asia and PST and I chose 10pm which seems wrong now

**tkstanczak** 16:24
shall we move it?

**tkstanczak** 16:24
or maybe 2am UTC?

**sky.cactus** 16:59
Personally, I can make the EU/East Coast meeting, so don't reschedule anything on my behalf.

**sky.cactus** 16:59
Unless you were *hoping* that I wouldn't show up to the EU/US one.  😉


### 2021-02-10

**patricio.palladino** 13:54
Hey <@!489256758989029405>, can you send me an invite? thanks

**tkstanczak** 13:54
The second meeting is split in two, with two different timezones (2pm UTC, 10pm UTC).
I will ensure that the knowledge flows from one timezone to the other.

Please visit the OASIS GitHub page ahead of the meeting and review links and comments and add your own:
https://github.com/ethereum-oasis/eth1.x-JSON-RPC-API-standard/issues/9

Best,
Tomasz


Tomasz Stańczak is inviting you to a scheduled Zoom meeting.

Join Zoom Meeting
https://zoom.us/j/92183904667?pwd=YTlUNCtxbnNRbHdZelJzbjlyQlVFdz09

Meeting ID: 921 8390 4667
Passcode: 818259
One tap mobile
+19294362866,,92183904667#,,,,*818259# US (New York)
+12532158782,,92183904667#,,,,*818259# US (Tacoma)

Dial by your location
        +1 929 436 2866 US (New York)
        +1 253 215 8782 US (Tacoma)
        +1 301 715 8592 US (Washington DC)
        +1 312 626 6799 US (Chicago)
        +1 346 248 7799 US (Houston)
        +1 669 900 6833 US (San Jose)
Meeting ID: 921 8390 4667
Passcode: 818259
Find your local number: https://zoom.us/u/abWg8sPrUQ

**patricio.palladino** 13:55
thanks!

**sky.cactus** 13:56
Does anyone actually use the phone dial in systems?

**tkstanczak** 14:47
https://github.com/ethereum-oasis/eth1.x-JSON-RPC-API-standard/issues

**tkstanczak** 14:47
Thanks everyone for participation and please have a look at the open issues and whether there is an area that you would like to lead.

**belfordz** 14:47
ty and great work getting all this together

**tkstanczak** 14:48
ty

**tkstanczak** 14:49
<@!329594653097721856>, would you like me to help with Ethereum PMs and OASIS to kick start the gRPC effort?
https://github.com/ethereum-oasis/eth1.x-JSON-RPC-API-standard/issues/15

**vorot93** 15:59
<@!489256758989029405> sure, why not?

**vorot93** 16:00
I suppose it all starts with a sketch of the desired protobuf API?

**vorot93** 16:01
prototype will manifest itself as the gRPC `rpcdaemon` for turbo-geth

**tkstanczak** 16:56
sounds great

**tkstanczak** 16:57
<@!552133098075193354> <@!642887713246150666> <@!301186049323958275> are you the best people to open a new EIP for Artem for the gRPC spec?

**sky.cactus** 16:59
Just file a PR to create a new file in the EIPs directory following the template found here: https://raw.githubusercontent.com/ethereum/EIPs/master/eip-template.md

**sky.cactus** 16:59
You can read <https://eips.ethereum.org/EIPS/eip-1> for more details on the process.

**sky.cactus** 17:00
It would be Standards Track, Interface

**tkstanczak** 21:50
Notes from the 2pm UTC call: https://gist.github.com/skmgoldin/b455a6315949c9fe5b715c1e437e2583

**tkstanczak** 21:56
Tomasz Stańczak is inviting you to a scheduled Zoom meeting.

Topic: ETH 1. JSON RPC Standard Meeting 2 (Asia / Pacific Edition)
Time: Feb 10, 2021 10:00 PM London

Join Zoom Meeting
https://zoom.us/j/94676124616?pwd=UjFXdXNpZHVTaWhra0lLdXhaZXoxQT09

Meeting ID: 946 7612 4616
Passcode: 339803
One tap mobile
+13126266799,,94676124616#,,,,*339803# US (Chicago)
+13462487799,,94676124616#,,,,*339803# US (Houston)

Dial by your location
        +1 312 626 6799 US (Chicago)
        +1 346 248 7799 US (Houston)
        +1 669 900 6833 US (San Jose)
        +1 929 436 2866 US (New York)
        +1 253 215 8782 US (Tacoma)
        +1 301 715 8592 US (Washington DC)
Meeting ID: 946 7612 4616
Passcode: 339803
Find your local number: https://zoom.us/u/ado5rA5Ob7

**tkstanczak** 22:51
https://github.com/ethereum-oasis/eth1.x-JSON-RPC-API-standard/issues/17

**tkstanczak** 22:52
Hi <@!642887713246150666>, I have heard that the Cat Herders would like to organize a Peep an EIP session on EIP-1474 (JSON Standardization). Please have a look at the link below. This would be great to organize The sooner, the bettter.

**tkstanczak** 22:54
There has been a consistent ask for tooling support for the new spec. There is a suggestion to run Open RPC effort to match any spec created so that everyone can get familiarised with it and provide feedback. The outcome of our calls may be the spec in the EIP format (EIP-1474 extension), an Open RPC spec and the ethereum.org hosted spec.

**tkstanczak** 22:54
https://github.com/ethereum-oasis/eth1.x-JSON-RPC-API-standard/issues/16


### 2021-02-11

**poojaranjan** 01:02
Hi <@!489256758989029405> , yes we're planning to have the author(s), (at least one) client implementer & if possible someone from user (wallet). Targeting it for early to mid March. Thanks for creating the issue, we will keep updating it as we receive confirmation.

**juanblanco** 09:49
Hi has anyone started that list of rpc methods to nominate usage?

**juanblanco** 09:50
Once done we can share it widely so people can validate their usage too

**juanblanco** 09:50
Rergarding Tracing and trace filter.. one of the most common usages are:

**juanblanco** 09:51
Discovery of all transfers / received of Ether (including smartcontracts)

**juanblanco** 09:51
Internal smart contract calls

**juanblanco** 09:53
As an example this is a pain point for BTC Payserver (accounts transfers / receivable) surely should not be a requirement to index this

**eaoe** 11:41
does anyone know how to capture a smart contracts function call outputs using web3j

**th4s_** 13:48
Hi, I just published this  https://crates.io/crates/ethane if anyone is interested. Web3 in rust without async runtime. Not all namespaces supported yet. 🙂

**tkstanczak** 17:59
<@!187490121698770945> would you like to reach out to the guys from ethereum.org?: https://github.com/ethereum-oasis/eth1.x-JSON-RPC-API-standard/issues/8

**tkstanczak** 18:00
oh, you already have


### 2021-02-14

**tkstanczak** 22:05
<@!382487564755402762>, who do you think would be best to run the users survey on JSON RPC?


### 2021-02-15

**juanblanco** 07:25
<@!489256758989029405> For communication my guess Hudson with Vitalik nodge will be the best, this way it can reach out the most people. Although it will be good to have something preliminary so it is easier to identify the ones that are in debate. I believe Hudson started something like this a while ago with Bob

**tkstanczak** 12:46
Do you think you can write a survey and then use guys like Tim Beiko, Hudson and other to advertise? You know best the kind of wuestions to ask as you work closest to dApp devs

**tkstanczak** 12:46
What do you think?

**0x6e69636f** 15:03
I think this would be a good idea, maximum audience.

**timbeiko** 16:38
Happy to share 👍


### 2021-02-17

**juanblanco** 12:10
<@!489256758989029405> sorry i missed this, yes it could be started, but i guess we might want to add specific clients apis

**juanblanco** 12:11
or the eea ones (<@552133098075193354> ?)

**juanblanco** 12:12
any ideas how to make this a collaboration solution for everyone

**juanblanco** 12:15
anything better than google forms ?

**juanblanco** 12:50
ok it looks like https://surveyjs.io/create-survey

**juanblanco** 12:50
can be the easiest option, although it needs a license

**juanblanco** 14:39
https://ethereum.limesurvey.net/survey/index/action/previewquestion/sid/399941/gid/1/qid/1

**juanblanco** 14:40
ok limesurvey.. seems ok and i guess only £50

**juanblanco** 14:40
Thoughts?


### 2021-02-18

**juanblanco** 09:11
oh the link is authenticated (realised this morning)

**juanblanco** 09:12
[attachment: unknown.png]

**juanblanco** 09:12
This is how it looks


### 2021-02-19

**tkstanczak** 14:18
this looks great

**tkstanczak** 14:38
do you also want to ask open questions so people can say what they care about on JSON RPC side?


### 2021-02-24

**tkstanczak** 13:57
Hi,

Please note that there will be two editions of this meeting for different timezones.
Visit the link below for more information and the agenda:

https://github.com/ethereum-oasis/eth1.x-JSON-RPC-API-standard/issues/20

Best,
Tomasz

Join Zoom Meeting
https://zoom.us/j/97379916322?pwd=ZUhSTHVSZVlVaFRVNHpRTnJBdWdDZz09

Meeting ID: 973 7991 6322
Passcode: 310788
One tap mobile
+13126266799,,97379916322#,,,,*310788# US (Chicago)
+13462487799,,97379916322#,,,,*310788# US (Houston)

Dial by your location
        +1 312 626 6799 US (Chicago)
        +1 346 248 7799 US (Houston)
        +1 669 900 6833 US (San Jose)
        +1 929 436 2866 US (New York)
        +1 253 215 8782 US (Tacoma)
        +1 301 715 8592 US (Washington DC)
Meeting ID: 973 7991 6322
Passcode: 310788
Find your local number: https://zoom.us/u/abopKSU58V

**0x6e69636f** 14:52
<@!489256758989029405> could you remind me where the gRPC discussion takes place on discord... can't find it... thanks!

**tkstanczak** 20:12
https://discord.com/channels/595666850260713488/804019759934078987/809105806599127080

**tkstanczak** 20:12
Maybe I was not clear enough -> this discussion can be started. Would you like me to arrange the channel on it?

**tkstanczak** 20:12
or is it still small enough to keep discussing here?

**tkstanczak** 20:14
I believe that being an ardent advocate of gRPC Artem will be willing to lead the process. I will be happy to help you do it or potentially bring gRPC back to life in the future JSON RPC calls after we solve the current problems.

**tkstanczak** 22:00
Tomasz Stańczak is inviting you to a scheduled Zoom meeting.

Topic: ETH 1.x JSON RPC API Standard Meeting 3 (Asia / Pacific Edition)
Time: Feb 24, 2021 10:00 PM London

Join Zoom Meeting
https://zoom.us/j/94202302477?pwd=T1RuWkJIM21nM3dxellHT25BSXJXZz09

Meeting ID: 942 0230 2477
Passcode: 857836
One tap mobile
+19294362866,,94202302477#,,,,*857836# US (New York)
+12532158782,,94202302477#,,,,*857836# US (Tacoma)

Dial by your location
        +1 929 436 2866 US (New York)
        +1 253 215 8782 US (Tacoma)
        +1 301 715 8592 US (Washington DC)
        +1 312 626 6799 US (Chicago)
        +1 346 248 7799 US (Houston)
        +1 669 900 6833 US (San Jose)
Meeting ID: 942 0230 2477
Passcode: 857836
Find your local number: https://zoom.us/u/a3LhBbV4F

**ryanleeschneider** 22:55
Carrying over the discussion from the call here, sounds like the earlier call proposed using `eth_call` as an example to write a spec for, our "counter proposal" is to write specs for `eth_getTransactionByHash` and `eth_blockNumber` for a couple reasons:

- some `eth_call` implementations have extra params (e.g. geth's overrides) that are probably a bit too much to tackle for a first method.
- edit: `eth_call`  returns a single `DATA` value or an error we might want practice returning more complex objects
- `eth_getTransactionByHash` (and related tx RPCs) will be changing for Berlin and EIP-2718/-2930 so it'd be good to get clients in alignment on those changes sooner rather than later.
- `eth_blockNumber` looks simple on the surface but introduces a lot of complexity how it responds when the node is fast syncing vs. archive syncing so might be a good example to help us determine what level of detail these specs should go into on expected behavior 

I'm definitely willing to help spend some cycles on the specs for these but would probably benefit from someone else starting the process since I need to come up to speed with OpenRPC.

**tkstanczak** 23:04
<@!301186049323958275> / what would be the best way to start two separate EIPs for these two methods -> eth_blockNumber, eth_getTransactionByHash

**ryanleeschneider** 23:22
Alongside the EIPs maybe we should setup a shared "sandbox" repo where we can iterate on the openrpc specs for these methods?  Not sure if we have a good place to house something like that already?


### 2021-02-25

**sky.cactus** 03:53
Your first reason is explicitly the reason I like `eth_call` as the example, it will force us to deal with cross-client inconsistencies and thus allow us to show the full path.  Your argument that `eth_getTransactionByHash` is changing soon is also compelling, as that is another piece that I think we need to exercise in our "example".

**sky.cactus** 03:54
Just create a new file in https://github.com/ethereum/EIPs/tree/master/EIPS that follows the instructions in https://raw.githubusercontent.com/ethereum/EIPs/master/eip-template.md.  Though, I still weakly argue that we should start with defining *current* behavior across all clients in the eth1.0-specs repository and then create an EIP that proposes a *change* to that.

**sky.cactus** 03:55
eth1.0-specs I think is a good place.  We'll need <@!187490121698770945> to carve out a folder for us to put JSON-RPC specs in if we want to go that route, and perhaps name some people with merge rights so we don't get blocked on James being the only one who can merge.  🙂

**samajammin** 04:50
Hey <@!489256758989029405> <@!187490121698770945> - let me know if it'd be helpful for me to join the next call. If so, much appreciated if you could send me a calendar invite (sam.richards@ethereum.org).

Quick update on our end, we do have a PR up add the api docs to ethereum.org: https://github.com/ethereum/ethereum-org-website/pull/2352
We welcome input on this. If anything, the thought here is to provide a short term improvement over the current eth.wiki page.

**0x6e69636f** 07:41
No that's fine, thanks! I thought there was already some ongoing discussion about it, but I agree that we can totally handle that here.

**tjayrush** 14:16
If I wanted to try to invite a few "Node-as-a-service" folks (assuming I can find contact info), would this channel be the right place to point them if they wanted to get involved?

**sky.cactus** 14:19
Probably a good place to start at the least.  🙂

**sky.cactus** 14:19
Getting them on the calls would be another starting place.

**sky.cactus** 14:20
I think <@489256758989029405> is the maintainer of the call email list.

**ryanleeschneider** 15:59
Good point.  Maybe we try to do all three to start?  If we get stalled out on one for different reasons hopefully the other two can still make progress and the lessons learned from each can cross-apply quickly.

**juanblanco** 17:15
<@!489256758989029405> apologies I missed your reply and the call (the reminder when to spam)

**juanblanco** 17:16
yes It will be great to have open questions, i am truly no expert on that side

**juanblanco** 17:16
do we want to have a general comments question after they have selected all the apis they used?

**juanblanco** 17:18
we could also add a column to highlights how is this api super important ie.. eth_call... cannot live without it

**juanblanco** 17:18
now I need help!!

**juanblanco** 17:18
i want to get a formalised list of all the clients so

**juanblanco** 17:19
1 all can be compared (mainly the standard ones)

**juanblanco** 17:19
2 so we can add specific questions per each client

**juanblanco** 17:19
and specific usage

**juanblanco** 17:19
for example Quourom - EEA

**juanblanco** 17:20
OpenEthereum XX

**juanblanco** 17:20
Nethermind Marketplace

**juanblanco** 17:20
etc

**juanblanco** 17:20
(please tag me .. as I miss the notifications)

**juanblanco** 17:21
who is representing each client for the survey?


### 2021-03-10

**tkstanczak** 10:45
moving our call today to 17th of March because of Berlin Ropsten fork (probably some work required on most of the JSON RPC teams)

**tkstanczak** 10:45
also we did not progress much and I have a feeling that we will want to build sth together on 17th


### 2021-03-16

**poojaranjan** 18:25
An announcement: PEEPanEIP meeting for EIP-1474: Remote procedure call specification 
Guest: Erik Marks &  Marius Van Der Wijden
Date & Time: Mar 17, 2021 at 2:30 ET (~24 hrs)

**poojaranjan** 18:25
Join us for an overview of the proposal and Q&A with guests.


### 2021-03-17

**poojaranjan** 13:32
EIP-1474 RPC spec meeting in 5 hrs.

**tkstanczak** 13:52
https://github.com/ethereum/EIPs/pull/3410

**tkstanczak** 13:55
Join Zoom Meeting
https://zoom.us/j/99991413308?pwd=Mm90R21VMmZlOFAxVUMwNWJmNWZxUT09

Meeting ID: 999 9141 3308
Passcode: 264172
One tap mobile
+16699006833,,99991413308#,,,,*264172# US (San Jose)
+19294362866,,99991413308#,,,,*264172# US (New York)

Dial by your location
        +1 669 900 6833 US (San Jose)
        +1 929 436 2866 US (New York)
        +1 253 215 8782 US (Tacoma)
        +1 301 715 8592 US (Washington DC)
        +1 312 626 6799 US (Chicago)
        +1 346 248 7799 US (Houston)
Meeting ID: 999 9141 3308
Passcode: 264172
Find your local number: https://zoom.us/u/atG0dmJDs

**sky.cactus** 14:09
<@489256758989029405>
[attachment: unknown.png]

**poojaranjan** 18:02
PEEPanEIP meeting for EIP-1474 meeting in 30 mins.

**poojaranjan** 18:02
Join Zoom Meeting
https://us02web.zoom.us/j/88586901088?pwd=K21PcWtsOVZta2l3WDNnV0tQOGgxZz09

Meeting ID: 885 8690 1088
Passcode: 247851

**samajammin** 19:30
Hey folks - apologies but I won't be able to make the calls today.

Quick update, we published a JSON RPC API page on ethereum.org, largely gathered from the info on eth.wiki: https://ethereum.org/en/developers/docs/apis/json-rpc/

We view this as a rough v1 & have some ideas on how to improve it but we welcome any input on it! Feel free to ping me here or raise an issue on our Github. Happy to iterate on this quickly, even if this is just a temporary home for these docs.

**tkstanczak** 21:51
omasz Stańczak is inviting you to a scheduled Zoom meeting.

Join Zoom Meeting
https://zoom.us/j/93356807022?pwd=M2pYOENSQ0t6L25Qd3hvM1pDTTlRdz09

Meeting ID: 933 5680 7022
Passcode: 757091
One tap mobile
+12532158782,,93356807022#,,,,*757091# US (Tacoma)
+13017158592,,93356807022#,,,,*757091# US (Washington DC)

Dial by your location
        +1 253 215 8782 US (Tacoma)
        +1 301 715 8592 US (Washington DC)
        +1 312 626 6799 US (Chicago)
        +1 346 248 7799 US (Houston)
        +1 669 900 6833 US (San Jose)
        +1 929 436 2866 US (New York)
Meeting ID: 933 5680 7022
Passcode: 757091
Find your local number: https://zoom.us/u/abfYbfDghS

**tkstanczak** 21:51
the list of clients seems to be outdated


### 2021-03-18

**sky.cactus** 07:51
<@489256758989029405> You should fill out <https://github.com/ethereum/EIPs/pull/3410> relatively soon.  We have had problems in the past with people squatting EIP numbers so as editors we generally frown on people creating empty EIPs.  I think in this case you just wanted to get some links created ASAP, but I'm hesitant to give special consideration for you because I happen to know your motives.

**samajammin** 23:11
Thanks! Created an issue, will update ASAP https://github.com/ethereum/ethereum-org-website/issues/2687


### 2021-03-22

**poojaranjan** 13:46
Thanks <@!316669976130093056> <@!360491619402776577> <@!489256758989029405> and everyone who joined the PEEPanEIP to discuss EIP-1474: RPC specification. Recording available at https://www.youtube.com/watch?v=fxhXsg9g4nc&feature=youtu.be


### 2021-03-26

**ethereumdegen** 21:34
Hey so I spun up a full node and I was asking it for Event Logs and I have hard evidence that it was returning 0 events for segments of blocks that have multiple events

**ethereumdegen** 21:35
Mind you that this full node was totally synced

**ethereumdegen** 21:35
Oh yeah.. and the call never errored it just said there were 0 events

**ethereumdegen** 21:35
Infuriating !!!!

**ethereumdegen** 21:35
This was using open-ethereum

**ethereumdegen** 21:35
What can be done about this ? This is horrible design

**ethereumdegen** 21:36
Is there a spec where the api should error if it can't give you the correct logs ?

**ethereumdegen** 21:36
What types of nodes can or can't give those logs and why ?

**mariusvanderwijden** 21:44
All types of nodes can provide events. You need to specify _what kind_ of events you want to listen to.
You can _usually_ not just query for all types of events.
Regardless, this is the channel for future jso-rpc-api updates not for usage advice. 
If you're using OpenEthereum, I suggest asking in their discord

**ethereumdegen** 22:08
Well I am specifying the types of events. I'm wondering  if there's a spec in the ethereum protocol that states that If a node can't give the logs that there is a formal error code returned

**ethereumdegen** 22:08
Is there not such an error code. ?

**ethereumdegen** 22:08
If not - I suggest we make a future update to add that

**ethereumdegen** 22:08
👍

**ethereumdegen** 22:08
Like Error ### - unable to provide those event logs

**ethereumdegen** 22:09
There aren't enough error codes in the protocol or graceful types of failures. From what I'm experiencing ...

**ethereumdegen** 22:25
For example another huge annoyance : if I call get_logs using a web3 provider and it hits a cap (of like 1044 entries) I want it to throw an error/alarm at me saying that I'm not getting all of the logs that there actually are

**ethereumdegen** 22:26
Basically, scraping logs right now super duper sucks


### 2021-03-30

**miohtama** 18:12
At the moment I am not aware of a way to query logs in a robust paginated manner

**miohtama** 18:13
A wrote a web3.py example to use throttling to query all logs for a certain events here https://web3py.readthedocs.io/en/latest/examples.html#advanced-example-fetching-all-token-transfer-events

**miohtama** 18:13
If you find anything better please let me know

**miohtama** 18:14
Here is also one GoEthereum issue that might be a bit related https://github.com/ethereum/go-ethereum/issues/20426


### 2021-03-31

**tkstanczak** 12:56
omasz Stańczak is inviting you to a scheduled Zoom meeting.

Join Zoom Meeting
https://zoom.us/j/95992099556?pwd=TVlML0tta2tnM0VRYjlLeWZ5eFJXQT09

Meeting ID: 959 9209 9556
Passcode: 767690
One tap mobile
+16699006833,,95992099556#,,,,*767690# US (San Jose)
+19294362866,,95992099556#,,,,*767690# US (New York)

Dial by your location
        +1 669 900 6833 US (San Jose)
        +1 929 436 2866 US (New York)
        +1 253 215 8782 US (Tacoma)
        +1 301 715 8592 US (Washington DC)
        +1 312 626 6799 US (Chicago)
        +1 346 248 7799 US (Houston)
Meeting ID: 959 9209 9556
Passcode: 767690
Find your local number: https://zoom.us/u/a2pVVQqQn

**sky.cactus** 13:13
In an hour right?

**sky.cactus** 13:13
Or is my calendar wrong?

**sky.cactus** 13:15
Looks like my calendar was wrong, be there shortly.

**sky.cactus** 13:41
Sorry for being late, smooth meeting though!

**sky.cactus** 13:43
<@!187490121698770945> How can the JSON-RPC group get the ability to iterate inside the eth1.0-specs repository on the JSON-RPC spec?

**sky.cactus** 13:43
Perhaps one or two core members with merge rights or something initially, with some kind of merge bot in the future?

**superfreek** 21:11
<@!489256758989029405> we meeting now?

**tkstanczak** 23:57
eth_blockNumber
https://github.com/ethereum/EIPs/pull/3410/files

**tkstanczak** 23:57
we are moving our specs to this repository:

**tkstanczak** 23:57
https://github.com/ethereum/eth1.0-specs

**tkstanczak** 23:59
<@!187490121698770945> would you be able to setup Write access for a representant of each team: Besu, Geth, Nethermind, OpenEthereum, TurboGeth and a few more that can be interested: Alchemy, ethers.js, Infura, Metamask, Truffle


### 2021-04-01

**mariusvanderwijden** 08:15
<@!489256758989029405> Sorry I missed the calls yesterday. Do you have a recording or short summary of the call?

**mariusvanderwijden** 13:53
passcode?

**tkstanczak** 13:56
Topic: Ethereum 1.x JSON RPC API Standards Call 5 (Europe/EST)
Date: Mar 31, 2021 01:57 PM London

Meeting Recording:
https://zoom.us/rec/share/2D7fzq4xrT--_7kL6lGv2lcT3Y2Sj14naDxq_gG3Us_0vxVFHkxpd0ebJelNg72y.JG0Da1yVKZiJugui


### 2021-04-03

**foflexity** 15:40
Hi all!  Working on an EVM implementation and seem to be hitting this issue when testing with metamask - https://github.com/MetaMask/metamask-extension/issues/5894

It shows fixed but I am clearly observing metamask calling estimateGas before I've entered a value... and a zero value transfer does use less gas than a non-zero transfer in my instance.

**foflexity** 15:44
Somewhat related... in the case where this happens and the transaction fails due to out of gas, is there any way that the RPC is intended to tell metamask or other clients about the cause of an error (in my case I know exactly why as part of sendRawTransaction) so that it can display a meaningful error message to the user?  I looked at the JSON-RPC spec and did not see anything about errors, just `json-rpc-error-codes-improvement-proposal`


### 2021-04-09

**superfreek** 18:34
The initial version of the MetaMask api-playground up: you can play around with it here: https://metamask.github.io/api-playground/api-documentation

it uses the https://github.com/MetaMask/api-specs repo which gives a place to spec the MetaMask API in a human and machine-readable way.

**superfreek** 18:34
[attachment: api_playground.gif]

**superfreek** 18:35
[attachment: api_playground_autocomplete.gif]


### 2021-04-13

**pedrouid** 15:46
Hey everyone, as recommended by <@!301186049323958275> I would like to purpose to add/replace the method name for arbitrary signing on the Ethereum JSON-RPC API

TLDR' eth_sign and personal_sign have had its history and I think we have the opportunity of converging into a single method by simplifying changing its method name and defining its standard behavior to return prefixed signatures

https://ethereum-magicians.org/t/eip-3361-eth-signmessage/5969


### 2021-04-26

**ryanleeschneider** 22:06
Hey all, I wanted to get the ball rolling on updating the JSONRPC endpoints for EIP-1559 transactions.  To start, i think it's important for us to come to a rough consensus on _what_ sort of changes to make for these txs, then we can lock down names and format.  To get things started I created a new eth-magicians thread here: https://ethereum-magicians.org/t/jsonrpc-changes-for-type-0x2-eip-1559-transactions/6101


### 2021-04-27

**timbeiko** 15:09
<@!388751025789468672> hopefully we make async progress before then, but I've added it to the ACD agenda for Friday as well: https://github.com/ethereum/pm/issues/302


### 2021-04-28

**jochembrouwer** 13:11
Hi guys, I just tried sending EIP1559 txs over TurboGeth/Besu/Nethermind but all of them failed. If I just try to serialize a tx such that it represents the bytes which we use for the transactions trie (so for EIP1559 these bytes start with `0x02`) then nodes do not accept it. However, if I re-RLP the byte sequence (so the one starting with `0x02`) then I get a valid RLP which can be directly decoded and nodes seem to accept this. This, however, breaks some stuff like in web3;

```javascript
var Tx = require('ethereumjs-tx').Transaction;
var privateKey = Buffer.from('e331b6d69882b4cb4ea581d88e0b604039a3de5967688d3dcffdd2270c0fd109', 'hex');

var rawTx = {
  nonce: '0x00',
  gasPrice: '0x09184e72a000',
  gasLimit: '0x2710',
  to: '0x0000000000000000000000000000000000000000',
  value: '0x00',
  data: '0x7f7465737432000000000000000000000000000000000000000000000000000000600057'
}

var tx = new Tx(rawTx, {'chain':'ropsten'});
tx.sign(privateKey);

var serializedTx = tx.serialize();

// console.log(serializedTx.toString('hex'));
// 0xf889808609184e72a00082271094000000000000000000000000000000000000000080a47f74657374320000000000000000000000000000000000000000000000000000006000571ca08a8bbf888cfa37bbf0bb965423625641fc956967b81d12e23709cead01446075a01ce999b56a8a88504be365442ea61239198e23d1fce7d00fcfc5cd3b44b7215f

web3.eth.sendSignedTransaction('0x' + serializedTx.toString('hex'))
.on('receipt', console.log);
```

If I try to `sendSignedTransaction` for a EIP1559Transaction, then I need to `rlp.encode(serializedTx)` and then send that byte sequence. This is not the case for LegacyTxs. If we want to do this (not really have any opinion yet) then this should be documented. I also find it somewhat weird that we don't "doubly" RLP these txs for the transactions trie, but we do "doubly RLP" then if we want to send them over RPC, I find this inconsistent.

(From <#749160974506000444> but this place is more appropriate for this discussion)

**jochembrouwer** 13:53
CC <@456226577798135808>

**Deleted User** 13:56
Over the wire, in devp2p message, the version with first byte being TxType for non-legacy txs is used

**jochembrouwer** 14:03
Where does this sentence come from? Cause I can't find it in 2718

**jochembrouwer** 14:03
If we don't "double-RLP" EIP2930, then we also should not "double-RLP" 1559

**marekm3498** 14:09
<@!508125616940515329> Are you sure that we don't wrap EIP2930 transactions?

**jochembrouwer** 14:10
Uhh sorry I should have verified this, repeating <@!552133098075193354> here. I'll check and try to see what happens if I send a non-doubly-RLPd EIP2930 to Nethermind

**jochembrouwer** 14:10
At least for TransactionTrie and stuff like that I am 100% sure

**marekm3498** 14:11
yes, but we don't need to wrap 1559 tx for TransactionTrie too

**marekm3498** 14:14
In Nethermind if we want to use sendRawTransaction we need additional wrapping for 1559 and 2930

**jochembrouwer** 16:34
Ok just checked, Nethermind does not accept 2930 txs in the form of `0x01 || TxData`, it only accepts `RLP(0x01 || TxData)`

**jochembrouwer** 16:35
We should standardize this though, but I'm not sure why on devp2p layer / TransactionTrie we do not extra-RLP them, but for RPC we RLP them again. Don't think we can really revert this change either

**timbeiko** 17:07
IIRC we had a discussion about this when planning Berlin and <@!301186049323958275> created a doc with the various options for encoding.

**timbeiko** 17:09
https://discord.com/channels/595666850260713488/779922457631916064/781908060520185896

**sky.cactus** 17:10
Ugh, this issue is a recurring point of confusion.

**sky.cactus** 17:10
Devp2p is RLPx, which means the protocol messages are RLP encoded.

**sky.cactus** 17:11
Transactions are always sent over RLPx as a list of `Transaction | LegacyTransaction`.
`LegacyTransaction` is a list of byte arrays (`[nonce, gasPrice, gasLimit, ...]`).
`Transaction` is a byte array (`new Uint8Array([TransactionType, ...TransactionPayload])` in JS notation).

**sky.cactus** 17:11
<@508125616940515329>

**sky.cactus** 17:16
Though, reading more maybe you are talking about sending transactions via RPC... since this is the json-rpc channel...

**jochembrouwer** 19:18
This is indeed about the RPC; if you send legacy TX over RPC you serialize the txn and then dump these bytes into RPC. But, for non legacy TX you have to RLP the serialized data and then send that over RPC. So this is a difference. Especially in web3 this makes a difference, please see:

**jochembrouwer** 19:18
the example here (in web3 js)


### 2021-04-29

**jason.carver** 00:04
IMO, the format you send over `eth_sendRawTransaction` should always be the pre-image of the transaction hash. So the extra RLP-encoding of the typed transaction over json-rpc sounds wrong to me.


### 2021-04-30

**g11tech** 06:08
hi guys, is there a reference document/spec for json rpc end points for transaction access list that one might be computing for w.r.t. EIP 2929

**mariusvanderwijden** 07:04
Not yet, we have a preliminary version in geth, but that is subject to change once I finally come around to proposing a standard

**g11tech** 10:39
is it possible if i could have a look at any prelim doc or the PR, i just want to study it a bit to gain my understanding of access list generation process

**mariusvanderwijden** 11:05
https://github.com/ethereum/go-ethereum/pull/22550


### 2021-05-07

**lightclient** 21:53
Sorry for barging in, I haven't really been involved in the json-rpc spec discussions until recently when I commented on <@!104006934562107392>'s PR for `eth_call`. I think the current format is overly verbose and will not be useful to by anyone other than maybe the engineers implementing the interface. I found there is a nice specification language OpenRPC for JSON-RPC services and there are already ethereum JSON-RPC specs written in it (both by the ETC Core team). I have opened a PR against the eth1.0-specs repo to use these specs. I've also updated them to add support for EIP-2718 and EIP-2730. Although the OpenRPC spec currently lacks the specificity that <@!104006934562107392>'s work provides, we should be able to translate it into the description of the methods and types. This spec will be useful not only for coordination on the JSON-RPC standard, but non-core developers will also be able to easily view, use, and understand the spec. Here is a the web version: https://playground.open-rpc.org/?uiSchema%5BappBar%5D%5Bui:splitView%5D=false&schemaUrl=https://raw.githubusercontent.com/lightclient/eth1.0-specs/4a2dbcaf90eedab7d966546b062bcf6f0f6220a9/json-rpc/spec.json

**lightclient** 21:54
eth1.0-specs PR: https://github.com/ethereum/eth1.0-specs/pull/44


### 2021-05-08

**timbeiko** 00:13
Will give folks the weekend to chime in, <@!543900561460822016> and merge early next week 👍 Please ping me if I'm the blocker 🙂

**alita85** 04:49
<@!88765147048333312> mentioned this as well, the primary issue I saw with it was the specificity but I'm also not sure what exactly the goal is, then. If it's just to be a documentation for others to use the JSON RPC then that makes sense, but if it's meant to capture all the edge-cases / be used to specify a reproducible api then I think the specifics are necessary. As I understand it, this was discussed in the JSON RPC calls which <@!489256758989029405> may be able to provide more info on. I was considering that we could do a high fidelity specification for the purposes of the implementation and then follow up with a surface level documentation formatted in the OpenRPC style. cc <@!543900561460822016>

**sky.cactus** 05:18
My thoughts on the matter is that I think we want extreme specificity, but the current layout puts all of that specificity front and center where I think it would be more valuable if you could "drill in".

**sky.cactus** 05:19
For example, specifying what an `Address` type is somewhere, and then just referring to that in the spec instead of re-specifying an Address in each spec.

**sky.cactus** 05:20
Similarly, I think utilizing a structure similar to what people are already familiar with is valuable.  For example, I think everyone knows that `{ apple: bigint }` represents an object with an apple property that is a `bigint`, and this is *much* more terse and readable than 15 lines of a specification that painstakingly describe an object in English.

**sky.cactus** 05:22
Picking a language with an expressive type system I think could get us like 98% of the way there.  I like TypeScript's type system for its expressiveness, but I'm open to other type systems.  We probably shouldn't use native types, and we would want types that have constraints on them.  If the spec is executable that is even better.

**alita85** 05:54
I don't totally follow because when I think of a specification I think of an excessively wordy document. On the one hand, this is impossible to read, but on the other it is easier to draft (because it is derived directly from the tests that establish a behavior). So converting what is given in eth_call to another format is also fine. We have type definitions and will define types explicitly and use them wherever possible. From my point of view I think the hard part of the JSON RPC is collecting, itemizing, and agreeing on all the edgecases. How we format and display that information is sort of trivial and can be changed much more easily after the fact. Just my 2 cents.


### 2021-05-09

**lightclient** 17:35
Could you give a few examples of edge cases you're trying to capture? `eth_call` is one of the more complex rpc methods anyways, so if it needs a more robust description, that's okay.


### 2021-05-10

**tkstanczak** 06:44
Hi <@!104006934562107392> I think that just moving edge cases to the bottom would help? So whoever reads the spec, starts with understanding how it behaves. Then for anyone who is implementing there are edge cases.

**tkstanczak** 06:44
<@!543900561460822016> - the edge cases were mentioned as the major problem for existing implementations

**tkstanczak** 06:46
OpenRPC is important, we were meant to have the OpenRPC team participate in this and provide specs. Would love to hear from them.

**lightclient** 15:25
<@!489256758989029405> are the edge cases too complicated they can be codified in the OpenRPC spec? It seems like there may only be a few things like "eth_call" doesn't affect underlying state that can't really put *in* the spec, but seems like it would be fine to mention in the description?

**timbeiko** 16:44
Apologies for derailing this a bit, but one of the concerns that caused <@!543900561460822016> to look into this AIUI is that we need a fairly easy way to generate JSON RPC diffs for London, and a lot of tooling is currently blocked on this. 

I understand that moving the entire spec over "just" for London may seem fast and need additional discussions, but OTOH this does seem like a very easy way to generate a diff. The other option is to open EIPs like we did for the block headers (e.g. https://eips.ethereum.org/EIPS/eip-3041). It seems unlikely we'll have re-transcribed the entire spec as <@!104006934562107392> was starting in the next week or so, but that's the timeline where we'd need the 1559 diffs. 

I don't have a strong opinion on how we do it, but just want to highlight the two different timescales.

**sky.cactus** 17:20
I think what we need is to pay someone full time to work on JSON-RPC stuff.  I *believe* the problem is that right now we have a bunch of backseat drivers and no actual driver.  Alita took a solid stab, but I don't *think* they are full time on the project.

**timbeiko** 17:22
Yes, but those are two different things: completely changing the spec and adding the 1559 diff. If someone's blocker for the latter is money, **please ping me**. We have funds for 1559 and can 100% spend them on this.

**timbeiko** 17:24
So far, everyone who has reached out to maybe help with the 1559 diff is basically a client dev, which is not ideal because there are a ton of other things we'd like them to do prior to London 🙂

**sky.cactus** 17:26
We can have whoever we hire focus on the 1559 impacted JSON-RPC methods first.

**sky.cactus** 17:27
And we can have them build in the new system rather than the old.

**timbeiko** 17:28
Yeah, it might be a different pool of funds though, but that's an "implementation detail". If you have suggestions in mind, happy to chat with them 👍

**sky.cactus** 17:28
If I had friends I could recommend I would spend my day chatting with them instead of arguing with strangers on the internet.  😛

**trent_vanepps** 17:48
micah still thinks i'm a stranger 😢

**alita85** 17:58
<@!301186049323958275> is this the 1559 stuff that was mentioned in the eth magician's post?

**alita85** 17:59
I am not full time, that's true.

**alita85** 17:59
regardless, I can also focus on certain things first and at least start on them now. if someone else supercedes me that's fine, but I can make progress now as well.

**alita85** 18:00
what JSON methods are being affected <@!552133098075193354>? Is EIP 1474 enough to generate this diff?

**lightclient** 18:02
all rpcs which accept or return tx structure or block structure, potentially receipts but that's up for discussion

**alita85** 18:02
I was more or less waiting a bit on things being more official, but at this point, and considering the priority I don't mind working on this with intent starting immediately

**alita85** 18:02
to at least make *some* progress before someone fulltime takes over

**timbeiko** 18:03
<@!104006934562107392> in short, we need somewhere which shows the diffs between the current behavior and the one post-1559. <@!574864862338088960> had done a few EIPs for the block ones (see the list here: https://github.com/ethereum/pm/blob/master/Fee-Market/mainnet-readiness.md#eips--reference-tests). There may be some missing, but that's the gist of it.

**alita85** 18:03
I am not super familiar with the low level stuff right now so it would be especially helpful to have a list of endpoints listed by priority <@!543900561460822016>

**timbeiko** 18:03
We still need to figure out the actual names, though, which is being discussed in <#745077610685661265>

**alita85** 18:04
oh okay, this appears to be a different thing than the JSON RPC spec (as I understood the project), but I will work on it as well regardless

**alita85** 18:05
Is there anyone who works on 1559 who can assist me with understanding / verifying the changes?

**lightclient** 18:07
```
eth_signTransaction
eth_sendTransaction
eth_call
eth_estimateGas
eth_getBlockByHash
eth_getBlockByNumber
eth_getTransactionByHash
eth_getTransactionByBlockHashAndIndex
eth_getTransactionByBlockNumberAndIndex
eth_getTransactionReceipt
eth_getUncleByBlockHashAndIndex
eth_getUncleByBlockNumberAndIndex
```

**lightclient** 18:07
i believe those are the ones that will change

**timbeiko** 18:17
I updated the list here https://github.com/ethereum/pm/blob/master/Fee-Market/mainnet-readiness.md#eips--reference-tests and linked the EIPs that are already done. Note that they may have to be updated if we change the `baseFee` name, but worst case that should be easy to do and I can take care of it.

**alita85** 18:17
I understand what you mean now with regards to the diff, would a github PR diff not be enough? i.e. adding / removing requirements on an MD file. that might not be ideal but it would probably work.

**timbeiko** 18:17
I think an EIP is a bit more "permanent" in terms of linking, and then perhaps we can create a doc which links all the EIPs (or use the doc above?)

**timbeiko** 18:18
This tool can make the overhead of the new EIPs a bit quicker to deal with: https://github.com/abdelhamidbakhta/generator-eip

**alita85** 18:18
good idea yeah, it might be useful to see a diff history in some form as well

**lightclient** 18:18
i would still rather have this done against the openrpc spec though

**alita85** 18:19
to me there appears to be two major goals

**alita85** 18:20
1) build a reproducible spec to guarantee the behavior of clients
2) create an easy to edit / change specification so that it's easy to propose and keep track of changes to the RPC behavior in the future

**lightclient** 18:20
i would rather we *try* to do 1)  via 2)

**alita85** 18:21
given `eth_call` is there a simplified version that you could draft that would accomplish that without losing any of the information specified?

**sky.cactus** 18:27
> we need somewhere which shows the diffs between the current behavior and the one post-1559. 
Do you *specifically* want a diff, or do you want a spec for the new behavior?

**sky.cactus** 18:27
This gets back to the "we don't have a change control process" problem I think.  Even if we did EIPs, they would not be diffs.

**lightclient** 18:56
we're talking about 2 different things i think 1) is getting spec for the 1559 changes and 2) is creating an all encompassing spec for the json rpc interface

**alita85** 18:57
but also we want 2 to be able to easily accommodate  1 in the future, right?

**sky.cactus** 18:57
I *personally* think that (1) should be done as the first step of (2).

**lightclient** 18:57
agreed

**alita85** 18:57
oh okay

**lightclient** 18:57
oh 😦

**alita85** 18:58
to me it's just based on priority

**sky.cactus** 18:58
What does it mean for (2) to be the first step of (1)?

**sky.cactus** 18:58
Or maybe we are saying the same thing with different words?

**alita85** 18:58
they don't appear to be directly related

**lightclient** 18:58
merge this PR: https://github.com/ethereum/eth1.0-specs/pull/44
then create a PR for the changes for 1559

**alita85** 18:58
i.e. (2) as first step i write up comprehensive documentation for current spec THEN build diff

**sky.cactus** 18:59
I think that we should write some specs for post-1559 JSON-RPC methods.  We should build them in the new location for JSON-RPC specs, and in the new format (whatever that is).

**alita85** 18:59
good idea

**alita85** 18:59
okay then I'll do (2) first so that way it can be built off of

**sky.cactus** 18:59
I think that is also quite reasonable.

**alita85** 18:59
wrt to <@!543900561460822016>'s point I think that the exact presentation is not espeically critical and can be addressed later

**sky.cactus** 18:59
I'm assuming you mean focusing on the methods that we *know* are going to change with 1559?

**alita85** 19:00
yes

**lightclient** 19:00
yeah, i think the openrpc spec is a good place to go ahead and start since it is already 80% of the way there

**sky.cactus** 19:00
I also weakly favor OpenRPC beacuse a lot of decisions have already been made and work already done I think.

**sky.cactus** 19:01
Though, I am mildly *against* having the entire spec in one mega file.

**sky.cactus** 19:02
I would rather have a file per method personally, or at least a file per prefix?

**lightclient** 19:03
why's that?

**sky.cactus** 19:03
Purely pragmatism with git and GitHub.  Working with large files in git and GitHub is harder than working with many files.

**sky.cactus** 19:04
I recognize this is a fairly weak argument.

**lightclient** 19:04
makes sense - if we can figure out how to plug multiple files into OpenRPC that would be nice

**lightclient** 19:04
the spec is currently one large json object

**superfreek** 19:10
heres an example of a repo that breaks an openrpc doc into multiple files: https://github.com/MetaMask/api-specs/

**timbeiko** 19:11
Ok so no objections to me merging <@543900561460822016>’s PR?

**sky.cactus** 19:12
Not from me.  Might want to get <@489256758989029405>'s thoughts though.

**timbeiko** 19:13
I think we should be able to agree on that and the naming in the next 18-24h then 😄🎉

**sky.cactus** 19:16
Ugh, the change <@543900561460822016> just pushed may greatly slow things down.

**sky.cactus** 19:17
I suspect I know the answer to my question immediately after asking it though...

**lightclient** 19:17
😦

**sky.cactus** 19:17
Ethereum and Ethereum Classic teams have butted heads *many* times on licensing.

**sky.cactus** 19:18
ETC refuses to do anything public domain, and ETH is staunchly against anything that isn't public domain.

**sky.cactus** 19:18
The problem would be solved if someone would hire a lawyer to draft up "public domain with patent protection".

**sky.cactus** 19:18
Which is a gaping hole in the mess of licenses out there.

**sky.cactus** 19:19
Apache 2 provides patent troll protection, while public domain doesn't explicitly do so (I don't think it has ever been tested in court though).

**lightclient** 19:19
we can rewrite it from scratch in the meantime?

**timbeiko** 19:20
Is the issue that “Ethereum” doesn’t want an Apache 2 JSON RPC spec?

**sky.cactus** 19:20
Yeah, in theory we could use OpenRPC but without using their definitions as a starting point.

**sky.cactus** 19:20
It is unfortunate, but may be the best way to avoid the quagmire that is licensing.

**sky.cactus** 19:20
Ethereum Foundation has historically done everything 100% free/open.  Apache is certainly permissive, but it isn't "free for everyone no strings attached".

**sky.cactus** 19:21
Many of the clients (all maybe?) are licensed differently, but all of the protocol definition stuff is unconstrained/untethered.

**sky.cactus** 19:22
(note: I'm biased toward public domain/unlicensed, so you should get second opinions here)

**sky.cactus** 19:23
Just know that this issue has come up multiple times in the EIPs repository, and I think it is the number one reason that Ethereum Classic devs no longer contribute to the EIPs repository.

**alita85** 19:35
My only concern with the OpenRPC thing (as I understand it) is that it's a re-wrapped EIP 1474. This is fine, of course, it would be very easy for me to just move all that over to an OpenRPC format, but it sort of defeats the purpose of the explicit specification, no?

**alita85** 19:37
i.e. I'm fine with converting 1474 to OpenRPC for the purposes of priority but it won't contain the explicit detail dicussed by the spec requirements as I undertand it

**lightclient** 19:37
the issue with 1474 (and EIP as specs in general) is they aren't amenable to changes

**lightclient** 19:37
once it's final, you need another full EIP

**alita85** 19:42
okay so then what come first? An explicit specification or a baseline documentation that's easy to diff? As I understood what <@!301186049323958275> said it would be better to do the diff *from* the explicit specification, but then that's not particularly compatible with OpenRPC, so it seems like we should instead first do a OpenRPC version of 1474 to allow for diffs to be generated, then follow through with a thorough specification. However, if this isn't compatible with the OpenRPC spec then the two will be impossible to maintain. So I guess I'm just kind of confused on what we want to do here...

**sky.cactus** 19:42
Why do you think we can't be explicit in OpenRPC?

**alita85** 19:43
I mean the way that information is conveyed in OpenRPC appears to be incompatible with how it's conveyed here: https://github.com/ethereum/eth1.0-specs/pull/35

**lightclient** 19:43
IMO, we do the following:
1) merge the apache 2.0 version of the RPC spec to unblock people working on 1559
2) people working on EIP-1559 make diffs against this
3) in parallel we work on building a CC0 version of the OpenRPC spec
4) we switch over to the CC0 version and begin fleshing out edge cases

**alita85** 19:44
that sound good to me, what other initiatives are being blocked? It would be good to prioritize unblocking moving forward because the edgecases will take a bit

**alita85** 19:45
the only thing to be clarified is how to make eth_call compatible with OpenRPC

**alita85** 19:45
but the flow of things make sense

**sky.cactus** 19:45
1. Create PR for OpenRPC specification of eth_getTransactionByHash
2. Merge (1)
3. Create PR against (1) that *adds* support for EIP-1559 transactions.
4. Don't merge it until clients go live with it (maybe London HF?)

**sky.cactus** 19:46
Repeat for the others.

**alita85** 19:46
so then would it be okay to have 50 lines of specification though...

**alita85** 19:46
like it make sense wrt how 1474 is conveyed

**alita85** 19:46
but not `eth_call`

**sky.cactus** 19:47
If we have funding for Alita to prioritize this work, then I would weakly favor just skipping straight to CC0 since I don't think that will be a blocker for long.  If we don't have a full time person on the task, I agree with <@543900561460822016>'s plan.

**sky.cactus** 19:47
I think for v1 that is fine, but I do think we should figure out how to add specificity over time.

**alita85** 19:47
okay that's fine,

**alita85** 19:47
also I can't do full time

**alita85** 19:48
I'm doing 16 hours per week on this

**alita85** 19:48
I am funded

**alita85** 19:48
but just have other responsibilities at the moment

**sky.cactus** 19:48
Okay, let's go with Matt's strategy then if you aren't available for full time work.

**alita85** 19:48
sounds good

**lightclient** 19:48
cc: <@!552133098075193354> sounds like we're good for a merge

**timbeiko** 19:49
Good, and to be clear, <@104006934562107392> you can own (2) for now (part time)?

**alita85** 19:50
I haven't worked on EIP 1559, so if someone else is available that would be better. If no one is available, I can own it.

**alita85** 19:50
but i really should be a last option i think

**alita85** 19:51
by the way I can guarantee 16 hours total 🙂 so whatever it is I'm working on I will try to make sure it's the most impactful

**alita85** 19:52
regardless let's wait for <@!489256758989029405> to verify <@!543900561460822016> but I'm in agreement

**timbeiko** 19:59
<@!104006934562107392> I don't think 1559 knowledge is the most important bit here: JSON RPC knowledge is far more important: we are adding one parameter to the block header, and two to the transaction object. Knowing how the JSON RPC spec is constructed (especially post-2718) is the main prerequisite.

**alita85** 20:02
alright that's fine, what timeframe does this need to be done in? Also it would be helpful to have a JSON RPC geth server to help verify the claims. Does this exist yet?

**sky.cactus** 20:06
ASAP so people stop ruining perfectly good standards with out-of-scope information.  😬 
https://discord.com/channels/595666850260713488/745077610685661265/841404804752343090

**alita85** 20:12
alright I'll start working on this tonight, then

**belfordz** 20:55
Zach here from OpenRPC. If you have any questions, or need help with describing a particular method, feel free to ping me or DM. I'm open to grant work for things that are more involved. (for example, adding reflect-based rpc.discover to filecoin lotus was done as a grant).


### 2021-05-11

**alita85** 02:52
<@!552133098075193354> this is the an updated / diff for 1559 on the (1) https://github.com/ethereum/eth1.0-specs/pull/47/files

**alita85** 03:04
you can view the OpenRPC spec here https://playground.open-rpc.org/?uiSchema[appBar][ui:splitView]=false&schemaUrl=https://raw.githubusercontent.com/ethereum/eth1.0-specs/82806ded8152203d5e943b7e26ec309463797ee0/json-rpc/spec.json

**alita85** 03:08
two questions: does this look good? Have we decided yet on whether or not to do an EIP for each change or is the above diff sufficient?

**sky.cactus** 04:15
No EIPs for JSON-RPC anymore.

**sky.cactus** 12:05
We should figure out how we want to do versioning.

**timbeiko** 14:52
This looks good, yes! Thanks for shipping it so quickly <@!104006934562107392> 😄  I left a small comment about the proper terms to expose in the JSON RPC API as per https://discord.com/channels/595666850260713488/745077610685661265/841688008259534888


### 2021-05-12

**alita85** 16:38
of course! speaking of which, because the full spec is going to take a long time (lots of edge cases, editing, and tests) I can prioritize different things to whatever is necessary to unblock certain initiatives / changes that may not require the full spec to be done for every endpoint. Please feel free to reach out to me and I will happily prioritize!

**rekmarks** 16:46
Have we discussed what to do for new methods, in particular those that are only implemented by wallets as opposed to clients?

For present purposes, I'm thinking of `wallet_switchEthereumChain`, which has an open draft PR that would add it has EIP-3326. MetaMask is going to ship an implementation of that method, and it'd be great to add the specification to the appropriate spot in the "new" repo.

https://github.com/ethereum/EIPs/pull/3326

**sky.cactus** 23:56
I am of the opinion that it should go to the same place.

**sky.cactus** 23:57
We really need someone to write a capabilities system for the JSON-RPC.  😖


### 2021-05-14

**timbeiko** 17:44
<@!104006934562107392>'s PR was updated with the terminology agreed upon today: https://github.com/ethereum/eth1.0-specs/pull/47

**timbeiko** 17:45
There seems to only be one outstanding comment by <@!301186049323958275>: https://github.com/ethereum/eth1.0-specs/pull/47/files#r630108834

Does this need to be resolved before we merge the PR or is this something we can fix after? cc: <@!543900561460822016>


### 2021-05-15

**sky.cactus** 02:53
I do think that should be addressed.  The current PR is incorrect.

**timbeiko** 02:54
Got it, thanks, cc: <@104006934562107392> if you could look at this early next week it’d be great!


### 2021-05-16

**alita85** 08:35
<@!88765147048333312> is there a way to union types in open rpc? for example (in typescript) `{one: string, two: string} && ( {three: string} || {four: string})` which is to say it's either `{one, two, three}` or `{one, two, four}`

**alita85** 08:36
this is particularly useful for 1559 changes which will add a new return type while not deleting the previous

**alita85** 08:38
I suppose we could just say that the old is old is just standard and new is 1559 or something

**sky.cactus** 08:50
Yes, I looked into it a while back and found it was possible.

**sky.cactus** 08:50
Something like `anyOf` I thinik.

**sky.cactus** 08:51
Oh, sorry, `anyOf` is union, but you want intersection.

**alita85** 08:55
such as `oneOf`?

**sky.cactus** 08:55
No, that is a weird thing.

**sky.cactus** 08:55
It is a union, bet it doesn't support subsets.

**sky.cactus** 08:56
I don't actually know why you would ever use it instead of `anyOf`.

**sky.cactus** 08:56
`allOf` I think is what you want.

**sky.cactus** 08:57
`allOf({one, two}, anyOf({three},{four}))`

**alita85** 08:57
oh okay cool

**alita85** 08:58
do you have the documentation at hand?

**sky.cactus** 08:58
Nope.  Just examples.  <https://github.com/open-rpc/examples/blob/master/service-descriptions/petstore-expanded-openrpc.json>

**sky.cactus** 08:58
That one uses `allOf` in it, I think one of the other examples uses `anyOf`.

**alita85** 08:59
weird, looks like the docs don't have much on it (from a cursory look) <@!88765147048333312> do you know about this at all?

**alita85** 08:59
Okay, I can use it, then / figure it out

**sky.cactus** 08:59
They have a Discord server, may be worth asking in there to see if someone can give a quick answer.

**sky.cactus** 09:01
Ah, they are part of JSON Schema, not OpenRPC.

**sky.cactus** 09:01
<https://json-schema.org/understanding-json-schema/reference/combining.html>

**alita85** 09:04
oh nice find, thanks

**alita85** 09:05
wouldn't it just be oneOf though?

**alita85** 09:05
becuase if you did anyOf then that'd say you could have the removed + added stuff on the transaction

**alita85** 09:05
so oneOf would presumably prevent that, no?

**sky.cactus** 09:15
`oneOf` would work in place of `anyOf` there, but not always.

**sky.cactus** 09:16
Hmm, actually I see what you are saying now.

**sky.cactus** 09:17
If someone sent `{one, two, three, four}`, that would match `allOf({one, two}, anyOf({three},{four}))` but it would not make sense.

**sky.cactus** 09:17
OK, I'm convinced that `oneOf` is right here.

**alita85** 09:45
<@!301186049323958275> updated PR https://github.com/ethereum/eth1.0-specs/pull/47


### 2021-05-21

**pedrouid** 19:26
Hey everyone 👋 I know that EIPs are no longer the place for JSON-RPC methods

**pedrouid** 19:26
But I would really like to propose the addition of eth_signMessage

**pedrouid** 19:26
In order to avoid the troubled history of eth_sign vs personal_sign

**pedrouid** 19:27
https://ethereum-magicians.org/t/eip-3361-eth-signmessage/5969

**lightclient** 19:28
I think the best approach is to create a PR against the json-rpc spec (https://github.com/ethereum/eth1.0-specs/tree/master/json-rpc) and convince core devs to accept

**lightclient** 19:28
probably via ACD

**pedrouid** 19:29
I’m guessing that removing eth_sign would be going to far right?😅

**pedrouid** 19:30
Perhaps just adding the same with different name

**pedrouid** 19:31
Actually I just noticed that is not even there

**lightclient** 19:35
hmm, that's unfortunate

**lightclient** 19:36
we may need to separate the spec into "this is the minimal json-rpc" and "this is the wallet-compatible json-rpc"


### 2021-05-22

**alita85** 01:34
what license should I put the new JSON RPC under?

**lightclient** 03:09
CC0

**alita85** 04:22
Also it looks like open RPC won't work for the type of specification we're doing (explaining all edge cases). In this case, we can probably champion an additional property for the open RPC spec or something along those lines to include it.

**alita85** 04:22
Either that or we can link to the verbose specification documents from the open RPC itself as external documentation

**sky.cactus** 04:24
What won't work about it?

**alita85** 04:59
You can't do anything like a list or table that's not just an extension of parameters. It'll be impossible to read an kind of pointless imo. It would be better to just say link to the MD file with more detailed specs for those interested

**belfordz** 05:58
not sure if it helps your specific situation, but in the open-rpc spec, all description fields MAY be github-flavored markdown. There is probably not the best support for it inside of playground (yet), but its intended to be supported.

**belfordz** 05:59
also worth noting, Microsoft has adopted a standard for JSON-Schema descriptions, they use `markdownDescription`

**sky.cactus** 07:09
Why do we need a list or a table?

**alita85** 19:47
ah yeah I saw this but I guess it wasn't supported for my client. But even here do you know how I could represent an md file in json form? Could i somehow import a .md file or something along those lines?

**alita85** 19:47
just because of how many requirements we will have (i.e. `eth_call`)


### 2021-05-23

**sky.cactus** 01:54
The requirements should almost all be able to be expressed via the type system and constraints.

**sky.cactus** 01:55
Do you have some examples of requirements that cannot be expressed via the type system or constraints?

**alita85** 06:18
I mean just basically most of the edgecases here https://github.com/ethereum/eth1.0-specs/pull/35/files#diff-a3320140c8ae691c7c5541819c25ca20b83062778aa6ffcda0a15751c01a5364R50, you could reference the definitions of certain type etc. but not the exact behavior of the endpoint. The OpenRPC appears to just be for input <-> output definitions.

**alita85** 06:19
As I understood it, we wanted a definition similar to the one merged by lightclient and then in addition implementation specifications.

**alita85** 06:39
Also just to be clear I intend on converting EIP 1474 to the open rpc format before I do anything else, but I don't think that OpenRPC is built to handle defining a specification for implementation.

**sky.cactus** 07:05
Hmm, I see.  Your concern is with invariants and how certain pieces of data should be collected and under what conditions behavior changes.  🤔

**alita85** 07:33
yes

**alita85** 07:34
if we're trying to build an implementor specification that is

**alita85** 07:34
if it's just documentation then it's another story

**sky.cactus** 08:03
I *think* the best option is to embed markdown in the schema as was suggested above.  Perhaps on the method description or something, we can include more details about specific constraints.  When it makes sense, the constraint could be in the description of a particular property/parameter instead.

**sky.cactus** 08:04
Like if one of the return values available is `null`, the description of that return value could include the conditions under which `null` will be returned.

**alita85** 08:06
yeah but the issue there is writing mardown in JSON format isn't a fun experience, lol. If you can somehow import directly from a md file that'd be different. Also, I made a post in OpenRPC Discord so maybe they can add a new data type 🤷‍♀️

**sky.cactus** 08:10
Hmm, good point about the UX around writing/editing markdown in JSON.

**sky.cactus** 08:10
I wonder how hard it would be to engineer around that so we *can* write the markdown somewhere eles?

**alita85** 08:10
yeah also developing in general in OpenRPC is a pain (one I'm finding workarounds for, though)

**alita85** 08:10
well I'll figure it out if it's the only option

**alita85** 08:11
I thin unsurprisingly this is going to be a bit of an uphill battle, but still probably worth it

**alita85** 08:12
but also I think it'd be *mainly* worth it if OpenRPC made it so we can have a bank of specifications that we can then reference

**alita85** 08:12
that way, similar to schemas, we can reference specific ones potentially multiple times and it'd be easier to diff (which is the main value in this that I can see)


### 2021-05-25

**foflexity** 19:38
Is there a definitive piece of documentation that explains how various RPC methods should behave in failure mode?  i.e. sendTransaction on revert and out of gas?  (and call/estimateGas in those cases too)

**sky.cactus** 19:47
Not yet.

**foflexity** 19:58
Is there anything better than https://eth.wiki/json-rpc/API ? (which doesn't cover much at all... I've had to wireshark some tests against <@&814631391181930606>/vm to figure out the expected behavior)

**mariusvanderwijden** 20:03
Nope, we're working on a better standard that specifies the behavior and adds test cases


### 2021-05-26

**mariusvanderwijden** 11:13
<@!395438948488445973> There's a bit better spec here: https://github.com/ethereum/eth1.0-specs/blob/master/json-rpc/spec.json

**mariusvanderwijden** 11:14
It still does not define the behavior but rather the interface

**lightclient** 14:02
Per the 1559 wallet call, there was a desire for `eth_gasPrice` to be backwards compatible so initial thought is to add a new optional parameter that signals the caller would like to receive a 1559-style estimate. The alternative is we could add new endpoints `eth_maxPriorityFeePerGas` and `eth_maxFeePerGas` that clients can call to get the new info. cc: <@!322222239850168331>

**gregthegreek** 14:05
Either way, we need to maintain the current functionality of the GPO within the nodes for those using legacy transactions

**gregthegreek** 14:06
Good with either 🙂

**gregthegreek** 14:06
The one concern was that we’re basically versioning an inversioned api.

**foflexity** 15:08
I’m looking for failure mode... I’ve taken some test suites off GitHub for both truffle and hardhat and my project had tests not passing.  Those tests were expecting failure (reverted) and were not failing with the embedded EVM, so I wiresharked the embedded one to see what it was doing and learned about some convention with an error object in the response containing message and data properties.  I also then found it discussed in GitHub issues of go-ethereum.


### 2021-05-27

**fvictorio** 13:42
Hi, is there some client that implements the `eth_sendTransaction` endpoint for 1559 transactions?

**fvictorio** 13:43
I tried both geth and nethermind, and they don't _seem_ to work yet, but I'm not sure if that's the case or if it's a problem on my side

**lightclient** 14:17
<@!130156954273316865> did you try the rpc changes PR? https://github.com/ethereum/go-ethereum/pull/22834

**holgerd77** 14:22
<@543900561460822016> is the initial description of this PR correct? 🤔 Then it would be unrelated to the mentioned RPC call.

**lightclient** 14:23
i think there may have been some updates that haven't been updated in the PR description - apologies for that confusion

**fvictorio** 14:37
No, I'll try it out, thanks! I also assumed it was unrelated from the description 😅

**fvictorio** 16:55
No, that branch doesn't work either

**fvictorio** 16:57
This is the tx I' sending:

```send("eth_sendTransaction", [{
  from: a,
  to: a,
  maxFeePerGas: "0x3b9aca00",
  maxPriorityFeePerGas: "0x3b9aca00",
  gas: "0x10000",
  chainId: "0x66a",
  accessList: [],
  value: "0x1"
}])
```


### 2021-05-30

**lightclient** 19:12
Add `eth_maxFeePerGas` and `eth_maxPriorityFeePerGas`: https://github.com/ethereum/eth1.0-specs/pull/201


### 2021-05-31

**fvictorio** 13:31
<@!543900561460822016> is there anything decided about the behavior of the `eth_sendTransaction` RPC method? I've thought a bit about this, and the way I'd implement it in Hardhat would be like this:

- If `gasPrice` is combined with `maxFeePerGas` or `maxPriorityFeePerGas` (or both), throw an "invalid input" error.
- If only `gasPrice` is passed, then this is interpreted as `{ maxFeePerGas: gasPrice, maxPriorityFeePerGas: gasPrice }`
- If only one of `maxFeePerGas` and `maxPriorityFeePerGas` is passed, throw an "invalid input" error
- If `maxPriorityFeePerGas` is bigger than `maxFeePerGas`, throw an "invalid arguments" error

**fvictorio** 13:31
But we are probably willing to make changes for better compatibility with geth

**lightclient** 13:40
> If gasPrice is combined with maxFeePerGas or maxPriorityFeePerGas (or both), throw an "invalid input" error.
yes, this should return an error

> If only gasPrice is passed, then this is interpreted as { maxFeePerGas: gasPrice, maxPriorityFeePerGas: gasPrice }
no, if only `gasPrice` is passed then the transaction will be sent with using it (although 1559 will be definition understand it as you've described)

> If only one of maxFeePerGas and maxPriorityFeePerGas is passed, throw an "invalid input" error
i believe yes, it should throw

**lightclient** 13:41
> if maxPriorityFeePerGas is bigger than maxFeePerGas, throw an "invalid arguments" error
yes it should throw

**lightclient** 13:42
<@!130156954273316865> sorry i didn't get to debugging `eth_sendTransaction` more last week - a new PR has superseded mine: https://github.com/ethereum/go-ethereum/pull/22964

**fvictorio** 13:44
Thank you! Yes, the third point was confusing. It will be a legacy tx, the protocol will interpret it like that as per 1559, but the results of `eth_getTransactionByHash` (and company) and the receipt will be legacy

**lightclient** 13:45
btw your thoughts would be appreciated on https://github.com/ethereum/eth1.0-specs/pull/201 if you have a chance to review

**fvictorio** 14:27
Sure, will do!


### 2021-06-01

**fvictorio** 13:10
<@!543900561460822016> have you folks started thinking about the receipt of 1559 txs? Maybe the current one is fine, but maybe it would make sense to include something like the "effective fee"

**fvictorio** 13:11
I mean, that can be inferred from the tx and the block's base fee

**fvictorio** 13:11
But perhaps it should be included in the receipt too?

**lightclient** 13:21
Are you wanting it in the receipt object or just to be returned from the RPC?

**fvictorio** 13:21
What is the difference?

**lightclient** 13:27
The original 1559 spec had effective tip as an element in the receipt object. The value was serialized and hashed into the receipt trie root. We removed it because the value can be computed. I believe it was decided to return the value via the json-rpc. I’m guess the spec doesn’t have this element?

**fvictorio** 13:55
Oh, I see what you mean, it's not included at the protocol level

**fvictorio** 13:55
And no, the spec doesn't mention the RPC at all

**lightclient** 14:10
ah okay i am remembering now - we were thinking of having transaction objects in the rpc return their effective gas price

**lightclient** 14:10
but that wouldn't include receipts

**fvictorio** 14:11
Does that make sense? You can have a tx object from a tx that is not mined, and therefore you can't know the effective gas price

**fvictorio** 14:11
I think it makes more sense to have it in the receipt

**sky.cactus** 14:21
I agree, receipt is where this type of information lives currently for legacy transactions.

**sky.cactus** 14:21
Like logs (derived data) are in the receiipt.

**lightclient** 14:24
but you can't compute an effective gas price for tx if it isn't mined, because it is dependent on the block's base fee

**sky.cactus** 14:24
I suspect we may all be saying the same thing.

**fvictorio** 14:25
That's what I'm saying too? 😅

**fvictorio** 14:25
Haha yeah

**sky.cactus** 14:25
Effective gas price should be included in the `eth_getTransactionReceipt` JSON-RPC response.

**lightclient** 14:26
and not `eth_getTransactionBy*`?

**sky.cactus** 14:26
Correct.

**sky.cactus** 14:27
`eth_getTransactionBy*` currently returns the transaction object, not derived data about the transaction's execution.

**lightclient** 14:27
it also returns `blockHash` and `blockNumber`

**lightclient** 14:27
i think it should return `effectivePrice`

**sky.cactus** 14:27
Yeah, it isn't 100% consistent, but *most* additional data is in the receipt.

**lightclient** 14:28
i don't have a strong opinion about the receipt, but there is currently no fee info in the receipt so it seems less intuitive

**sky.cactus** 14:28
I wouldn't be terribly against changing the `eth_getTransactionBy*` functions to return additional data like logs and such *when available*, but currently they are pretty narrowly focused (minus a couple oddities).

**lightclient** 14:28
i would be for changes like that

**lightclient** 14:29
i think we can start with `effectiveTip` in the tx object?

**sky.cactus** 14:29
`blockHash`, `blockNumber`, `from`, `transactionIndex` are the only things that aren't actually in the hashed data of a transaction.

**sky.cactus** 14:30
`getTransactionReceipt` includes all of that plus a bunch of derived data (some of which is actually in the receipt, some which is not).

**fvictorio** 14:31
I think there's no fee info right now because it wasn't needed. But if you think of the receipt as containing "information that can only be computed after mining the tx", like the gas used, then it makes sense to have the effective fee there

**sky.cactus** 14:31
~~A lot~~ Most of the current JSON-RPC endpoints have somewhat random/arbitrary data that was asked for or needed by developers for some task circa 2016.  I do feel that this data (effective fee) is more appropriate in the receipt, even though the transaction object is not internally consistent with its named function.

**fvictorio** 14:31
I also feel that including blockNumber/hash in the tx object was a mistake in retrospect, so I wouldn't add more stuff like that

**fvictorio** 14:32
`from` seems ok because it's derived from the same data in the tx

**sky.cactus** 14:32
I can get on board with that one.

**lightclient** 16:51
updated with the `effectiveGasPrice` as a return value on `eth_getTransactionReceipt`: https://github.com/ethereum/eth1.0-specs/pull/206

**fvictorio** 18:07
What would `eth_getBlockByNumber` return as `baseFee` for blocks before the hardfork? Options that come to mind are:

1) Don't show this property
2) Use a `baseFee` of 0
3) Use `null`

**fvictorio** 18:09
Option 1 wouldn't be very consistent, since transactions pre-Berlin return a `type` value of 0

**fvictorio** 18:09
I think using a `baseFee` of 0 makes sense (no fee is being burned), but I don't know if that could cause issues or be misleading

**lightclient** 18:21
i don't think transactions pre-berlin are supposed to show type value of 0?

**fvictorio** 18:23
Check this

```
curl -s -X POST --data '{"jsonrpc":"2.0","method":"eth_getTransactionByHash","params":["0x8cd030cb5c760d76badf6e44b87b00210219a2180f044376f2ed3041d1f7e27b"], "id": 1}' URL -H 'Content-Type: application/json' | jq .result.type
```

**lightclient** 19:15
This is geth you’re seeing this?

**fvictorio** 20:38
Yes


### 2021-06-02

**fvictorio** 15:29
Will there be an RPC endpoint that gives you the base fee of the next block?

**lightclient** 15:30
atm there is not

**fvictorio** 15:31
It seems like a useful method to have. What is the right channel to propose adding one?

**sky.cactus** 15:32
Interesting.  That *is* known information.

**fvictorio** 15:35
Yes, as far as I understand it can be computed just with the latest block, right? But it's a non-trivial formula (even if it's not exactly advanced math) and it involves some constants that can change

**timbeiko** 15:35
I think this channel is the right place, <@!130156954273316865> but it seems like right now figuring out how to adapt the gasPrice APIs and add PriorityFee are the biggest priority. 

Perhaps opening an issue or draft PR on the Eth1 specs repo is the way to go?

**fvictorio** 15:36
Sure, I don't need this right now, it's just something that turned up while working on our support for London. I'll submit an issue in the specs repo 👍

**timbeiko** 15:36
Great, TY!


### 2021-06-03

**fvictorio** 14:38
Here's the proposal: https://github.com/ethereum/eth1.0-specs/issues/207

**timbeiko** 14:48
Thanks <@!130156954273316865> ! Added to the call agenda Friday to get people's thoughts on it. Worth noting not all clients are likely to be there, but it should be a good way to get initial feedback


### 2021-06-08

**fvictorio** 16:34
<@!543900561460822016> does some branch of geth return the `baseFeePerGas` field when calling `eth_getBlockByNumber`?

**lightclient** 16:38
<@!130156954273316865> this should be available on `master` - are you not seeing it return?

**fvictorio** 16:38
Nop

**fvictorio** 16:38
Maybe I'm doing something wrong

**fvictorio** 16:38
I'll double check

**fvictorio** 16:39
Nop, not getting it

**fvictorio** 16:39
I can DM you the `genesis.json` file I'm using if that helps

**lightclient** 16:41
you aren't running with `--calaveras` flag?

**lightclient** 16:41
shouldn't matter though

**fvictorio** 16:41
No, but I set the `londonBlock` to 0 in the genesis file

**fvictorio** 16:42
I'll try `--calaveras` anyway

**lightclient** 16:44
london doesn't kick in until block `500` on the testnets

**lightclient** 16:44
```console
$ curl -H "Content-Type: application/json" -d '{"id": 1, "method": "eth_getBlockByNumber", "params": ["latest",false]}' localhost:9045
{"jsonrpc":"2.0","id":1,"result":{"baseFeePerGas":"0x7","difficulty":"0x2","extraData":"0x4e65746865726d696e6420312e31302e37322d33352d6631303931646463612d709ee0a82f10562a6125a573f655f6ff010e635d5cc67fbda445383b42e81fed10e24a8908d9a7810d23ece3c711c236d4fb1c01394bcd99d65d3d39985af09901","gasLimit":"0x1c9c380"
...
"transactionsRoot":"0x56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421","uncles":[]}}
```

**lightclient** 16:44
my output

**fvictorio** 16:44
Even if I set the block to 0 in the genesis.json?

**fvictorio** 16:45
Maybe that's just being ignored for now

**fvictorio** 16:45
Anyway, I'll try that, thanks!

**lightclient** 16:45
are you trying to sync to a testnet or run your own?

**fvictorio** 16:45
My own

**lightclient** 16:46
ah okay i see - when you start up geth it should say what block each fork is beginning on, what does it say for london?

**fvictorio** 16:46
This?

```
INFO [06-08|13:46:39.069] Initialised chain configuration          config="{ChainID: 123 Homestead: 0 DAO:
<nil> DAOSupport: false EIP150: 0 EIP155: 0 EIP158: 0 Byzantium: 0 Constantinople: 0 Petersburg: 0 Istanbul
: 0, Muir Glacier: <nil>, Berlin: 0, YOLO v3: <nil>, Engine: clique}"
```

**lightclient** 16:47
what's your `geth version`?

**fvictorio** 16:48
Built from master, but:

```
$ ./build/bin/geth version
Geth
Version: 1.10.4-unstable
Git Commit: c503f98f6d5e80e079c1d8a3601d188af2a899da
Git Commit Date: 20210608
Architecture: amd64
Go Version: go1.14.7
Operating System: linux
GOPATH=/home/fvictorio/.go
GOROOT=go
```

**lightclient** 16:49
how are you instantiating geth? you shouldn't be seeing `YOLO v3`, that makes me think you're calling an old executable there

**fvictorio** 16:57
Ugh

**fvictorio** 16:57
Yeah, I'm an idiot, sorry

**fvictorio** 16:57
I was using the globally installed one

**fvictorio** 16:57
Now it works, thank you and sorry for wasting your time 😅

**lightclient** 16:58
haha all good, many times i've pulled out my hair over the same thing

**mariusvanderwijden** 17:49
I found a tiny difference between nethermind and our JSON-RPC regarding eip-1559 transactions. 
We reject a transaction with negative fee cap while nethermind turns it into a legacy transaction with the gas price set to tip

**mariusvanderwijden** 17:49
Might be good to come to a consensus what to do here

**mariusvanderwijden** 17:49
<@&652918665943056397> <@!211091239112671234> ^

**timbeiko** 17:53
Is there a use case for a negative fee cap txn?

**mariusvanderwijden** 17:54
No, they should not be allowed

**timbeiko** 17:54
Got it, that's my intuition too 🙂

**mariusvanderwijden** 17:54
Geth rejects all transactions where feecap is smaller than tip, but nethermind turns them into legacy tx's

**timbeiko** 17:56
Ah, got it. Doesn't Nethermind's behavior contradict the constraint we added to the EIP in the last ACD? 
```
require(maxFeePerGas >= maxPriorityFeePerGas) # Makes sense that the total is larger than a part thereof
```

**mariusvanderwijden** 17:57
It should, but the others don't reject the transactions either

**mariusvanderwijden** 17:57
It's super weird

**mariusvanderwijden** 17:57
I'm probably wrong about something here

**timbeiko** 17:58
Yeah, or the teams didn't update their implementation yet, but you would hope they did before joining Calaveras 😅

**mariusvanderwijden** 17:58
Nah, my local node is updated and it verifies the blocks too

**timbeiko** 17:59
yeah, and this seems merged in Nethermind: https://github.com/NethermindEth/nethermind/pull/3090

**timbeiko** 18:00
Same for Besu: https://github.com/hyperledger/besu/pull/2338/files

**mariusvanderwijden** 18:04
Hmm now I can't repro it anymore

**mariusvanderwijden** 18:07
Nethermind still seems to accept transactions like this over RPC:
```
tip := new(big.Int).Mul(big.NewInt(100), big.NewInt(params.GWei))
feecap := new(big.Int).Mul(big.NewInt(1), big.NewInt(params.GWei))

tx := randomTx(f, nonce, price)
tx = to1559Tx(tx, chainid, tip, feecap, price)
```
but they are not mined afaict. Still they should be rejected by the RPC


### 2021-06-09

**marekm3498** 07:52
Strange. That should be something with our RPC endpoint. I'll check and fix it

**marekm3498** 10:23
<@!552133098075193354> We're rejecting these transactions, but it looks like other clients are informing about rejection in their RPC endpoints. We're returning txhash no matter if the tx is valid or not. I'm not surprised that it confused <@!360491619402776577> . However, we'll discuss internally why we're doing it in this way. Maybe, there are some good reasons for that.


### 2021-06-10

**timbeiko** 14:56
<@!130156954273316865> had a question about the JSON RPC spec: what do we return for `baseFeePerGas` on pre-London blocks? Is the field just not there?

**timbeiko** 14:57
The spec seems to show that the block will return a `baseFeePerGas` value in all cases. Is it just 0 pre-London?

**lightclient** 15:12
it appears geth just doesn't return any `baseFeePerGas` pre-london

**timbeiko** 15:19
Yeah, I think that's the sensible thing to do: it would also help know if a chain supports 1559 or not. Is this an easy spec to make to the change?

**lightclient** 16:27
should be pretty easy, i take a stab at it today or tomorrow

**yuppie.eth** 19:11
hi all, im looking for an easy way to watch the TX pool using golang. Is there a good library where this can easily be done?
Main goal is to watch certain TXs and parse them.

**mariusvanderwijden** 19:15
I just wrote something for that: https://github.com/ethereum/go-ethereum/pull/22977

**yuppie.eth** 19:19
In this client, I would use `SubscribePendingTransactions` func in order to just watch _all_ pending TX's, right?

**mariusvanderwijden** 19:20
Yes

**yuppie.eth** 19:23
very cool, but why is the CI failing?

**yuppie.eth** 19:24
```
ethclient/gethclient/gethclient_test.go:184:11: unnecessary conversion (unconvert)
    if uint64(result.Nonce) != nonce {
             ^
util.go:46: exit status 1
```

**mariusvanderwijden** 19:27
Our linter is pretty rigorous

**yuppie.eth** 19:27
I don't think this is the channel for that kind of discussion lol

**yuppie.eth** 19:27
That's cool. Hope the PR gets merged soon!

**yuppie.eth** 19:30
Next question -- If I'm sitting here mining ETH on my GPU -- Can I use that as my ETH node?

**yuppie.eth** 19:31
Can I watch the TX pool there?

**mariusvanderwijden** 19:31
<@&595685821026271242> ^

**mariusvanderwijden** 19:34
No, your GPU does not verify the blockchain. It receives work packages from the mining pool which are only hashes of the blocks.
So you don't even know which transactions your mining on. 
You need to setup a geth node to watch the txpool (might be able to run it in `syncmode=light` but I'm not sure about that)

**yuppie.eth** 19:35
I'm trying to decide if I should run my own node (resources required? raspi ok?) or just using CloudFlare's ETH node.

**mariusvanderwijden** 19:39
Just looked it up, you have access to the txpool in the lightclient.
So you can start your node with `syncmode=light` which requires ~10 GB and can be run easily on a raspi

**yuppie.eth** 19:40
Realistically, when do you think your PR will be merged?

**yuppie.eth** 19:40
and a new release cut?

**yuppie.eth** 19:42
does geth just run a js interpreter locally?

**mariusvanderwijden** 19:42
Don't know if it will be part of the next release as we have a lot of stuff to do with London. 
Next release is probably due monday, so if it's not in by that it will be in 2-3 weeks.

**mariusvanderwijden** 19:43
Yes, for the RPC

**mithril1600** 20:42
this is cool!


### 2021-06-14

**yuppie.eth** 04:08
ok if i have a TX hash that interacts with a contract, how can i see which methods it called?

**lightclient** 04:16
<@!158129453925400577> plug the first 4 bytes of calldata into https://www.4byte.directory/

**yuppie.eth** 04:22
Where can I find the first 4 bytes on etherscan?

**yuppie.eth** 04:24
is that on the "Logs" tab?

**yuppie.eth** 04:32
hm, i found the data

**yuppie.eth** 04:33
but its a multicall

**yuppie.eth** 04:35
`     multicall(bytes[])`

**morten** 13:24
Then you can decode the byte array and check the first 4 bytes of each array item

**samajammin** 14:26
Hey folks - could someone please review/confirm these additions? 🙏 😃  https://github.com/ethereum/ethereum-org-website/pull/3252

**0xraino** 15:36
Is this the up to date fee history spec?
https://gist.github.com/zsfelfoldi/473e29106d38525de6b4413e2ebcddf1

**timbeiko** 15:39
<@!213672586264051717> there's a PR opened: https://github.com/ethereum/eth1.0-specs/pull/212

**timbeiko** 15:39
And there were a few commits done after opening the PR, so I imagine that is more up to date than the spec.

**0xraino** 16:06
<@!552133098075193354> sweet, thanks!

**0xraino** 19:37
Left a comment on the PR: https://github.com/ethereum/eth1.0-specs/pull/212/files#r651221636


### 2021-06-15

**timbeiko** 18:05
Opened an issue to split the JSON RPC spec from the eth1.0 specs repo, feedback welcome: https://github.com/ethereum/eth1.0-specs/issues/213


### 2021-06-16

**timbeiko** 19:25
And the repo is live 🎉  cc: <@!543900561460822016> https://github.com/ethereum/eth1.0-apis

**lightclient** 19:26
already put the code in it 😄

**timbeiko** 19:27
You're quick 😄

**timbeiko** 19:27
I wasn't sure if that was you or the EF devops person lol


### 2021-06-17

**0xraino** 00:53
Regarding the feeHistory api:
If the user requests `n` block count and a highest block higher than chain head, what do we want to do?
1. Return `n` blocks from chain head, thus preserving the expectation of `n` blocks?
2. Find the oldest block from the given highest block number thus preserving the expected `oldestBlock`?

**0xraino** 00:58
I'm going to implement 1 for now until people say otherwise.

**lightclient** 01:14
I’d think there should be an error for an unknown block?

**timbeiko** 01:22
<@!213672586264051717> how does this deal with "pending" blocks? I tend to agree with just having an error, except maybe for the case of head+1, which may include the pending block?

**0xraino** 01:26
<@!552133098075193354>  I don't think we should add that overloading to it, especially since there's a way to signal you want the pending block already.
<@!543900561460822016> We so often try to be clever and find overloads that I forgot error was an option 😅  I like it.

**timbeiko** 01:27
Ok, in that case I'm all in favor of error 👍

**timbeiko** 01:27
It's also most likely that a "future" block is actually quite far in the future (e.g. a typo vs. say HEAD+10), so it seems more logical to error out

**0xraino** 01:33
And just to verify, there's no standardization for error codes or messages, right? Unless they're documented somewhere besides the eth1 specs repo

**timbeiko** 01:35
JSON RPC EIP had this: https://github.com/ethereum/EIPs/blob/master/EIPS/eip-1474.md#error-codes

**0xraino** 01:35
sweet! thanks

**timbeiko** 01:35
If that's not in the new spec, we should think of a way to port it over 😅

**sky.cactus** 01:54
For the fee history API, is there an option for "latest n"?

**0xraino** 02:18
<@301186049323958275> Is it not just `n` for block count and `"latest"` for highest block?

**sky.cactus** 04:55
If that works I'm happy.  I asked the question from mobile and didn't actually look at any spec documents at the time of asking.  😬

**zsfelfoldi** 17:39
yes, that works :)

**robocopsgonemad3303** 20:13
Crosspost from ACD:  https://discord.com/channels/595666850260713488/745077610685661265/855169444002136064

**robocopsgonemad3303** 20:14
tl;dr - should the default block for "latest" be the most recent one with fully synced state?


### 2021-06-18

**timbeiko** 15:35
Can someone explain what the two different "specs" on the JSON RPC repo aim to provide? There are a few new PRs (e.g. https://github.com/ethereum/eth1.0-specs/pull/216) which seem to go for a longer, more descriptive spec vs. the one that is already there (https://playground.open-rpc.org/?uiSchema%5BappBar%5D%5Bui:splitView%5D=false&schemaUrl=https://raw.githubusercontent.com/ethereum/eth1.0-specs/master/json-rpc/spec.json&uiSchema%5BappBar%5D%5Bui:input%5D=false). Is there value in having both? cc: <@!104006934562107392> <@!489256758989029405> <@!543900561460822016>

**lightclient** 15:53
I don't understand the need for the non-openrpc spec. I believe ~95% of the rpc spec can be clearly defined within the bounds of the openrpc format. Most of the "verbose" requirements of the RPC can just be defined with regular expressions and a description. The ~5% that depends on internal interpretations of the spec can be documented clearly in the description. Once we have the rpc spec encoded in the openrpc format we can do lots of nice automated things like run tests against clients in CI and make sure they return correct values. I would prefer we focus our efforts on that rather than the alternative waterfall format.

**alita85** 16:57
This is a widely unanswered question. <@489256758989029405> can answer better as he is the stakeholder for the edgecasing work that we're doing. 

The primary value added is that it very strictly defines the behavior of the endpoints. It is also where edgecase tests come from. A good examine of this is that eth_gasPrice returns a different value based on the ethereum network at large. This is outside of the scope of the standard OpenRPC spec. 

The more verbose specification is an implementor specification which can be used for standardizing the behavior of the JSON RPC client.

I am currently being paid to do both. And when I get paid I tend to default to whoever the stakeholder is (@tkstanczak). I think it would be good to come to a conclusion here before we spend more time and money on something that doesn't appear to have value consensus.

To answer your question more simply, it's meant to be used by people that are actually building the endpoint. The specific edgecases can be automated into tests which are not possible via regex as <@543900561460822016> pointed out, but this will still be done in conjunction.

This appears to be a question of 80 / 20 wherein the remaining 20÷ of the test coverage takes 80÷ of the work. In any other situation I would say that we should not put in the extra effort, but when it comes to communication and consensus between clients on how the endpoints behave it may be worth it. But again, I want to default to my stakeholder <@489256758989029405> to provide the specific value add justification and who else is on board with this.

**lightclient** 17:02
Agreed, we should come to consensus on this. I think it would be useful to have a couple examples of things that are difficult to express in the openrpc format. The main things I can think of are things like `eth_gasPrice` or `eth_estimateGas` where there could be implementations could vary significantly under the hood. Basic getter methods shouldn't really have any edge cases afaik.

**timbeiko** 17:03
Perhaps a dumb question, but do we _want_ to force common behavior in things like `eth_gasPrice`?

**lightclient** 17:03
I think <@!322222239850168331> would like to see clients be closer in their approximations.

**timbeiko** 17:04
IMO this is a case where client teams can actually differentiate themselves and offer a better experience to their users

**lightclient** 17:04
Yeah this is a good point

**timbeiko** 17:04
Not a very strong opinion, but it seems like it may be quite hard for folks to come to agreement + it removes one "degree of freedom" that clients have

**alita85** 17:05
hmm, it would be better if we instead pointed out a subset of the endpoints that are worth edgecasing

**timbeiko** 17:05
And, IMO it's also better to have a case where the return type is defined and clients can provide better algorithms than having clients with their own set of non-standard APIs (e.g. `parity_trace*`) which end up causing massive lock-in, to the extent that other client teams have to then replicate them up to the bugs 😅

**alita85** 17:05
So this is where client review comes in

**mariusvanderwijden** 17:06
I would like to see most endpoints strictly defined and underspecified endpoints being the exception

**alita85** 17:06
Wherein they all read the edgecases and then either agree or reject with the idea being that they can maintain as much or as little freedom as they have consensus for

**mariusvanderwijden** 17:07
Regarding the detail of the specification, I would like to see a good OpenRPC standard and have the edgecases be in the form of test cases rather than in plain english

**alita85** 17:08
Agreed <@552133098075193354> but this is why review is important

**alita85** 17:09
<@360491619402776577> that sounds reasonable. Keep in mind that the plain English is the way that it is because it's the equivalent of describing explicit test cases

**alita85** 17:10
All of which are derived from data driven experimentation to maximize its translatabikity once we get to that stage

**tkstanczak** 17:10
Hi guys, the specs to be provided are EIP-1474 basic spec, OpenEthereum spec and edge cases

**tkstanczak** 17:11
For each endpoint we will have three sections -> EIP-1474 style explanation of types, technical OpenEthereum like spec and edge cases for implementers and test builders

**tkstanczak** 17:11
This is based on multiple meetings where various stakeholders were invited to discuss together

**tkstanczak** 17:12
<@!543900561460822016> you may want to watch the recordings of this discussion to see various requirements that various stakeholders had:  https://github.com/ethereum-oasis/eth1.x-JSON-RPC-API-standard

**lightclient** 17:12
thanks, i'll check them out!

**lightclient** 17:38
<@!489256758989029405> seems like there are passcodes on most of the calls after the second one?

**gregthegreek** 17:46
I honestly think they need to be closer or we’re all going to just use the same client.

**gregthegreek** 17:47
For some of our software we have to use specific commits because I don’t trust the gas price

**gregthegreek** 17:47
We shouldn’t expect the differentiation from something that is so core to the protocol.

**gregthegreek** 17:49
If client teams want to differentiate by having the ability to spin up 100 mempools and maybe 10 instances of chain syncer that can be tied together so be it, but not having the gas the standard to some degree of error seems wrong.

**lightclient** 17:50
From what i was able to see, on call 2 (asia / pacific) at 45:55 it appears everyone was sold on open rpc? So i'm not sure why 1474 format continued to be pursued. On the agenda, it seems like openrpc spec is an auxiliary item to the spec pipeline, but imo this is confusing because it is actually a stand alone spec of json-rpc?

**lightclient** 17:51
<@!88765147048333312> do you have any insight on why openrpc wasn't pursued as the canonical spec format?

**lightclient** 17:54
I'm sorry I'm bringing these things up now and I wasn't involved in these original calls. It looks like the group did great work on deciding how to go about this spec work and I agree with everything in the pipeline except the EIP-1474 work. I strongly believe OpenRPC can replace the EIP-1474 format and it will make the rest of the things in the pipeline easier -> auto-generate docs for ethereum.org, derive test cases from the spec itself, and more

**gregthegreek** 17:54
Afaik Virgil was trying to get it going. But ya

**gregthegreek** 17:55
That sorta stopped

**alita85** 20:12
We're doing it in open RPC and then the edge cases are in markdown

**lightclient** 20:44
i guess i’m confused then because the openrpc spec isn’t done yet

**alita85** 20:58
ah, it's in the works. Remember that I have worked approximately 2-3 weeks in total in terms of actual time spent and the OpenRPC that you mentioned previously was introduce about a week ago (in this time scale) and I've been hiring / training someone. So it's in progress, I can share you what I have so far if you want?

**lightclient** 21:01
i think it’s best if you just open a draft PR against the eth1.0-apis repo

**lightclient** 21:01
that way we can follow along and comment on things in the open

**alita85** 21:01
will do that today

**lightclient** 21:11
thank you <@!104006934562107392>!


### 2021-06-19

**yuga.eth** 02:01
HI all! I just wanted to call out that the current Calaveras network (http://18.224.51.102:8545) returns the field "baseFee" for block objects, e.g. eth_getBlockByNumber, rather than "baseFeePerGas" as in the spec. I think it's Besu currently running Calaveras? This should probably be fixed.

**tkstanczak** 09:26
it is pursued

**tkstanczak** 09:26
OpenRPC is one of the specs to deliver

**tkstanczak** 09:27
<@!104006934562107392> mentioned there are licensing issues and that it needed to be rewritten and that this work has started, <@!104006934562107392> what is the timeline for the OpenRPC? (I wrote it before seing Alita's response above)

**tkstanczak** 09:28
If someone would like to help <@!104006934562107392> and <@!181920051333431296>  with writing the spec (for example with the OpenRPC) please reach out to me, I have budget for this work (I wrote it before reading Alita's response)

**tkstanczak** 09:28
In particular if anyone with great knowledge of OpenRPC would like to deliver a full OpenRPC spec -> please DM me - > we want this to happen

**sky.cactus** 09:36
I believe <@543900561460822016> submitted a PR that did a rewrite of the OpenRPC stuff from scratch (not copying anything from the Apache licensed one).

**lightclient** 14:29
yes you can find it here https://github.com/ethereum/eth1.0-apis

**timbeiko** 16:25
cc: <@&836981603216654336>


### 2021-06-20

**suburbandad_** 01:08
I think we are running a non-release version of besu on calaveras, will fix.  Thx for the heads up

**alita85** 05:13
<@!543900561460822016> here's the PR: https://github.com/ethereum/eth1.0-apis/pull/2

**alita85** 05:13
I'll be able to get this done by next meeting

**alita85** 15:06
<@543900561460822016> can you please add me with admin access to the apis repo? The freedom will make it easier to work on the rpc stuff

**lightclient** 15:13
<@!104006934562107392> what sort of things do you need access to?

**alita85** 18:10
I want to be and to make branches and to add / remove people like <@181920051333431296> its fine if you also want to add him and me with write access though

**matkt0** 19:12
we just updated the nodes to the latest version. I just tested a GetBlockByNumber and it's now ok

**lightclient** 19:35
I'd prefer branches be managed externally under your own forks. If you need to collaborate on a certain branch, you can add one another as contributors on your fork. I do the same - this keeps the branch name space on the upstream clean and forces us to follow the same process that external contributors

**alita85** 20:48
how do you keep your fork updated with master?

**lightclient** 20:53
I rebase changes in, so usually `git fetch upstream && git rebase upstream/master`  and repair any conflicts

**alita85** 20:54
huh, okay. the biggest issue is that it's so much easier to keep branches up to date, but if that's easy enough then I guess it doesn't matter

**lightclient** 20:56
you'll have to track the ethereum repo as `upstream` though, so `git remote add upstream git@github.com:ethereum/eth1.0-apis.git` to start tracking

**lightclient** 20:56
replace ssh address with https if you don't use ssh keys `https://github.com/ethereum/eth1.0-apis.git`

**alita85** 20:57
github is so annoying 🤦‍♀️ but okay, thank you for the help


### 2021-06-21

**sky.cactus** 02:01
<https://stackoverflow.com/a/42332860>
```
git checkout origin/master
git pull upstream/master
git reset --hard upstream/master
git push --force origin master
```


### 2021-06-22

**ricmoo** 04:45
I was originally told not to rely on typed transaction type 0 to refer to legacy transactions, but it appears the JSON-RPC is using type 0 for I typed transactions. Is that bow a safe assumption? The 0 is reserved and used for legacy transactions?

**sky.cactus** 04:51
What endpoint is setting type to 0 for legacy transactions?

**sky.cactus** 04:52
0 is *not* reserved for legacy transactions in any specification.

**ricmoo** 04:52
GetTransactionReceipt

**ricmoo** 04:52
0x0

**sky.cactus** 04:52
You are seeing this in production, or in the JSON-RPC spec?

**ricmoo** 04:52
Production. INFURA, Etherscan.

**sky.cactus** 04:52
😖

**sky.cactus** 04:52
This is why we can't have nice things.

**ricmoo** 04:53
I’ve only tested homestead. But have no reason to suspect any different on other networks.

**ricmoo** 04:53
I could try the others.

**sky.cactus** 04:54
1. we'll ask them to stop
2. they'll tell us "it makes things easier for our users"
3. we'll tell them but your users are going to break in a horrible way when we add a type 0 transaction type
4. they'll tell us that they'll deal with that when the time comes
5. we'll proceed to waste hundreds of engineering hours arguing over whether it is acceptable to break those users sometime in the future when we go to add a type 0 transaction

**ricmoo** 04:54
It’s Geth and Parity (or whatever it’s called now).

**sky.cactus** 04:55
I suspect the conversation will go as above no matter who the culprit is.  😢

**sky.cactus** 04:55
Though, depending on the culprit, avoiding future pain may sit better with some than others.

**sky.cactus** 04:55
<@543900561460822016> Do you happen to know which client is putting `0` for the transaction type of legacy transactions?

**ricmoo** 04:55
I mean, we could also just reserve type 0 (along with 0x19). That still gives us like 126 types? And eth2 will use a different format, so that should be enough types for the next bit, no? 🙂

**ricmoo** 04:56
Well. To be honest, type 0 would make my life easier. Although, my life would be equally useful is -1 was used.

**ricmoo** 04:56
But a number would be nice.

**sky.cactus** 04:57
You mean you want a discriminated union?
```ts
type Transaction = { type: 0, ... } | { type: 1, ... }
```

**sky.cactus** 04:58
I can appreciate how that might be marginally easier than:
```ts
type Transaction = { type: never, ... } | { type: 1, ... }
```

**lightclient** 04:58
geth uses 0 for legacy txs internally https://github.com/ethereum/go-ethereum/blob/5228b2a353726c7b163a534f5145e2f554c497dc/core/types/transaction.go#L45

**ricmoo** 04:59
Oh, more that the return type is `number` instead of `number | null` everywhere, which also means all consumers have to use `(tx.type == null) thingA: tx.type`.

**sky.cactus** 04:59
```ts
switch (transaction.type) { ... }
```
vs
```ts
if ('type' in transaction) { ... } else switch (transaction.type) { ... }
```

**sky.cactus** 05:00
I think I can be convinced to "reserve" a type for legacy transactions just from a usability standpoint.

**lightclient** 05:00
i guess the rpc is not omitting it for legacy txs?

**ricmoo** 05:00
a: Record<number, Thing> = …; return a[tx.type] is nice and easy.

**ricmoo** 05:01
Null checks are just unpleasant for everything. Especially if we can easily have a canonical value in the same type. 0xff is fine too. But something. 🙂

**ricmoo** 05:03
I can just make type 0 become type -1. But I’d rather not deviate too far if it is just going to be accepted as the canonical value, then some things will use 0 and ethers -1.

**sky.cactus** 05:04
Don't do negatives.

**sky.cactus** 05:05
The Ethereum protocol goes to great lengths to avoid negative numbers, they cause a ton of interoperability problems.

**ricmoo** 05:05
Well they get converted before they hit the network.

**ricmoo** 05:06
I already use -1 in serializeTransaction to be explicit to use legacy. Because there needs to be *a* number.

**ricmoo** 05:08
tx = { type: null, value: 100 }

should not be treated critically different, and generate completely different output from:

tx = { type: undefined, value: 100 }

**ricmoo** 05:09
Keep in mind ethers is largely porcelain, so negative numbers are isolated. But I would prefer 0. 🙂

**sky.cactus** 05:09
IMO you shouldn't be using `number` in ethers (as I believe I have expressed before).  😁

**ricmoo** 05:09
Yes, but that change cannot be made in v5.

**ricmoo** 05:09
And a major version change isn’t ready yet.

**sky.cactus** 05:10
If you are passionate about this and have the time, I think the best way to get `0` as reserved is to create the doc I mentioned in <#779922457631916064>.  It is on my todo list, but far enough down that it will probably never actually get done.

**ricmoo** 05:10
(I’m working on it though, and am quite excited for it. :))

**sky.cactus** 05:10
If we had that list, we would have a place to reserve values, which would let us reserve 0.

**ricmoo** 05:10
Yeah. My todo list still has 3 EIPs to update. :p

**ricmoo** 05:11
Where does this list need to live?

**sky.cactus** 05:11
eth1.0-specs seems ideal.

**ricmoo** 05:11
Ok. I just check out the repo and make a PR?

**ricmoo** 05:12
I’m pretty passionate that 0x19 gets reserved. 🙂

**ricmoo** 05:13
Make a new folder in the root?

**ricmoo** 05:13
I can get that together.

**sky.cactus** 05:22
I'm not sure, that is part of the challenge.  😬

**sky.cactus** 05:22
<@552133098075193354> would be a good person to talk to about getting a place for a living document that tracks reserved secp256k1 signature prefixes.

**sky.cactus** 05:23
I'm pretty confident that eth1.0-specs is the right place, but I'm not sure *within* that where to put it.

**sky.cactus** 05:23
Maybe just create a folder called "lists" and put it in there?  😁

**ricmoo** 05:26
Ok. 🙂

**ricmoo** 05:26
I’ll ping him in a PR. 🙂

**sky.cactus** 05:32
0, 1, leading legacy transaction bytes (I forget what they are, but it is a pretty constrained range), 19, and 3 should all be reserved I think.

**sky.cactus** 05:33
And 2.

**sky.cactus** 05:33
`[0,1,2,3,19,...valid_first_bytes_of_legacy_transaction]`

**sky.cactus** 05:33
<@358385024573243393> ☝️

**ricmoo** 05:34
What is 3?

**sky.cactus** 05:34
0 = legacy transactions
1 = 2930
2 = 1559
3 = 3074
19 = signed message

**ricmoo** 05:34
I’ve added 0, 1, 2 and 0x19 so far.

**ricmoo** 05:34
Ok. I’ll look up and add 3 now. 🙂

**sky.cactus** 05:34
https://eips.ethereum.org/EIPS/eip-3074


### 2021-06-25

**alita85** 00:01
<@!543900561460822016> <@!301186049323958275> <@!489256758989029405> <@!360491619402776577> , I'm working with <@!181920051333431296> right now on the JSON RPC, and he's curious if someone would be free for a 15 minute crash course on how to setup a private test network / test node for a client? I can also do this, but I'm not extremely well versed yet and I think getting more info from those with direct experience with clients would be useful. <@!543900561460822016> if you'd be wiling that would be very helpful because Jared is currently using geth.

**timbeiko** 01:21
<@!104006934562107392> not sure if this is helpful, but Besu had a tutorial: https://besu.hyperledger.org/en/stable/Tutorials/Private-Network/Create-Private-Network/

**timbeiko** 01:21
I suspect it's pretty similar with Geth

**alita85** 01:42
cc <@!181920051333431296>

**alita85** 01:43
thanks <@!552133098075193354> !

**sky.cactus** 05:02
```
./Nethermind.Runner --config spaceneth
```

**mariusvanderwijden** 06:15
`geth --dev --http console`


### 2021-06-30

**alita85** 15:58
<@!489256758989029405><@!301186049323958275> <@!543900561460822016> thread about the JSON RPC edgecase formats


### 2021-07-01

**tkstanczak** 04:07
hi Alita, which thread?

**sky.cactus** 04:09
I believe Alita is blocked on the JSON-RPC stuff around differences of opinion about path forward between you and lighclient/me and was hoping to get resolution.

**sky.cactus** 04:10
Specifically, lightclient and I think we should use OpenRPC for the spec, while it sounds like you would like to use some other format?

**sky.cactus** 04:10
It is also possible there is just some miscommunication and we just need to resolve that.  😄  <@489256758989029405>

**sky.cactus** 04:12
<@489256758989029405> This comment from <@543900561460822016> I think is the end of the last discussion: https://discord.com/channels/595666850260713488/804019759934078987/855504737411399730

**tkstanczak** 04:12
everybody agrees on OpenRPC

**tkstanczak** 04:13
as one of the deliveries

**tkstanczak** 04:13
and this is being worked on

**sky.cactus** 04:13
Which was in response to this comment by you: https://discord.com/channels/595666850260713488/804019759934078987/855494817047511070

**tkstanczak** 04:13
lightclient made a comment that he wants the edgecases in prose

**tkstanczak** 04:13
I said to Alita to ignore this

**sky.cactus** 04:13
I agree with lightclient that having 3 separate specs is going to be a nightmare to maintain.

**sky.cactus** 04:14
They will almost certainly end up out of sync with each other and one or more will end up unmaintained.

**tkstanczak** 04:14
EIP-1474 spec can be generated automatically from OpenRPC, right?

**sky.cactus** 04:14
In *theory* with enough engineering work you can generate anything out of anything these days.  😉

**tkstanczak** 04:14
I just want a human readable spec generated for users -> it can be auto generated from OpenRPC

**sky.cactus** 04:14
I don't get the impression that we have the engineering resources available to build such things at the moment though.

**yambo** 04:15
I like this thinking 😎

**sky.cactus** 04:16
Hmm, trying to find a link to the OpenRPC rendering tool...

**sky.cactus** 04:16
Ah, here it is: https://playground.open-rpc.org/?uiSchema%5BappBar%5D%5Bui:splitView%5D=false&schemaUrl=https://raw.githubusercontent.com/etclabscore/ethereum-json-rpc-specification/master/openrpc.json&uiSchema%5BappBar%5D%5Bui:input%5D=false

**sky.cactus** 04:16
That is what we get out-of-the-box with OpenRPC (almost no engineering required, just some initial setup).  IMO, this is significantly better than EIP-1474 style in terms us UX.

**tkstanczak** 04:20
can we use the OpenRPC rendering tool?

**sky.cactus** 04:21
I believe so.  We want the spec itself to be CC0, so there is work being done to whitebox rewrite it, but I believe a lot of hosting/infrastructure for Ethereum website and such is built using Apache/MIT stuff.

**tkstanczak** 04:23
and OpenRPC rendering is a tool that we have to keep using for refreshing the page or it is code that we deploy?

**tkstanczak** 04:23
when I mean EIP-1474 I mean readability for humans

**tkstanczak** 04:23
it is not like it has to follow exactly the same pattern

**sky.cactus** 04:23
My understanding is that the renderer is dynamic, meaning it just gets fed a spec file at runtime and it will render it.

**tkstanczak** 04:24
what is the license of the renderer?

**sky.cactus** 04:24
Yeah, I find OpenRPC when rendered using the above tool to be more human readable than 1474.

**sky.cactus** 04:24
Could be personal taste though?

**tkstanczak** 04:24
not necessarily, I mean that I see no huge conflict with the requirement if this renderer is used

**sky.cactus** 04:24
Looks like Appche 2.0 for the render (which I think is fine).

**tkstanczak** 04:25
deliveries: 1) technical OpenRPC to be available for auto generators / auto validation tooling whowver would like to write it; 2) human readable (EIP-1474 style) spec; 3) edge cases for testing purposes

**sky.cactus** 04:25
<https://github.com/open-rpc/playground> it is basically a react app that just takes in an OpenRPC document and renders it and adds in the little tool for live testing of endpoints (which is a pretty rad feature IMO).

**sky.cactus** 04:26
Would (2) be satisfied by the OpenRPC renderer then?

**tkstanczak** 04:26
I think that example field would be nice for each method for the JSON RPC spec on top of what OpenRPC renderer does

**sky.cactus** 04:26
For (3) I didn't realize you wanted something that was written in a way that was automatically testable.  That complicates things and I don't think we have a solution for that yet.

**tkstanczak** 04:27
I think Apache 2.0 is permissive but would need to confirm with OASIS

**tkstanczak** 04:27
is the OpenRPC spec itself permissive enough to use it?

**sky.cactus** 04:27
I think it would come out cheaper for us to add support to OpenRPC for examples (if it doesn't support them natively) than to build a separate spec/renderer just to present examples.

**sky.cactus** 04:28
No.  Has to be CC0.  <@543900561460822016> did a whitebox re-implementation that we are migrating to because of that.

**tkstanczak** 04:28
I do not mean the Ethereum spec in OpenRPC

**tkstanczak** 04:28
I mean the spec of OpenRPC spec

**sky.cactus** 04:28
Oh, OpenRPC itself is Apache 2.0 I think?

**sky.cactus** 04:28
Pretty much everything from ETC community is Apache 2.

**sky.cactus** 04:29
As I understand it, for Ethereum, the critical bit is that specifications for Ethereum be CC0.

**tkstanczak** 04:29
generator does not seem to have a license specified

**tkstanczak** 04:30
this is in Apache 2.0 : https://github.com/open-rpc/meta-schema

**sky.cactus** 04:31
Generator is Apache 2.0, just doesn't have a LICENSE file in the project root:
<https://github.com/open-rpc/generator/blob/master/package.json#L31>

**tkstanczak** 04:31
this too: https://github.com/open-rpc/spec

**sky.cactus** 04:32
Yeah.  Apache 2.0 is fine for tooling and pretty much everything except this one, which we have to whitebox rewrite: <https://github.com/etclabscore/ethereum-json-rpc-specification>

**tkstanczak** 04:34
lightclient did or Alita?

**sky.cactus** 04:34
<@543900561460822016> Where is your whitebox re-implementation of Ethereum JSON-RPC in OpenRPC with CC0 license?

**lightclient** 04:35
https://github.com/ethereum/eth1.0-apis

**tkstanczak** 04:35
https://github.com/ethereum/eth1.0-specs/commits/master/json-rpc/spec.json

**sky.cactus** 04:35
I believe it isn't as complete yet as the ETC version, but IIRC it is a very solid starting point to work from.

**sky.cactus** 04:37
This one is the Apache 2.0 licensed one copied from ETC.  We would like to move away from that ASAP and build on the CC0 one linked above.

**tkstanczak** 04:37
<@!104006934562107392> are you aware of lightclient's rewrite or you are rewriting it separately?

**sky.cactus** 04:37
We used it to start just so we could explore using OpenRPC in general.

**sky.cactus** 04:37
We talked about it on the EIPs call last night/this morning.

**sky.cactus** 04:38
Which is what lead to this conversation.  🙂

**sky.cactus** 04:38
(speaking weakly on behalf of Alita only because I think they are in a time zone that means they may respond slowly to a conversation right now)

**lightclient** 04:39
they are aware because they opened this PR to the repo: https://github.com/ethereum/eth1.0-apis/pull/2

**tkstanczak** 04:39
I think I am less likely to be in a timzeone to respond than Alita 😄

**tkstanczak** 04:43
[attachment: unknown.png]

**tkstanczak** 04:44
[attachment: unknown.png]

**tkstanczak** 04:44
<@!181920051333431296> <@!104006934562107392> if your commits copy paste from OpenRPC spec then is it a risk of invalidating lightclient's work of rewriting to get the license clean?

**tkstanczak** 04:48
[attachment: unknown.png]

**tkstanczak** 04:48
[attachment: unknown.png]

**tkstanczak** 04:49
This doesn't look to me like it is coincidental .

**sky.cactus** 05:07
That description for chain ID is from https://eips.ethereum.org/EIPS/eip-695

**sky.cactus** 05:07
And the other is from the eth.wiki JSON-RPC docs: https://eth.wiki/json-rpc/API

**sky.cactus** 05:08
Note: I *do* agree with <@489256758989029405> that we need to be extremely careful about not copying anything from the ETC Ethereum OpenRPC spec.  I am just mentioning here that I think the ETC OpenRPC spec actually copied a large amount of their content from Ethereum's CC0 documentation (perfectly fine legally) so there is likely to be some overlap if we source from the same places.

**sky.cactus** 05:20
<@489256758989029405> In order to unblock progress on the JSON-RPC front, is it reasonable for now to move forward with a focus on OpenRPC (white box, no copying from Apache 2.0 OpenRPC) while we continue to debate the merits of presentation (human readable version) and automated edge case testing solution?

**sky.cactus** 05:20
I have thoughts on both of those, but I am concerned that the people working on the JSON-RPC stuff right now are a bit blocked on the disagreement on the latter two things.

**tkstanczak** 05:20
makes perfect sense to me

**sky.cactus** 05:21
I think Alita is planning a call this weekend where we can try to hash out the details of the latter two things, or at least make sure everyone is on the same page in terms of requirements for them.

**tkstanczak** 05:21
as for focus yes, it doesn't mean that some things cannot happen in parallel since we have both Alita and Jared working on it

**sky.cactus** 05:21
I'm also fine with continuing the discussion here.

**tkstanczak** 05:21
call / here both work for me

**sky.cactus** 05:22
I have a pretty strong preference to keep everything in one document.  OpenRPC has tooling already built around it that is pretty nice, so that is my preference.

**sky.cactus** 05:23
For the documentation, my inclination is to use the stuff the ETC team built for rendering, and perhaps submit some upstream PRs if we want additional features added (like example payloads/responses which I think is a cool idea).

**sky.cactus** 05:24
As for edge case testing, I similarly would rather see us enhance OpenRPC and OpenRPC tooling rather than build our own.

**sky.cactus** 05:24
One can imagine building the test cases directly into the OpenRPC spec and enhancing the renderer such that it presents those edge cases in a nice way.  For example, a test case that describes an example response when a a given block is not yet mined.

**sky.cactus** 05:25
This could be presented to users in a friendly way, and also used by automated testing tools for spec compliance testing.

**tkstanczak** 05:26
If we described edge cases in the text file in a simple table format then they should be easily transferrable to OpenRPC ahen we actually find a way of expressing them there?

**tkstanczak** 05:26
Edge cases work is time consuming as it requires launching multiple clients, verifying outcomes and so on.

**tkstanczak** 05:27
If there is a way of adding it to OpenRPC then it would be my preference too but I would not like the 'pending OpenRPC' format to stop the progress on collecting edge cases.

**tkstanczak** 05:28
Collecting edge cases is long. They can be reformatted later IMHO.

**sky.cactus** 05:31
I think I'm generally in agreement, but with the caveat that we don't waste effort on figuring out a "format" for the edge cases until we have some general agreement on where they will live long term.  Basically treat it like internal data gathering (can just be a spreadsheet, text document, whatever) until we have a more permanent home for it.

**sky.cactus** 05:32
If we agree that whatever format is used for now is purely internal, then I'm fine with continuing and letting the people doing the leg work choose whatever format they want for their edge case documenting work.

**alita85** 12:01
Okay, in this case we will continue as normal and submit edgecases with a loose format. Right now that is a markdown file with a table and edgecases labeled in a cascading format. I spoke with OpenRPC and they mentioned they may include the ability to reference an MD file in the spec itself so that we don't have to write MD in JSON format.

**lightclient** 13:09
I still prefer to just note the edge cases in the OpenRPC method description for now and focus on improving the typing of the methods along the way

**lightclient** 13:09
but if i'm in the minority, just continue on

**lightclient** 13:09
i would prefer to not merge internal documents in official repositories though, so we should figure out how to deal with that

**sky.cactus** 13:11
It sounds like the tentative plan is for Alita and Jared will track edge cases however they like in an unofficial capacity for now, and then once we agree on the right place to codify that we can migrate it over.

**sky.cactus** 13:12
Is your concern just that right now that is going into an "official" location, and it would be preferable to live in a more-obviously-internal location (like HackMD)?

**lightclient** 13:13
my concern is i) a lot of the "edge casing" can just be done as part of the openrpc spec via types / regex, so IMO it would be more productive to start ramping onto that. I'm also a lot more likely to review these things since I am actually looking at a final version vs. an intermediary version. ii) yes, i prefer to avoid merging internal docs into official repositories

**sky.cactus** 13:16
I do agree that a strict type system can deal with many "edge" cases.

**sky.cactus** 13:16
There are others that are less obvious that we need a way to deal with (the part that requires more discussion).

**lightclient** 13:16
also, IMO a lot of the edge casing should just be immediately used to change the spec to not have an edge case

**lightclient** 13:17
e.g. why do clients return a value for `eth_gasPrice` if they haven't even synced to the head of the chain??

**sky.cactus** 13:43
Ideally, but that is likely not pragmatic.

**alita85** 16:24
The problem with unofficial is we need to collect client consensus which can take time and so is best we start asap. Wrt the non edgecases, I agree. Sometimes we may make a mistake and include one by accident. In this case we with remove it

**alita85** 16:24
In some capacity as well we are simply collecting test cases

**alita85** 16:25
So there is still value if in the future you want to switch it from MUST to MUST NOT


### 2021-07-02

**superfreek** 16:56
theres support for ExamplePairings, which couples example payloads/responses, populates the 'try it now' when available, heres an example: https://playground.open-rpc.org/?url=https://raw.githubusercontent.com/open-rpc/examples/master/service-descriptions/api-with-examples-openrpc.json

**bayesianmind** 17:04
I'm looking to learn about available tooling - I'd like to extract data from the chain, for example to plot the total supply of an ERC-20 token over time. My best idea currently is to programatically fork a ganache client forked to successively later blocks, call totalSupply() on the token, and iterate. Any other recommended ways to look into doing this?

**superfreek** 19:26
core-geth does something similar to 1474, generates markdown out of an openrpc document to produce this site via mkdocs: https://etclabscore.github.io/core-geth/JSON-RPC-API/modules/eth/

I believe its a custom markdown generator though, I think the code is here: https://github.com/etclabscore/core-geth/blob/e9b5f6068ebfa4445fa66ad126d29b5ae9adaebb/ethclient/docsgen_test.go

**lightclient** 19:42
that's really awesome


### 2021-07-03

**sky.cactus** 09:23
<@543900561460822016> Did you ever coordinate a meeting for this weekend re: JSON-RPC?

**lightclient** 13:39
it was cancelled afaik


### 2021-07-06

**alita85** 07:06
ah yeah it was cancelled because it seemed that we had reached consensus. Here's the OpenRPC spec ready for review <@!301186049323958275> <@!543900561460822016> <@!489256758989029405> https://github.com/ethereum/eth1.0-apis/pull/2

**lightclient** 16:21
Thanks for the review <@!88765147048333312>! Could you possibly help me understand the preferred layout of openrpc specs, with respect to alias types to specific meanings in the spec? For example, the `miner` property of `block` is an `address`, is there a need to also create a `Miner` alias for `address`? Would a `title` not suffice?

**superfreek** 16:22
not sure, i think <@!104006934562107392> was referring to `methods => content descriptors => json schemas`, and content descriptors as the alias in that example

**lightclient** 16:23
what is the difference between `content descriptors` and `json schemas`?

**superfreek** 16:25
to keep the parameter name separate from a type

**lightclient** 16:27
i thought that was the purpose of the key in `properties`?

**lightclient** 16:27
https://github.com/ethereum/eth1.0-apis/blob/29ebf73b0c6c465d3e9c9c6348aa6ea50c4dcfca/openrpc.json#L910-L913

**superfreek** 16:29
for typescript and typed languages you get named params:

`type Addition = (first: Integer, second: Integer)`

for jsonrpc it gets you 

`paramStructure: "by-name"` or `"by-position"`  and defaults to `either`

**lightclient** 16:30
i guess i don't understand why that isn't derived from the property key?

**superfreek** 16:31
because this gives you the same spec for both, and if you just had a json schema you'd need to rewrite the whole spec with an `anyOf` to support both arrays and objects as params

**lightclient** 16:32
ah so json-rpc by default accept either an object or array?

**superfreek** 16:32
yea

**lightclient** 16:33
if so, i guess i still don't understand why you can't use the property keys? 😦 what about that is different from aliasing a type?

**lightclient** 16:34
properties key => object key, properties order => array order

**superfreek** 16:34
lol its definitely been brought up, but the separation is better for code generation, and lines up with openapi that we forked, having `name, summary, description, schema, deprecated`

**superfreek** 16:53
and the property keys would just be for by-name, and you'd need `type: "array", items: {}` for by-position

**alita85** 17:34
<@!543900561460822016> yeah the repeating is purely a workaround for the way that schemas work in open rpc

**alita85** 17:35
alternatively we could automatically do this in the compile step

**alita85** 17:35
to avoid repeats

**lightclient** 17:35
it sounds like it has to do with client generation though, not openrpc

**lightclient** 17:36
but let me keep looking into this

**alita85** 17:36
sounds good, not exactly sure what you mean.

**lightclient** 17:38
> for typescript and typed languages you get named params
to me this is unrelated to openrpc, but has to do with how you automatically convert a spec to a client

**superfreek** 17:52
object keys aren't required to be order preserving

**lightclient** 17:55
how do content descriptors fix this though? they're still objects

**lightclient** 17:55
i don't see anywhere where a canonical ordering is set?

**superfreek** 17:55
params is an array of content descriptors that have names

**lightclient** 17:56
i see

**superfreek** 17:56
for by-position, just uses the ordering in the array, for by-name, uses the names as keys

**lightclient** 17:57
but in the etc spec, you aren't defining the ordering, you're linking to a content descriptor? https://github.com/etclabscore/ethereum-json-rpc-specification/blob/97178e7dc3b417318e2977171254f6e21d080076/openrpc.json#L180

**lightclient** 17:57
so i don't understand the need for the indirection - why not just link to the schema there?

**lightclient** 17:58
which eventually refs back to the unorder tx schema: https://github.com/etclabscore/ethereum-json-rpc-specification/blob/97178e7dc3b417318e2977171254f6e21d080076/openrpc.json#L1473

**superfreek** 17:58
that maps to `params: [{from: "0x0"}]` nicely, but if geth support by name, it would support `params: { transaction: { from: "0x0" } }`

**lightclient** 18:01
so it's only necessary to create content descriptors for top level params of methods?

**lightclient** 18:02
e.g. `nonce` doesn't need a content descriptor because it always has to be named, but `transaction` should?

**superfreek** 18:02
yes, and they are used as top level result 'descriptors'

**superfreek** 18:03
result descriptors are debatable, as they are pretty simple, but it helps lib builders and tooling if they just have to deal with top level contentdescriptors

**lightclient** 18:03
okay i think can get on board with that, but things like `Miner` IMO shouldn't have content descriptors since they are not exposed at the top level

**superfreek** 18:05
yea, i actually liked the way you had your rewrite with no reffed content descriptors

**superfreek** 18:05
but at some point you probably gotta re-use em


### 2021-07-07

**p_bitfly** 10:59
when will https://eth.wiki/json-rpc/API be updated for eip 1559?

**p_bitfly** 11:00
especially the eth_sendTransaction call

**timbeiko** 12:43
<@!471975503859810316> eth.wiki is out of date, the latest spec for JSON RPC is at https://github.com/ethereum/eth1.0-apis

**p_bitfly** 12:52
thanks, maybe consider updating https://github.com/ethereum/wiki/wiki/JSON-RPC as its the first google hit when searching for the json api

**timbeiko** 13:12
Will do, thanks!


### 2021-07-08

**timbeiko** 18:13
<@!471975503859810316> updated: https://github.com/ethereum/wiki/wiki/JSON-RPC

**timbeiko** 18:13
I'll also submit a PR to the wiki page that was linked htere to also point to eth1.0-apis

**timbeiko** 18:27
PR merged: https://github.com/ethereum/eth-wiki/commit/05aae71a027d93274c081d94293b3ddb988648d1 trying to figure out how the UI updates


### 2021-07-09

**adewale0351** 16:15
Hello everyone, Please can anyone point me to where I can  find new json-rpc methods introduced with the hard fork?


### 2021-07-10

**perama** 12:47
https://github.com/ethereum/eth1.0-specs/commit/45d49bf403e0a5ec356e4940cf15800d0a59a661#diff-c56024dc5c5982b3df8a0e683e2e340ff092b384030ce455e4a4b45239a43b81

The hard fork is separate from the json-rpc in that it is not consensus-impacting. The link is to a new endpoint, returning information about fee history. There is also a change to behaviour of effectiveGasPrice:

https://github.com/ethereum/eth1.0-specs/commit/297e6b7c2c409e1dc7566304d1f10720f299c640#diff-c56024dc5c5982b3df8a0e683e2e340ff092b384030ce455e4a4b45239a43b81

Plus, the base fee is a new value returned in the block header: which can be seen searching "basefeepergas" https://github.com/ethereum/eth1.0-specs/blob/master/json-rpc/spec.json


### 2021-07-15

**matkt0** 07:42
Regarding changes related to gasPrice in RPC methods :
- Legacy transaction pre london (gasPrice)
- 1559 transaction post london (effectivePriorityFeePerGas)
And the question is for Legacy transaction post london should we return the gasPrice or the effectivePriorityFeePerGas (gasPrice-baseFee)?

**sky.cactus** 08:09
The receipt should have `effectiveGasPrice` I think?

**sky.cactus** 08:09
`effectivePriorityFeePerGas` can be calculated from that and the block header.

**sky.cactus** 08:10
In a perfect world, the transaction should only contain transaction data.  It should be the receipt that contains the all of the data that is only available *after* a block has been mined.

**sky.cactus** 08:11
Unfortunately, for legacy reasons there are a number of fields returned with the receipt that are unavailable until after mining (like block number, block hash, etc.).  I don't think we should go and break those, but I don't think we should be adding *more* stuff to that set.

**matkt0** 12:37
The question if I remember correctly was to put gasPrice for 1559 transactions returned when calling eth_getTransactionByHash for example. And if I remember well it had been said to put effectivePriorityFeePerGas in the gasPrice field in this case for mined transaction and maxfeePerGas for unmined. But maybe I misunderstood .  I'm not talking about the recepit .

**timbeiko** 14:59
That's correct.

**matkt0** 15:17
Ok thank you and for the transaction legacy pre / post london gasPrice will  always be gasPrice

**timbeiko** 15:54
Yep 👍

**matkt0** 16:23
ok thanks


### 2021-07-19

**timbeiko** 15:48
<@!202397237962211328> there's a comment from <@!130156954273316865> about the default values for `eth_feeHistory` on the spec: https://github.com/ethereum/eth1.0-specs/issues/271https://github.com/ethereum/eth1.0-specs/issues/271

**zsfelfoldi** 17:29
thanks, will fix it soon


### 2021-07-20

**ryanleeschneider** 22:44
I noticed that the openRPC schema has `Integer` which is defined here: https://github.com/ethereum/eth1.0-specs/blob/master/json-rpc/spec.json#L1788

But that doesn't fully enforce/encode the `QUANTITY` logic from the JSONRPC page: https://eth.wiki/json-rpc/API

Namely the removal of leading zeroes (e.g. "0x3" vs "0x03").  Is `Integer` meant to be a superset of `QUANTITY` that also accepts leading zeroes or does it just need to be more strictly defined?

**lightclient** 23:04
I think it needs to be more strictly defined


### 2021-07-29

**trent_vanepps** 17:27
does anyone know of any posts with summaries of JSON RPC changes related to 1559?

**lightclient** 17:34
i could probably write one

**timbeiko** 17:40
<@!543900561460822016> can you just review this 🙂 ?https://hackmd.io/@timbeiko/1559-json-rpc

**lightclient** 17:40
even better 😍

**lightclient** 18:32
<@!552133098075193354> looks pretty good, just expanded a bit to describe the changes and left a couple comments / todos

**timbeiko** 18:33
TY!

**trent_vanepps** 19:30
#teamwork

**trent_vanepps** 19:30
add to 1559 resource page?

**trent_vanepps** 19:33
added to Cheatsheet: https://hackmd.io/4YVYKxxvRZGDto7aq7rVkg?view

**fvictorio** 19:44
<@!552133098075193354> `eth_sendTransaction` should be included too, shouldn't it? And also `eth_estimateGas`

**fvictorio** 19:45
It might also be worth mentioning that the `"pending"` block returns the next base fee, but maybe that's out of scope, idk

**lightclient** 20:29
<@!130156954273316865> you're right - i'll add them

**timbeiko** 20:37
Cheatsheet already in the resources ➿

**trent_vanepps** 20:38
no i meant add your doc

**trent_vanepps** 20:38
maybe you already did haha

**timbeiko** 20:39
The cheetsheet is in the resource page, so it would be a weird "double link" to have the JSON RPC stuff, and there isn't anything really related to implementers in the resoruces pages.

**perama** 23:10
Just a smol note: the eth_FeeHistory should be eth_feeHistory I think


### 2021-07-30

**timbeiko** 15:54
We discussed the 1559-txn `gasPrice` field on the infrastructure call, and <@!358385024573243393> was basically the only one with a strong opinion. 

He said: 
- Deprecating this after the next HF is too soon, given that there is still a ton (50%+, IIRC) of <5.4 ethers usage and this will break them. 
- BUT, we could potentially hardcode this value to `0` at that point to not fully break things, but make it "clearly wrong".
- The long term solution he prefers would be to version the JSON RPC API. Maybe this is something we could consider for the merge? (cc: <@!291925846556540928> <@!425572898787426305>)

In terms of next steps, I think we should:

1. Figure out of `0` is an OK field to return after the December fork 
2. If this SG, merge https://github.com/ethereum/eth1.0-specs/pull/251, as there were no major concerns about the value changing before/after a txn is mined (and all the clients already do that, 1 week from the fork). 

For (1), perhaps we just open another PR when 251 is merged and get feedback on that? WDYT <@!543900561460822016> <@!301186049323958275> ?

**sky.cactus** 16:08
Was there any talk about the current behavior (`gasPrice` return value changes based on time/reorgs) vs the behavior I recommended (`gasPrice` returns a consistent value for 1559 transactions)?

**timbeiko** 16:10
I didn't bring up your suggestion explicitly, sorry! There was no pushback to it returning different behaviors based on time, though.

**sky.cactus** 16:14
I thought <@135612611923279872> was against the variable-return behavior, I'm curious if they changed their mind and if so why, or if they weren't on the call?

**danfinlay** 16:16
I’m pretty comfortable with Micah’s proposal, and also with Ricmoo’s “return 0” one. Not sure what we’d version flag here, we still wouldn’t have a gasPrice field for some txs, even on an “old version” api.

**danfinlay** 16:16
I did originally suggest a variable one, and I do think it would be “most accurate” but also error prone, and so likely not worth the maintenance.

**timbeiko** 16:23
To be clear, Ric's versioning proposal was for _future_ changes (e.g. start versioning JSON RPC API, drop `gasPrice` then, and always keep `gasPrice` in the pre-versioned one). We can additionally set `gasPrice` to 0 in the pre-versioned one to not break tooling.

**danfinlay** 16:24
Ok, not worth getting too deep into now, but I hope a versioning scheme has more motivations than that 🙂

**timbeiko** 16:24
I think his main motivation is that versioning allows us to start doing backwards incompatible changes to JSON RPC in general

**danfinlay** 16:25
Except for keeping the old version around 😉

**danfinlay** 16:26
Just trying on an api maintenance philosophy for size. Theory: versioning doesn’t actually avoid the problems of breaking changes, and you can achieve the same results with lower overhead by adding new methods.

**timbeiko** 16:27
Yes, but we could eventually deprecate the unversioned spec altogether, which we can't really do now.

**timbeiko** 16:27
Yeah, I guess the tradeoff here is you end up with really long API names, right? `eth_getTransactionByHashAndType`?

**danfinlay** 16:27
Sure, you can deprecate any method you want! Doesn’t mean it won’t break things (in either case)

**danfinlay** 16:28
Sure. But just shuffling around the extra data to a version param

**timbeiko** 16:30
I don't have a strong opinion about how to resolve this, but AIUI, the core of the problem is (1) there will be breaking changes to protocol primitives (2) this will break things (3) we can "patch" things in the meantime (which, fwiwi, is kind of what we're doing with the merge by setting a bunch of block header fields to 0) but (4) it's not great to have a ton of patched/0 fields as part of the API long term.

**sky.cactus** 17:45
I feel like we have one very immediate problem that we keep getting side tracked away from deciding a solution for because there are long term problems that are more interesting to talk about.  🙂

**sky.cactus** 17:47
The very immediate problem is that we launch in a week with a field that (IMO) is going to cause a lot of developer and user pain and suffering.  There is an open proposal to formalize this behavior across *all* clients.  I think we should change the behavior ASAP (as soon as we can reasonably get a patch up date out) for Geth and any other client who has already implemented the pain causing behavior, and for clients who have not yet deployed the Geth behavior they move forward with the alternative (less painful) behavior.

**sky.cactus** 17:48
I recognize that this change won't make it in to most clients by London, but I feel like waiting for months before we replace this behavior is only going to make the situation worse for everyone.

**sky.cactus** 17:49
Note: this is all separate from the longer term issue of deprecation and versioning, which I definitely think we need to talk about more!

**sky.cactus** 17:49
I just want to come to a resolution on this immediate problem ASAP.

**timbeiko** 17:59
So, it kind of seems like a lot of people are OK with the behaviour your find problematic, which is why I suspect it is not “coming to resolution” quickly. I may be wrong here, but my read is that it seems mostly fine to leave as is, make the field “useless” rather quickly (say, after December) to not break things, and eventually have a clean way to remove it altogether

**sky.cactus** 18:03
The current behavior *does* break things.

**sky.cactus** 18:04
Doing something is the "not break things" path.  Doing nothing is the "break things" path.  🙂

**sky.cactus** 18:04
I think you and I are both reading our own biases into what people say.

**sky.cactus** 18:04
I think if I try to step away from that, what I'm hearing is a lot of ambivalence, with *weak* support of my proposal.

**sky.cactus** 18:05
I think the only person I have heard oppose it so far was Martin, though I was never totally clear on <@358385024573243393>'s position (conversation kept getting distracted).

**sky.cactus** 18:05
Well, let me try to be a bit more fair.  Only Martin has spoken against it (in ACD), only Dan has spoken in favor (in discord the other day).

**sky.cactus** 18:06
Everyone else seems to rapidly get distracted by the long term problem and not answer the short term problem.  🙂

**sky.cactus** 18:06
I am very sad I missed the call, I would have liked to get a feel for the proposed change from the people on the call. 😢

**ricmoo** 19:13
So, from ethers point of view, either solution is fine, as long as something that can be interpreted as a number is present.

**trent_vanepps** 19:13
we're planning another 1559 Coordination Call for two weeks from now to assess mainnet behavior, discuss API strategies, and generally see where everything settled. bookmark Friday 14:00 UTC Aug 13.

**ricmoo** 19:14
RicMoo’s opinion is somewhat ambivalent as to which to choose. Both options are wrong in their own unique way, and I can imagine both being useful and both causing issues.

**ricmoo** 19:15
My versioning was specifically to mean that a JSON-RPC response never changes it’s types or removes a field without a major version bump, but adding new things in fine.

**ricmoo** 19:17
It is nice having a field stay constant before/after a block is mined, but anyone computing the tx hash from that data is is for a bad surprize anyways, which seems to be the main advantage to it remaining static. Changing before/after mining feels akin to the block hash changing from null to something, but means caching breaks for people.

**ricmoo** 19:17
If there was a vote, my official response would be to abstain. 🙂

**ricmoo** 20:00
<@543900561460822016> <@552133098075193354> just got a link from Trent re: the changes to the JSON-RPC and I had most of the changes but noticed one I don’t account for currently. That is the eth_estimateGas. It now requires fee data. Is that only for eip-1559 networks? If you are running a node without London, is it ok to still leave gasPrice as 0?

**ricmoo** 20:01
The concern is backwards compatibility. Yesterday an issue came up with Kovan, which doesn’t look like adopted Berlin, so the `type` field in call and estimateGas were failing.

**ricmoo** 20:02
So, ideally, I’d like to only include max*FeePerGas in eth_estimateGas if the network supports London (this is checked by looking for baseFee in the latest block).

**ricmoo** 20:02
So that legacy networks continue doing whatever they are doing today.

**timbeiko** 20:06
Better question for `@lightclient` than me. I assume `eth_estimateGas` should work as it previously did on non-1559 networks, but I'm not actually sure.

**sky.cactus** 20:38
IIRC (definitely double check this with someone who actually looks at code), estimate gas will work if you leave out (not set to 0) all of the gas price fields.

**sky.cactus** 20:38
If you include one of the 1559 gas pricing related fields then you **MUST** include both.

**sky.cactus** 20:39
Again, my confidence in the accuracy of these statements is low, so seek personal validation or second opinion.

**ricmoo** 21:14
Yeah, I currently leave it as zero, but according to this document, that isn’t the case anymore post-eip-1559; https://hackmd.io/@timbeiko/1559-json-rpc

**ryanleeschneider** 21:22
> It is nice having a field stay constant before/after a block is mined, but anyone computing the tx hash from that data is is for a bad surprize anyways 

Will `gasPrice` change for legacy transactions though?  If `type` is `0x2` then you _have_ to use the EIP-1559 process for computing the tx hash anyways, which ignores the `gasPrice` field.  

If `gasPrice` is changing to "effective gas price" for mined _legacy_ tx then I 100% agree that that's a _really_ bad thing; but it's my interpretation that `gasPrice` is only changing post-mined for 1559 txs.

**ryanleeschneider** 21:24
Then again, for legacy txs the passed in `gasPrice` should be the "effective gas price" after it's mined, so I guess it wouldn't change.

**ryanleeschneider** 21:28
I guess what I'm getting at is the preimage for the tx hash is fully dependent on the `type` field of the tx, like in https://github.com/INFURA/go-ethlibs/blob/master/eth/transaction.go#L134

**ricmoo** 22:17
That’s my question. If geth is running on a network without London enabled, will the fee data requirement be enforced. If so, I should make estimateGas populate gasPrice with 0 on those networks.

**ricmoo** 22:17
Regardless, if on eip-1559, I will populate those values if missing. But more curious about legacy chains running modern Geth. 🙂

**ryanleeschneider** 22:26
I _think_ that `eth_estimateGas` behaves the same as `eth_call` described here: https://github.com/ethereum/go-ethereum/pull/23027 cases 1, 2 and 3 ("Prior to 1559") _should_ apply to chains that will never activate 1559 as well.


### 2021-07-31

**ricmoo** 02:01
There is a difference in opinion on how <@552133098075193354> and <@388751025789468672> think estimateGas works in eip-1559. Who would have the final say? <@!206016661470314496>, what says you? 🙂

**sky.cactus** 05:59
The Geth PR is what I remember from prior discussion.  Perhaps <@552133098075193354> can shed some light on the source of info for that document.

**sky.cactus** 05:59
Though <@358385024573243393>, I'm not sure 0 is the same as missing?  That Geth PR says missing.

**superfreek** 15:58
i'm also a big fan of creating new methods and using the `deprecated` field

**superfreek** 16:04
ethers, metamask, lots of other tooling doesnt just support ETH mainnet, so a timeframe for any of the tooling to actually deprecate things in practice in userland doesn't seem possible


### 2021-08-02

**timbeiko** 13:31
I don't recall how it  behaves, so I don't think I _have_ an opinion here 😅


### 2021-08-03

**plumber6322** 05:54
Hi,


### 2021-08-04

**sky.cactus** 07:59
*grumble* how did `v` end up in the JSON-RPC for 2930 and 1559 transactions?
https://github.com/ethereum/eth1.0-specs/blob/master/json-rpc/spec.json#L1691-L1695

**sky.cactus** 07:59
We went to so much work to drop `v` in those two specifications.

**sky.cactus** 08:16
https://github.com/ethereum/eth1.0-specs/pull/293

**sky.cactus** 08:16
I'm guessing though that all clients have already shipped with the incorrect JSON-RPC for 2930 and 1559 transactions?

**gregthegreek** 09:27
Yeah I definitely remember seeing v in ethereumjs so all js tooling probably has it

**gregthegreek** 09:27
What was the reason for dropping it

**gregthegreek** 09:31
https://github.com/ethereumjs/ethereumjs-monorepo/blob/master/packages/tx/src/eip1559Transaction.ts#L150

**gregthegreek** 09:32
<@301186049323958275> how important is this? I can patch it relatively quickly

**sky.cactus** 09:33
The real question to ask is "what is the reason we have `v` in legacy transactions instead of `yParity`.

**sky.cactus** 09:33
And the answer to that is "because of history and ancient Bitcoin things".

**sky.cactus** 09:33
Switching from `v` to `yParity` was us finally (after many years) shedding that horrific baggage.

**sky.cactus** 09:34
I encourage all libraries and clients to start returning `yParity` in all of their 2930 and 1559 transactions ASAP.  I *also* encourage returning it in legacy transactions, but that matters less.

**sky.cactus** 09:34
You can still fill in the `v` for backward compatibility if you want, but just know that it is a lie and may cause confusion in developers.

**gregthegreek** 09:35
<@425269142615097345> any chance you can cut a release and I’ll update our end?

**sky.cactus** 09:36
My guess is what will end up happening is all 3 transaction types will get both `v` and `yParity` in most places.  On the wire (RLP encoded transaction), 2930 and 1559 both only have `yParity` and legacy only has `v`.

**sky.cactus** 09:37
As annoying as that it, is is probably the most pragmatic solution for now and maybe we can look at figuring out a way to long-term deprecate the usage of `v` at all.

**gregthegreek** 10:00
Makes sense

**gregthegreek** 10:00
I’m dependent on ethereumjs

**gregthegreek** 10:00
So once there’s a release I can fix clean ours up

**holgerd77** 10:33
<@!322222239850168331> <@!301186049323958275> We did this for implementation reasons, since otherwise this would have substantially complicated tx type implementation by cutting through the respective inheritance patterns. We will very likely not do a short-term release on this - this would reach too deep into our code base and eventually also lead to unwanted quick shots (and realistically this is generally too late in the process for client changes at this point). Very much open to keep this in discussion though.

**sky.cactus** 10:34
You should really structure your codebase to not assume that transactions are inheritable, they are by design not.

**sky.cactus** 10:34
In the future there will be transaction types with different signature schemes, entirely different field sets, different encoding schemes, etc.

**holgerd77** 10:36
We spent a lot of thinking on this (actually: weeks) but in the end came up with this - for now - very much pragmatic approach since we didn't find a JS pattern which would serve the specification design well and would avoid too much code redundancy *and* allow our user base to somewhat stick to the existing API.

**sky.cactus** 10:36
That is, you will find it harder and harder going forward to maintain compatibility with the ecosystem if you assume that transactions are inheritable.

**sky.cactus** 10:36
So the problem is that what you are doing at the moment is **wrong**.

**sky.cactus** 10:37
`v` is not part of the 2930 or 1559 signature.

**sky.cactus** 10:37
I feel like that trumps "it is awkward in our codebase"?  IMO, doing the right thing is more important than not duplicating code.

**holgerd77** 10:40
Hmm, not completely convinced, this is *just* about a name and there is some strong legacy demand to be served here. There is some reason why this sneaked into stuff like the RPC specification for example.

(not saying that this is beautiful or elegant or whatever).

**holgerd77** 10:52
I've just looked into the go-ethereum code base https://github.com/ethereum/go-ethereum/blob/15fe3050a156af1e13ea2f7d7b48bfefe41d72ad/core/types/transaction.go - using `v` all over the place, same for Ethers https://github.com/ethers-io/ethers.js/blob/master/packages/transactions/src.ts/index.ts, and they don't even *use inheritance* (lol), but rather throw more or less everything in one file (if I read the code correctly).

Not saying this is good or anything: but tx types came in extremely quickly and everyone had very little time to implement. Coming up with some good and robust design here takes time and this will realistically take another round of 2-3 tx types until we have the core libraries and the ecosystem where we would like to have it.

**sky.cactus** 11:16
It is unclear to me how we ended up in this situation.  The specifications for the wire protocol all very clearly used `yParity` and there was discussion about it and rationale.  I do recognize that somehow the ball got massively dropped along the way, but I don't think that is a good reason for leaving the ball on the floor.

**sky.cactus** 11:16
`yParity != v`, these are two different values that represent two different things.

**sky.cactus** 11:17
Naming them both `v` is just going to lead to confusing, frustration, and bugs for dapp developers.

**sky.cactus** 11:17
I am pretty strongly against making choices in API design that makes it easier for the API authors and harder for API users, since the relationship there is usually few (API providers) to many (API consumers).

**sky.cactus** 11:26
What I have learned from this experience is that people seem to care fairly little about JSON-RPC API design.  It seems to be a second-class citizen that gets tacked on to applications after consensus changes are in.  Would be great to do better at this and have APIs that are more intentionally designed and thought about in advance, with a focus on the developers they are serving rather than the developer that is authoring them.

**holgerd77** 17:12
Not sure if someone is already working on this or if it exists already, but I would be a fan of slowly bringing together some kind of hardfork playbook or checklist - structured by topic (consensus, RPC, ..., TBD) and time (after the first testnet fork, 1-2 days before mainnet fork, whatever) where we note down the things we stumble upon and which are candidates to be forgotten and then go down that list along HF milestones enfolding and make the appropriate checks.

Could look something like:

**RPC**

**After first testnet fork**

- [ ] Check on all RPC calls if a format update is needed
- [ ] Check on all RPC calls if internal behavior changes
  - [ ] On EIPs with opcode changes the following RPC calls are likely affected: Call1, Call2,...
- [ ] Is there a need for call or attribute deprecation?

**After second testnet fork**

- [ ] Is the RPC specification on eth1.0-specs updated?
- [ ] Is there a deprecation plan if deprecation is necessary?

**Transaction Types**

- [ ] Should one of the existing tx types be deprecated along the HF
- ...

**Consensus**

...

Something like this. Would this make sense?
(made everything up here, just for some initial illustration)

//cc <@!552133098075193354> <@!420951281910284289>

**lightclient** 17:17
+1 this is a great idea, it would awesome to have more explicit structure like so things don't get missed

**timbeiko** 17:54
Yes, I think at a high level we need to do something like **Consensus** -> **APIs**, and I expect we will with the merge

**timbeiko** 17:55
IMO we can't do things like decide if a txn type is deprecated after a testnet fork, because we want to have all the consensus changes wrapped up before that.

**holgerd77** 17:57
<@!552133098075193354> please ignore the content of what I've written, that is just about illustration how such a list could look like

**timbeiko** 17:58
Maybe the "steps" should be the following:

1. Devnets:
- Make sure all the clients agree on the consensus changes, fix the spec/EIPs as we find bugs, etc. 
- Make sure we deprecate any relevant consensus things
- Have a first pass at the APIs to see what we expect to change and implement a v1

2. Testnets:
- No more consensus changes, unless critical bug
- Reach out to community/infra/tooling to ensure they support the changes, and iterate over JSON RPC
- Once we feel JSON RPC is pretty stable, set a mainnet block

3. Mainnet
- No changes, just wait for it to happen. Maybe some tooling adds support still, but we don't expect to change any APIs for them.

**timbeiko** 17:59
And I suspect for something like the merge, we can expect (1) and (2) to each last a few months.

**fvictorio** 18:17
I think you are talking about different things. What you (Tim) are saying is a broader timeline, and I think Holger is talking about a lower-level checklist of things that need to be done. I'm assuming that checklist would be more of a living document (the timeline too, but I guess it won't change as often)

**fvictorio** 18:17
Both things seem useful and complementary btw

**timbeiko** 18:38
Yes, agreed! I think we need to have checklists for each of the milestones in my timeline 🙂

**timbeiko** 18:39
But some things can't be changed when we go from one phase to another, so we want to be sure we've gotten them covered in the right phase.


### 2021-08-05

**gregthegreek** 15:38
Yaaa I love this. Like today we should have had a script ready to test a type 2 tx. still don’t know anyone aside from myself who fired one off within the first 100 blocks

**trent_vanepps** 15:50
i believe this is the first, in block 12,965,001

https://etherscan.io/tx/0xed382cb554ad10e94921d263a56c670669d6c380bbdacdbf96fed625b7132a1d

**gregthegreek** 15:51
Ahhh didn’t index it properly dope


### 2021-08-07

**dock_boss** 06:41
Spec description format


### 2021-08-18

**alita85** 22:11
are we okay if the tests for the JSON RPC are just standard request + response tests?

**alita85** 22:11
anyone know of a good style / framework in particular?


### 2021-08-20

**fvictorio** 11:05
This has probably been discussed before, but what do you think about exposing the revert reason of a transaction somewhere (my guess is in the transaction receipt)

**fvictorio** 11:06
I mean, not the parsed reason string, but the returned bytes

**fvictorio** 11:06
`debug_traceTransaction` includes that, but that's not always available, so tools can't rely on it

**sky.cactus** 11:21
Gas pricing on it is hard (but not impossible) if it is part of consensus.

**sky.cactus** 11:21
If it is just part of the JSON-RPC but not part of the receipt it means that fetching the transaction's receipt suddenly becomes much harder because either you need to store additional information for every transaction (increases state growth) or you need to re-execute the transaction (which essentially means running a trace, and has the same availability problem).

**fvictorio** 16:58
I see. That makes sense, thank you. Maybe `debug_traceTransaction` should have a way to only return that (since the main reason to not expose it seems to be that the result can be huge), or a new method should do that, I don't know.

**fvictorio** 16:59
I think you can reduce the size of each item in the trace, but you can't omit the trace entirely

**_shemnon** 21:09
Adding the revert reason as part of the transaction receipt is an optional flag that can be enabled for Hyperledger Besu (`--enable-revert-reason`).

**_shemnon** 21:10
I'm not sure why it doesn't default to on.  My theories are size impact in storage and conformance with existing APIs by default.

**_shemnon** 21:16
The main problem is that you need to have executed the transaction to have the revert reason, so a fast or snapshot sync would not have revert reasons prior to the pivot because the reason is not stored in the over-the-wire RLP

**fvictorio** 22:28
Yeah, that makes sense. The reason I'm interested is because it would be nice to have a (somewhat) standard way to assert a revert reason in unit tests.

**fvictorio** 22:30
So at the very least it should be supported by Hardhat and exposed by providers like Alchemy/Infura if a testing library wants to rely on that

**_shemnon** 23:49
I think we were copying the API of  how one of the dev chains did it (Truffle?)


### 2021-08-22

**alita85** 19:03
<@!301186049323958275> do you represent a client or shoudl we add a micah checkbox 😆


### 2021-08-23

**sky.cactus** 01:31
No need for a Micah checkbox, and I don't represent any client team.

**tkstanczak** 07:56
<@!758579010027782144> can represent Nethermind

**hack3r_0m** 14:23
hi, not sure if it is correct channel for ether.js interactions via RPC api

i want to use https://docs.ethers.io/v5/api/contract/contract/#Contract-on and listen to any event for any new incoming transactions on a given contract by subscribing over wss.

does it detect both eip-1559 & non eip-1559 transactions?
does  it detect internal transactions ?
is there any timeout or is it bound by rpc provider regarding for how i can keep wss connection open ?
is it client agnostic ?

thanks, i am not able to find answers to these anywhere

**hack3r_0m** 14:24
<@!358385024573243393>

**fvictorio** 14:30
<@!370231100850831380> I think the proper channel for asking ethers.js questions is https://github.com/ethers-io/ethers.js/discussions

**fvictorio** 14:31
Also, tagging maintainers like that is generally considered rude

**hack3r_0m** 14:37
apologies, will take care from now onwards

**alita85** 17:11
Just to review we have
Nethermind: <@758579010027782144>
Geth: <@360491619402776577>  Felix Lange (not sure about discord ID)

Who will be representing openethereum, besu, and erigon?

**mariusvanderwijden** 17:36
<@194432762315407360> ^ (Tldr. we're responsible for reviewing the json rpc api changes + edge cases)

**.fjl** 18:04
Is this about the tests?

**lightclient** 18:57
What do people think about automated testing (via hive) of the RPC? It seems to me this would be easier than having devs from each client sign off on the implementation of each method

**lightclient** 18:59
Then we can focus the discussions around deviations

**fvictorio** 19:31
What is this for? Does it make sense to include someone from the Hardhat team?

**lightclient** 19:33
<@!130156954273316865> it's to approve the RPC definitions that <@!104006934562107392> and <@!181920051333431296> have been working on

**lightclient** 19:33
probably makes sense to include someone from hardhat if they have some time


### 2021-08-24

**alita85** 05:42
<@!130156954273316865> do you want to be the representative for the hardhat team?

**marekm3498** 09:05
Great idea! I think we should go this way

**marekm3498** 09:06
<@456226577798135808> will help me on Nethermind side

**lightclient** 18:05
Ideally, we can also validate the responses against the rpc spec as well as test cases

**lightclient** 18:05
The spec likely still has many inconsistencies that would be much easier to sus out with automated tooling

**lightclient** 18:05
I'm gonna spend some time this week working on improving the spec, and maybe next week I can try to integrate something with Hive


### 2021-08-25

**alita85** 01:22
<@!543900561460822016> happy to help in any way I can

**alita85** 01:22
but automated testing sounds good. Not sure how we'll recreate the evm state, though (which is necessary for some edgecases)

**alita85** 05:28
<@489256758989029405> mentioned an idea for building out python implementations for the endpoints on execution-specs repo. How complicated is that task, do you think?

**lightclient** 05:32
I'm not sure I understand the goal for that?

**lightclient** 05:33
IMO between the spec and hive tests we should have great coverage

**tkstanczak** 05:45
just when I noticed the edge cases files and looked at the rest of the ethereum execution specs I see that everything else is written in python (VM, state transition, etc)

**tkstanczak** 05:45
so I am asking if this edge case format is better?

**tkstanczak** 05:46
<@!543900561460822016> , with tests for hive do you use the edge case files or you think that after the tests are added in hive the edge cases will be discarded?

**sky.cactus** 05:49
I think if we have the manpower to build out a cross-platform test suite that covers the edge cases that would be ideal.  However, writing the edge-case files like has been done I think is significantly lower engineering effort, and so may be a more pragmatic solution.

**sky.cactus** 05:49
In general, anything related to specifications that can be automated is good because it is less likely to fall out of date and it is easier for clients to verify compatibility.  But good is often expensive.

**ppf.** 13:37
i have this assumption that querying for ethereum-state that is distributed through a big amount of smartcontracts will be slower than querying state which is only in 1 smartcontract because of the distance between each state in the merkletree. does this make sense?

**ppf.** 13:37
asking because right now I try to query all rocketpool state naively by just querying state through getter-functions in the smartcontracts, its slow. will now try to instead subscribe for emitted events and only query updated state.

**sky.cactus** 13:48
While one can imagine an optimization where you cache recently accessed state, and having a particular account be warm can avoid a disk hit, I don't think you should assume that you are getting cache hits.

**sky.cactus** 13:48
This is definitely a better strategy in most cases, and one of the primary reasons why events exist I believe.

**ppf.** 13:50
thanks, yeah i thought so - querying state from 500 different smartcontracts takes a lot more time than querying the same number of state from just one smartcontract. was wondering about my assumption that location of state in memory is the cause.

**ppf.** 13:51
filtering events results in much less queries anyway

**sky.cactus** 13:54
Are you doing the query via a single getter in the faster case, or are you making 500 JSON-RPC calls in both cases?

**ppf.** 13:56
multiple rpc-calls in both cases

**sky.cactus** 14:01
That surprises me a bit, but not terribly.

**sky.cactus** 14:47
This isn't the right server to get this type of help.  I recommend looking for tutorials online, or asking on Ethereum Stack Exchange.


### 2021-08-26

**sky.cactus** 17:56
<@543900561460822016> I figured out why Nethermind supports both input and data on a transaction, and why we should consider fixing Geth...

**sky.cactus** 17:56
Apparently Geth uses `input` when returning a transaction over JSON-RPC, but it expects `data` when receiving a transaction over JSON-RPC.

**sky.cactus** 17:57
This causes pain for integrators because they have to have two different transaction data structures in their codebase, which inevitably leads to bugs.

**sky.cactus** 17:59
I recommend we get a patch for Geth out that adds a data field to returned transactions that mirrors the input field, and make a deprecation announcement for the input field.  EOL can be measured in years if we want, but I think we should start now.

**sky.cactus** 17:59
cc <@360491619402776577>

**sky.cactus** 18:00
This would also eventually let Nethermind delete the code they have for returning both (which they do so integrators don't have to suffer I suspect).

**fvictorio** 18:01
I think you need two structures anyway. Tx input and output are slightly different. That's what we do anyway.

**mariusvanderwijden** 18:01
```
// We accept "data" and "input" for backwards-compatibility reasons.
    // "input" is the newer name and should be preferred by clients.
    // Issue detail: https://github.com/ethereum/go-ethereum/issues/15628
```

**fvictorio** 18:02
But consistency is always good anyway, so using only data makes sense

**fvictorio** 18:02
Oh, `input` is the new one? Weird

**lightclient** 18:05
are you sure it doesn't also expect / allow `input`?

**sky.cactus** 18:06
If you all claim it should I can research more.

**lightclient** 18:09
```
> params = { input: "0x6001", from: personal.listAccounts[0], gas: 100000 }
> personal.sendTransaction(params)
"0x659bd022a69b16afcebb92ab9e5bd59e7a2cef9344e5f65d12ab7e5c79c2b314"
```

**lightclient** 18:09
seems to accept `input`

**sky.cactus** 18:10
I'll chalk it up to doing something wrong on my end then.  At least now I understand why there is both input and data.

**lightclient** 20:05
At least we uncovered a bug out of this! https://github.com/ethereum/go-ethereum/pull/23476


### 2021-09-10

**dock_boss** 23:57
Would anyone be able to send me a link to the erigon discord server **or** could possibly help me figure out why I can't get the rpcdaemon to work?


### 2021-09-11

**sky.cactus** 02:28
<@&688101493978562687> ☝️ IIUC the server is private, and only team members can invite.

**funnygiulio** 02:30
Check out the github readme, the invite is there

**Deleted User** 07:21
Yes, that is true, we are running this "no transitive invitations" from the start. There are downsides, but so far we managed to avoid the need for moderation almost completely.


### 2021-10-02

**lakhoe** 10:28
Hi everyone, I hope this is the right channel for this. 

If you use geth to send a transaction using web3, what is the entry point for that in the code? 
I'm trying to trace the code and I'm finding it a little confusing since the DoCall() method inside internal/ethapi/api.go gets called multiple times before SubmitTransaction() gets called. Why's that?


### 2021-10-04

**pipermerriam** 18:37
This channel is more focused on discussion of the actual APIs and their specifications.  You will probably have better luck on the go-ethereum discord.  Check https://geth.ethereum.org/ for an invite link


### 2021-10-06

**pborgen** 15:30
Would like to do some Ethereum data analytics. I think I want to use GO to populate a neo4j db and go from there....Not really liking google bigquery. Anyone have experience with this hit me up will to compensate for a call


### 2021-10-07

**ja_0001** 17:06
Hi. Please find our attempt to start to debug traces APIs from different clients. We basically would like to know if someone considers that we should include one more or other trace for any client.   https://github.com/hansmrtn/evm-tracing-comparison

cohort-one #43


### 2021-10-24

**dock_boss** 17:58
I am currently drafting up the SRS doc for the JSON-RPC API, but I am still new to the community so I want to make sure I am on the right track. 
Does the following paragraph accurately summarize the scope of the API?

**dock_boss** 17:58
```The Ethereum execution layer JSON-RPC API will provide the basis for all external interaction with the Ethereum blockchain. The interactions with the Ethereum network can be divided into four categories. Transferring ETH, ERC-20 tokens, and ERC-721 tokens to different accounts or smart contracts. Pulling network, block, and transaction data from the blockchain. Allowing users to interact with and deploy Ethereum smart contracts. Lastly the JSON-RPC API **SHOULD** allow the sending and receiving of current client information and statuses. ```

**sky.cactus** 18:05
`s/will provide/provides`

**sky.cactus** 18:06
> The interactions with the Ethereum network can be divided into four categories. Transferring ETH, ERC-20 tokens, and ERC-721 tokens to different accounts or smart contracts.
This isn't quite right.  This class of interactions with the Ethereum network are "transfer ETH, deploy contracts, execute contracts".

**sky.cactus** 18:06
Tokens are a subset of the latter two and not really relevant for this level of discussion.

**sky.cactus** 18:08
What does "sending of current client information and statuses" mean?  Seems like that should be read-only.

**sky.cactus** 18:09
Also, I think there is another category for "administrative tasks", though personally I think that should occur at a different endpoint and on the JSON-RPC API.

**dock_boss** 19:00
I was trying to describe the endpoints that are focused towards people running nodes like eth_submitHashrate, eth_submitWork, and eth_syncing. Are these part of the administrative tasks?


### 2021-10-25

**sky.cactus** 02:19
The first two are going away with The Merge, so probably not worth categorizing them.  The third is read-only.

**dock_boss** 03:07
I have not been super up to date with merge info. Is there a doc that details the endpoints being removed/added?

**sky.cactus** 06:44
I don't think there is anything explicitly saying those will be removed, but those two specifically will do nothing after The Merge.


### 2021-10-28

**antazoey** 14:33
Does anyone know how I can replicate a `evm_snapshot` / `evm_revert` using only endpoints availabe in `geth`, such as `debug_setHead` ?

**antazoey** 15:47
I seem to get nonce errors when I try to use `debug_setHead`  otherwise I think I could have something, I am not sure if this is a bug or not


### 2021-11-01

**philngo** 19:52
Hey <@!420951281910284289> <@!552133098075193354> , I have <@!416370369675395072> from web3.js here working on type safety for our web3.js typescript rewrite. We're having some trouble figuring out the ultimate source of truth for the JSON-RPC specifications as there seems to be some methods missing between https://eth.wiki/json-rpc/API and link to spec on https://github.com/ethereum/execution-apis. Example being `getUncleBy` methods which has been addressed by <@!543900561460822016> here: https://github.com/ethereum/execution-apis/issues/30. Any guidance on what we should be using?

**lightclient** 20:01
The ultimate source of truth is what clients are doing today. The `execution-apis` repo is attempting to take on that burden, but there are still likely still a handful of bugs in the spec and missing methods. Everything is being tracked in the issues

**nazarhussain** 20:22
Hey, Nazar from web3 team. If we want to refer to a documented version of the Eth JSON-RPC specs, do you think Eth Wiki as mentioned above is the right reference? As going into implementation details of any client could be less productive and not good for us for future reference in in our docs.

**lightclient** 20:22
no you should refer to the `execution-apis` repository, the wiki is no longer maintained

**nazarhussain** 20:26
We identified that some RPC methods e.g. `eth_getStorageAt` ,`eth_getUncleByBlockHashAndIndex` and few others are not in the `execution-apis` repository but are there in the Wiki. On the reverse case `eth_feeHistory` is not in the Wiki but in the `execution-apis`. 

So if we follow this pattern. 

1. Use all the methods defined in the `execution-apis` repo 
2. Use additional methods defined in the Eth Wiki 

Will that cover the Eth JSON-RPC API completely? I want to limit our implementation point to a referable source.

**nazarhussain** 20:27
FYI Here the pull request, if you guys want to add your feedback. https://github.com/ChainSafe/web3.js/pull/4513

**timbeiko** 20:33
The two methods you list from the wiki do seem to be supported by clients. I wonder why they aren't in execution-specs? Just missed them? Too complex to define in the spec?

**timbeiko** 20:34
It might be valuable to open a PR against execution-specs with the missing spec methods with a "TODO" definition so at least the list is comprehensive?

**lightclient** 21:02
The missing uncle methods is documented in the issues, i'll open another issue for the `eth_getStorageAt`

**lightclient** 21:03
I will get to filling these in eventually, but if anyone wants to take a stab i am more than happy to review and merge 🙂

**nazarhussain** 23:19
Thanks guys for the input. We will proceed further with keeping `execution-apis`  as main focus for all methods. And what ever we found missing will create the issues and hopefully PRs for those.

**lightclient** 23:27
thank you!!


### 2021-11-05

**nazarhussain** 12:58
A question, does this `execution-apis` repo is the output of the following discussion? https://github.com/ethereum-oasis/eth1.x-JSON-RPC-API-standard

**lightclient** 13:39
roughly yes


### 2021-11-09

**tkstanczak** 08:19
does anybody have a Discord handle for TJayRush?

**trent_vanepps** 13:50
tjayrush#9164


### 2021-11-11

**daniellehrner** 12:12
I would like your feedback, regarding a possible change to the rpc call `admin_nodeInfo`. Even though there does not exist any specification, it is at least implemented by geth,  Hyperledger Besu and Nethermind. Some libraries like web3j and web3.py support it as well.

While it provides various information about the node, one important information the ENR (Ethereum Node Record) is missing. We at Hyperledger Besu were thinking about including it, to support tooling to retrieve it and have a common RPC call to it in general.

One potential use case would be to retrieve the ENR of a node and check if it is included in discv4-dns-lists of the EF.

An alternative approach would be to add a new endpoint. We were thinking to call it `admin_enrInfo`, to use a similar naming pattern.

What do you think? Any feedback is welcome.

Geth admin_nodeInfo: https://geth.ethereum.org/docs/rpc/ns-admin#admin_nodeinfo
Besu admin_nodeInfo: https://besu.hyperledger.org/en/stable/Reference/API-Methods/#admin_nodeinfo
Nethermind admin_nodeInfo: https://docs.nethermind.io/nethermind/ethereum-client/json-rpc/admin#admin_nodeinfo
web3j admin_nodeInfo: https://javadoc.io/doc/org.web3j/core/latest/org/web3j/protocol/core/methods/response/admin/AdminNodeInfo.html
web3.py admin_nodeInfo: https://web3py.readthedocs.io/en/v4.0.0/web3.admin.html#web3.admin.nodeInfo

ENR EIP: https://eips.ethereum.org/EIPS/eip-778

discv4-dns-lists: https://github.com/ethereum/discv4-dns-lists)


### 2021-11-12

**deliriumdrop** 11:06
Hi all, I saw a tweet that was asking for contributions to this very channel. Are there any priority items that a beginner dev can take up? I know JS, Rust, and Solidity pretty okay. Or if I can get pointed to some guidance documentation or anything that would be helpful too. I'm a senior dev in my day job, and I'm looking to get into more open source work.

**jgm** 11:12
There are a number of open issues at https://github.com/ethereum/execution-apis/issues you can take a look at

**trent_vanepps** 17:47
welcome! glad to see some new faces here


### 2021-11-13

**deliriumdrop** 01:56
What version of Node and npm are used in `execution-apis` ? I'd be happy to set a minimum for the repo's `package.json` That way moving forward, everyone that joins will at least have the same exact dependency tree in `node_modules`  when they `npm install`. Prevents issues like "well, it worked on my local environment..." 😂

**deliriumdrop** 02:11
Also, I'm looking at 
```
        "params": [
            {
                "name": "Proof-of-work hash",
                "required": true,
                "schema": {
                    "$ref": "#/components/schemas/bytes32"
                }
            },
```
... how would I change this to an 8 byte type ? I can't find `byte8` base type here: https://github.com/ethereum/execution-apis/blob/main/src/schemas/base-types.json

**deliriumdrop** 02:31
Actually I figured it out.. The base-types.json was throwing me off.
```
        "byte": {
        "title": "hex encoded byte",
        "type": "string",
        "pattern": "^0x([0-9,a-f,A-F]?){1,2}$"
    },
    "bytes": {
        "title": "hex encoded bytes",
        "type": "string",
        "pattern": "^0x[0-9a-f]*$"
    },
         ????       <----------------------- I was expecting a bytes8 with a title like "8 hex encoded bytes" or a pattern like "pattern": "^0x[0-9a-f]{16}$"
    "bytes32": {
        "title": "32 hex encoded bytes",
        "type": "string",
        "pattern": "^0x[0-9a-f]{64}$"
    },
```

**deliriumdrop** 02:44
Is this right? https://github.com/ethereum/execution-apis/pull/124

**lightclient** 02:58
i think lts (v14.15.1) would be a good min

**lightclient** 02:58
i think you're gonna need to create the type since it hasn't been used before

**deliriumdrop** 03:00
Would that be necessary?
I found another "Nonce" type elsewhere and it was using the regular `bytes` schema. https://github.com/ethereum/execution-apis/blob/main/src/schemas/block.json#L82-L85

**lightclient** 03:05
bytes allows an arbitrary number of bytes, we should use the most prescriptive types that we can in the spec and in the case of the PoW nonce (different than account nonce) the max size is only 8 bytes

**deliriumdrop** 03:07
so is `src/schemas/base-types.json` the proper place to define bytes8 ?

**lightclient** 03:07
yes it is!

**deliriumdrop** 03:10
should I define bytes16 while i'm at it? is there such a thing?  And do these data types come from solidity data types?

**deliriumdrop** 03:13
a quick internet scan says that bytes1, bytes2, bytes3,... up to bytes32.... exist in Solidity. I guess for now, i'll just define bytes8 and if a new one comes around, just define that then.

**lightclient** 03:16
i would keep the diff minimal, only added what is necessary at this time

**deliriumdrop** 03:17
I just noticed something. Does it matter that the pattern for `byte`  allows for characters `[0-9,a-f,A-F]` but the patterns for `bytes`, `bytes32` `bytes64` are only lowercase `a-f` ?

**lightclient** 03:19
this could be something we look into more, but generally i wrote this to be as strict as possible and so AFAIK geth doesn't return any uppercase hex values (maybe a checksum address? but don't recall)

**lightclient** 03:19
i think it accept upper case hex, but for the spec i think it's better to say it's not accepted to maintain strictness

**deliriumdrop** 03:19
no worries. I'll just go wth the least amount of changes and continue the consistency with the other bytes types

**lightclient** 03:20
thank you - be sure to be mindful of this existing issue https://github.com/ethereum/execution-apis/issues/106

**lightclient** 03:21
actually sorry - i don't think this is an issue with bytes8 because it *must* be 8 bytes, `0x0` is invalid

**deliriumdrop** 03:22
is that issue just fixing the pattern to allow 0x0?

**lightclient** 03:22
i think so

**deliriumdrop** 03:35
okay i fixed that too. I'll be updating the PR in a min

**deliriumdrop** 03:45
cool. It's ready for review. I kept the two issues as two separate commits. LMK if you want me to squash that into 1 commit.

**deliriumdrop** 03:45
https://github.com/ethereum/execution-apis/pull/124


### 2021-11-14

**tkstanczak** 14:27
thank you!


### 2021-11-20

**deliriumdrop** 02:21
I have another small PR for adding a description & summary to `eth_feeHistory` https://github.com/ethereum/execution-apis/pull/128


### 2021-12-13

**dock_boss** 17:30
https://github.com/ethereum/execution-apis/pull/145

**dock_boss** 17:30
<@!489256758989029405>

**dock_boss** 17:32
I am finishing up the JSON-RPC API spec. If anyone has feedback on how it looks or if something is wrong it would be much appreciated.


### 2021-12-15

**tkstanczak** 16:27
<@!543900561460822016> - can we merge it ina  proper location and then I would like to invite more people to start submitting PRs for fixes / more info


### 2021-12-17

**konstantin_matkin** 12:46
Hi all, is it possible to calculate exact amount of gas that will be used by contract call (ERC20 transfer contract call with transfer all funds to be accurate)? As far I know `estimateGas` estimates gas value using binary search for call to not throw error for future calls but it could be higher than actual used value


### 2021-12-22

**trent_vanepps** 01:08
https://twitter.com/smpalladino/status/1473374811783057411?s=20


### 2021-12-28

**dock_boss** 16:54
I am finalizing the JSON-RPC spec. I was asked to note which endpoints are going to be deprecated after The Merge. I haven't seen any discussions about it so I would like to get some consensus before I just do it.

**dock_boss** 16:54
These are the endpoints I can think of:
eth_coinbase
eth_etherbase (if any client other than Geth even has it) 
eth_mining
eth_getWork
eth_submitWork
eth_hashrate
eth_submitHashrate

**dock_boss** 16:54
I have also thought about deprecrating these endpoints ater The Merge as well.
The few people I asked about it told me that they still could be useful to users who want to get hisrotical data about Uncle blocks.
Which makes sense to me, but am I correct in saying that they should probably be deprecated after "four fours" is implemented?
eth_getUncleCountByNumber
eth_getUncleCountByHash
eth_getUncleByBlockHashAndIndex
eth_getUncleByBlockNumberAndIndex


### 2021-12-29

**sky.cactus** 06:18
`eth_coinbase` *may* still make sense.

**sky.cactus** 06:19
I recommend against making plans around EIPs that are still in draft.  Lots of EIPs never see the light of day.  That being said, those methods don't make sense for blocks after the merge and at the least there would be value in having clear/consistent error responses for those functions.


### 2022-01-01

**dock_boss** 23:43
This feels like a silly question, but I am a little confused on how to finalize my reference and terminology sections of this document. If anyone would be able to take a quick look and give me some advice or feedback it would help me out a lot, thanks.
https://github.com/ethereum/execution-apis/pull/149


### 2022-01-02

**sky.cactus** 05:19
What do you mean by "finalize"?

**sky.cactus** 05:34
I wish I had time to do a full review of all of the assertions.  Hopefully someone else does'.  😖

**dock_boss** 14:15
<@!301186049323958275>  I am just wondering if I have too many or too few terms listed and if it is even necessary to define terms that are already defined in my references like the yellow paper?

**sky.cactus** 14:15
I think defining terms that aren't common knowledge is valuable.

**dock_boss** 14:15
Yeah it's not the most interesting read in the world.

**sky.cactus** 14:15
Including a full dictionary is not useful.


### 2022-01-07

**wjmelements** 00:48
How can I update the documentation here: https://geth.ethereum.org/docs/rpc/ns-debug
disableMemory should be enableMemory now


### 2022-01-11

**m.kalinin** 10:52
Agree with <@!301186049323958275> that `eth_coinbase` might make sense as the option to pass coinbase as a parameter is not going to be removed and will be probably be useful in some setups. I have walked through the list of JSON-RPC methods and came up with the same subset that is going to be deprecated be the merge.

I think we should keep the part of the API that provides access to uncles untouched. Echoing <@!301186049323958275> here

**dock_boss** 17:56
<@!425572898787426305> <@!301186049323958275> 
Okay keeping `eth_coinbase` makes sense to me.
I know that things can change on a dime, but right now it looks like there are plans to implement some form of state expiry sometime this year. Right?
So would it be smart to at least note that the uncle endpoints will eventually be deprecated when Ethereum's state no longer contains any uncle blocks?
Or should I just leave it out for now?

**dock_boss** 17:57
Also would `eth_coinbase` return the node operator's "main account" in a post-merge Ethereum?
Instead of the account they would like their block reward sent to?

**sky.cactus** 17:57
"this year" for state expiry I think may be overly optimistic.

**dock_boss** 18:01
Sounds good, I am still figuring out the development timeline here. Also I probably do not grasp the full complexity of this problem.


### 2022-01-12

**m.kalinin** 05:24
I think that semantics of this method shouldn't be changed at all. And I'd leave uncle-related methods as they are right now without any notice. And get back to it when chain history expiry will be on the schedule


### 2022-02-22

**m.kalinin** 11:15
I am going to incorporate the feedback on `eth_` methods used by CL clients (https://hackmd.io/E9VKRcmRSc2Imo8RBtqxlw?view) into Engine API spec. What is the best resource/document to be referred as a specification for each of these methods? http://eth.wiki/json-rpc/API ?

**m.kalinin** 11:21
A related question. We have new block tags post-merge, and Engine API has required data to support all of these tags: `finalized`, `safe`, `unsafe`, `latest == safe`. What is the best document to be updated to make these new tags become a part of post-merge JSON-RPC API?

**sky.cactus** 12:07
https://github.com/ethereum/execution-APIs/

**sky.cactus** 12:08
Same document for both.  That is the "official" (but woefully incomplete) location of all of the JSON-RPC stuff.


### 2022-02-23

**m.kalinin** 09:26
There is an issue with `eth_chainId`, this method is used at least by Lighthouse and Teku to check `DEPOSIT_CHAIN_ID` value from the config with what does actual EL endpoint returns. It seems like formally we can't include `eth_chainId` into a subset of methods that EL must exposed at Engine API endpoint as it's not a part of execution apis spec 🤔

**sky.cactus** 09:55
The execution APIs page is not complete (there is no complete specification, which is part of the problem).

**sky.cactus** 09:56
So just because a method isn't listed there doesn't mean it isn't supported by all clients.

**sky.cactus** 09:56
I don't know if `eth_chainId` is supported by all clients or not.  Easiest is to just manually test them all.

**sky.cactus** 09:56
Hopefully they all return the same datatype as well, this isn't alway the case.

**m.kalinin** 09:57
Yes, this is true. I was going to say that each of these methods is specified in `eth` section of... which is easy to do

**m.kalinin** 09:58
but now I think that it would be easier to avoid saying anything like that

**m.kalinin** 10:03
Btw, what is the actual spec document? Is it this one: https://raw.githubusercontent.com/ethereum/eth1.0-apis/assembled-spec/openrpc.json ?

**sky.cactus** 10:04
~~Yes, but there is a renderer for that.~~ No, I'm not sure what that is.

**sky.cactus** 10:05
https://playground.open-rpc.org/?schemaUrl=https://raw.githubusercontent.com/ethereum/eth1.0-apis/assembled-spec/openrpc.json&uiSchema%5BappBar%5D%5Bui:splitView%5D=false&uiSchema%5BappBar%5D%5Bui:input%5D=false&uiSchema%5BappBar%5D%5Bui:examplesDropdown%5D=false

**m.kalinin** 10:05
So, if I want to reference the spec I should use this renderer, right?

**sky.cactus** 10:05
Er, actually, I'm not sure what that file is: https://github.com/ethereum/execution-apis/tree/main/src/eth

**sky.cactus** 10:05
Edit files in that folder if you want to add methods, update things, etc.

**sky.cactus** 10:06
Ideally, the engine API would be in the same format so it could be rendered with the same system.

**sky.cactus** 10:06
e.g., an `engine` folder with files in it with a similar shape to those in the `eth` folder.

**m.kalinin** 10:07
Right, but Engine API specification goes beyond a schema as it describes behaviour which some times is complicated. Schema should be accompanying in this case, IMO

**sky.cactus** 10:08
The schema supports text fields with in it.  You could specify certain behavior in there.

**m.kalinin** 10:09
I see. Schema renderer is focused rather on params and return value than on the behaviour. But need to try it out to see how does it work

**sky.cactus** 10:09
There is `summary`, `title`, and `description` fields depending on context.

**sky.cactus** 10:09
For example, `eth_feeHistory` has this:
> "description": "Requested range of blocks. Clients will return less than the requested range if not all blocks are available.",

**sky.cactus** 10:10
Which specifies the behavior of that method under certain conditions.

**sky.cactus** 10:10
A longer example:
> "description": "A monotonically increasing list of percentile values. For each block in the requested range, the transactions will be sorted in ascending order by effective tip per gas and the coresponding effective tip for the percentile will be determined, accounting for gas consumed.",

**m.kalinin** 10:11
Also, Engine API has Routines and Message ordering sections which might not fit this format well

**dock_boss** 19:47
<@!425572898787426305> <@!301186049323958275>   The spec detailing the behavior is almost done. The current version I have is based off of geth's behavior only. I have been writing edge case tests for the majority of the endpoints and should be finishing up later today. I will have a document detailing the inconcinnities and behavioral decisions that need to be agreed upon before I can finish the spec. I am also finishing up a spreadsheet that compares each clients response to all of the edge case tests I ran.

**dock_boss** 19:47
Also `eth_chainId` is supported by all clients


### 2022-02-24

**m.kalinin** 12:46
Also, if we want to add "safe", "unsafe", "finalized" to the spec it's a matter of adding this values to enum. And that's it, there seems to be no place to specify their meaning, and that "latest" is becoming an alias for "safe"

**sky.cactus** 14:07
Description of the enum I think?

**m.kalinin** 14:13
I'll try the description out


### 2022-02-25

**m.kalinin** 10:53
<@!301186049323958275> is this a rendered version you have mentioned in the PR comments?

**m.kalinin** 11:27
Also, I don't see that the spec allows block tags for `block.json` methods like `eth_getBlockByNumber` while in fact at least this method supports tags

**sky.cactus** 11:56
Yeah.

**sky.cactus** 11:57
The spec there is incomplete and not fully validate against all clients.  For the engine API, we should make sure the spec *is* complete since it is critical infrastructure (unlike JSON-RPC stuff which is non-critical).

**sky.cactus** 11:57
So if you see something missing, feel free to submit a PR to fix it!

**sky.cactus** 11:57
Ideally, test against all the clients to validate they all return the same thing, but I think at the moment just getting *something* in is valuable, and then we can iterate on client differences leading up to the merge.

**m.kalinin** 12:01
ok, I see


### 2022-03-04

**timbeiko** 15:37
Unscientific and still in progress poll about JSON RPC unsafe/latest/safehead: https://twitter.com/TimBeiko/status/1499757081888317440

**timbeiko** 15:38
My rough read is that it aligns pretty well with what <@!301186049323958275> said: "experts", in the reply, want `latest` to be `unsafe`, but the poll is in majority towards `latest` to map to `safe head` 🙂

**timbeiko** 16:15
Good argument in favor of `unsafe`: https://twitter.com/Mudit__Gupta/status/1499780220555247616

**timbeiko** 16:17
Another good comment re: spelling https://twitter.com/Durer1502/status/1499780613888524288

**sky.cactus** 16:20
I think most people won't notice the responsiveness difference (12 vs 16 seconds), especially compared to PoW blockchains with incredibly high variability.

**sky.cactus** 16:20
That is to say, we aren't changing the responsiveness by an order of magnitude, just like 30% increase or so.

**timbeiko** 16:20
I think you might be comparing against the wrong thing: people compare this to 1-ish second finality blockchains

**timbeiko** 16:20
but fair point!

**sky.cactus** 16:21
Right, we aren't choosing between 1 second and 16 seconds (order of magnitude difference in speed), we are choosing between 12 and 16 seconds (basically the same number to most people I suspect).

**timbeiko** 16:21
"safehead is the difficulty bomb of PoS" 😛

**sky.cactus** 16:56
~~<@!383836935480803339> ☝️~~

**sky.cactus** 16:56
That isn't <@&595685821026271242> (Sorry Moody!)

**m.kalinin** 18:02
Note that depending on node's configuration unsafe may turn into safe with the next received block which is roughly 12 seconds. This is for the case if a regular node isn't subscribed to attestation aggregates subnet to reduce its bandwidth (aggregates are mandatory for validators, not for regular nodes) and receives attestations to a block within the child of this block. Nothing substantial but just to clarify, so, I'd say 12 seconds in general case, 8 seconds in a specific case when node is subscribed to attestation aggregates overlay

**timbeiko** 18:36
From Etherscan: https://twitter.com/EnigmaticUnreal/status/1499815595562307586

My rough feeling is that the vast majority of application developers who have bothered to reply so far seem to prefer `latest` to map to `unsafe`

**timbeiko** 18:36
https://twitter.com/nicksdjohnson/status/1499815512528027649

**timbeiko** 18:36
Seems to encapsulate the general feeling ^

**sky.cactus** 18:44
Do you get the impression they understand the question?  Do you get the impression they understand the tradeoffs?  Have they been giving consistent reasoning?

**sky.cactus** 18:44
I tried scanning the Twitter thread (which is painful), but I didn't get the impression that people are really grocking what they are being asked.

**sky.cactus** 18:44
Like "latest should mean latest" suggests to me that they don't fully understand the question.

**sky.cactus** 18:45
The question shouldn't be "which term lines up better", it should be, "what makes the most sense for a *default* for users when The Merge lands now that we have two choices?"

**sky.cactus** 18:48
I disagree with this pretty strongly:
> 12 vs 16 seconds is an eternity when it comes to UX
1 vs 4 is seconds is an eternity.  100 vs 104 is unnoticeable.  12 vs 16 is noticeable if you are paying close attention.  PoS vs PoW drowns this out entirely, so we still are getting a huge benefit either way.

**timbeiko** 18:49
My feeling is that they probably don't get all the tradeoffs, but would like to make an informed choice in updating their application vs. having it happen for them automatically.

**sky.cactus** 18:50
We should make it 100% clear that any dapp that wants to choose can and should!

**sky.cactus** 18:50
This is *only* a discussion about the default for dapps that *do nothing*.

**timbeiko** 18:52
Right, and I think they'd rather have nothing change if they do nothing

**timbeiko** 18:52
But, of course, this doesn't reflect the opinion of people who will never see this / learn about `safeHead` and hence not update their application 🙃

**sky.cactus** 18:53
Behavior *will* change no matter what.

**timbeiko** 18:54
If it maps to `unsafe`, it returns the latest block, which can be re-orged, no?

**sky.cactus** 18:56
The probability of reorgs goes up, which is a significant change IMO.

**timbeiko** 18:58
If we see that in practice, though, we can either then change the value of `latest`, or push people towards `safe` and deprecate `latest` slowly 🙂

**sky.cactus** 18:58
I believe this tweet is incorrect: https://twitter.com/TimBeiko/status/1499778632029388802

**timbeiko** 18:59
How much more likely is it, though?

**timbeiko** 18:59
AIUI, it's more likely for the itme when the block has 0 attestations

**timbeiko** 18:59
but these come in very quickly

**sky.cactus** 19:00
So a big change is that one can *actively attack* PoS unsafe head.

**sky.cactus** 19:00
Unlike PoW which you can't functionally actively attack IIUC.

**timbeiko** 19:01
Unless there is a major security concern, I'd probably still lean towards having `safe` be separate, and then comms about why using it is better than `latest`, because application devs don't seem happy about the semantics changing, but it's not a strong opinion and had the opposite one about 3h ago 😅

**sky.cactus** 19:02
Reading this Twitter thread, most of the people seem to care about the name lining up, rather than focusing on desirable behavior for end users, which also requires defining the end user we are targeting (which I still advocate should be the Ethereum Novice, not the Etheerum expert).

**timbeiko** 19:07
Right, I guess the couterargument is that we are building for the developers, and they then use the tools we provide them to build applications for novice users. In that view, it seems like they are asking for backwards compatibility + clear naming as good "tools" to then build the best experience for their users.

**sky.cactus** 19:08
I still argue that there isn't a strictly-the-same backward compatibility thing.

**sky.cactus** 19:09
And for naming, everyone should be moving away from `latest`.  It is deprecated.


### 2022-03-05

**m.kalinin** 07:41
One thing we haven't probably taken into account is proposer boost. If a block is timely it gets a proposer boost which significantly reduces attack surface on LMD GHOST (via inducing re-orgs) as boosted block is likely to be accepted (it temporarily receives 70% weight in the fork choice). So, with proposer boost it makes it more or less comparative to the PoW status quo. In both PoW and PoS we have: timely + valid = unlikely to get re-orged, while there is a difference between nature of PoW's "being uncled" and PoS' "not timely" I would disregard it for this particular case.

**m.kalinin** 08:31
To dive deeper into semantics of these block tags:
- "finalized" 
    - irreversible in terms of Casper FFG
    - irreversibility (safety) assumes 6.5 minutes synchrony
    - irreversibility (safety) is crypto-economically secured, i.e. adversary owning 2/3 of stake will be slashed attempting to finalize conflicting checkpoints
- "safe"
    - irreversible in terms of LMD-GHOST
    - irreversibility assumes honest majority (>1/2) and 4s synchrony, no crypto-economics security
- "unsafe"
    - if it's built atop of a safe head and is timely it becomes next safe head, thanks to proposer boost
    - if it's built atop of unsafe or ins't timely then it depends
    - timeliness assumes 4s synchrony and absence of local proposer failures

cc <@!273808422753796097> <@!555483069038198827> to double check me

**m.kalinin** 08:41
I also don't think that we should play with "safe" semantics on CL side; it should rather be strict by it's definition and allow users and dapps to adjust behaviour depending on the gap between "safe" and "unsafe". And in this case "latest" == "unsafe" might be more reasonable

**sky.cactus** 08:50
Another benefit of safe as default is if there is a network partition and you are on the minority side, you will correctly not progress.  Latest however can result in continued chain progression that may result in a large reorg.

**sky.cactus** 08:51
For novice users, seeing their transaction confirm and then coming back later to see it all unwound is a very poor experience.  Similarly, a user who does X and then after success does Y will be frustrated to find later that X and Y didn't actually succeed.

**m.kalinin** 08:59
I see. We probably need a network with latest == safe where we have dapps and infra deployed, and then induce pretty long chain of unsafe blocks ending up with re-org to see if latest as an alias for safe would work


### 2022-03-18

**sky.cactus** 14:51
I'm extremely loath to tell people to write code like this <@!425572898787426305> <@!291925846556540928>:
```typescript
try {
    eth_getBlockByNumber('finalized')
    // TODO: PoS finalized-based decision making
} catch (error) {
    if (error.message === NO_FINALIZED_BLOCK_YET_MESSAGE) {
        // TODO: PoW confirmation-based decision making
    }
}
```
There are books (probably) written on why this is ~~bad~~ terrible code.

**m.kalinin** 15:02
I agree. This is an anti pattern

**ryanleeschneider** 17:19
If your basis on this being terrible is the try/catch I don't see why that's needed:

```
response = eth_getBlockByNumber('finalized')
if response.error && response.error.message == NO_FINALIZED_BLOCK_YET_MESSAGE { 
   // POW
} else {
   // POS
}
```

But maybe you meant having to check the blockbynumber result at all?

**sky.cactus** 17:21
That assumes that you don't have some higher level architecture for dealing with errors (which feels like ae bad design in the first place).


### 2022-03-21

**m.kalinin** 16:43
Before we have crystallized `safe` and `unsafe` by adding them to the JSON-RPC spec and thus implementations (though we already have `safe` in Engine API but this is not the end yet), I would like to get back to the naming question once again. Are we happy in general with these terms?

My main concern is that `safe` is too abstract, for instance, `finalized` is safe too. Also, why would ethereum node serve an `unsafe` block to a user -- my concern from the other side. A bit of a background:
- "finalized" block -- irreversible Casper FFG checkpoint, it has a set of assumptions
- "safe" block -- irreversible block as per LMD-GHOST, it has another set of assumptions

"finalized" is strongly associated with Casper FFG (as casper is a finality gadget), the main goal of this algorithm is to add finality property to the chain. It would be great to have something similar in the context of LMD-GHOST to just borrow it but we don't.

What comes to my mind as an alternative to `safe`:
- `reliable` -- the block is reliable in some context
- `solid` -- as alternative to the above
- `durable` -- the last word from ACID abbreviation

Any other suggestion are very welcome.

**timbeiko** 17:16
Why not just use `justified` ?

**m.kalinin** 17:21
`safe` isn't necessarily `justified`. Safe will be justified in the first version as we have decided on the recent ACD, but once we have a safe block rule fully designed then `safe` will be much closer to the head than `justified`

**m.kalinin** 17:34
Relations between all these blocks are as follows: `finalized <= justified <= safe <= latest`


### 2022-03-22

**sky.cactus** 04:44
Ideal term is one that a user can intuit to mean "unlikely to reorg".

**sky.cactus** 04:44
I'm fine with `safe`, but I'm also fine with `reliable` or `durable`.  I'm not a big fan of `solid`.

**sky.cactus** 10:29
Alternatively we could abstract it away a bit and just have a numbered reliability scale or something.  I'm not sure the API layer is the right place to do that though.

**m.kalinin** 16:07
I don't think there is a way to properly define this scale. What could the scale factor be? A portion of adversarial stake that is required to revert a block would be useful but it's hard to compute it in general case.

**m.kalinin** 17:11
A PR that adds justified block to Ethereum JSON-RPC with the corresponding change to Engine API https://github.com/ethereum/execution-apis/pull/203


### 2022-03-24

**m.kalinin** 12:16
<@!301186049323958275> Thanks a lot for your work on descriptions to the block tags. I have created a document that is using your suggestions as the basement with a little modification: https://hackmd.io/T8LBBP6HSLqGFWM8ikQakA. I suggest to have a round of review in the hackmd doc and then move the result to the PR -- should be more convenient.


### 2022-03-30

**m.kalinin** 09:40
<@!301186049323958275> Considering the comment below are you still insisting on removing `latest` from the enum?

https://github.com/ethereum/execution-apis/pull/200#pullrequestreview-921609481

**sky.cactus** 09:43
I didn't find <@291925846556540928>'s argument against deprecating latest to be very compelling.  If a new developer is building something post-merge, there is no reason I can think of why they should use `latest`, hence why it should be deprecated.

**sky.cactus** 09:44
That is, you can more precisely use `unsafe` or `justified`, depending on what you actually want, and I don't see why a new developer would use latest.

**sky.cactus** 09:45
Unless the plan is to move `latest` to `safe` after we have fast safe, and the idea would be that a new developer can use `latest` in anticipation of that transition?

**m.kalinin** 09:46
Btw, we will not have `justified` because it requires breaking changes to Engine API (an extra field added to the `forkchoiceUpdated` call) and if `safe` points to justified it doesn't add much value to introduce separate tag for justified. After `safe` will be replaced with more advanced algorithm that returns a block much closer to the head then it will have even less value.

**sky.cactus** 09:47
We will never expose `justified` to EL?

**m.kalinin** 09:49
Unless we see a value of doing so. If we have `safe` that is close to the head and have `finalized` which is secured crypto-economically I don't see a big value for adding `justified` which isn't theoretically guaranteed to forever stay in the chain, `justified` maintains a weaker security than `finalized`

**m.kalinin** 09:52
No new devs should use `latest` -- I agree with that, but removing it from the spec means that clients may not support it right after it's been removed -- this is what we don't want to happen

**sky.cactus** 09:53
I disagree with this statement: "removing it from the spec means that clients may not support it right after it's been removed"

**sky.cactus** 09:54
Deprecated (IMO) means that new JSON-RPC clients shouldn't use it, but it will remain supported server side until some point in the future.

**sky.cactus** 09:54
In HTML:
> So as the blog you linked to eludes, obsolete elements should never be used, there are alternatives available. For deprecated elements, browsers will generally still support and render them for backwards-compatibility, but your page will not pass conformance validation.

**sky.cactus** 09:56
<https://www.w3.org/TR/html401/conform.html#h-4.1>
Deprecated: [...] User agents should continue to support deprecated elements for reasons of backward compatibility. [...]
Obsolete: [...] for which there is no guarantee of support by a user agent [...]

**m.kalinin** 09:56
I would expect it's marked as deprecated in the description but still exist among enum values as a supported one. Once it's removed from enum values it would mean that some point in the future is already in the past and it's been removed entirely

**m.kalinin** 09:56
I don't think we disagree on the deprecation. We probably disagree on how to correctly mark it as deprecated

**sky.cactus** 09:57
I think this is an issue with OpenRPC and being unable to attach details to specific enum elements.  If we could leave it in the list, but marked such that it was immediately obvious to all readers that it shouldn't be used, then I would agree.

**sky.cactus** 09:57
By only having the deprecation info in the description, I'm concerned that most people won't read it.

**sky.cactus** 09:58
That being said, I can see myself being convinced to leave it in the enum and do our best to draw attention to its deprecation status.

**sky.cactus** 09:59
Re: Justified, I feel like there is value in giving the EL escalating information on the path from `unsafe` to `finalized`.  The more concrete "steps" along the way, the more apps are able to appropriately build to target whatever it is that they need to target for their use case.

**sky.cactus** 09:59
`unsafe > safe > justified > finalized` seems strictly superior to `unsafe > safe > finalized`.

**sky.cactus** 10:00
What is the complexity addition like for adding justified?  I assumed that it was information the CL already had and could trivially forward along to the EL.  Is it, for some reason, hard to access or transmit information about?

**m.kalinin** 10:23
It's not hard but it requires a coordinated upgrade on Kiln as the new version of Engine API with justified field sent to EL won't be backward compatible with the current version.

Understanding the flavour of `justified` vs `finalized` requires a deeper understanding of Casper FFG, not sure if many ppl would like to dive that deep to make a meaningful usage of `justified` in their apps/services. So, it feels to me that `justified` won't be that popular and valuable

**sky.cactus** 10:26
What is the time difference between justified and finalized?

**m.kalinin** 10:30
`justified` is usually 1 epoch closer to the head than `finalized`

**m.kalinin** 10:36
In a healthy network (a network that justifies every epoch) a `finalized` and `justified` blocks may be 3 and 2 epochs behind the head respectively in the worst case. We have 1 extra epoch because Casper FFG votes are targeted to the first slot in the epoch.

**m.kalinin** 11:02
Agreed. Probably "DEPRECATED" at the beginning of the description will be more noticeable than at the end

**sky.cactus** 11:13
Hmm, so the order of magnitude of time between finalized and justified is similar?

**m.kalinin** 11:20
Yes, it is. And i would say that on the Mainnet if we have regular justification then finalized block will almost always closely follow the most recent justified one. If justification is irregular and appears from time to time then the network is experiencing a mass liveness failures, not sure if `justified` will be reliable under this circumstances.

**djrtwo** 18:17
as long as safe is trailing by an epoch, many many users are going to want to use `latest` or `unsafe`. thus a notion of `latest` seems semantically valuable until `safe` is *usually* following closely behind the head (if not equal to)

**djrtwo** 18:18
but.. as long as `latest` isn't removed immediately, I'm fine.
I don't think it should be fully removed until `safe` algorithm proves more useful

**m.kalinin** 18:42
FYI, https://github.com/ethereum/execution-apis/pull/200#issuecomment-1083296734


### 2022-03-31

**sky.cactus** 16:20
<@!291925846556540928> I dislike the reasonableness of your argument here: https://github.com/ethereum/execution-apis/pull/200#issuecomment-1084783438

**djrtwo** 16:34
🤣

**djrtwo** 16:34
I apologize


### 2022-06-07

**killari.** 07:25
could use "verysafe" "unsafesafe" and "safestsafe"


### 2022-06-08

**naivesheep** 20:00
hi, has the possibility of updating `eth_call` to return logs ever been discussed? i'm interested in the possibility because it would allow us to have more info on what actually happens during execution

**naivesheep** 20:44
apparently it's possible using geth-specific api: https://github.com/ethereum/go-ethereum/issues/20694#issuecomment-677457387


### 2022-06-21

**samajammin** 17:16
Wow TIL there's a GraphQL schema?? 🤯 https://github.com/ethereum/execution-apis#graphql

**samajammin** 17:17
<@543900561460822016> do you know if any clients besides Besu & Geth have plans around this?

**lightclient** 17:17
i don’t know if any others intend on supporting it

**lightclient** 17:17
(although that’s a driven a bit by demand too)

**samajammin** 17:18
Gotcha.

**samajammin** 17:19
Ya I suppose it raises the question of if it's worth clients investing the resources vs. letting other services like the Graph solve this demand.

**samajammin** 17:20
I'm probably not qualified to speak to the tradeoffs to consider there.

**samajammin** 17:21
I wonder if there's any way to quantify the usage of e.g. Geth's GraphQL servers? https://geth.ethereum.org/docs/rpc/graphql

**lightclient** 17:33
I think Sina would be the best person to talk to

**lightclient** 17:33
<@259648573401071617>

**samajammin** 18:28
<@543900561460822016> I cleaned up my notes from our call: https://notes.ethereum.org/@samajammin/json-rpc-api-docs

As you have time over the next couple weeks, please feel free to edit & expand off this (or use your own doc if you like). Would be great to start outline what specific changes you'd like to see to the playground. I tried to capture what you folks mentioned but I may have missed some.


### 2022-06-22

**s1na** 08:01
No not really...I measure the usage by number of issues on GH and chatter about it on Discord 😄  It feels like some people recently figured out it can be way faster. But still a niche thing

**s1na** 08:10
I feel like the graph is mostly for dapp-level and higher-level data whereas with the client graphql API you can basically get the same data as with json-rpc API

**sky.cactus** 11:22
<@543900561460822016> As the official spokesperson for go-ethereum, can you let me know what it would take to convince the go-ethereum team to return the transaction hash of a transaction when `eth_sendRawTransaction` is called twice for the same transaction?

**sky.cactus** 11:22
Right now it returns an error, which is unhelpful and breaks apps when instead it could have just returned the hash and broken nothing.

**sky.cactus** 11:25
Related to this issue, which is on the topic but I think didn't really cut to the heart of the discussion back when it happened: <https://github.com/ethereum/go-ethereum/issues/22093#issuecomment-1162978272>

**lightclient** 12:21
i can ask - in the mean time i opened an issue against the spec to track https://github.com/ethereum/execution-apis/issues/245

**lightclient** 14:28
Big PR to the json-rpc spec changing the format from json to yaml: https://github.com/ethereum/execution-apis/pull/246

**lightclient** 14:29
will leave this up for 24 hrs in case anyone has thoughts/objections on this - i feel like it will make interacting with the spec substantially better though


### 2022-06-24

**lightclient** 09:07
Proposal to standardize `debug` namespace across clients: https://github.com/ethereum/execution-apis/pull/247

**sky.cactus** 11:47
Weakly against because what information is readily available for debugging and the mechanism for getting that information out of clients is likely to differ significantly pur client.

**sky.cactus** 11:47
At the least, there should be a way for individual clients to add stuff to the debug namespace without fear of colliding with future things.

**jgm** 11:51
The only one of those in the PR that could fall in to that category is `debug_getBadBlocks`, the rest shouldn't have any wriggle room in terms of what they return.  And the PR says it's a minimal set so from that I take that individual clients can continue to create additional endpoints if they so desire (and maybe even push for them to be added to standards, if they are found to be useful!).

**lightclient** 13:36
Right, clients are free to add more endpoints if they desire. But for things that are particularly useful, it would be great to just go through the process of standardizing them across clients. Realistically, if there is a collision we'll most likely just adjust the standard methods to avoid the collision

**ryanleeschneider** 21:02
I'm also weakly against just because some of the debug namespace RPCs are inherently dangerous (as mentioned `debug_setHead` but there are others) so standardizing them feels like it might be misinterpreted by users that these are RPCs safe to expose.

I'd be for keeping the debug namespace "private" and for us to petition that the RPCs mentioned be promoted to a different namespace (e.g. `eth` for most of them).

**ryanleeschneider** 21:04
For example geth exposes it's `pprof` interface via `debug` and that can trivially be used to take down a node.

**ryanleeschneider** 21:06
also my guess is multiple RPCs in that namespace can be used for data exfiltration since I'm not sure the ones that refer to filesystem paths have been properly secured

**ryanleeschneider** 21:09
and i guess finally: do hive tests have access to the node over ipc?  If not this would require exposing the entire debug namespace over http to execute the tests.

**lightclient** 22:59
I think usually no, because the hive simulator runs in a different container than the client

**lightclient** 23:03
I removed setHead due to the feedback. There are now only 4 standard methods proposed for debug. All just read data about the chain. I’m not sure I understand the argument to promote the methods to `eth` instead? I think generally we want to avoid ppl from using these methods, they’re more for debugging chain issues. It’s just useful for all clients to provide similar interfaces so devs don’t need to know how to get info out of each client

**lightclient** 23:05
I made a proposal for how geth could reorganize its RPC namespace actually, so the methods that used to be in debug are moved to more appropriate namespaces https://github.com/ethereum/go-ethereum/issues/24808#issuecomment-1149916550


### 2022-07-11

**lightclient** 22:52
Spec + tests for `eth_getProof`, PTAL if you have a chance! https://github.com/ethereum/execution-apis/pull/260


### 2022-07-26

**lightclient** 14:32
Big PR with lot's of basic tests for most defined `eth` methods (skipped some methods related to mining and signing), fixed several small spec issues, added `eth_createAccessList -- PTAL https://github.com/ethereum/execution-apis/pull/265

**lightclient** 14:33
will leave up for at least 24 hrs

**sky.cactus** 15:28
It would be good to know if these have been run against multiple clients or not.

**sky.cactus** 15:29
I'm a bit hesitant about specifying things by "what geth does", especially when what geth doese isn't reasonable (not common, but sometimes this is the case).

**sky.cactus** 15:30
By running the suite against other clients, we can find out where they differ and then initially PR everything where there is consensus, and discuss items where there isn't.

**sky.cactus** 15:31
(glancing over these tests, nothing jumps out as "probably going to cause cross client problems")

**lightclient** 19:25
these tests power the hive test `rpc-compat` so once it is merged will see how other clients fair: https://hivetests2.ethdevops.io/

**lightclient** 19:25
im having some trouble running hive locally right now, but i expect there to be many failures as the tests verification is pretty rigid (e.g. no extra fields beyond what is specified)

**lightclient** 19:26
I'm not proposing this is the final form of the spec for these methods, but rather we use this as a tool to continue honing the spec (this is why it is still in alpha)

**sky.cactus** 19:45
Ah, OK.  If this is just step one towards reconciliation then I support it.  I thought this was proposing to be The Standard.

**lightclient** 23:13
that comes later, when we move out of alpha


### 2022-07-29

**hdxhaha** 09:14
<@301186049323958275> Hi, after merge, is there difference about geth api?
I understand the apis will be fully compatible with before after merge, except some value maybe set to be constant such as difficulty, nonce...etc

**sky.cactus** 09:15
I don't know what exactly, if anything, will change with The Merge regarding the JSON-RPC API.  Best bet would be to test your software against Sepolia to find out if anything you depend on has changed.


### 2022-08-01

**hdxhaha** 03:31
Thanks a lot!


### 2022-08-03

**hdxhaha** 08:01
<@301186049323958275>  Hello, Micah, I joined goerli testnet 2.0 merge, but I found all method return method "eth_getFilterChanges does not exist/is not available", any pointer to solve this is highly appreciated.

**m.kalinin** 09:19
Which client do you use?


### 2022-08-11

**hdxhaha** 07:34
<@425572898787426305> Hello~ Can I ask something ? I joined goerli testnet successfully .Syncing block is normal, after merge, I found that the api of "eth_getFilterLogs" myself is different with infura. I called the api got nothing result, but by infura i got results.My el client is geth-Nausicaa (v1.10.21) , cl lient is prysm-v2.1.4-rc.0.

**m.kalinin** 07:39
That's better to be answered by the <@&688090867927482525> team or maybe <@&975128241025204224>

**hdxhaha** 07:41
Thanks a lot!

**.fjl** 11:19
<@722676476121448489> please open an issue on GitHub


### 2022-08-12

**lightclient** 18:24
Hi I wrote some documentation outline the rough / informal process for changing the JSON-RPC API as well as some information about the new conformance tests (executed by `rpc-compat`) and how to generate them! PTAL if you have a chance: https://github.com/ethereum/execution-apis/pull/291


### 2022-08-15

**fvictorio** 16:42
Hi. Question about `eth_getBlockByNumber` post-merge: what should the `mixHash` value be when the `pending` tag is used?

I tested it on Goerli with both Infura and Alchemy and in both cases it returns `0x000...000`. It seems like a sensible thing to do to me, but I would like to be sure before implementing that in Hardhat.

**fvictorio** 16:44
Also, Alchemy returns non-zero values for both `difficulty` and `nonce`, so I don't trust these tests a lot 😛

**ryanleeschneider** 19:58
semi-related: Have we considered deprecating `pending` as a block tag post-merge?  I feel like it makes less and less sense as things like non-mempool txs (e.g. mev-boost or private txs flows) become more and more common.

**fvictorio** 20:21
Worth keeping in mind that if there's no `pending` block tag, then there's no way to obtain the next `baseFeePerGas` value

**ryanleeschneider** 20:25
hmm, ya, good to know.  I'd be in favor of adding a `eth_nextBaseFeePerGas` or what have you if that's the case.  Though is the number actually universally correct or is the value returned dependent on how the node is configured?  I forget if the fee change is 100% deterministic or if there's wiggle room left up to the miner.

**sky.cactus** 20:28
You can trivially calculate it locally from latest block.

**sky.cactus** 20:28
Deterministic from latest block (needs body for gas used).

**ryanleeschneider** 20:30
Ya looks like at least for geth the logic is all in one spot: https://github.com/ethereum/go-ethereum/blob/master/consensus/misc/eip1559.go#L55

So would be "easy" to make a `eth_nextBaseFee` type RPC to return this number.

**fvictorio** 20:31
I know, but IIRC the logic is complex enough to make sense for it to be provided by the node. I know it's not advanced math, but it wasn't precisely adding 2 and 2, was it?

**ryanleeschneider** 20:32
Would also be possible to implement the logic client-side in web3.js or ethers or where ever as well based off of data from `eth_getBlockByNumber("latest", false)`

**sky.cactus** 20:32
I believe they already have the logic?

**fvictorio** 20:33
The other problem with calculating it from the user-side is that there are some configuration parameters that could change

**sky.cactus** 20:33
I think the logic is in one function in almost every language now, can just copy it.  Maybe 10 lines of code?

**sky.cactus** 20:33
It is possible to change with a hard fork, yes.

**ryanleeschneider** 20:34
To be clear, if we added a new RPC it would still be done by the node, we're just pointing out that it's _also_ possible to do 100% client-side if necessary.

**ryanleeschneider** 20:34
My main point is if that's the only real value `eth_getBlockByNumber("pending", false)` is providing then we can implement that RPC and deprecate pending.

**fvictorio** 20:34
Agree

**sky.cactus** 20:35
I believe you need `true`, since you need the gas used which I don't believe is part of the header?

**sky.cactus** 20:35
Oh, but maybe it is included in the jsonrpc response?

**ryanleeschneider** 20:35
I see `Header.GasUsed` in the geth code, not sure if that's calculated or an actual consensus field.

**fvictorio** 20:35
It should also simplify the spec of the JSON-RPC, because the `pending` tag has some annoyingly different fields (at least in PoW, I'm not sure post-merge)

**sky.cactus** 20:36
Pretty sure it isn't part of the consensus header.

**ryanleeschneider** 20:37
Looks to be in the yellow paper: `gasUsed: A scalar value equal to the total gas used in transactions in this block; formally Hg.`

**sky.cactus** 20:38
Oh. I was wrong.  You are right.

**ryanleeschneider** 20:40
I do remember there was some other related field not part of consensus though that did sneak into the `eth_getTransactionReceipt` response but don't recall exactly what it was.

**ryanleeschneider** 20:41
Ya that's the `gasUsed` that you were probably thinking of: it's not a consensus field but is returned by the tx apis.

**sky.cactus** 20:41
There are a bunch of fields in Jason RPC responses that don't exist in their respective consensus data structures IIRC.

**sky.cactus** 20:42
It is why I always just assume redundant data (like gas used) is one of those.

**fvictorio** 20:47
Btw, I would still love to get an answer about this. I'm pretty sure we'll just return the zero value in that case, but having extra confirmation would be appreciated.

**ryanleeschneider** 21:30
while not explicitly called out I think it's reasonable to expect that EIP-3675's requirements apply to the `pending` block post-merge as well, so I would expect mixHash, difficulty, nonce etc to all be zeros. https://github.com/mkalinin/EIPs/blob/7bf827255510b95ffc0b2c8f02ce53e51d6cec2f/EIPS/eip-3675.md#block-structure

No idea if most clients have a TTD-aware implementation of `pending` or not though, so there might be a corner case where a client still returns say a non-zero mixHash for `pending` even once they've reached TTD (but before the first PoS block).

**fvictorio** 21:33
Wait, but I thought `mixHash` should have the RANDAO value, shouldn't it?

**ryanleeschneider** 21:37
Oops I pointed to a draft of the EIP not the final one: https://github.com/ethereum/EIPs/blob/master/EIPS/eip-3675.md

**ryanleeschneider** 21:39
hmm but the final spec doesn't mention that either, perhaps it's in another EIP

**ryanleeschneider** 21:42
Ok ya that's confusing: https://github.com/ethereum/EIPs/blob/master/EIPS/eip-4399.md

**ryanleeschneider** 21:47
Hmm, so ya IMO this is another reason for removing `pending`, 4399 doesn't mention how pending blocks should be built at all.  An correct me if I'm wrong but I assume only the next actual validator knows the "correct" RANDAO value to add.  If that's the case 0x0...0 seems like a sane value for the JSONRPC to plug in but this area is definitely under-specified.

**ryanleeschneider** 21:48
Then again, I'm not sure how to interpret: `Beginning with TRANSITION_BLOCK, client software MUST set the value of the mixHash, i.e. the field with the number 13 (0-indexed) in a block header, to the latest RANDAO mix of the post beacon state of the previous block.` in the context of the `pending` block to be honest.

**ryanleeschneider** 21:49
Probably someone who's actually read and understood https://eth2book.info/altair/part2/building_blocks/randomness should chime in and not me 🙂


### 2022-08-16

**sky.cactus** 05:28
Pending blocks aren't part of consensus, so they aren't specified in consensus EIPs.

**sky.cactus** 05:29
They *should* be specified in the JSON-RPC specs, but those are perpetually languishing.

**fvictorio** 08:03
> An correct me if I'm wrong but I assume only the next actual validator knows the "correct" RANDAO value to add.  If that's the case 0x0...0 seems like a sane value for the JSONRPC to plug in but this area is definitely under-specified.

Agree. Thank you for the feedback!

**.crystal21.** 13:23
Hello, I am not sure if this the right place to ask. We noticed change of behavior with our Geth node,  eth_syncing returns false, while eth_blockNumber shows the node is still catching up. We are running Geth version 1.10.21-stable, paired with Prysm v2.1.4. We tested in both Goerli and mainnet, both environments have the same issue. This was not observed in older versions of Geth alone without CL. Any insights on the issue is much appreciated.

**ryanleeschneider** 21:36
> They should be specified in the JSON-RPC specs, but those are perpetually languishing.

One way to help the specs team catch up would be if we dropped support for `pending` 😃

**ryanleeschneider** 21:38
This Discord isn't really meant for specific client implementation behaviors, more around R&D efforts on where the clients need to behave the same way.  That said, IIRC during my testing geth returns false for `eth_syncing` during snap sync, which was made the default sync mode in recent releases.  If this impacts you I'd suggest raising an issue on the go-ethereum Github.


### 2022-08-28

**sambacha** 11:36
we already have marked it as depreciated fwiw 

https://github.com/manifoldfinance/libsushi/blob/c6d8282613748fe4f46f888f498ec56bdc431fa8/src/core/isTransactionState.ts#L35

**sambacha** 11:37
This is what is used for submitting private tx flow from sushiswap / other frontends currently and managing responses from our RPC


### 2022-08-30

**hidaloop** 13:14
Hello everyone! Hope you are doing well.

I am learning about ethereum protocol right now, and currently I am trying to understand the way JSON-RPC is implemented, what API is exposed, and how it is wrapped with JS in `geth` in particular.
I have been greping through the codebase, and I am trying to understand how are the namespaces like `admin, eth...` defined.
I was also wondering if it is possible to read the documentation on the methods, to see the args that the methods expect, and their return values? Does it have some `help` method or `go doc`? Or is it only available on external resources?

What i understood:
For now it seems that `geth` uses `web3.js` file as the root for env spawning and then appends objects compiled from go constants to the JSRE? Probably anyone of you also knows, what was the motivation behind such a decision, why not use `.js` files for each module? Cheers.

**hidaloop** 13:21
Probably respond to me in DM, not to flood here (if you know the answer, or would want to at least think about it)

PS
I still have this message pending, in case anybody of you knows the answer, I would highly appreciate it ❤️
https://discord.com/channels/595666850260713488/874767108809031740/1013368556936769566


### 2022-08-31

**sky.cactus** 06:48
https://ethereum.github.io/execution-apis/api-documentation/

**sky.cactus** 06:48
Not complete, but it sounds like you are looking for somewhere to start.

**sky.cactus** 06:49
`geth` is written in Go, not JavaScript.  It exposes a JSON-RPC server API over HTTP/WS/IPC and many clients that connect to it are written in JS (some subset of which use `web3.js` library).

**hidaloop** 08:58
Yep, I understand that 🙂 My confusion was the decision to use go string variables with JavaScript syntax in them. Like on the photo.

But it doesn't matter that much, was simply curious.
[attachment: IMG_20220831_105656_861.jpg]

**hidaloop** 08:59
Thank you ❤️

**sky.cactus** 09:05
I don't know what this screenshot is from.

**mariusvanderwijden** 09:08
This is geth's definition of the rpc methods

**mariusvanderwijden** 09:09
The implementations are written in go, but we need the definitions in js to give them to the goja compiler

**mariusvanderwijden** 09:12
This allows us to call them from the java script console. It has nothing to do with the JSON-RPC API server

**mariusvanderwijden** 09:12
(We just server the same things over the js console as we do over the JSON-RPC server)

**mariusvanderwijden** 09:14
The api's are usually defined in `api.go` files (e.g. `internal/ethapi/api.go`)

**hidaloop** 09:33
Ah sorry for being not specific enough. This is `go-ethereum` project the file that contains this variable is `internal/web3ext/web3ext.go`

**hidaloop** 09:34
Aha, this is exactly what I needed to hear. Thank you so much!

**hidaloop** 09:36
Great, thank you very much once again!
I would just prefer using protocol implementation as a source of truth, rather than external source (be it an "official" one).

**sky.cactus** 09:54
To be clear, there are 5 different actively maintained clients that implement the JSON-RPC API, and none of them is more "official" than the other.

**sky.cactus** 09:55
The link I provided above is an attempt at standardization (which will be official once completed).

**hidaloop** 09:55
Yes, of course, again sorry for being unclear.

**hidaloop** 10:06
Thank you, guys, for being responsive. I really appreciate your help!


### 2022-09-04

**ja_0001** 22:56
How blocks formatting would be addressed? I have compared blocks between some of the clients and are different (format). May be a get_standard_block API ? (By Previously Defining block standard formatting).

**sky.cactus** 23:04
Blocks containing different sets of properties is one of the many things that different between clients.  There should be a set of things that all clients provide at least though.

**ja_0001** 23:23
I understand that. And Thats great. I was just referring to an API that regardless the client return a block into standard formatting (whatever it would be) and may be points out what is the “additional” that each specific client “provides” against it.

**sky.cactus** 23:32
That is what the linked API wants to do eventually, but it needs someone to actually do the work of figuring out what exactly each client returns and document that.

**ja_0001** 23:38
(Question:)  Should this be a PR ? , I have done some observations between geth and nethermind, it  is really interesting btw.

**ja_0001** 23:43
^

**sky.cactus** 23:49
If you want to contribute, I think it would be appreciated. <@543900561460822016> may have ideas on how to express cross-client differences in the spec.

**ja_0001** 23:50
As usual: thanks for your feedback Micah.

**lightclient** 23:50
<@834543635587924028> I have a set of tests running against all clients that show their deviations from geth here: https://hivetests2.ethdevops.io/

**lightclient** 23:50
checkout the `rpc-compat` test results!

**lightclient** 23:50
ideally, there should be no difference across clients

**lightclient** 23:51
so if you see them, it would be great to determine which client is "right" and raise the issue with the "wrong" client

**lightclient** 23:51
and potentially issue a spec change

**ja_0001** 23:51
Great ! I will take a look on it ! Wonderful. Thanks!

**sky.cactus** 23:51
This is often non-trivial.  😖

**ja_0001** 23:51
Nothing is trivial. Those are your words.

**ja_0001** 23:53
But that’s the original question what is standard or right for block formatting ? Where is defined ? Any EIP ?

**lightclient** 23:53
https://github.com/ethereum/execution-apis

**ja_0001** 23:54
I know but is this not basically geth ?

**lightclient** 23:54
geth afaict adheres to this

**lightclient** 23:55
there have been some small changes in geth along the way, but generally the spec represents what geth has implemented

**ja_0001** 23:56
Ok. So what about the rest of the clients ?

**sky.cactus** 23:56
I think what <@834543635587924028> is getting at is that Getting doesn't return the same thing as Nethermind (for example) and the specs currently are just "what geth does".

**ja_0001** 23:56
Will these specs be taken as standard ?

**sky.cactus** 23:57
So the question is, how do we express the different structures in the spec, so it is clear to users where the differences are?

**ja_0001** 23:57
Exactly. That’s the whole idea of standardization.

**lightclient** 23:57
I mean, the goal should be no differences?

**sky.cactus** 23:58
Sure, but step one is identifying the differences.  Step two is deciding which is correct (hard problem).  Step 3 is updating clients to match decision from 2 (slow problem).

**ja_0001** 23:58
I understand it. But who defined ?

**sky.cactus** 23:58
We are still on step 0 effectively (we haven't started step 1).

**ja_0001** 23:59
And these should be a PR. !

**lightclient** 23:59
It's been defined by many client devs and EIPs over the last 7 years

**sky.cactus** 23:59
What has been defined?

**lightclient** 23:59
the API

**sky.cactus** 23:59
4 different APIs have been defined.


### 2022-09-05

**ja_0001** 00:00
Yes. But not what returned or so !

**sky.cactus** 00:00
One is partially documented in the execution APIs repository, the other 3 have not been.

**lightclient** 00:00
I don't follow

**ja_0001** 00:00
Geth!

**sky.cactus** 00:01
Each client exposes a slightly different API.  They are all similar, but not identical.  Execution APIs currently documents the API that geth exposes.

**lightclient** 00:01
everyone has more or less implemented the execution specs as they are -- there are some disagreements about _exactly_ which fields should be exposed in responses and some other optional parameters and we should sort that out

**ja_0001** 00:01
They are different!

**sky.cactus** 00:02
This is incorrect I believe.  Execution APIs just documents Geth, but the other clients don't all match exactly.

**ja_0001** 00:02
Precisely.

**sky.cactus** 00:02
Saying that it is the spec because it is what Geth does implies that Geth is the Ethereum reference implementation, which is not supposed to be the case.

**ja_0001** 00:03
I think you both said the same: it should be fixed.

**lightclient** 00:03
If you look at the results from the hive2 tests, you'll see they are quite close

**lightclient** 00:03
generally there is disagreement about a few extra fields on responses

**lightclient** 00:03
(for example, chain id on all txs)

**sky.cactus** 00:04
Quite close != same, and we need a way to document and then come to agreement on those differences.

**lightclient** 00:04
they are documented here https://hivetests2.ethdevops.io/

**sky.cactus** 00:04
Which I think is what <@834543635587924028> is asking how to do.

**ja_0001** 00:04
So the problem is not a problem ?

**sky.cactus** 00:04
So this is the spec, not execution-apis repository?

**lightclient** 00:05
no, this is showing how other clients fair against the spec

**sky.cactus** 00:06
What you have isn't a spec, it is just docs of Geth.

**sky.cactus** 00:06
I am pretty strongly against saying "everyone has to follow Geth".

**lightclient** 00:06
They are welcome to make a PR to the spec and we can discuss

**sky.cactus** 00:06
Geth is one of 4 clients that *should not* get preferential treatment.

**lightclient** 00:06
but it is The Spec right now because other clients have not engaged with it

**sky.cactus** 00:07
This is exactly what <@834543635587924028> is asking how to do.  Should he just submit a PR that changes the spec to match Nethermind?

**sky.cactus** 00:07
Then Geth would be out of compliance.

**lightclient** 00:07
I think they could make a list of some areas where clients disagree and we could discuss on a breakout call

**sky.cactus** 00:08
Personally, I would rather see the spec expanded so it becomes an actual specification.

**lightclient** 00:08
it is an actual specification haha

**ja_0001** 00:08
Please share the outcome. If you both do not mind.

**sky.cactus** 00:08
It is a specification of Geth currently.

**sky.cactus** 00:08
Not of the Ethereum JSON-RPC.

**sky.cactus** 00:09
So if one client returns a string and another returns a number then the spec would be updated to indicate that either a string or a number can be returned.

**lightclient** 00:09
I have made changes to geth so that it is conformant with The Spec

**sky.cactus** 00:09
That way it *accurately* represents the current reality, and in the future if clients all start returning a number we can drop the string from the type union.

**ja_0001** 00:09
And which client does what ! That’s a spec.

**lightclient** 00:10
I don't think this is where any of the disagreements occur

**sky.cactus** 00:10
Oh, which client does what I don't think is important.

**lightclient** 00:10
I would rather we focus on all clients returning the exact same values

**sky.cactus** 00:10
There was something, I forget what, where some clients returned a number and some returned a hex string.

**lightclient** 00:10
we can debate _what the values should be_, but I don't think we should add flexibility to the spec

**ja_0001** 00:10
Ask to a new comer..

**lightclient** 00:11
i think this was eth_feeHistory

**lightclient** 00:11
and i think geth was wrong iirc

**sky.cactus** 00:11
Then execution APIs won't be an actual specification until we come to agreement, which may take a while.

**sky.cactus** 00:12
By widening the spec, we can turn it into an actual standard sooner rather than later, and then iterate with all clients on narrowing the standard over time.

**lightclient** 00:12
I disagree

**sky.cactus** 00:12
On which part?

**ja_0001** 00:12
May I ask Why ?

**lightclient** 00:12
on widening the spec

**sky.cactus** 00:13
Do you disagree that it would be faster to widen the spec than to update clients?

**lightclient** 00:13
That's not what the debate is though

**sky.cactus** 00:14
What do you think the debate is about?

**lightclient** 00:14
about how clients currently deviate the spec and how we can reach convergence

**lightclient** 00:14
I have already stated that I generally don't want to widen the spec just to reach convergence

**sky.cactus** 00:15
I think the best way to reach convergence is to widen the spec so it is a standard, then work with client teams to narrow the standard over time.

**lightclient** 00:15
I think the majority of differences currently is due to client teams simply not prioritizing the JSON-RPC

**sky.cactus** 00:17
A single individual (such as <@834543635587924028>) can widen the spec into a standard without needing to interact with any teams.  Once we have a standard, the differences will be clear and dapp developers can actually start using the execution APIs repository (right now it is useless since it just describes Geth).  With clarity on where all the differences are, we can then discuss and lobby for changes in various clients (a long slow process) to get the standard narrowed.

**sky.cactus** 00:20
I think having the execution-apis be useless for integrators until we have convinced every client team to make changes (which we haven't actually defined anywhere yet) is a poor use of resources.  By widening into a standard, we start providing utility to the repository and that may incentivize more people to participate in the lobbying effort to get clients updated.

**ja_0001** 00:22
Why is this not considered ? ^, btw is there a group (as the EIP Editors) that works on standardization / specs -APIs / JSON-RPC ?

**sky.cactus** 00:23
I think it is functionally just <@543900561460822016> at the moment.  <@181920051333431296> worked on it a bit early on as well.

**ja_0001** 00:26
Ok. Well if you both agree or not on anything during the breakfast call, please share it if you don’t mind. Thanks

**lightclient** 00:26
breakfast call?

**ja_0001** 00:29
🤠 breakout call I meant.

**sky.cactus** 00:29
There is not currently any breakout call scheduled.  Lightclient was merely suggesting that as a potential way to resolve cross client differences.

**ja_0001** 00:31
Agree. I understood it. Well in case that you agree or not in anything about it please share if you don’t mind ! Thanks !!

**mysticryuujin** 19:10
Does anyone know if there will be a way to subscribe to new blocks as they are finalized, as opposed to (e.g. newHeads)?


### 2022-09-06

**ryanleeschneider** 19:13
if I had to guess, there'll be 4 different ways at some point 🙂 that would be a good one to get standardized though _ahead_ of any teams implementing it, but I'm not sure what the state of the spec is WRT subscriptions.

**lightclient** 19:14
mostly non-existent on subscriptions


### 2022-09-11

**sambacha** 10:24
https://eth2docs.vercel.app my problem with execution clients is openrpc format

**sky.cactus** 11:12
Link to GitHub is broken (404).  Also, please change "ETH2" to "Consensus Layer".  Though, in some places I think you just mean "Ethereum".

**sambacha** 14:21
bruh consensus layer too long to type

**sambacha** 14:22
at least for url but yea got ya on the semantics correction

**sky.cactus** 14:23
`CL` then.

**sambacha** 14:24
ack

**sambacha** 14:25
EL then too

**sambacha** 14:25
a journey of a thousand steps starts with one step 📝

**ja_0001** 21:11
Geth - Consensus Clients APIs. I believe this cover 70% of the diversity?


### 2022-09-15

**brotherlymite** 17:19
gm
Does anyone know any ETH POW RPC which is working?

Wanna dump some POW ETH


### 2022-09-21

**m0_ox** 17:43
Does `eth_newBlockFilter` still just return `latest` or is there any change after `safe` and `finalized` became a thing? Talking out loud... "latest" should include blocks which may eventually be "safe" which may eventually be "finalized"... I'm guessing that `eth_newBlockFilter` would still return the "latest" blocks - whether they are ever eventually safe or finalized... but just checking if that dynamic has changed at all.

**m0_ox** 17:48
Ah, scrolling up a bit it seems that it's still "latest", new heads


### 2022-10-04

**wjmelements** 00:05
We've been using `eth_syncing` to detect when our node is behind so we can stop certain operations. But `eth_syncing` seems under-specified; the `highestBlock` might not be known to be valid, and syncing execution layers are importing blocks without knowing if they are valid. In a Github discussion (https://github.com/ethereum/go-ethereum/issues/25845#issuecomment-1259447646) <@211091239112671234> points out that an execution client doesn't have enough information to know whether it is actually behind anymore, and wants `eth_syncing` to refer to a subset of catching-up behaviors, distinguishing state sync from importing. I mostly want it to be the same API because of my own usage, but it would not be a problem for us if there was a separate `eth_behind` flag.

In the same vein, the execution layer seems to require some additional information from the consensus layer in order to be able to know whether it is behind. I think it can be accomplished by adding a block number to one of the `ForkChoiceUpdated` parameters. My preference would be for there to be a block number for each of `head`, `safe`, and `finalized`.


### 2022-10-09

**sambacha** 11:18
A separate flag or a separate rpc method?

**sambacha** 22:46
Admin


### 2022-10-11

**wjmelements** 16:54
> A separate flag or a separate rpc method?
`eth_behind`, if others agree to distinguish this situation from `eth_syncing`.


### 2022-11-08

**m.kalinin** 13:40
I have gathered all ideas that were brought up during the Engine API session at the R&D workshop and put them into a proposal. It would be great to get everyone's opinion on it before we move on https://github.com/ethereum/execution-apis/issues/321


### 2022-11-16

**m.kalinin** 06:28
I has been recently working on decoupling Shanghai Engine API spec from Paris and noticed that `forkchoiceUpdatedV2` returns error if `payloadAttributes.withdrawals == null` and withdrawals are activated. At the same time `newPayloadV2` returns `INVALID` in the same situation. I personally don't like this inconsistency, and I also against abusing `INVALID` payload status. I am curious what EL clients return if `transactions == null`; do they return error or `INVALID` payload status?

My preference is to return error in all cases when payload is malformed. I remember <@543900561460822016> and <@755590043632140352> opinion on that is different. cc <@539495253418180618>

**draganrakita** 13:22
How does the user get blocks `PREVRANDAO` variable after merge https://eips.ethereum.org/EIPS/eip-4399#abstract, I would expect jsonrpc changed but there is nothing in spec: https://github.com/ethereum/execution-apis/blob/main/src/schemas/block.yaml

**draganrakita** 13:23
How did clients handle it, if it is not accessible it will break dev tools

**m.kalinin** 16:13
It should be returned in the “mixHash” field as the EIP says that this is the place where prevrandao lands on the execution layer chain. I feel like we should rename this field to “prevRandao” in JSON RPC schema

**draganrakita** 16:49
i should have continues reading. ty <@425572898787426305>

**ralexstokes** 16:57
yeah i'm open to making this an error instead of the `INVALID` condition


### 2022-11-17

**m.kalinin** 14:54
<@583892532644151312> do you see any difficulties or potential issues in implementing `V2` in a backwards compatible way to `V1`? Or is it just inconsistency of `blockHash` computation for the same payload before and after the fork that worries you? I didn't find any issues related to this inconsistency except for it being ugly

**m.kalinin** 14:58
<@449019668296892420> would you mind to share you thoughts about no necessity in introduction any `getCaps` method in the issue? (https://github.com/ethereum/execution-apis/issues/321)

**yperbasis** 15:19
I'm fine with either strictly requiring V2 methods to be used for Shanghai blocks only or with accepting V2 methods for pre-Shanghai blocks; we just have to pick one option and clarify that in the spec. But to my mind V1 methods should definitely be rejected for Shanghai blocks.

**m.kalinin** 15:32
I also think that both approaches, `getCaps` as a method and fallback on error, may perfectly co-exist. CL may rely on whatever it want to


### 2022-11-22

**rufusg.** 01:51
<@425572898787426305> Can I ask for your help in getting https://github.com/ethereum/execution-apis/pull/314 merged?  A few client teams have implemented/prototyped this, so I don't want the spec to be holding up a release.   We were going to use "engine_getPayloadV2" but that has been added to support withdrawals, so I'd like your input on the best way forward here.  It is ugly, but should we add "engine_getPayloadWithFeeV1 (current payload + block value) and engine_getPayloadWithFeeV2 (capella payload + block value)"?

**m.kalinin** 05:47
I left a couple of comments in the PR. As for the versioning, we should use `V2` for the block value update and `V3` for Shangai. Clients have already implemented `V2` and using it in withdrawals devnets but it shouldn't be a big problem cc <@539495253418180618>

**ralexstokes** 15:12
is there a problem w/ keeping v2 for shanghai and adding the new stuff as a "v3" ?

**ralexstokes** 15:12
just thinking how to keep code churn to a minimum


### 2022-11-23

**m.kalinin** 09:43
If we want to rollout `blockValue` before withdrawals on the mainnet then they have to go as `v2` and `v3` correspondingly. If we want them to be release at once, then `v3` isn't needed at all


### 2022-11-24

**macfarla** 03:15
EIP-1898 - Geth and Besu implemented this a while ago but the EIP went to stagnant. EIP-1898 has moved back to draft https://github.com/ethereum/EIPs/pull/5980 however it also depends on EIP-1474 so here's the PR to move it back to draft https://github.com/ethereum/EIPs/pull/5986 and here's the PR adding relevant parts ie blockNumberOrTagOrHash to the spec https://github.com/ethereum/execution-apis/pull/326 - feedback welcome!


### 2022-11-29

**lightclient** 15:43
We're requesting a new JSON-RPC method be added, `eth_getAccount`: https://github.com/ethereum/execution-apis/pull/329
PTAL, we'll try to discuss on ACD 151!


### 2022-12-01

**termina1** 09:36
Hi, I'm implementing proxy for load balancing of JSON RPC and I have 2 questions, may be someone can help me:
1. Do I understand correctly, that subscriptions are currently not a part of any spec? Is there an EIP somewhere?
2. Is there any way for server to terminate a subscription without terminating full WS connection? Because I didn't find anywhere a description of the message that could do that, if there is one can you point me towards it?

**termina1** 10:30
Hi I m implementing proxy for load


### 2022-12-19

**macfarla** 11:14
Any feedback on this PR adding blockHash param to RPC methods that accept block parameter? Or tips on how to progress it? https://github.com/ethereum/execution-apis/pull/326


### 2023-01-09

**protolambda** 15:58
<@543900561460822016> can you help review above PR from <@680245613258211336> ? I think it helps a lot. And e.g. Infura/geth/nethermind support it for `eth_getProof` at least AFAIK, but Alchemy is watching the specs closely and waiting for them to match the implementation before supporting it.

**lightclient** 21:49
i added some tests and merged it

**lightclient** 21:49
thanks <@680245613258211336>


### 2023-01-10

**lightclient** 22:56
fyi, i reverted the "BlockHash" object - I misunderstood that this required the parameter be an object - this isn't how most clients have implemented afaik - unfortunately the tests passed because hash32 turns out to be subset of uint!

**lightclient** 22:56
https://github.com/ethereum/execution-apis/pull/351


### 2023-01-11

**macfarla** 06:08
EIP-1898 change to Review - https://github.com/ethereum/EIPs/pull/6309

**lightclient** 14:44
note that i) I don't recommend pushing forward JSON-RPC eips at this point, we've mostly switched over to `execution-apis` now and ii) I removed the object parameter from the methods so now they only support a hex integer, block tag, or hex block hash


### 2023-01-24

**m.kalinin** 12:32
There is a spec proposal for `engine_getCapabilities` method, any input would be very much appreciated https://github.com/ethereum/execution-apis/pull/364


### 2023-02-07

**ryanleeschneider** 00:09
Out of curiosity what client/version is `rpc.zhejiang.ethpandaops.io` running?  Shouldn't `withdrawals` be omitted until `withdrawalRoot` is included?

```
curl https://rpc.zhejiang.ethpandaops.io/ -H 'Content-Type: application/json' -d '{"method":"eth_getBlockByNumber","params":["latest",false],"id":1,"jsonrpc":"2.0"}'
{"jsonrpc":"2.0","id":1,"result":{"baseFeePerGas":"0x7","difficulty":"0x0","extraData":"0xd883010b00846765746888676f312e31392e35856c696e7578","gasLimit":"0x1c9c380","gasUsed":"0x0","hash":"0x004bb6b851562e5168611c6d04681396e3030b393280ec8685d8737e32b12faf","logsBloom":"0x00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000","miner":"0xf97e180c050e5ab072211ad2c213eb5aee4df134","mixHash":"0x270e787669a38aa2aac84dfac068d91e2a4de0c068174c60949775e0b6ab47c2","nonce":"0x0000000000000000","number":"0x9402","parentHash":"0xeb60b00084e06eefbaa7ac440f2a1673d0dcd62834a92e25e18930e7647d6733","receiptsRoot":"0x56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421","sha3Uncles":"0x1dcc4de8dec75d7aab85b567b6ccd41ad312451b948a7413f0a142fd40d49347","size":"0x219","stateRoot":"0xb9f2da8accb9170adbd999e39bda94d546d3a43c0ce50b954853a658456c5b07","timestamp":"0x63e19600","totalDifficulty":"0x1","transactions":[],"transactionsRoot":"0x56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421","uncles":[],"withdrawals":null}}
```

**ralexstokes** 03:42
the idea was that the withdrawals are small enough to not need to pass a root (like with transactions) and instead just pass the full data

**ralexstokes** 03:43
separately, the json rpc APIs are not separately versioned so `null` is returned if things are pre-capella (like now)

**ryanleeschneider** 23:27
I find it odd that a null `withdrawals` is included but `withdrawalsRoot` is omitted, seems like both should be either there or absent, looking at the geth code that's my understanding of how it works there: https://github.com/ethereum/go-ethereum/blob/master/internal/ethapi/api.go#L1256-L1258


### 2023-02-08

**lightclient** 13:46
I think you might be misinterpreting this - `withdrawals` are _always_ returned if `withdrawalsHash` is not `nil` -- `withdrawalsHash` is added by `RPCMarshalHeader`: https://github.com/ethereum/go-ethereum/blob/9842301376b4328421e8a6163f12766dfa6641f8/internal/ethapi/api.go#L1217-L1219

**ryanleeschneider** 19:59
Sorry my comment was a bit convoluted. I agree that geth seems to be implementing it correctly in `RPCMarshalHeader`.  I wasn't sure what client `rpc.zhejiang.ethpandaops.io` was using, but the RPC behavior of that endpoint was what seemed inconsistent at the time (see my snippet above from block `0x9402` where `withdrawals` is included even when `withdrawalsRoot` isn't.

*but* it looks like `rpc.zhejiang` was updated, since if I try to request that block again now it is (IMO correctly) returned w/o `withdrawals`.  So I think everything is good now. And sure enough it seems to be running a recent version of `geth`:

```
curl https://rpc.zhejiang.ethpandaops.io/ -H 'Content-Type: application/json' -d '{"method":"web3_clientVersion","params":[],"id":1,"jsonrpc":"2.0"}'

{"jsonrpc":"2.0","id":1,"result":"Geth/v1.11.0-unstable-2f73f4f0-20230207/linux-amd64/go1.19.5"}
```

I think it was your fix here that got everything to expected behavior: https://github.com/ethereum/go-ethereum/pull/26565/files#diff-c426ecd2f7d247753b9ea8c1cc003f21fa412661c1f967d203d4edf8163da344L1250


### 2023-02-09

**ryanleeschneider** 23:41
Actually <@543900561460822016> I just found a discrepancy between geth and the spec yaml on withdrawals: https://github.com/ethereum/go-ethereum/issues/26657


### 2023-03-16

**s1na** 11:00
I'm proposing some specification to how the Long type in GraphQL API is formatted. It entails a breaking change of returning hex-encoded values instead of decimal for some fields. Requesting feedback from the Besu team.
https://github.com/ethereum/execution-apis/pull/389


### 2023-03-20

**timbeiko** 18:26
<@543900561460822016> <@425572898787426305> are we planning to cut a release on the execution APIs repo for Shapella?

**timbeiko** 18:27
Otherwise going to just link https://github.com/ethereum/execution-apis/blob/main/src/engine/shanghai.md in the anniouncement, as for the testnet posts


### 2023-03-21

**m.kalinin** 04:01
I am looking at the changes to the Engine API made since the last one (https://github.com/ethereum/execution-apis/releases/tag/v1.0.0-beta.2) and finding them minor. There is also a change to JSON-RPC. Slight preference in favour of cutting a release, cc <@543900561460822016>


### 2023-03-24

**ashvardanian** 13:31
We have been building a new JSON-RPC implementation recently. Its designed for newer Linux kernels (5.19+) and seems to be the fastest public implementation for the TCP/IP stack. Would it be of value to the Ethereum project or it's satellites? 🤗 

https://github.com/unum-cloud/ujrpc
[attachment: image.png]

**ryanleeschneider** 20:31
thats some very impressive numbers, but the vast majority of cpu time on clients isn't spent in the JSONRPC layer itself but rather all the logic that needs to happen to service the actual request (e.g. reading state, initializing an EVM instance, etc.)


### 2023-03-25

**ethereumdegen** 15:31
Hey guys im running a full node now (erigon) to help capture data for ENS domains.  However its giving me sooo many issues .  I have it syncing its at 2% and for some reason the RPC endpoint on it at 8545 is extremely unreliable

**ethereumdegen** 15:32
One day it will respond to requests on 8545 and the next day it wont .   So is this a bug with erigon …? What am i missing here . Going crazy

**ethereumdegen** 15:45
Hmmm okay i was able to start the rpcdaemon separately and now its working .

**ethereumdegen** 15:45
Strange that erigon by itself is so unreliable w it tho

**sky.cactus** 22:06
Best to ask in the Erigon discord server.


### 2023-04-11

**m.kalinin** 11:53
Crossposting from <#892088344438255616> :

I am going to work on Engine API spec for Deneb, and before that I would like to engage EL and CL client devs attention to https://github.com/ethereum/execution-apis/issues/376. If more ppl support it then it makes sense to make it into the spec, otherwise, I would probably leave everything as is for simplicity.

Shortly: when introducing ExecutionPayloadV3 is the only change to newPayload, should we spec out newPayloadV3 or simply modify newPayloadV2.


### 2023-04-20

**holiman** 18:09
Hey ho! I'd like to iron out a minor wrinkle in the EL spec, to align CL and EL withdrawals-json. More info: https://github.com/ethereum/go-ethereum/issues/27129

**siladu** 20:33
I don't think engine API _needs_ to align names with beacon API, but agree it might be nice.
It's more important to me that engine API fields are internally consistent and engine API uses camelCase all over so I wouldn't agree to just changing one field
https://github.com/ethereum/execution-apis/blob/main/src/engine/shanghai.md

**siladu** 20:36
oh, I guess you might be talking about eth_getBlockBy* rather than engine api...that would be annoying in besu since the Withdrawal object is shared between both APIs :/ (but also the same argument stands about getBlockBy* using camelCase already)

**holiman** 21:07
I am talking about withdrawals wherever they appear really, but specifically the point I raised was in thw context of a block, e.g eth_getBlockXx . Seems silly to not align on new things. Can't really blame legacy.

**siladu** 21:15
I guess the trade off is creating "internal" (still exposed to users though) inconsistency within one API for the sake of _some_ consistency across EL/CL specs. Not really sure the benefit of aligning EL APIs with CL APIs is worth it. If we change one field, then the API will be inconsistent both internally and across EL/CL boundary (for fields other than withdrawals).


### 2023-04-21

**holiman** 05:40
If the argument is that EL json specs consistently use camelcase, and we want to retain that, I guess that's fair. I had in mind that it was a mixed bag anyway...

**lightclient** 14:37
i also agree with this, afaik there are no snake case values in the json-rpc currently - starting to add some now might feel like a bug to users imo

**lightclient** 14:37
i think consistency should be retained here


### 2023-05-24

**s1na** 12:39
Hey all, I have a proposal to add withdrawals to the GraphQL spec. I'd like to avoid bringing this on ACD since not all clients support graphql yet. Asking the Besu team to please take a look.
https://github.com/ethereum/execution-apis/pull/400


### 2023-06-05

**smimz** 11:48
Hey Folks, Good day!!
Im working on an Proposal to standardise the RPC error codes across execution clients and EVM chains. Currently, there is no reliable way to utilise the returned RPC error codes to uniquely identify an error and rather rely on the message descriptions returned, which vary very differently between implementations. Hence, applications that want to interoperate between these implementations must handle errors in a not-so-standard solution.
Just asking around to get some feedback on the idea and the right approach to execute this. Appreciate any help. Thank you!!


### 2023-06-07

**spencer_tb** 18:19
I'm very for standard-izing the RPC error codes. I've had issues with testing before as clients had different error messages for specific errors. 

Not sure on the best method, but having more error codes seems to be the best I can think of - otherwise clients all return specific error messages

Maybe the error code can be something like `-32602_01` so its the same error type (-32602), but the 01 specifies the specific error


### 2023-06-08

**smimz** 14:44
Thank you for your input, it's helpful. Hopefully, we get a bit more input and direction on how and where to present it.


### 2023-06-14

**smimz** 09:16
Hey all, just following up on this, just wanted some guidance on where to initiate this conversation or how to go about getting this through.
Would you suggest raising a PR against the execution-api repo? or file it as an EIP?  Would appreciate any feedback here.

**lightclient** 09:50
should be a pr to the execution apis

**smimz** 10:24
thanks, that's great to know. So if any clients/implementations have concerns over the proposed error codes standard, they can initiate the discussion against the PR in the execution repo for feedback?

**lightclient** 10:25
yes

**smimz** 10:29
gotcha, thanks for the confirmation


### 2023-06-15

**0xunclebill** 11:05
recently erigon implemeted a getBalanceChangesInBlock RPC endpoint (https://github.com/ledgerwatch/erigon/pull/4609)

the endpoint returns a list of addresses + balances whose balance has changed in the specified block

i'm working on adding a similar endpoint to the reth client. I was wondering if there was any interest in adding this to the official rpc api spec. from what I understand, this endpoint might not be practical for certain client implementations.

fwiw go ethereum has something similar `GetModifiedAccountsByHash (/ByBlock)` which returns a list of addresses changed in a block (only returns data for the last 128 blocks)


### 2023-06-21

**m.kalinin** 08:03
PTAL, https://hackmd.io/@n0ble/deprecate-exchgTC


### 2023-06-27

**ajsutton** 01:35
Currently the execution-apis spec for `eth_estimateGas` doesn't specify what value is used for `Block` if it isn't specified. In Geth prior to 1.12.0 it defaulted to `pending` but now has changed to `latest`. This has turned out to break a bunch of stuff - most notably anything that tries to access the block hash of the current chain head block because that's not available on-chain when using `latest` but is for `pending`. 

So it seems like specifying the default is important, but I'm not sure what that default should be. Right now I'd love to go back to pending but I'm not sure why geth chose to change to latest. It was https://github.com/ethereum/go-ethereum/pull/24363 but I don't understand what the PR description is saying.

**ajsutton** 03:22
From what I can see, besu always uses `latest` and doesn't support the second parameter to specify a target block for `eth_estimateGas`.  Besu only supports `pending` for `eth_getTransactionCount` though and never actually builds a pending block or applies those transactions.


### 2023-06-28

**ryanleeschneider** 16:30
> This has turned out to break a bunch of stuff - most notably anything that tries to access the block hash of the current chain head block because that's not available on-chain when using latest but is for pending. 

Personally I'd rather keep the change to `latest` but fix this issue, do you have an example tx that fails, if so I'll take a look and see if I can pinpoint the issue.  FWIW Infura has run w/ our default block for estimate gas patched to latest for the last couple years simply because performance of generating the pending block was so onerous it required way too much infra for this one RPC.

**ryanleeschneider** 16:37
Oh I see, I think it's because for pending `BLOCKNUMBER` returns `latest + 1` so `BLOCKHASH` of the previous block is available, whereas if `BLOCKNUMBER` returns `latest` then the latest block's hash isn't actually available.  Hmm what do other clients like Besu do in that scenario?

**big_tech_sux** 18:23
i've been discussing with several folks about adding an (optional) `returndata` field to the `eth_getTransactionReceipt` RPC, is the best place for this a new EIP or a PR to execution specs?

**lightclient** 19:15
pr to execution-apis

**big_tech_sux** 19:17
ah ok. is eip-1474 kind of outdated then? if so it should be updated to point to execution specs as i think people still use it. i think there are other RPC-related EIPs including eip-1898, not sure if those should be updated as well.

**lightclient** 19:18
yeah i'm not sure the best way to deal with this - i'm not the author of those eips unfortunately


### 2023-06-29

**big_tech_sux** 17:57
maybe the best thing is to produce another meta ERC stating the new JSON RPC spec is subsumed under execution-specs and explicitly link to all known existing EIPs relating to JSON-RPC. the authors of the existing EIPs can update if they wish, but at least there will be some kind of PSA so that people know.


### 2023-07-24

**ryanleeschneider** 22:17
Will EIP-4788 changes show up in JSONRPC "block" responses as well?  So far the only execution-api mentions I see of it are around the Engine API: https://github.com/ethereum/execution-apis/pull/420/files

**ryanleeschneider** 22:23
^ opened https://github.com/ethereum/execution-apis/issues/449 to track


### 2023-08-07

**.fjl** 22:11
Just in case you are still working on error codes, please know that JSON-RPC allows any number as the error code. It is a common misconception that errors need to be negative.

**.fjl** 22:13
Mostly saying this because there were some error proposals in the past that used the negative range which is also given by the JSON-RPC protocol definition


### 2023-08-11

**rjected** 20:40
AFAICT EIP-4844 does not specify the RPC changes required, for example adding a blob field to `TransactionArgs`, or the encoding format changes for `eth_sendRawTransaction`. How will this be specified? I'm also wondering if there is a reference impl that includes the planned changes to these methods


### 2023-08-17

**ralexstokes** 17:54
i would think the updates will be here: https://github.com/ethereum/execution-apis

perhaps <@543900561460822016> knows something about timing for the 4844 updates?

**lightclient** 17:57
yeah there are some PRs, but we haven't discussed much how to deal with `TransactionArgs` usually that happens a bit closer to the fork when web3 clients start integrating things

**lightclient** 17:58
I would be appreciative of any initial takes - Felix and I were talking yesterday a bit and it seems important for people to be able to submit blob data in `TransactionArgs` and have the RPC provider calculate the KZG commitments

**rjected** 18:01
Yeah, I haven't thought about it too much but that makes sense, commitments / proofs could also optionally be provided by the user

**rjected** 18:01
assuming for now that `eth_sendRawTransaction` will be the same as the other tx types, ie it will be the network encoding without the RLP string header

**lightclient** 18:02
correct


### 2023-08-21

**ryanleeschneider** 20:25
>  it will be the network encoding without the RLP string header

Wait are you both saying that the payload for `eth_sendRawTransaction` will include the additional `blobs, commitments, proofs` fields from the Networking section?  I assumed it was just the tx format specified in the "Blob transaction" section.

**ryanleeschneider** 20:46
My reading of geth's code implies that the additional fields are required for the txs to make it into geth's mempool.  IMO we need either a execution-apis PR or clarification in the EIP, as I don't think it's at all obvious from reading the EIP that `eth_sendRawTransaction` payloads are expected to include those additional fields.

**rjected** 21:12
yes, if `eth_sendRawTransaction` were to not include the `blobs, commitments, proofs`, the transaction lifecycle would lack a blob insertion step

**rjected** 21:17
i.e. you'd have this:
1. user calls `eth_sendRawTransaction` for a blobtx (without blobs, commitments, proofs) to the node
2. node sends `NewPooledTransactionHashes` to peer
3. peer requests txs using `GetPooledTransactions`
4. node cannot fulfill request because it doesn't have blobtx sidecar

**rjected** 21:35
agree on this though

**ryanleeschneider** 21:36
Yep, after looking at it I agree, but I feel like the EIP is rather underspecified in that regard, IMO we need to list somewhere the _exact_ format of the eth_sendRawTransaction payload.  Geth's implementaton currently expects the payload to be something like:

` 0x03 || rlp([tx_payload_body, blobs, commitments, proofs])`

which IMO seems correct but that's not mentioned anywhere in the EIP

**ryanleeschneider** 21:41
Currently the execution-api forgoes specifying any details of the tx payload itself, `params[0]` is just typed `bytes`: https://github.com/ethereum/execution-apis/blob/fe8e13c288c592ec154ce25c534e26cb7ce0530d/src/eth/submit.yaml#L12-L22

This probably makes sense given the limitations of OpenRPC/OpenAPI, so IMO I'd be in favor of expanding the Networking section of the EIP to include the `eth_sendRawTransaction` payload, but I'm curious what <@543900561460822016> thinks on the subject.


### 2023-08-23

**acolytec3** 01:49
Just to throw in my lot on this, when I implemented this change in the EthereumJS client, I think older versions of the EIP did include general language that the transaction should always be in the "Network Wrapper" format (what you specified above) when passing through the mempool/EL so it was more apparent that the RPC calls ingesting these transactions expected the same.  And would also be in favor of an update to the execution API specs to reflect this.  I'll look at dropping a PR for this in near future


### 2023-08-28

**acolytec3** 19:45
Here's my first version of an edit for 4844. https://github.com/ethereum/EIPs/pull/7530  I'm not 100% sure if we need a new paragraph specifically for RPC stuff but this first edit just places the `eth_sendRawTransaction` specifics under `Networking` since the transaction level validation is the same as for when txs are received over eth/68

**acolytec3** 19:45
Basically just borrowed <@388751025789468672> 's specification with very minor edits


### 2023-09-05

**lightclient** 15:20
Hey I updated the original 4844 receipts PR with updates to the tx object and a note on `eth_sendRawTransaction`: https://github.com/ethereum/execution-apis/pull/398

**lightclient** 15:20
PTAL


### 2023-09-06

**acolytec3** 01:51
LGTM though would ask <@388751025789468672> to also look and see if this makes sense to him

**ryanleeschneider** 23:23
lgtm!


### 2023-09-12

**s1na** 16:21
Hey all here's a spec change to add eip-4844 fields to the graphql schema. PTAL
https://github.com/ethereum/execution-apis/pull/468


### 2023-09-19

**ryanleeschneider** 18:38
Any reason why https://github.com/ethereum/execution-apis/pull/450 hasn't been merged?  I see that https://rpc.dencun-devnet-8.ethpandaops.io/ returns this field.

**lightclient** 20:55
yeah we need to make tests for this


### 2023-09-20

**robocopsgonemad** 15:30
since the v2 engine api is timestamp aware and can serve v1 requests, is there a plan for deprecating v1?

**lightclient** 19:57
would be nice


### 2023-09-21

**m.kalinin** 11:05
I am wondering what would the benefit be? Simplified EL code?

**robocopsgonemad** 11:41
yes, lower maintenance for the ELs and possibly CLs, assuming both sides only maintain 2 versions for either side of upcoming fork. I am assuming that the CL can send blocks being imported to the EL over newer versions of the api.  So it would be ok to send paris blocks over v3.

**m.kalinin** 11:59
did you mean sending paris block over *v2*? i believe that when v4 is introduced during the next hardfork we won't be able to deprecate v2. So deprecating v1 is a one time thing we can do because it can be handled by v2

**robocopsgonemad** 12:19
i did mean v2, thx

**robocopsgonemad** 12:23
so the ability for a version Y to allow deprecation of prior version X is a per-upgrade question. for example, if version Y is only additive to version X, it may happen to be the case that CLs can send a vX payload to a vY endpoint, and then vX can be deprecated.  This is a bit ugly, but if specified explicitly, would allow for pruning old code versions.

**m.kalinin** 12:27
We got this discussion before and decided not to mix several versions in one method as it leads to ever growing complexity and increased risk of bugs

**robocopsgonemad** 12:31
yes, and thank you for that, because it's a good move. I think i'm talking about something subtly different... what I'm imagining doesn't result in any switching within the method implementation... 🤔

**m.kalinin** 12:43
whenever we decide that say paris and shanghai blocks won't have to be imported in lock-step we can deprecate v2. i don't think this is gonna happen soon, maybe when those blocks are pruned from the network due to 4444 proposal

**robocopsgonemad** 12:58
ok thanks. I think i'm just gonna expect this to work just like p2p fork handling does, with each version being eternal for its fork.

**marekm3498** 13:04
A developer from 1inch reached out to us and reported that our `eth_estimateGas` logic, when using the timestamp opcode, could be improved. We decided to implement the suggested change. Based on what they said, other clients seem to behave in a similar way.

The issue was that for our estimation, we used to add 1 to the timestamp, while a better estimate would be to add SLOT_TIME to the timestamp. https://github.com/NethermindEth/nethermind/pull/6037/files

This change is important when estimating values using the timestamp opcode. It appears to be an obvious improvement in estimation, so I'm sharing it in case other clients wish to implement the same logic.

**lightclient** 13:26
How exactly does this work though? `eth_estimateGas` takes in the block hash or number on which to estimate the call against. We don't increment the timestamp at all, we use the timestamp of the block they requested. I see how this could cause issue a bit, but this seems to change the meaning of the block hash/number value from "execute as if at the end of this block" to "execute as if first in the next block"

**lightclient** 13:26
we have always done the former

**marekm3498** 13:31
Interesting, never ending story of JSON RPC standarization 😄 so for Nethermind we have this flag treatBlockHeaderAsParentBlock and we set it true for eth_estimateGas. For eth_call it is set to false. Tbh I think our logic makes sense for gas estimation. In most use cases it would work better

https://github.com/NethermindEth/nethermind/blob/master/src/Nethermind/Nethermind.Facade/BlockchainBridge.cs#L247

**marekm3498** 13:31
Is it specified in JSON-RPC spec? I mean
"execute as if at the end of this block" vs
"execute as if first in the next block"

**lightclient** 13:32
it isn't clear from the spec if the param is the parent or current block to execute under

**lightclient** 13:33
i do agree that trying to execute in the context of the next block is probably what 99% of people actually want

**lightclient** 13:34
is your `treatBlockHeaderAsParentBlock` flag the third param in the call after the block hash?

**marekm3498** 13:35
no, it is set to true for eth_estimateGas
and it is set to false for eth_call and eth_createAccessList

**s1na** 13:35
I think we should solve it by allowing users override timestamp (and other block fields). In geth eth_call optionally takes in a `BlockOverride` object which lets you do that. We could add the same to estimateGas

**marekm3498** 13:36
Yeah, makes sense. However, the best UX we will have if by default estimateGas will work in the context of the next block

**marekm3498** 13:37
the other solution would be distinguish "pending" and "latest" as a blockParameter

**lightclient** 13:37
yeah i wondered if there could be a "next" tag

**marekm3498** 13:38
and by default for estimateGas we should use "next", not sure about eth_call - probably not

**marekm3498** 13:39
Btw thx for this, I will create an issue to add support for `BlockOverride` in Nethermind

**s1na** 13:49
I think it makes sense for eth_call not to increment timestamp and number. But for estimateGas yes. However for `pending` we also apply the pending txes on top which changes the state. Not sure that's desirable either

**marekm3498** 13:57
You're right!

**s1na** 14:09
Thanks for sharing btw, created an issue to track this

**marekm3498** 15:31
Cool, let me know when you decide what you plan to implement 🙂

**m.kalinin** 16:51
Sure, as far as i know some CL clients had an option to lock-step from genesis, not sure that this is still the case, but at least Nimbus supported it in the past cc <@654267572107083777> 

If lock-step from genesis is no longer the case then we can deprecate e.g. v2 with transitioning to v4 and say that Shanghai and older blocks have to be backfilled.

**robocopsgonemad** 18:00
out of curiousity, why do we mandate the checking of the param validity before checking for the fork being supported?  https://github.com/ethereum/execution-apis/blob/main/src/engine/cancun.md#engine_newpayloadv3

**robocopsgonemad** 18:02
asking because "you shouldn't even be calling this" seems to me it should take precedence over "you called it wrong" but perhaps that is an aesthetic opinion

**sky.cactus** 19:06
Nice to be able to check if you have a bug/incompatibility prior to the fork being activated?

**siladu** 21:08
so IIUC, once deneb fork has passed, a CL needs to look at the timestamp of the EL block and if it is pre-cancunTime, send it to the EL using engine_newPayloadV2 otherwise EL should invalidate?


### 2023-09-22

**potuz** 00:19
Prysm supports syncing from genesis. Although backfilling will be up soon it's still not ready. I do think that eventually we need to get rid of genesis forward syncing, but removing this now will break historic prysm nodes

**m.kalinin** 06:34
Yes, CL should determine whether a block is pre-Deneb or pre-Capella by whatever mean it relies upon, it can be a slot number, timestamp etc. And then call the corresponding EL method

**m.kalinin** 06:35
this is because you must be sure that `timestamp` is provided before evaluating a check that involves the timestamp value

**m.kalinin** 06:43
considering genesis sync is still the case, i'd suggest we don't deprecate v1 either if there is no strong desire for that, and postpone its deprecation until the time after getting rid of the genesis sync when it becomes possible to do the deprecation of old versions with more or less regular cadence

**robocopsgonemad** 13:04
sorry, i knew that but I should have elaborated: since that timestamp drives more than just the validity of the PayloadParam, we could consider passing it as its own arg to the rpc call. it happens to be a non issue in the case of validating v1 vs. v2 payloads from within the v2 method, since it is in the "lowest common factor" of the payload param.

**m.kalinin** 18:15
interesting idea! could you also please elaborate on why would it make more sense to check the fork support prior to checking the arguments? is this because the call with a payload belonging to the previous fork will be likely missing one of the require params?

**robocopsgonemad** 18:24
that is the main reason, but it also allows us to choose the proper payload validator without assumptions on the payload, which makes them a bit more reusable. we are in the design phase of refactoring our Engine API, and this separation allows better encapsulation

**m.kalinin** 18:29
So the spec could change to the following sequence:
1) Check that timestamp isn't null and respond with the invalid params error, check the fork is supported and respond with the error if not
2) Check other fields depending on the fork and return the error if the check has failed

**robocopsgonemad** 18:30
yes

**m.kalinin** 18:36
would you mind opening a PR with this proposal to bring this for discussion? maybe we can make it into Cancun as this is not a substantial change to the spec and implementations

**robocopsgonemad** 19:16
i have a busy weekend planned, but could open one first thing monday


### 2023-09-23

**seamonkey82** 01:40
I've noticed that pre-genesis, querying `eth_syncing` returns `false` in besu and geth, but none of the other EL clients.  Shouldn't this be considered the correct behavior in order to prevent the CL client throwing warnings about the EL not being in sync?


### 2023-09-25

**robocopsgonemad** 17:44
since we spec that fcuV3 throws the unsupported fork error ONLY when payloadAttribs.timestamp is out of range, I'm assuming that CLs will call fcuV3 during the last slot of shanghai?

**robocopsgonemad** 18:13
after deeper thought, this idea falls apart and I don't think would yield a material improvement to the API. adding a timestamp parameter doesn't help you validate the payload any better than knowing the name of the method being called does. then you really should check the method param matches the payload field, and now you've had to validate the input first anyway, before know its a wrong fork.


### 2023-09-26

**m.kalinin** 06:57
got it! thanks a lot for exploring this opportunity to improvement

**matt_mm** 19:41
⛓️ For all forgotten PHP web3 developers, 🎉 we've just released some beta... feel free to use 🏗️: https://github.com/m8b-dev/ether-binder


### 2023-10-12

**robocopsgonemad** 21:24
so here's a weird rabbit hole I fell into... besu is failing a test by returning SYNCING too early- hive is expecting it to fail fast on a missing parentBeaconRoot. in the process of refactoring to accomodate it, I realized that there was another validity check in the way:

**robocopsgonemad** 21:24
```Client software MUST ensure that payloadAttributes.timestamp is greater than timestamp of a block referenced by forkchoiceState.headBlockHash. If this condition isn't held client software MUST respond with -38003: Invalid payload attributes and MUST NOT begin a payload build process. In such an event, the forkchoiceState update MUST NOT be rolled back.```

**robocopsgonemad** 21:25
that's from fcuV1 specs

**robocopsgonemad** 21:25
so in our attempt to check that, if we don't have the headBlockHash and have to go get it, we return SYNCING.

**robocopsgonemad** 21:27
i'm not sure how we could return the 38003, since we don't have the comparison block, so we must be inviolation of this rule

**robocopsgonemad** 21:29
but if I fix this, will I be confusing the CL by telling them the payload is invalid, when in fact i'm just out of sync?

**ajsutton** 23:09
Returning `-38003: Invalid payload attributes` does not mean saying the execution payload is invalid (ie it's not marking a block as invalid) - it means the request was invalid.  CLs shouldn't apply that to their fork choice state and be confused by it - it's roughly equivalent to the EL being unavailabe at the time.
You get into trouble with CLs when you return a `status: INVALID` response.

**ajsutton** 23:10
That said, it does seem rather impossible to check the timestamp of a block you don't have and the call must not block while the EL fetches that block from peers.


### 2023-10-13

**potuz** 00:39
I think in this situation the CL has to have a bug: you shouldn't trigger a payload build if your EL is syncing. If the EL does not have the head state then there's no possible way that the CL could have had a VALID reply for its head, and therefore should not be building on that

**ajsutton** 00:44
This could happen if the CL imported the block successfully, then the EL state was wiped and then the CL started building a new payload on that head.

**potuz** 00:44
But I find it strange that you get to that point before stopping on 4)
> Before updating the forkchoice state, client software MUST ensure the validity of the payload referenced by forkchoiceState.headBlockHash

**ajsutton** 00:44
So weird, but not invalid.

**m.kalinin** 04:39
The spec doesn't say it explicitly but `payloadAttributes` is supposed to be processed after the forkchoice state has been applied. So if `SYNCING` is returned as a result of applying the forkchoice state then no `payloadAttributes` validation should happen

**m.kalinin** 04:43
Hmm, there is another issue related to the order of checks in fcUV3, https://github.com/ethereum/execution-apis/pull/476. I'll try to clarify the order of forkchoice state and payload attributes processing in the spec

**potuz** 11:04
So I think that's the failure in 4) that I mentioned above right?

**m.kalinin** 14:24
Right, but the spec does only say that in case when the payload is `INVALID` the software must not proceed with the forkchoice state update and the build process. It does not say that if the payload can't be validated, i.e. the `SYNCING` case, the software must act the same, such behaviour is implied but it might be better to explicitly state that to avoid confusion

**robocopsgonemad** 20:25
yes! and this test will need updated in hive: `Invalid PayloadAttributes: Missing BeaconRoot (Syncing) (Cancun)`


### 2023-10-18

**lightclient** 20:37
cancun changes for eth namespace merged: https://github.com/ethereum/execution-apis/pull/477


### 2023-10-25

**m.kalinin** 14:51
Status of engine_exchangeTransitionConfiguration deprecation


### 2023-10-26

**emlautarom1** 12:29
Hello, I'm currently working at Nethermind and recently we got a report for an issue on the `eth_estimateGas` method, specifically related to the resulting error that this method can produce. This is not the first time that we get such report, and we've been discussing with the team how to best tackle this kind of issues.
We've created a ticket on the official JSON-RPC spec (https://github.com/ethereum/execution-apis/issues/463) to discuss this topic with the rest of the core devs and we would appreciate any input/suggestion.

**sky.cactus** 12:35
Subscribed.  I recommend coming up with a suggestion for how you *think* it should be done.  Standardization always goes better when you start with a concrete and complete proposal and solicit feedback on it rather than asking a large group of people "how should be do this?".


### 2023-10-31

**m.kalinin** 07:18
PTAL, small clarification to the fcU skip scenario https://github.com/ethereum/execution-apis/pull/482

**lightclient** 15:28
im actually struggling to understand two things here:

**lightclient** 15:29
* how does FCU on 5 "reference an ancestor of the head of canonical chain" ? isn't it just the current head of the canonical chain?
* what does it mean "EL must update its forkchoice state when FCU: 5 is sent" ? isn't the EL already aware LVH is 5?


### 2023-11-01

**m.kalinin** 08:10
Yes, you're right . The spec has point (4) which prescribes to proceed with the forkchoice state update only if `headBlockHash` references a `VALID` payload. So it implies that in the case when FCU: 6 -> SYNCING the forkchoice state won't be updated.

> how does FCU on 5 "reference an ancestor of the head of canonical chain" ? isn't it just the current head of the canonical chain?

Yes it either the current head or a *descendant* of it (if only FCU 4 was fully processed before newPayload 6).

Considering the above, I would still make a clarification to the skip process and would add a test for this scenario if it doesn't exist. Though, now it seems this clarification is more informational than practical

**m.kalinin** 08:18
Put a comment into the PR: https://github.com/ethereum/execution-apis/pull/482#issuecomment-1788577223

**m.kalinin** 08:19
Thanks for taking a look, btw!


### 2023-11-06

**m.kalinin** 07:06
<@543900561460822016> <@300026497274478592> let me know whether you're happy with this or not https://github.com/ethereum/execution-apis/pull/479#issuecomment-1791968875

**smimz** 18:44
<@543900561460822016> : I was playing around with Open RPC to have a better approach to write this standardization spec. Currently OpenRPC lacks the ability to write it clean without duplicating a huge number of lines for every error code / range. So I am reaching out to the Open RPC forum to check for the ability to add the feature to support ranges of error codes ( which it lacks currently, but there are open discussions already).
If incase I can amend the OpenRPC to allow the range definition for the Error codes, will that work?


### 2023-11-09

**jgm** 14:23
[Following on from https://discord.com/channels/595666850260713488/745077610685661265/1172178198822387903]

My point (and I think that Micah said much the same in one of the comments to the items linked above) is that it isn't up to the client to be providing a priority fee value, it's up to the user.  Gas price and blob gas price, yes absolutely because they are known by the client and so the user needs to know them to create a transaction.  Putting them into a single call makes sense.  But tip should be purely user-driven.

**lightclient** 14:24
tip is based on current market conditions though

**lightclient** 14:25
<@144468805697929216> what do you mean by gas price? the base fee?

**jgm** 14:25
Yes.

**jgm** 14:26
Very rarely.  Only comes into play if the current block is going to be 100% full.

**lightclient** 14:26
precisely, but at that point you need to ask the client for a reasonable max priority fee

**lightclient** 14:26
which we offer

**lightclient** 14:29
we’ll get to it

**jgm** 14:31
Reasonable in what sense, though?  It's no guarantee of inclusion, and providing a value that results in anywhere from "just missed out" to "way off the mark" has the same ultimate impact.

If what you are supplying is actually "this is the current median tip for the next block" or similar that's reasonable, but I'd be inclined to give it a name that matches that (and possibly also include how full the next block is, if the idea is for the user to use this information to inform their decision on what tip to give).

**sky.cactus** 14:59
My strategy for priority fee selection is "always 0.1".  I think MetaMask uses this strategy by default as well, as do many other wallets I believe.

**sky.cactus** 14:59
This works perfectly like 99.9% of the time, and the times it doesn't work it still fails well (you get included a few blocks later).

**sky.cactus** 15:00
I haven't been following the conversations that lead up to this discussion, but it seems unnecessary to include complexity in clients for a problem that no one has.

**sky.cactus** 15:03
Well, I do have one exception to this strategy which is when I'm doing Tornado transactions, in which case I do "always 1" to help overcome the censorship that occurs on those transactions.
👦 "I would like to include this Tornado transaction."
👮 "No!"
👦 "What about for $1?"
👮 "Well, I guess just this one time."

**lightclient** 17:58
`eth_maxPriorityFeePerGas` just follows the naming convention of `eth_gasPrice` -- it is the name of the actual transaction value, max has nothing to do with guaranteeing inclusion

**lightclient** 17:59
if wallets don't use the method, i think we would be happy to remove it. ultimately the code complexity didn't really increase because it is the same code that was previously used to return a gas price value for `eth_gasPrice`

**lightclient** 18:00
more reason that `eth_gasPrices` method is probably not the right direction

**ajsutton** 19:08
The fun thing about these strategies is that 0.1 tip on L2 is significantly overpaying, but lots of wallets do hard code it.  But then if you try to estimate the tip to use based on what other people are paying you wind up getting an answer around 0.1 because that's what everyone's paying.  op-geth did wind up modifying the gas price oracle logic so that if blocks aren't full it returns a hard coded lower value which seems to have made a difference.

**ajsutton** 19:09
I do think that users should always be able to change the tip paid - any library or wallet missing that functionality is doing their users a severe disservice and making them either wait longer than they may want to in times where the base fee is rising or potentially overpay when really low tips might be accepted.

**ajsutton** 19:11
The challenge with calculating a value is that you are basically trying to find the min tip accepted by miners on the network (otherwise you'll never get included) but that's not a single value and isn't actually visible anywhere. The best you can do is look at what the minimum tip of included transactions are and maybe look at tx stuck in your pool with low tips (but you may have filtered them out because your min fee is higher than the miners).


### 2023-11-16

**robocopsgonemad** 19:27
rebumping rfc on https://github.com/ethereum/execution-apis/pull/479 so we can get this clarified and i can get besu to 💯 on the cancun engine tests in hive

**robocopsgonemad** 19:27
(i'm for it, have approved.)

**m.kalinin** 19:34
we were discussing with <@543900561460822016> the possibility to move `payloadAttributes` validation to the end, after the fork choice state is applied. Like if any field is missing in the attributes the forkchoice state won't be reverted and the error in the response will be `Invalid payload attributes`, semantically it is "I have applied the forkchoice state but the build process has not started because of bad attributes"

> Revisiting my original concern in this PR, I think we can modify our behavior so that every field is optional, which will allow us to validate the payloadAttributes later in the flow (i.e. after the fc state is applied).

the above is the original comment by <@543900561460822016>, what do you think making it into the spec and implenting this logic in Besu?

**robocopsgonemad** 19:36
no problems here, and not far off from what we are doing already

**m.kalinin** 19:36
sounds great!


### 2023-11-20

**killari.** 19:27
hey, could I get workflows enabled for <https://github.com/ethereum/execution-apis/pull/484> thanks!


### 2023-11-21

**sky.cactus** 03:27
cc <@552133098075193354> who probably knows who owns/operates that repository.


### 2023-11-23

**s1na** 15:16
Requesting feedback on this proposal to deprecate the "pending" block tag. TL;DR, we'd like to avoid building pending state. Idea is to default to "latest" (assume nothing in mempool) with exception of `eth_getTransactionCount` (even that is questionable) which will return latest nonce in mempool.
https://github.com/ethereum/execution-apis/issues/495


### 2023-11-29

**smimz** 07:31
<@543900561460822016> we have some discussions started on the forum and they are in favour, interested to get your opinions

**s1na** 14:33
I think it's cool you're doing this. Do you have a proposal/gist for people who want to follow the conversation?


### 2023-12-06

**smimz** 14:21
Hey Thanks, I don't have one yet, ill work on it in a week or two and then share it here

**tyntynq4** 14:21
<#745072678079168654>

**tyntynq4** 14:21
<#804019759934078987>


### 2023-12-10

**happymonkey50** 19:01
Hi


### 2023-12-11

**m.kalinin** 07:05
A couple of Engine API PRs to be merged on Wed this week. Last call on the review and raising concerns if any:
https://github.com/ethereum/execution-apis/pull/498
https://github.com/ethereum/execution-apis/pull/493


### 2023-12-12

**__flcl** 13:40
Why do we need `blobs` here: https://github.com/ethereum/execution-apis/blob/431cf72fd3403d946ca3e3afc36b973fc87e0e89/src/schemas/transaction.yaml#L414 ?

**ryanleeschneider** 20:19
Looks to have been added in https://github.com/ethereum/execution-apis/pull/477 but I don't actually see if being consumed anywhere in there.  It does seem somewhat out of place to be a field in `GenericTransaction`

**lightclient** 21:14
eventually we'll get around to update eth_fillTransaction so that it will calc the blob hashes for the tx

**lightclient** 21:14
the idea being, every eth lib shouldn't need to also have kzg libraries

**ryanleeschneider** 23:47
What I find surprising w/ it being in `GenericTransaction` is that that schema is the input for `eth_call` and friends, are we expecting all of these RPCs to accept `blobs` params? https://github.com/ethereum/execution-apis/blob/main/src/eth/execute.yaml.   Perhaps `eth_fillTransaction` should have its own schema object when its added?


### 2023-12-13

**__flcl** 10:40
<@388751025789468672>  <@543900561460822016> What if we:
- exclude blobs from GenericTransaction
- create FullGenericTransaction for `eth_sendTransaction` and `eth_fillTransaction`, that is GenericTransaction + optional blobs/commitments/proofs

Btw `TransactionUnsigned` looks the same as `GenericTransaction`. I guess `GenericTransaction` is just more explicit and simple, any more reasons for it to exist?

**ryanleeschneider** 18:30
That sounds good to me! (assuming `blobs` is _not_ meant to be supported in `eth_call`)

**_shemnon** 19:43
The one nice thing about including blobs in the definition is that for client specific and vendor specific calls to introspect their memory pools it has a standard place and meaning.  But if it has no meaning within the standardized calls it does feel out of place.

**lightclient** 20:37
why does it feel out of place with `eth_call`? if we assume interface libs won't include kzg, that means they also can't simulate their txs which include blobs, because they would need to calculate the versioned hashes

**lightclient** 20:40
`TransactionUnsigned` has a lot of strict requirements about which fields should and should not be present, where `GenericTransaction` is very lax and it is up to the handling methods to determine conflicts (e.g. you could provide `gasPrice` and 1559 fee params and be valid w.r.t. the schema, but the rpc would return error, where as it would actual be invalid per schema for `TransactionUnsigned`)


### 2023-12-14

**sky.cactus** 06:30
Why does `GenericTransaction` exist at all?  Feels like it should just be deleted in favor of the union types.

**sky.cactus** 06:31
It also seems to currently be inconsistent (the reason de-normalized data is a bad idea), as `GenericTransaction` includes a `blobs` field while `Transaction4844Unsigned` doesn't have a `blobs` field.

**killari.** 07:01
it exists because `eth_call` ,`eth_estimateGas` and `eth_sendTransaction` all can take in an unsigned transaction that is missing fields. So we would need to replace it with object that is `TransactionUnsigned`, but would allow missing fields

**sky.cactus** 08:32
I don't think the fields on GenericTransaction are marked as optional either?  If we really want that, we should duplicate the whole Union and Mark some as optional for certain endpoints.

**killari.** 08:37
they are. In the spec you have to mark fields as required, and none of them are marked

**killari.** 08:38
this is how requireds are marked:
```ts
required:
        - yParity
        - r
        - s
```

**killari.** 08:38
I think the best solution is to make copies of unsigned transaction types that are the same except without requires and then make the generic transaction as union of those

**sky.cactus** 08:40
Hmm, could we add the required in a derived type?

**killari.** 08:40
I think it should be called something else than `genericTransaction` too 🤔

**killari.** 08:40
hmm maybe

**sky.cactus** 08:41
```
Unsigned1559TransactionStrict extends Unsigned1559Transaction {
    required: ... 
}
```

**killari.** 08:42
I think thats possible with `$ref` but not sure

**lightclient** 14:06
yeah we could probably have a bit more type safety per method but it's kind of a mess imo

**lightclient** 14:06
i think `GenericTransaction` is more than fine for these methods

**sky.cactus** 14:29
It is just a poor duplicate of the unions though, and at the moment out of sync with them even.

**sky.cactus** 14:30
Feels like a bad idea to maintain both.  I would rather just list everything on the union as optional than have denormalized structures like this.

**lightclient** 14:33
you're proposing maintaining many different types though? the types like "Signed1559Transactions" have pretty strict requirement on what values should be present, so we'd have to duplicate them

**sky.cactus** 14:34
My hope is that we can put only the requirements into a separate derived type, that way we duplicate nothing.

**sky.cactus** 14:34
That needs to be tested/investigated with openrpc first though.

**sky.cactus** 14:35
If that fails, my preference is either to leave everything required, or move everything to optional, or duplicate the unions (last option).  That is to say, if we are going to denormalize the structures, we should at least have both copies be correct.

**lightclient** 14:35
yeah i'm not sure if what you're describing is possible in the current type system

**sky.cactus** 14:36
Currently the generic transaction isn't accurate, as it doesn't make sense to include gasPrice and maxFeePerGas in the same transaction.

**lightclient** 14:36
what isn't accurate about it?

**sky.cactus** 14:37
It doesn't tell you that you can't have a gasPrice with type 2 transaction (for example).

**lightclient** 14:38
the inputs don't have that level of type safety though

**lightclient** 14:38
it would be nice to get to that point eventually, but isn't how client implement the methods

**lightclient** 14:38
that is a valid input to `eth_call` for example, the method will see the user is trying to use two different fee mechanisms and return an error

**killari.** 14:39
there's no spec that says that should return error for that tho

**sky.cactus** 14:39
I think your definition of "valid input" may be different from mine... if you get an invalid parameters error, that sounds like invalid input to me.

**lightclient** 14:40
if you can send the inputs to the method and it can interpret both, then it is a valid input to the json-rpc method, that isn't really up for debate

**lightclient** 14:41
if it were "invalid" then the json parsing library would fail early and say the shape of the object was incorrect

**lightclient** 14:41
i get that semantically, it is an invalid input, but that isn't what the spec defines

**sky.cactus** 14:42
Eh, I disagree with that delineation pretty strongly.  It is definitely up for debate at the least!

**sky.cactus** 14:42
One can use a JSON parser that simultaneously does input validation, then it would fail at the same point in the pipeline.

**sky.cactus** 14:43
And the spec, minus GenericTransaction, does in fact specify this clearly.

**lightclient** 14:43
that's not how clients implement it though

**sky.cactus** 14:43
Are you sure?  Including EthereumJS?  Also, how current clients implement things today doesn't matter.  What matters is that the inputs are invalid and an error is returned if you try them.

**killari.** 14:43
I feel the clients should take the spec files directly and parse based on them.

**sky.cactus** 14:44
I think we are a ways away from that, though with OpenRPC it is possible.

**lightclient** 14:44
okay sorry i actually need to go do some other stuff 😂  PRs are welcome! i'm not going to update this on my own in the near future

**killari.** 14:44
but now I am hearing thats not even the idealistic goal


### 2023-12-16

**sebastiantf** 06:25
Is there a way to port the OpenRPC spec to a Postman collection? Does a collection already exist?
The inspector on the website doesn't seem to autofill the params fields which is kind of a dealbreaker to use it frequently. I did find some collections in the wild (besu, sherpax), but would be nice to have one for the spec


### 2023-12-18

**sky.cactus** 13:53
<@&1070471163219824730> <@&836981603216654336> Is anyone on your teams working on implementing `eth_multicall` at the moment?  We are looking to finalize the spec, and we want to make sure that you both had an opportunity to give input before we do.

**killari.** 14:01
how would you guys feel if we deprecated `eth_sendTransaction` from the Ethereum nodes. And then spec out a `wallet_sendTransaction` method that is not included to the nodes, but intended to be in wallet interface only. The `wallet_sendTransaction` could be the only method that will include blobs

**killari.** 14:02
there was some discussion in twitter about making a method for wallet that would support sending of multple transactions at once. Eg, `wallet_sendTransactions`. The effort for that could be joined with this as well

**mariusvanderwijden** 14:05
I would love if we could deprecate `eth_sendTransaction` and only provide `eth_sendRawTransaction` moving forwards

**nordbjerg** 15:14
We've skimmed over the spec but no one is concretely working on it as of this time. One thing I'd note is that for me personally the spec is pretty hard to read

**robocopsgonemad** 15:15
nobody is working on multicall yet, and no word (at the moment) on possible scheduling. i'll see what we can come up with.

**sky.cactus** 15:21
Is this just due to the nature of OpenRPC, or something in particular about this method in particular?

**nordbjerg** 15:26
The yaml spec itself is really really big and its unclear what the reasoning behind a lot of it is (e.g. the eth transfers -> erc20 event logs feature). The mutlicall notes doc is a bit messy/leaves out a lot of details as well

**nordbjerg** 15:26
My personal feeling on it, but other than that we haven't really put it on our internal schedule either

**killari.** 15:37
shoot us questions and we are happy to answer.
The reasoning for eth transfers:
1) When doing eth_call there is no way to get logs at all
2) When looking at logs, you can see how all other tokens move around between accounts, but not ETH
3) So its quite natural to create logs for ETH so that that you can see movements of all assets
4) We were thinking of putting eth logs separately with the other logs, but then you lose the ordering of the logs. We could have made separate list that lists an index that denotes after which real log it comes, but this felt quite cumbersome

**sky.cactus** 15:38
We should put those points in the `.md` file, since this isn't the first time people have expressed curiosity/uncertainty with the ETH logs.

**killari.** 15:39
we also have blog post <https://mirror.xyz/killaridev.eth/NXR9v4r8b4SWl-hbqJqRQyIAcE4GACobzMObREvL0fo> and a presentation: <https://docs.google.com/presentation/d/1lEaqHTY3ud8pe6VAFwLkb-jdoHpTMBfuF1K9OKy-azs/edit#slide=id.g29706cecfe6_0_24> that explain some reasoning

**nordbjerg** 15:39
Similar question about the motivation for being able to relocate precompiles, set nonces and balances etc. for precompiles. Afaik a lot of EVM impls assume precompiles are "static" when you build the runtime, so they are handled differently than normal accounts and EOAs

**nordbjerg** 15:40
Most precompiles are statless with the exception of the new dencun precompile

**killari.** 15:40
This wasn't the point of the `.md` file initially. But I could modify it more to explain reasoning of things

**killari.** 15:42
the motivation with balances is that you often need ETH to perform operations on the chain. So its handy to be able to mint ETH out of thin air. For nonce, there's less reason, but its more for completionist (why not be able to set the whole state). Setting the state variables, is also quite handy (eg, the ecrecover example in the blog post / presentation)

**killari.** 15:42
precompile moving is mostly to be able to spoof `ecRecover`

**killari.** 15:42
are you aware which assume this? Geth and Nethermind does not seem to do this

**nordbjerg** 15:43
Off the top of my dome, revm, evmodin, sputnik

**sky.cactus** 15:43
`revm` is what `reth` uses?

**nordbjerg** 15:43
Yes

**sky.cactus** 15:44
Hmm, would love to dig into this a bit more.  The ability to override precompiles is a pretty critical feature, and I would hate to lose it, but I also want to make sure all of this is implementable in all clients.

**nordbjerg** 15:44
Essentially the assumption until the new precompile for beacon root was added was that precompiles are just pure functions with an address

**sky.cactus** 15:44
If we constrained the override to still be pure does that help?

**nordbjerg** 15:45
Can you unpack that a bit?

**sky.cactus** 15:46
Right now, if you override a precompile you can do anything in the override that a normal contract can do, which includes reading/writing state.  Is your concern around allowing precompiles to be overriden specifically due to the overrides not being pure (they can read/write state), or is there more to the concern than that?

**killari.** 15:46
hmm. It would be difficult to add a mapping before a contract is called, that could forward the call to another address?

**sky.cactus** 15:47
If the overrides had a pure requirement you would have to hard-code any values into it.

**sky.cactus** 15:47
I think this limitation would add complexity to other clients, so I don't want to promise anything here.  I just want to understand where the pain points for reth/revm are around precompile overrides.

**nordbjerg** 15:49
I'll talk with the team and we'll get back to you

**nordbjerg** 15:50
Thanks for the clarifications

**killari.** 15:54
please check the blog post. The .md was not intended to explain reasoning, or even explain what multicall is :). It was intended to communicate edge cases that we couldn't communicate easily in the open api

**killari.** 15:55
I guess it would make sense to modify the markdown to give more reasoning on things. Maybe I move some information from the blog to the .md 🤔


### 2023-12-19

**ryanleeschneider** 16:38
RE: `eth_call` and related RPCs: I wonder if we'd be better served by having two explicitly different RPCs for the two use cases (calling a static EVM function and seeing if a tx is executable).  See for example Peter's description of the heuristics that geth makes (https://github.com/ethereum/go-ethereum/pull/23027#issue-916923366) where it assumes if `gasPrice` is added then the user is trying to determine if their tx is executable.

While probably too late to change the behavior of `eth_call` perhaps `eth_multiCall` should be split into something like `eth_multiCallStatic` and `eth_multiCallExecutable` (horrible first pass names just to get the point across).


### 2023-12-20

**sky.cactus** 05:06
In `eth_multicall` we have a flag for `verification`.  If set to false, then it follows `eth_call` semantics which (unfortunately) is different for each client, but generally the clients do relatively little validation and they just execute.  If `validation: true` then the intent is that clients will fully validate everything and follow all of the normal rules *except* a couple explicitly disabled ones (cannot-send-from-contract and signature-valid).  Does this sound like the same thing as what you are thinking of?

**ryanleeschneider** 16:25
Ya I think having that flag goes a long way, but if we see that there are any spots where the schema inputs or outputs are conditional on the value of this field I'd suggest splitting the RPC.

**sky.cactus** 16:36
Currently we have well defined defaults for everything that is missing (e.g., if you are missing `maxFeePerGas` in validation mode then default is `block.baseFee` IIRC), so I don't think there are any schema differences.


### 2023-12-21

**killari.** 05:55
it defaults to 0 atm

**sky.cactus** 06:02
Hmm, I thought we changed it to return `baseFee` for `validation: true`?

**killari.** 06:03
no, as we tried to strive for simplicity

**sky.cactus** 06:08
Hmm, this would suggest that there is functionally a schema difference then, as <@388751025789468672> was hinting at.

**sky.cactus** 06:08
Since it means that `maxFeePerGas` is *effectively* required for `validation: true`.

**killari.** 07:42
right, it will fail without setting that


### 2023-12-26

**controlcthenv** 21:13
Where does geth support blockNumber as an optional parameter for `eth_getBalance`, was checking here https://github.com/ethereum/go-ethereum/blob/d2e3cb894b6deab6ef599c6c241527124d8984bd/internal/ethapi/api.go#L639 and it doesn't seem to auto-populate `latest` but AFAIK the geth-json-rpc spec says its optional


### 2024-01-03

**s1na** 14:09
Yep you're right in geth it is required as opposed to the spec. PRs are welcome!

**controlcthenv** 16:31
Awesome, will start working on it now then


### 2024-01-04

**enchantress3669** 09:21
Hi everyone, I have been looking at using the state override feature provided for geth. I have a doubt and I was hoping that someone here could point me in the right direction.

Advanced geth feature state override allows us to query RPC methods in Geth by providing fake slot values for state variables.
please see this example to fake an ERC20 approval before making an eth_call -  https://www.libevm.com/2022/01/12/advance-geth-pt-2-stateoverrides/
In the above example, they use const slot = 3; for the DAI contract allowance mapping. How can I find the slot number for allowance mapping for other ERC20s?
We tried doing this for USDT, and via trial and error got a valid output for slot 5 (allowance mapping in USDT). So it’s not the same for all tokens and it depends on the order of the variable in the deployed contract.

Web3js and ethersjs libraries provide a function called getStorageAt(), which takes a contract address and a slot number to return a Bytes32 representation of the value stored at that slot. We need a method to retrieve the slot number given the contract address and name of the state variable.

Reference to this question posted on Ethereum stack exchange - https://ethereum.stackexchange.com/questions/158785/how-to-find-the-slot-number-for-state-variable-overrides-in-eth-call-eth-estima

**ryanleeschneider** 16:31
I don't think you can generalize beyond reverse engineering (or reading the code of) each contract.  Importantly note that slots and mappings are solidity level constructs, there's _technically_ no reason why someone can't code an ERC20 contract in another language or via raw opcodes that doesn't use these concepts.  _Practically_ I've no idea if any common ERC20 contracts have taken this route though.

For solidity contracts, if you have access to the JSON output from the compiler the slot is available, see: https://docs.soliditylang.org/en/v0.8.5/internals/layout_in_storage.html#json-output

Take all of the above w/ a grain of salt though, I don't actually work w/ Solidity much. :). (Also I think this question is probably off topic for this channel, though I'm not sure which channel would be better.. edit: Oh I see you also asked in <#706868829900505180> )

**enchantress3669** 16:35
Thanks Ryan.. Yes I haven't managed to find a good solution yet. I did come across the link you just shared. But the storage Layout is visible in remix only for newer versions of the solidity compiler. But most of the tokens are written in early compiler versions.


### 2024-01-05

**ryanleeschneider** 00:11
Just a hunch but I wonder if you decompiled a bunch of contracts you'd start to see a pattern in the opcodes that load the "slot".  For example decoding the approve function of DAI I'm pretty sure this `memory[0x20:0x40] = 0x03;`is where its loading the slot value: https://ethervm.io/decompile/0x6b175474e89094c44da98b954eedeac495271d0f#func_approve, you can see the same pattern in `balanceOf` which I'm pretty sure is using slot 2: https://ethervm.io/decompile/0x6b175474e89094c44da98b954eedeac495271d0f#func_balanceOf (`memory[0x20:0x40] = 0x02;`)

**enchantress3669** 07:41
This is interesting.. Will try it thank you


### 2024-01-08

**matt.nelson** 17:49
Hi folks - did anyone take notes or minutes from today's `eth_multiCall` discussion?


### 2024-01-09

**sky.cactus** 04:04
I *think* all of the calls are recorded.  cc <@552133098075193354>

**sky.cactus** 04:06
Biggest discussion point was renaming `eth_multicallV1` to `eth_simulateV1`.  This was due to a comment on the spec someone made that `eth_multicall` name conflicted a bit with existing contracts on Ethereum mainnet, and we agreed that eth_simulate captures everything that this method does (which is more than just "calls").

We also talked about desire to get things finalized so we can start getting this into mainline clients and into Hive tests, but we want to lockdown the spec first (which means no more renaming the method and such 😬).

And a bit of discussion around naming of base fee/gas price for 4844 transactions.

**ryanleeschneider** 19:45
Was this "schema difference" based on the validation flag setting resolved?


### 2024-01-10

**sky.cactus** 04:49
No.  From the sound of it, we are likely to punt on getting validation synchronized between clients before release, which makes me sad.

**sky.cactus** 04:50
We are waiting on Nethermind to review their current validation to make the final call, but I'm not optimistic.

**ryanleeschneider** 15:39
If thats the case, and the method is already being renamed to `eth_simulateV1` maybe this would be a good time to break it up into two different RPCs (e.g. something like `eth_callManyV2` which focuses on the non-validating path  and `eth_simulateV1` which always validates)?

**sky.cactus** 15:40
The main argument against `call` is that this lets you simulate more than just "contract calls".  It lets you simulate blocks and (in theory) any different type of transaction (like blob transactions, withdraws, etc.)


### 2024-01-16

**s1na** 10:46
Hey all, regarding EIP-4844, right now in the spec there are `blobVersionedHashes`, `maxFeePerBlobGas` and `blobs` in GenericTransaction. I propose we remove `blobs` and proceed only with the hashes as per the discussion here. I have a PR to that effect in geth (https://github.com/ethereum/go-ethereum/pull/28786). This means concretely the following changes to the API:
- `eth_sendTransaction` will fail if it notices a blob-related field. I.e. this will not be supported.
- Sending EIP-4844 transactions will be only possible via `eth_sendRawTransaction`
- `eth_signTransaction` can sign a blob-tx (actually I'm hesitant about this one)
- `eth_call` can simulate a tx with blob hashes
- `eth_estimateGas` blobs have no effect here
- `eth_fillTransaction`, this method is not even specced. In my PR it can fill in `maxFeePerBlobGas` if user provided blob hashes

**sky.cactus** 11:15
I recommend not adding blob transaction support to `eth_signTransaction` and instead we put it in the `wallet_signTransaction` namespace.  Same with `eth_sendTransaction`.  By not supporting blobs in those methods, it gives a bit of incentive for people to migrate to the `wallet_` namespace which is not managed/specced by the core devs.

**sky.cactus** 11:16
I feel like `eth_fillTransaction` should also move to the `wallet_` namespace, but maybe there are things that a node is needed to properly fill it in?

**s1na** 11:55
I think that makes sense. I'd even bootstrap the `wallet_` namespace in the same repo until it gathers momentum.

**s1na** 11:58
IMO the client is well-positioned to serve `eth_fillTransation`. Mostly because of the fee fields and gas estimation. Nonce and chainID can be optionally provided by the wallet.


### 2024-01-18

**.fjl** 17:34
wait, what is the `wallet_` namespace about?

**sky.cactus** 19:31
The idea is to create a new JSON-RPC method namespace that is for calls that Ethereum clients wouldn't implement, but wallets would.  `wallet_signTransaction`, `wallet_sendTransaction`, etc. would go there.

**sky.cactus** 19:32
And we would deprecate `eth_signTransaction` and `eth_sendTransaction` and other methods that are meant for wallets (the thing that holds user private keys and can sign stuff with them).

**.fjl** 19:32
It's a good idea

**.fjl** 19:33
We've had that goal for a long time, but it turned out very difficult

**.fjl** 19:34
`eth_fillTransaction` was introduced for that reason, to perform all the defaults-setting steps the node can do while not actually signing

**.fjl** 19:34
It's supposed to be an off-ramp for users of `eth_sendTransaction`

**.fjl** 19:35
We later kind of gave up and added external signer support in geth, because people didn't stop using sendTransaction but we didn't want the keys in the node anymore

**sky.cactus** 19:35
The biggest challenge is that wallets are very uncoordinated compared to client dev teams.  However, that isn't a good reason to continue to have the clients implement JSON-RPC methods that are really only for wallets.

**.fjl** 19:37
How about an official spec from us with tests and all?

**.fjl** 19:38
Judging by the last couple years of progress, we are actually getting way better at this coordination/spec process for the RPC API


### 2024-01-19

**sky.cactus** 03:49
The feeling I have gotten is that core devs feel they have enough on their plate already and speccing out other layers' stuff is too much.  Also, we really need wallet so to be providing feedback and such.

**sky.cactus** 03:50
There is probably value in sharing these specs near other ethereum specs though.


### 2024-02-01

**.fjl** 16:01
Quick announcement: I have just updated the hive rpc-compat tests with an improved chain, additional tests, and improved matching that allows for differing error messages across clients

**.fjl** 16:01
Another improvement to disable 'exact matching' on the result is in the pipeline.

**.fjl** 16:02
Most failing rpc-compat tests on hive2 are now actual spec deviations, or at least things worth discussing.

**.fjl** 16:03
I'll try my best to open issues in client repos, but you are also encouraged to check results yourself on hive2


### 2024-02-05

**smartprogrammer** 11:43
Hey guys,
We got the following issue:
https://github.com/NethermindEth/nethermind/issues/6641
looks to me like this could be an important aspect to standardise in the jsonRPC response. My opinon is that depending on strings is futile. and we should possibly try to depend on error codes for tx failure errors instead. 
Geth implementation:
https://github.com/ethereum/go-ethereum/blob/master/core/error.go
Neth implementation:
https://github.com/NethermindEth/nethermind/blob/master/src/Nethermind/Nethermind.TxPool/AcceptTxResult.cs
not sure where besu stands for this one.
cc. <@259648573401071617>  and <@194432762315407360>  🙏

**.fjl** 11:57
Yes, we should standardize error codes instead of error messages

**.fjl** 11:58
At the moment, we only have a single custom error code: when eth_call or eth_estimateGas hits a revert, Geth returns error code 3

**.fjl** 11:59
I have added a hive test to check this behavior and while other clients including Nethermind catch the revert and return an error, we do not all agree on the code in this situation

**.fjl** 11:59
As a first step, I propose we come up with a list of error situations

**.fjl** 11:59
Then we can assign the codes and add rpc-compat tests

**_shemnon** 16:40
This list should be prioritized, in case there are multiple things wrong with a single call.


### 2024-02-09

**s1na** 10:59
Update on EIP-4844: it was discussed here before, but now concretely proposing that we add possibility to:
- **compute** blob proofs in `eth_fillTransaction` if only blobs were provided
- or **verify** the proofs if the full sidecar was present. 
This means concretely: add `blobs`, `commitments`, `proofs` to GenericTransaction and the same fields to result of `fillTransaction`. This also means any `wallet_` method to sign a tx will have to take in these additional fields. I will push a spec PR if there was no disagreements.
*Reminder that `eth_fillTransaction` serves as a replacement for `eth_sendTransaction` to fill in tx fields so it can be signed externally.*
(PR to geth: https://github.com/ethereum/go-ethereum/pull/28839).

**sky.cactus** 11:21
Can you remind me, if `eth_fillTransaction` didn't exist would the EL have any need to ever generate blob proofs?

**s1na** 11:22
We have it only for testing. Apart from computing the blobHash from the commitment which is part of consensus

**sky.cactus** 11:23
I'm against having `eth_fillTransaction` include logic for turning blobs into proofs then.  I dislike the idea of requiring every client to have logic that will likely almost never be needed, and could be fulfilled by third party libraries written in the language that the user is using.

**sky.cactus** 11:24
But since I am not writing a client, I won't press the issue too strongly.  It is just a general feeling that clients are already big and complex enough, and we should be trying to limit what is required for a client to be "compatible" with other clients (including JSON-RPC) as much as possible.

**s1na** 11:28
So geth is mostly wrapping calls to a library that does the heavy lifting. I'm open to hearing from other clients if this is code they already have. But generally we'd like to support the full transaction lifecycle. After filling transactions users can sign it via clef.

**sky.cactus** 12:05
The full lifecycle includes some app that is generating the blob.  It feels like that should be the place the blob proof generation occurs?

**s1na** 12:13
Most dapps will not send blob txes anyway. Are you aware if any library has implemented this?
One thing I'd like personally is to be able to generate and submit blob txes in geth console when i'm trying out things in the dev mode

**.fjl** 12:18
It's really not a lot of code to add this feature

**.fjl** 12:18
And there is no other way to create a blob tx right now

**.fjl** 12:19
Arguably `eth_fillTransaction` is the best place to support it because you can create a tx with recommended defaults for all fields very easily. All you need is a destination address and the blobs you want to send.

**.fjl** 12:20
Requiring all of these details to be implemented in all the related client libraries is a lot more work, and adds complex crypto dependencies to them that very few people will need.

**.fjl** 12:22
I am wondering today, should we maybe add a little document to execution-apis that explains how to send transactions?

**.fjl** 12:23
I feel like it'd be nice to at least have some place that explains the different ways of sending a tx, and the tradeoffs attached to that.

**.fjl** 12:25
Another good reason to recommend fillTransaction over other ways to send blobs is that it will *keep working* even if we change the blob gas price mechanism later.

**sky.cactus** 12:30
Having something in the geth console to generate blobs I think is quite reasonable, or building a separate tool you all use for internal testing or even something you publish.  My only argument is that I don't think it should be a *requirement* for every client that wants to be JSON-RPC spec compatible to have to implement blob proof generation.

**sky.cactus** 12:31
It isn't the volume of code that is the problem, it is that it is a volume of code that is very difficult to remove later (removing features is nearly impossible once they are out there) and all of the little things add up to a lot over time.

**sky.cactus** 12:31
If all of the client devs think it is a good idea this certainly isn't a hill I'm interested in dying on by any stretch.  Just one of those things where I kinda suspect we'll regret it later.

**ryanleeschneider** 17:09
> My only argument is that I don't think it should be a requirement for every client that wants to be JSON-RPC spec compatible to have to implement blob proof generation.

Do we have any concept of "optional" RPCs in the spec?  This one feels like one that while it shouldn't be required it does feel like if implemented all implementations should be compatible.

**.fjl** 19:31
we don't have an official optional status

**.fjl** 19:31
but you know, after years of pseudo-standardized APIs and client differences, I am pretty sure people are used to certain features not being available everywhere

**.fjl** 19:32
does Infura support `eth_fillTransaction` right now?

**.fjl** 19:32
it's a useful API, but it's also mostly a convenience method that saves you the work of implementing a bunch of things in the client side

**.fjl** 19:34
it's for people who do not want think too hard about the Ethereum protocol minutiae related to transactions

**.fjl** 19:35
and also for people who don't want or need a tx RLP encoder in their software

**.fjl** 19:37
I checked docs and it is not supported by Infura

**ryanleeschneider** 20:42
Ya we don’t support it, I don’t recall anyone asking for it either, so I think it’s flown under the radar of our users tbh.

**ryanleeschneider** 20:45
Not sure how I feel about supporting it, feels a bit odd conditioning users to trust a remote endpoint for filling in tx details.

**.fjl** 20:52
I mean, they would otherwise fill it themselves via getTransactionCount, baseFee, estimateGas, etc.

**.fjl** 20:52
So it's kind of the same just more convenient (and less round trips)

**.fjl** 20:52
They already trust your endpoint

**ryanleeschneider** 21:01
True..


### 2024-02-10

**sky.cactus** 04:40
In the real world, different layers are doing each of these things.  `estimateGas`, for example, is often done by the application because they may need to add some padding that only they have the context to know about.

**sky.cactus** 04:43
`maxFeePerGas` on the other hand really needs to be done by the wallet based on prioritization information from the user+app.

**sky.cactus** 04:44
`transactionCount` also should be done by the wallet, not the node, because a user may have multiple transactions queuing up and the node may not have seen them all yet (especially if the intent is to bundle the transactions together).

**sky.cactus** 04:45
In other words, the Ethereum client doesn't have enough information to correctly fill out transactions in all cases, but there are some pieces that only it can do (gas estimation).


### 2024-02-14

**s1na** 11:41
Soliciting feedback for the `eth_fillTransaction` spec. https://github.com/ethereum/execution-apis/pull/512

**s1na** 11:47
And yet these methods are used widely in the clients. There are other classes of users to a client than a dapp. The UX of `eth_fillTransaction` is IMO much better as the output of that can be taken directly to the signer. I think introducing a new method for blob proofs is worse UX.

**sky.cactus** 11:59
I agree that `eth_fillTransaction` is useful.  My argument is only that it shouldn't be a requirement to properly implement an Ethereum Client's JSON-RPC.

**sky.cactus** 12:00
I would rather see such useful code be put into a library or something and have Ethereum Clients focus only on the lowest-level of interactions with the underlying blockchain.

**s1na** 12:03
I can stand behind a way to spec "optional" API methods. They already exist in some form. E.g. `trace_` namespace is implemented and agreed on by most clients, but not all (geth is the outlier here). But not specced. I think we're losing out by not having a spec for those.

**.fjl** 20:38
I have another hot spec topic for you guys today

**.fjl** 20:38
it's about `debug_getRawReceipts`

**.fjl** 20:39
I have noticed in hive tests that besu, nethermind and reth return the RLP encoding of receipts from `debug_getRawReceipts`

**.fjl** 20:40
go-ethereum returns the 'consensus encoding', ie. `tx-type || payload`

**.fjl** 20:40
which one is correct?

**.fjl** 20:40
we generally use the 'consensus encoding' in the RPC spec

**.fjl** 20:41
for eth_sendRawTransaction, we use the consensus encoding

**ajsutton** 21:13
I think it should be the consensus encoding.  I think I implemented the besu version so probably just screwed that up.

**.fjl** 21:34
I think same. But it's 3 against 1 currently.

**.fjl** 21:35
Though, to be fair, rpc-compat tests are still totally broken for erigon, nimbus and ethereumjs. So maybe it's actually 3 vs 3

**ajsutton** 21:40
Pretty sure geth was first though... Plus I'm not sure you can reliably parse the different receipt types without having the leading byte.


### 2024-02-15

**__flcl** 16:00
So in case of non legacy tx you guys prepend it with one byte of tx type, right?

**.fjl** 16:08
Nethermind, Besu and Reth currently return the RLP encoding of the receipt

**.fjl** 16:09
for typed txs, this encoding is an RLP byte array containing `tx-type || data`

**.fjl** 16:09
For legacy txs, it's just the normal encoding

**.fjl** 16:11
What we want returned there, for typed txs, is just the `tx-type || data` as hex without the outer RLP wrapper

**.fjl** 16:12
See what I mean here: https://hivetests2.ethdevops.io/suite.html?suiteid=1707979336-54d1b943ab3e0cf966e681ab2e2a959e.json&suitename=rpc-compat#test-8

**__flcl** 16:20
Yeah, test shows we wrap it additionally, but there is no need looks like


### 2024-02-16

**jens4601** 18:17
One of the biggest benefits (in my opinion) of (a) getting it as rlp in the first place and (b) getting all of them at once is that you can check the validity of them really easily, before even rlp decoding. A light client (or other applications that doesn't fully trust its full node) would have to convert it to the consensus encoding first before they can be used for checking their integrity.

In addition to that: If I remember correctly, Go-Ethereum's GraphQL endpoint also gives them back in consensus encoding. Not sure about the other clients if they support GraphQL in the first place.

**ryanleeschneider** 18:42
I'm kind of surprised we use any `debug` RPCs in hive tests, I always thought of that namespace as very client specific and typically more "wild west" so my suggestion would be if we standardize this RPC we move it to `eth_getRawReceipts` as part of the process.  Or maybe a new `raw` namespace?

**.fjl** 19:37
these methods are in the spec: https://github.com/ethereum/execution-apis/pull/247

**.fjl** 19:38
so at the time, there was almost no shared API between clients in the `debug_` namespace

**.fjl** 19:38
and we thought, we could at least standardize the non-controversial and obviously useful methods

**.fjl** 19:39
some of them could also be in `eth_` but we haven't looked into that

**.fjl** 19:39
are we talking about the same 'consensus encoding'?

**.fjl** 19:40
when i say 'consensus encoding', I mean the encoding that is *without* the outer RLP envelope

**ryanleeschneider** 23:17
Ah, ok, in that context of debugging consensus issues it totally makes sense for them to be both in the spec and standardized.  I'm so focused on the spec being around standardizing "public" JSONRPC endpoints had tunnel vision wrt to the need for standardization even if these are not intended for public consumption. 😊


### 2024-02-19

**jens4601** 10:03
I think I got a bit confused because there are 3 representations (unless I got it wrong again). I didn't have the last one in mind when writing this message:
- `payload` The RLP list that contains the logs at index 3
- `tx-type || payload` Additional transaction type byte for non-legacy transactions - 'consensus encoding' as you described, I was thinking about and is returned in Go-Ethereum's GraphQL endpoint.
- `rlp.encode_bytes(tx-type || payload)` Which (if I got it correct) is the way it is thrown into the merkle trie for calculating receipts_root - What I described and it's what I thought of when reading 'consensus encoding' (which is easy enough to add when needed)

So I guess I just confused myself by not having the exact detail in my head.

**.fjl** 10:16
Yes you are right

**.fjl** 10:16
So it looks there are no big objections to defining the geth behavior canon

**.fjl** 10:17
I.e. return `tx-type || payload`

**jens4601** 10:23
Throwing in my 2ct:
I think a `eth_getRawReceipts` or `eth_getRawBlockReceipts` would make a lot of sense to have in the enabled-by-default namespace. Before the addition of `eth_getBlockReceipts` (returns json) you had to request individual receipts (unless using GraphQL) and at the moment (without using the `debug_` namespace) light clients have to receive, json decode, rlp encode, add tx-type and rlp encode again before checking validity against `header.receipts_root` and using the json decoded data. Whereas with a `RawReceipts` method they only have to receive it (which is less data because it's more compact) and add the envelope + rlp bytes encoding before checking validity, and can then get the data needed directly out of the RLP list. Thus saving bandwidth, probably execution resources on both sides and the amount of steps needed before the data can be used.

It's the minimal amount of information needed by a light client to check validity of logs against a header and it is slightly more future proof (although that likely doesn't matter much), since a light client could check validity of all transactions of a block without knowing the encoding of not-yet-known transaction types (as long as it can check the validity of the consensus-layer), since it then requires no logic for how those are structured/encoded.

**lightclient** 18:20
<@1068184824575184896> I think we could be open to that. I also wonder if a namespace explicitly for light clients would be useful. And every method can have an accompanying proof

**jens4601** 19:38
That does sound nice, especially when they're designed so you never or rarely have to re-encode (RLP) something just to check the validity. Though there might not be too many of those methods:
- Many methods such as `eth_call`, `eth_estimateGas`, `eth_createAccessList`, ... simply cannot have a proof and require the client to execute EVM code itself or cannot have a proof with them by their nature (e.g. `eth_coinbase`)
- Some already exist and are usable, though require re-encoding the data to match the format, here such a namespace could be useful: `eth_getBllockBy*`, `eth_getBlockReceipts`
- Many would basically just be a `eth_getProof` with easier to use parameters: e.g. `eth_getCode`, `eth_getStorageAt`
    - Some of those require needlessly big proofs given the current way things are stored/hashed (e.g. `eth_getTransactionReceipt` requiring the entire receipt list if I remember correctly)
- Almost everything with `Filter` in the name won't work
- `eth_getLogs` might as well just be a proof + complete receipts list

Overall I can only think of the following that would be really useful (besides modifying some others slightly to make the output easier to use):
- `getRawBlockReceipts` - All receipts of a block
- `getRawHeader` - Though often you'd probably want it with another one
- Something that allows getting a header and receipts or transactions only if the bloom matches a condition (otherwise just the header), can currently be done with two requests

**jens4601** 19:40
Other than that I honestly can't think of much that would go into that namespace, so it might as well be part of the eth namespace if you ask me.

**jens4601** 19:40
I do like the idea of methods specifically made for light clients though.


### 2024-02-20

**ryanleeschneider** 16:56
If we go down this route we should make sure the proofs schema is verkle aware in some way so we don't paint ourselves into a corner.

**jens4601** 17:12
Good point, that could also open up a few more ways for partial/smaller proofs.
Slightly off-topic but related question: At the moment a light client requires the bloom in every receipt to be able to check validity of any receipt in the block. Are there plans to change that such that the bloom in individual receipts do not need to be sent to light clients? It's not a big deal, but those do add up and (my opinion) provide little benefit. For example: If I want to filter for some receipts I can do it using the block bloom to skip entire blocks, but I can't think of anything where we need the per-receipt bloom, as receiving and filtering on that is likely outweighs any benefit you could receive from skipping individual receipts based on the bloom (as we could just look at the logs that contain the information needed). This per-receipt bloom could be useful if the receipts are big and parsing the logs in them takes a while, but so far most I've seen most receipts are small and contain only a few logs.


### 2024-02-21

**.fjl** 11:48
yeah, we actually do not even store the bloom in the database in geth

**.fjl** 11:48
it's kind of useless

**.fjl** 11:48
so I agree we should not send it in this new endpoint

**.fjl** 11:49
<@1068184824575184896> since you have an opinion, can you please open an issue in ethereum/execution-apis about this new method?

**jens4601** 13:06
Sure, though I'm not sure what the best way of handling the bloom should be, as it is still needed for computing the receipts_root, so if it isn't sent the light client will still have to compute the bloom (though it saves bandwidth). I think there are three options:
- Send the receipts rlp encoded, so it can easily be checked against the receipts_root - Means computing the bloom in geth and sending it over the network
- Send the receipts as json or a custom format (e.g. rlp encoded without bloom field) - Means computing the bloom in the light client => Less bandwidth needed but more complex light client implementation (as the bloom still has to be computed for checking the proof), also not sure how exactly receipts without bloom should be formatted.
- A third option could be to remove the per-receipt bloom from the merkle trie (potentially when changing to verkle tries), then the per-receipt bloom wouldn't even be needed. Unfortunately that breaks backwards compatibility. I don't think anything relies on the per-receipt bloom being part of the merkle trie, but I don't know it for sure. Also, that's probably a bigger change than I think it is.

I see that third one as either far in the future or not going to happen (for backwards compatibility, even though the entire data structure changes).
As for which of the first two is better: I don't know. Any input/thoughts on that? I can also add both to the issue in ethereum/execution-apis, with the trade-off I've mentioned above.


### 2024-02-26

**arik_g** 08:20
I am totally not sure this is the right place to raise this - if not - happy for any guidance to find the relevant place for it.

We are not very happy with the JSON-RPC security for requests that require a signature, rather than data-reading.  

The general idea:
Today's Ethereum development flow relies on clients sending JSON-RPC requests to nodes.
The original JSON-RPC spec does not define an authentication or authorization mechanism. Some JSON-RPC providers added authentication that largely depends on API tokens, either in the request path or headers.

Security in private key management is paramount. For read-only operations, the current authentication methods may suffice. However, for operations needing access to private keys, like signing transactions and messages and sending them to the blockchain, enhanced security is crucial.

We wrote a short doc on it to start a conversation and it has a bit more details in it: https://hackmd.io/@FBmScpM6RVWuOxk-3aXkVw/S1mLcQGNT

**sky.cactus** 10:22
When are private keys being sent over JSON-RPC?  I'm not aware of any methods that include private keys over the wire.

**arik_g** 11:15
not private keys that are being sent - signatures that are being created.

**sky.cactus** 11:17
If you are sending a signed transaction over JSON-RPC, you already have authenticated yourself as the transaction is signed.

**sky.cactus** 11:17
Adding a second layer of authentication feels redundant.

**arik_g** 13:20
I might not be using the right terms/standard names to describe the problem.
Let's say I use web3.js to interact with the ethereum. Some of the calls are to get data and some are to sign/send transactions - I am talking about something like eth_sign or eth_sendTransaction.

**arik_g** 13:21
The question is what is the authentication that is considered standard in those requests.
Of course anyone can define any authentication they want - but if all the tools do not support it - that's not helpful.

**sky.cactus** 13:50
Ah, you are talking about the communication channel between the wallet and the application.  Ultimately, the application is not/should not be trusted and the wallet should tell you what is being signed.  The fact that most wallets fail to do this effectively *is* a big problem, but the solution isn't to sign the communication channel between application and wallet, but rather to make it so the application doesn't need to be trusted at all.

**sky.cactus** 13:51
An example of this is website + browser.  The browser goes to great lengths to ensure that even if you go to a malicious website, they can't do anything particularly bad.  Wallets should be doing the same thing.

**sky.cactus** 13:52
As for dealing with MitM attacks and similar, JSON-RPC can be done over an communication channel, which includes encrypted channels like TLS, which I think is the right place for encryption/authentication of the channel itself to be.

**arik_g** 14:06
The way that the EVM ecosystem evolved is that applications expect wallets to provide them with an API that is compatible with the JSON-RPC definition. We are not talking just about enduser oriented dapps, bit also for production execution developer tools, "wallet" that is more of a complete blockchain access layer a lot of times. That layer handles both sending (including signing) and getting data from the blockchain.

**arik_g** 14:08
of course the wallet has additional security elements in it - where it will not sign every message, but an important thing a wallet needs to check is that the request received is legit and provided by the expected user.

**arik_g** 14:10
The initiator of the transaction is not necessarily going to be the signer... there might be differentiation there, but we want both initiator and signer security constraints for "defense in depth".

**sky.cactus** 15:03
The wallet should never assume that a request is legitimate.  There are a lot of scam apps out there and assuming legitimacy will lead to even more fund losses than we currently see.

**arik_g** 15:04
exactly... so you need some level of authentication involved...

**sky.cactus** 15:04
Even if you use something like TLS or any other mechanism for signing over a request, you still cannot trust the source because anyone can make up a private key or have one registered with a certificate authority and then sign a request.

**arik_g** 15:15
What do you mean "make up a private key"? in this situation the private key is not on the client side - it's on the "server/node side"...

**sky.cactus** 15:19
Application makes a request to a wallet to send a transaction.  Even if the application somehow authenticated/signed/certified the request, the wallet still cannot trust it anymore than if it did not.  The application is unknown to the wallet in advance.

**sky.cactus** 15:19
There is no existing trust relationship that a signature over the JSON-RPC payload would resolve.

**arik_g** 15:56
I'm referring to a different use case, when there is pre-existing trust.

**sky.cactus** 16:02
Then it isn't the standard JSON-RPC over `window.ethereum` or JSON-RPC over HTTP to an Ethereum client and you can use a communication channel that is encrypted/signed.

**sky.cactus** 16:02
For example, you can do JSON-RPC over HTTPS, which would give you TLS and you could use a pre-shared certificate.

**sky.cactus** 16:03
Or you could do JSON-RPC over HTTP(S) with an authorization header containing a pre-shared key or signed identifier.

**sky.cactus** 16:03
This is all to say, if you have some trusted connection, you can use whatever communication channel you want, there is no need to standardize it.  All of the current broadly used JSON-RPC communication in Ethereum is untrusted (no established relationship).

**sky.cactus** 16:04
The Consensus client and Execution client communicate in a trusted way, but they use a pre-shared key and do REST over HTTPS I believe (someone can correct me here), but that is unrelated to the client JSON-RPC API.

**arik_g** 16:10
agree with you that I *could* use an authentication layer on top of this connection in this case and the standard that evolved over time is using a simple API token header or no authentication at all.

And the problem I am trying to solve is how can we get the ecosystem to support options that are more secure when it's not about a single relationships, but the entire ecosystem needs to adopt a new "standard" of authentication.
Althuogh the usecase is trusted, it does not mean we control both sides of the interaction... and the client side is using the existing "unofficial standard" of no authentication or API token header only.

**arik_g** 16:11
That is why I thought as standard could be useful - cause it would be a way to align multiple ecosystem actors towards an accepted way of doing the authentication in the trusted secure use cases

**sky.cactus** 16:20
It may help if you can give more specifics on what you are trying to achieve.  All of the situations I'm familiar with where the JSON-RPC is used are either untrusted (explicitly so), or they are already over secure communication channels.


### 2024-02-27

**arik_g** 10:34
Let's focus on the trusted use case.
Of course it runs over a secure communication channel (e.g. TLS), but that does not protect against theft of the API key or someone changing the message in the process via a bunch of attacks - it is eventually sent "clear text" over the secure communication channel. That may be ok for something small - but if we are talking about a wallet that protects millions of dollars - having a clear text API key is not considered protection at all - you wouldn't secure your bank account API like that.
So you want something that is more robust... some sort of a JWT with additional protections inside it - like message hash, expiration time, nonce etc.

**sky.cactus** 11:27
The transaction itself is secured by secp256k1, which is likely far more robust than your banking system.  The payload can be secured by TLS, which is sufficiently strong.

**sky.cactus** 11:27
I'm still not clear what problem you are trying to solve.  Can you describe an example message you want to send, and what an attack might look like?


### 2024-02-29

**jochembrouwer** 12:41
Hey all I have a small question how to handle RPC requests before we have forked. For instance https://github.com/ethereum/execution-apis/blob/main/src/eth/fee_market.yaml

`eth_feeHistory` already has specs for blob transactions. However these are not yet on mainnet. How should we proceed implementing this? "Just" follow the spec and thus return 0s per the spec for the blob gas fee? Or should we omit these fields pre-fork?

**sky.cactus** 14:00
Historically this sort of behavior has been "undefined" leading up to a fork.  It would be great to see it well defined this time around though!

**ryanleeschneider** 17:42
I feel like omitting the fields pre-fork is cleaner, but recognize that hasn't always been the way RPCs have been implemented in the past.


### 2024-03-01

**ryanleeschneider** 18:47
So RE: https://github.com/ethereum/execution-apis/pull/486 are clients settling on setting `baseFeePerBlobGas` and `blobGasUsedRatio` value for pre-Cancun blocks to `0`?  It looks like that's what `reth` and NetherMind are doing.  <@508125616940515329> what did you land on?  Likewise w/ `eth_blobBaseFee` I could see arguments for returning anything from `null` to `0` to a JSONRPC error pre-activation.

**jochembrouwer** 18:51
We are still adding this 🙂 https://github.com/ethereumjs/ethereumjs-monorepo/pull/3295 We plan to add (?) blobs too


### 2024-03-18

**lucassaldanhaconsensys** 01:04
As we start work on EIP-7002, I thought I'd take a stab at updating the specs for Prague: https://github.com/ethereum/execution-apis/pull/528


### 2024-04-19

**iamshubha** 18:36
i am building an application where I need to get all transaction data respective of a particular wallet till now . i am using golang eth client pkg. how to retrieve information any help ???


### 2024-05-03

**big_tech_sux** 12:09
what is the `additionalProperties` field in the `execution-apis` repo?

**big_tech_sux** 12:10
i see it is always set to false --
```
~/src-references/execution-apis $ git grep additionalProperties
src/eth/execute.yaml:      additionalProperties: false
src/eth/fee_market.yaml:      additionalProperties: false
src/schemas/block.yaml:  additionalProperties: false
src/schemas/block.yaml:  additionalProperties: false
src/schemas/client.yaml:      additionalProperties: false
src/schemas/filter.yaml:  additionalProperties: false
src/schemas/receipt.yaml:  additionalProperties: false
src/schemas/receipt.yaml:  additionalProperties: false
src/schemas/state.yaml:  additionalProperties: false
src/schemas/state.yaml:  additionalProperties: false
src/schemas/transaction.yaml:  additionalProperties: false
src/schemas/transaction.yaml:  additionalProperties: false
src/schemas/withdrawal.yaml:  additionalProperties: false
```

**big_tech_sux** 13:36
https://github.com/ethereum/execution-apis/pull/542


### 2024-05-06

**m.kalinin** 15:03
To the attention of EL devs!

We're making a renaming of `DepositRequest` to `DepositReceipts` as a quick fix to facilitate a smooth interop between CL and EL clients during devnet-0. More details are in the PR description: https://github.com/ethereum/execution-apis/pull/544


### 2024-05-12

**m.kalinin** 06:57
There is a PR extending payload bodies and adding new versions for the methods serving them.
PTAL, https://github.com/ethereum/execution-apis/pull/545


### 2024-06-05

**jens4601** 13:55
Is the node (tested with Go-Ethereum) supposed to return the following from `eth_getProof` when an account does not exist (exclusion proof)?
```bash
curl -X POST -H 'Content-Type: application/json' --data  '{"jsonrpc":"2.0","method":"eth_getProof","params":["0xf9d550b7ff989084171f6159cb46e66594bd948f",[],"finalized"],"id":0}' http://127.0.0.1:30312/ | jq
```

```json
{
    "address": "0xf9d550b7ff989084171f6159cb46e66594bd948f",
    "accountProof": [
        // ...
    ],
    "balance": "0x0",
    "codeHash": "0x0000000000000000000000000000000000000000000000000000000000000000",
    "nonce": "0x0",
    "storageHash": "0x0000000000000000000000000000000000000000000000000000000000000000",
    "storageProof": []
}
```

I'd have expected this to contain an `EMPTY_STORAGE_HASH = 0x56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421` and `EMPTY_CODE_HASH = 0xc5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470`, as that is the "correct" value for non-existent accounts.

[Helios](https://github.com/a16z/helios/blob/master/execution/src/proof.rs#L98-L112) seems to expect those constants when processing an exclusion proof, too, marking the proof as invalid when it does not match these constants.

I don't have other execution nodes handy to test this against, but I wouldn't be surprised if other implementations return the "correct" hashes.

The closest thing to a spec that I could find was [EIP-1186](https://eips.ethereum.org/EIPS/eip-1186), but it doesn't state anything about those values for exclusion-proofs (both variants are valid according to this):

> In case an address or storage-value does not exist, the proof needs to provide enough data to verify this fact. [...] In case of leaf-type, it must be pointing to a different relative-path in order to proof that the requested path does not exist.

**.fjl** 16:17
<@1068184824575184896> we can change it if you want

**.fjl** 16:18
Please open an issue in go-ethereum

**.fjl** 16:19
The fact that it's an exclusion proof should be deduced from the `accountProof`

**.fjl** 16:19
So IMHO it doesn't matter what the other fields are, since the account just doesn't exist

**.fjl** 16:22
I guess Helios expects it this way because they want to figure out if it's an empty account first, and then match it against the `accountProof`

**jens4601** 16:22
Same, I don't think it matters either (for exactly that reason), though I do find it interesting that the merkle proof verification code returns false (invalid proof) in that situation unless the caller inspects the proof (or the 0x00 values beforehand to pass in a "good" Empty account value.

**jens4601** 16:29
> we can change it if you want

To me it doesn't matter what those values are, I was mainly curious if that is a bug, intended or unspecified behavior (I guess it's unspecified behavior).


### 2024-06-11

**robocopsgonemad** 20:31
say, why don't we include the current slot number in any forkchoice calls into the engine api?  had an idea to include that in logging to aid debugging, but want to understand why it is omitted, i'm assuming its because it is unreliable and always subject to reorg... but it would still be useful to note as of time of the fcu call.


### 2024-06-12

**ajsutton** 01:07
The current slot number can be determined from the timestamp (although admittedly you do need to know the beacon chain genesis time which an execution client probably doesn't have).  The timestamp is always the start of the slot (the consensus layer enforces it)

**robocopsgonemad** 11:31
thx, thats probably good enough for diagnostics


### 2024-06-25

**yperbasis** 07:55
<@&652918665943056397> Do `trace_` methods  have the same convention as `eth_`ones where the block number means the state at the **end** of the block? We have an old issue in Erigon reported by Nikita Mescheryakov when Erigon & Nethermind produce different `trace_callMany` outputs due to discrepancy in block number (https://github.com/ledgerwatch/erigon/issues/7675)

**marekm3498** 09:49
trace_callMany output different from Net...


### 2024-07-02

**ryanleeschneider** 18:18
I thought `"safe"` was supposed to be a lot closer to `"latest"` than it appears to be?  

```
> for b in latest finalized safe; do echo $b && curl https://docs-demo.quiknode.pro/ \
  -X POST \
  -H "Content-Type: application/json" \
  --data '{"method":"eth_getBlockByNumber","params":["'$b'",false],"id":1,"jsonrpc":"2.0"}' | jq .result.number \
;done
latest
"0x1348a8e"

finalized
"0x1348a37"

safe
"0x1348a57"
```

**ryanleeschneider** 19:42
Ah n/m, for some reason I was thinking we'd found a way to move `"safe"` to just a couple blocks behind `"latest"` but I must be misremembering.  Mikhail gave this nice write up: https://discord.com/channels/595666850260713488/892088344438255616/1018796747507638302

edit: and a couple msgs down from that was where I got corrected last time this came up 🙂


### 2024-07-03

**m.kalinin** 02:16
We have a block confirmation rule coming soon (TM). This rule should give us something quite near to `"latest"` when the network conditions are good. The spec: https://github.com/ethereum/consensus-specs/pull/3339

**ryanleeschneider** 15:58
Oh nice!  Is this being considered for Pectra or still being fleshed out?


### 2024-07-04

**m.kalinin** 08:47
the confirmation rule does not require coordination. so it is not necessary to assign its delivery to a HF, tho the sooner we have it the better

**ryanleeschneider** 14:23
Has there been any more movement on designing this `wallet_*` namespace?  Semi-related: has there been any discussions around "better" nonce management features beyond `eth_getTransactionCount`?

**sky.cactus** 14:47
Not that I know of on either count.


### 2024-07-08

**lukaszrozmej** 12:13
We at Nethermind merged eth_simulate PR: https://github.com/NethermindEth/nethermind/pull/5530
We will provide a follow-up PR with a few additional minor fixes this/next week.
We will release that in the next release - late July or early August.

**s1na** 12:58
Geth PR is also ready! https://github.com/ethereum/go-ethereum/pull/27720.


### 2024-07-17

**eikix** 09:12
Add eth_simulate , support array of eth_...

**robocopsgonemad** 15:31
does anyone know of any projects that are driving an evm chain with a PoA consensus over the engine api?


### 2024-07-19

**.fjl** 21:31
<@827653956955406406>  https://github.com/protolambda/clique but it's outdated


### 2024-07-22

**poojaranjan** 10:42
A PEEPanEIP recording is organized for ✨**eth_simulate**✨ 

Join us for a talk on overall summary as well as implementation by Go Ethereum, Nethermind, The Interceptor & team working behind V1. 

Date & Time: **July 22 at 15:00 UTC**

Join Zoom Meeting
https://us02web.zoom.us/j/82690952105?pwd=NKkL8MmSdVJkn3WaoSdqvHuEIwPqxb.1

Meeting ID: 826 9095 2105
Passcode: 834625

**poojaranjan** 10:42
https://x.com/poojaranjan19/status/1814374355524092019


### 2024-07-23

**ryanleeschneider** 17:36
Is there a recording?

**poojaranjan** 17:54
Will be available early next week.


### 2024-08-12

**funnygiulio** 13:18
Is there any effort to remove "totalDifficulty" from GetBlockByHash? I think this field can just be removed without many to complain from the jsonrpc

**funnygiulio** 13:30
also this would allow for further simplifications in the clients from pre-merge debt

**lightclient** 14:26
there haven’t been any efforts to do so

**funnygiulio** 14:41
Is there anything impeding us to do so? i know block explorers use it but I doubt that it serves any real utility at a functional level

**funnygiulio** 14:43
so my question would be: would it be okay to deprecate it in the shorter term?

**lightclient** 14:45
honestly i can’t say, i’d like to better know who is using it and how before saying

**lightclient** 14:45
it seems like something reasonable to look into though

**funnygiulio** 15:18
so the reason why I am asking is that in Erigon - there would be a significant optimization with "hot-data" (which is something we want to keep as small as possible e.g <5GB), and getting rid of it could help for us

**funnygiulio** 15:19
i would be fine advocating for this but i do not know where to start really 🙂

**lightclient** 15:19
I would make a PR to ethereum/exeuction-apis with motivation and some discussion of implications, then post it to the ACDE agenda and get a tempurature check from other clients

**funnygiulio** 15:20
ok, thank you for the advice, will go through with this

**funnygiulio** 15:36
<@&652918665943056397> <@&836981603216654336> <@&1070471163219824730> <@&688090867927482525> any preliminary thoughts on this?

**nordbjerg** 16:15
this is used for the merge transition tests, so we'd have to remove those or figure out some other way to do them. otherwise we're in favor of removing td from rpc

**sky.cactus** 16:40
Nethermind used to use it for trustless syncing.  Not sure if they still do.

**funnygiulio** 17:00
Do transition tests require rpc? you are free to keep it as an internal, it is just a remotion from rpc

**funnygiulio** 17:01
I guess - same point, remotion is only from rpc, anyway I will raise a PR in execution-apis

**sky.cactus** 18:10
If it isn't possible to get total difficulty from an RPC, then users will have a hard time providing Nethermind's sync with total difficulty.

**sky.cactus** 18:10
This may not matter anymore since the switch to PoS.

**nordbjerg** 18:12
i think so. this is not our tests, its in hive iirc

**funnygiulio** 18:19
ah, yeah i mean the check can just be removed there i suspect, I will add this to the PR desc

**funnygiulio** 19:13
I made the PR: https://github.com/ethereum/execution-apis/pull/570


### 2024-08-13

**ryanleeschneider** 17:07
With 7702 coming in Pectra have their been any discussions about how `eth_getTransactionCount` will behave?  If a 7702 tx bumps the nonce of account A do we expect `eth_getTransactionCount(A, latest)` to return the bumped nonce?

**lightclient** 17:08
it would just return the nonce of the account

**ryanleeschneider** 19:35
Should we update the description in execution-apis to better match the reality? Currently it says:

> Returns the number of transactions sent from an address.

https://github.com/ethereum/execution-apis/blob/main/src/eth/state.yaml#L36

My guess is all the ELs already just lookup the nonce rather than tracking an actual tx count, so maybe say something like:

> Returns the nonce of the account.  NOTE: The name getTransactionCount reflects the historical fact that before the Pectra fork nonce and sent transaction count were the same.

We can iterate on the wording, but if that sounds like a reasonable approach let me know and I'll open a PR.

**lightclient** 20:54
yeah i think we should update the description to something along the lines of what you’re saying

**ryanleeschneider** 21:48
https://github.com/ethereum/execution-apis/pull/571


### 2024-08-15

**marekm3498** 13:22
For RPC it doesn't matter for us
For P2P, there is a <@360491619402776577>'s proposal to drop pre-merge fields from P2P with the new eth/69 https://github.com/ethereum/EIPs/pull/8271#issuecomment-1983279804  and we have a draft PR for it: https://github.com/NethermindEth/nethermind/pull/7052

**sky.cactus** 14:08
You no longer use total difficulty for the fast sync?

**funnygiulio** 14:37
so nobody had anything to say against  it in ACDE, what would the next steps be?

**lightclient** 14:38
would be good to get some clients to approve on the PR and then last call on next ACDE. if no one speaks against we can merge and consider it removed from the spec

**funnygiulio** 14:40
<@&652918665943056397> <@&688090867927482525>  <@&814631391181930606> <@&1070471163219824730> <@&836981603216654336>

**funnygiulio** 14:41
PR: https://github.com/ethereum/execution-apis/pull/570

**marekm3498** 14:44
Since the Merge, the most important information comes from the CL client, so you can't rely on the TD anymore. We use it only to find the best peers (they should have a TD higher than or equal to the merge TTD). I haven't checked our eth/69 PR yet, but it should remove the need for TD entirely

**funnygiulio** 14:44
if you have a block_hash, you can verify all blocks coming before it, given you trust that hash

**sky.cactus** 15:06
You need the total difficulty to verify difficulty adjustments during PoW, and Nethermind previously let the user supply it at startup so it could immediately start verifying blocks from head without needing to first calculate difficulty from history.  Or something like that.

**sky.cactus** 15:06
Sounds like not needed since merge though, so I'm happy to see it removed!

**nordbjerg** 16:38
we're good with removing td as well. need to be cognisant of this possibly breaking some hive sims though if they rely on td for any merge stuff

**lightclient** 16:39
i think in general we should consider removing merge related tests anyways?

**marekm3498** 17:05
Ah, I understand what you're referring to now—Sync.PivotTotalDifficulty. While the Pivot* concepts are still not 100% removed from the Nethermind codebase, they are no longer relevant to users, so there is no problem with removing them from the RPC.


### 2024-08-17

**jochembrouwer** 11:54
Hey all, has there been a discussion somewhere regarding JSON-RPC for EOF? For instance, what should `eth_getCode` return when called on an EOF contract? 🤔 <@403707149043105803>

**jochembrouwer** 11:54
The same goes for 7702. Should it return the actual code, or the code it is delegated to? <@543900561460822016>

**jochembrouwer** 11:55
I would assume that both would still return the raw bytecode of the contract though (and let downstream handlers of `eth_getCode` process it to return whatever the user expects)

**empir.ether** 12:00
The Ethereum JSON-PRC spec contains an eth_getCode method, but it is not specified what is being retrieved

**jochembrouwer** 12:03
Well, it says 

```
eth_getCode
Returns code at a given address.
```

So this is somewhat ambiguous for EOF I think

**empir.ether** 12:10
The command eth_getCode returns the bytecode associated with the address in the Ethereum world state, that will be the deployed bytecode (or runtime bytecode)

**jochembrouwer** 12:11
Right, so for EOF that should be the container?

**empir.ether** 12:12
I guess so

**empir.ether** 12:14
The init bytecode could be obtained from the deployment transaction's data field, unless it was created by a contract in which case you have to trace the transaction to obtain the details

**_shemnon** 14:52
I think using eth_getCode to get the EOF code for an account is fine.  The EVM doesn't have access to it, and clients/networks can always do something different as eth_getCode is outside of consensus.

**lightclient** 14:53
I think it should return the code that is actually present at the address, not the delegated code

**jochembrouwer** 14:54
Cool, agree with both 😄


### 2024-08-30

**funnygiulio** 14:21
can we merge this now?

**funnygiulio** 14:21
seems teams have given approval except geth (besu seems to be okay with it too)

**funnygiulio** 14:22
<@&688090867927482525> <@&836981603216654336> <@&652918665943056397> <@&814631391181930606>

**holiman** 14:24
I have no objection, fwiw

**funnygiulio** 14:25
so if geth is good with it,  we can just merge right?

**jochembrouwer** 14:29
Merge et 🫡

**funnygiulio** 14:30
ye i do not have perms to do that<:FeelsBadMan:740998004667973722>

**smartprogrammer** 14:35
<@543900561460822016>


### 2024-09-03

**funnygiulio** 08:55
<@543900561460822016> <:PeepoPing:740997008982016111>

**lightclient** 08:56
sorry i will get to this soon, just have some other things that am currently looking into !

**s1na** 17:21
What do people suggest we do with eth_simulateV1 spec and tests? It was raised on ACD twice without any objection from clients. It is implemented in nethermind and geth. Can <@&836981603216654336> <@&688101493978562687> <@&1070471163219824730> PTAL and give a thumbs up or down?
https://github.com/ethereum/execution-apis/pull/484

**_shemnon** 18:21
`execution-apis` has an implied “must implement” - so I think there needs to be a higher standard than “nobody complained”.  Like the engine APIs - consensus won’t work if they are not implemented.

**_shemnon** 18:22
Have you considered making it an EIP/ERC?


### 2024-09-04

**lightclient** 08:04
the whole point of the execution-apis is that we don't make eips for specific endpoints anymore

**lightclient** 08:05
if clients don't want to implement it, they should say so on ACD. not saying anything is implicit agreement to move forward. eventually we just have to decide if it will be accepted as a change. i think this process is okay, we don't make too many new changes to api

**_shemnon** 14:15
So to be clear my two requests are unrelated.  This should come in via EIP/ERC, whether or not the standard is "nobody complained" or "is now a must implement API."

**lightclient** 14:23
we have moved completely away from API changes requiring an EIP

**_shemnon** 14:25
Then where do you document alternate design decisions and why one was chosen over the other?  Those are just as important as the end result artifact.

**lightclient** 14:25
in the PRs to the execution-apis repo

**lightclient** 14:25
for example ^

**_shemnon** 14:26
I see no alternatives in 484

**lightclient** 14:28
what do you mean by alternatives?

**_shemnon** 14:29
Alternative designes that were not selected over the proposed design.  For example, instead of precompile renaming I proposed that some precompiels could have precomuted calls.  Why was the current design selected over that?  That should be documented so the same arguments are not rehashed in a year.

**sky.cactus** 14:30
EIPs don't document that in the EIP either.

**_shemnon** 14:30
That's part of the rationale of a good EIP.

**sky.cactus** 14:31
It is "documented" in the form of alternative non-final EIPs, and an alternative proposal for a an execution API change is in the form of non-merged PRs.

**sky.cactus** 14:31
Ah, you want the motivation/rationale sections.

**_shemnon** 14:32
Unless it's documented why EIP x's design was adopted over EIP y's design then when the enginerring teams start having turnover they will re-hash old arguments.  That is better if they can find why X was chosen over Y.

**sky.cactus** 14:32
In the `eth_simulateV1` execution spec  PR we added a `docs/ethsimulatev1-notes.md` file where we put prose text that doesn't fit in the `.yml` files.  Perhaps could do something similar?  <https://github.com/ethereum/execution-apis/pull/484/files>

**_shemnon** 14:34
Not the best place, but it would be better than a private telegram room or discord channel.  EIPs are the best place IMHO.  Rejecting that common store puts shared knowledge at risk.

**sky.cactus** 14:35
Figure out a way to get a small army of EIP editors and you may get your way.  😄

**_shemnon** 14:36
If that's the friction point we need to keep pressure on it instead of ignoreing it.  That's how we finally got the ERC repo split out, constanat sustained pressure.

**sky.cactus** 14:36
One of the biggest problems with the EIP process is that everyone wants to make changes to Ethereum and almost no one wants to do the painful work of sifting through all of that and giving feedback on everything.  This resulted in the EIP editors narrowing scope as much as possible.

**sky.cactus** 14:36
Essentially it is down to "consensus changes only" at this point, and client APIs (other than gossip protocol) are therefore out of scope.

**_shemnon** 14:38
EIP editors are just format enforcers and archivists, right?  They don't have jurisdiction over technical parts? Nor are they accountable for technical feedback? So lack of quality EIP reviews isn't the editors problem.

**_shemnon** 14:40
From an outsiders perspective choosing PRs over EIPs is choosing expediency at the cost of sustainability.

**sky.cactus** 14:41
Sort of, yes.

**sky.cactus** 14:41
They do try to give feedback to EIP authors to make EIPs readable beyond just formatting, and to help them deal with internal conflicts, technical mistakes, etc.

**_shemnon** 14:41
But the real technial reviews don't come from the editors.

**sky.cactus** 14:42
But when you get down to it, they are just process enforcement and archivists, yes.

**sky.cactus** 14:42
> So lack of quality EIP reviews isn't the editors problem.
Your first statements in this message do not obviously lead to this conclusion.

**_shemnon** 14:43
It's not a problem editors alone can fix.

**sky.cactus** 14:43
If you are suggesting that it is trivial to find "formatters and archivists who know enough about Ethereum that they can provide useful/meaningful feedback **for free**", then I will pretty strongly disagree.

**sky.cactus** 14:43
Editors need to understand Ethereum enough to know whether an EIP at least makes sense or not.

**_shemnon** 14:43
For free is the issue.  And again, the editors are not the primary source of technical review.

**sky.cactus** 14:44
They don't have to be experts in every system, but they need to understand enough to be able to provide useful feedback and filtering.

**sky.cactus** 14:45
It may surprise you the volume of *bad* EIPs that most core devs will never see because the editors "filtered" them.  Often this "filtering" is just in the form of the editor giving feedback to the author telling them 100 things they need to fix and the author then disappearing.  It is very rare (never?) that the editors will reject an EIP that the author actively iterates on and brings up to standard, but back when I was doing EIP editing maybe 90% or more of proposed drafts were dropped before making it to Review stage.

**_shemnon** 14:46
But this wouldn't be a bad EIP.  Why does that argument impact eth_simulate?

**sky.cactus** 14:46
I still feel that this role is important, as we can't have core devs wasting time looking at the 90% of garbage that people submit.

**_shemnon** 14:47
I'm not saying we don't need editors. We should have core devs reviewing good eips.

**sky.cactus** 14:47
The argument is that good EIP editors are a scarce resource, and it is better to spend that limited resource on consensus changes than trying to spread it out across other areas like client APIs and on-chain contract standards.

**sky.cactus** 14:48
We tried (for a long time) to spread it out across everything and what happened was *good* EIPs would sit waiting for editor review for over a year.

**_shemnon** 14:48
The problem is htat EIP editor has become a trophy job, and they are too may eip editors who insiste they have the title but don't work.  Scaring other people off from attempting to join the ivory tower.

**sky.cactus** 14:48
Eventually we realized the only way to fix that problem was to either increase number of editors (hard, they are a scarce resource) or decrease the scope of what editors do.

**_shemnon** 14:49
Remove the ones who don't work.  They are the ones who obstruct real change when it is propsed.  That's that real EIP editor issue.

**sky.cactus** 14:49
I have been out of the loop for a while so I'm not sure what the situation is now.  There was definitely some of that back when I was doing it, but there was also a lack of qualified people "applying" for the position.

**_shemnon** 14:50
When they see what a circus it is nobody want's to expend the effort to help out.  That's my situation.

**_shemnon** 14:50
(the EIP editors part)

**_shemnon** 14:50
But aside from the problems at the top, we should continue to support it by pushing good EIPs through.  That will help heal things.

**lightclient** 15:02
honestly this isn’t really about editors it’s about spec driven dev being better and simpler for the api


### 2024-09-18

**s1na** 14:44
Sorry for dropping the ball here. <@403707149043105803> I agree with your points about the benefits of an EIP or a similar process for something like eth_simulateV1. I've heard echoes of  those from others as well.

In the meanwhile I've added a rationale section in the accompanying document for the eth_simulateV1 spec for future reference. PTAL https://github.com/DarkFlorist/execution-apis/commit/55f657c44250c46f346f7a87f7f40b80126581a8on


### 2024-09-19

**killari.** 07:26
the link is now broken, its now part of the spec document


### 2024-09-20

**killari.** 13:50
I guess EIP editing and submiting is somewhat similar problem that scientific journals are solving in scientific writing. There's split "this is written in correct format" and "this thing makes sense technically"  people. The journal tries to find people who knows about the topic to review it before its published. I think in EIP's we would still need third set of people who would then decide if its implemented (depending on what kind of proposal it is)

**killari.** 13:50
I guess this is bit unrelated discussion for <#804019759934078987>


### 2024-09-24

**samiamm_73533** 19:44
Hi! The geth prestate tracer returns the accounts necessary to execute a transaction, however, it fails to include block hashes that are read during the execution of a transaction. This limits the tracer’s usefulness, as you are unable to reexecute a transaction if it includes the BLOCKHASH opcode.

I’d like to suggest the inclusion of block hashes in an upgrade to the prestate tracer and am hoping to hear initial thoughts from node client devs.


### 2024-09-25

**mariusvanderwijden** 04:53
Cc <@259648573401071617>

**m.kalinin** 07:54
PTAL, an alternative way to approach EL triggered requests in the EL and Engine API, https://github.com/ethereum/execution-apis/pull/591


### 2024-09-26

**lucassaldanhaconsensys** 23:43
Make execution requests a sidecar


### 2024-12-04

**ryanleeschneider** 22:08
I didn't want to start a new thread since it seems related so I resurrected the "make execution requests a sidecar" thread with some questions around the builder spec (just mentioning here out of thread since people i didn't ping might be interested but probably wont see that the thread updated): https://discord.com/channels/595666850260713488/1288408367068610585/1313989656714412034


### 2024-12-06

**siladu** 05:16
cross posting for visibility https://discord.com/channels/595666850260713488/688075293562503241/1314459650393116723
I think EIP-7742 as currently specified breaks eth_feeHistory - at least in Besu, would be good to confirm if it's an issue for others.


### 2024-12-10

**jgm** 10:38
I have raised https://github.com/ethereum/execution-apis/pull/608 which updates the `engine_forkchoiceUpdated` call to include a `gasLimit`.  At current execution nodes have no visibility into validator preferences for gas limit, so they use whatever default the execution node has.  This aligns `gasLimit` wih `suggestedFeeRecipient`, in that both are now provided from the validator client to the beacon node and, ultimately, the execution node.


### 2025-01-13

**.fjl** 11:28
For this week's ACD, I have created an overview document to explain where we stand w.r.t. the RPC standardization process: https://notes.ethereum.org/@fjl/rpc-standards-2025-01

**.fjl** 11:28
Let me know what you think about it

**.fjl** 11:29
I would also like to discuss our options on ACD, at least the part about managing spec updates. There doesn't seem to be a good way of proposing updates right now,  it really only works for changes mandated by forks.

**inspector.butters** 11:45
Great initiative. thanks for shining a light on this. 
I'm curious what "trustless-only API" means in practice?

**.fjl** 11:47
it means:

- block information only accessible via block hash
- receipt access contains receipt tree proof
- state (balance/nonce) available only via proof
- eth_call like functionality includes execution witness as proof
- estimateGas contains execution witness as proof

**.fjl** 11:47
some things are very hard to do this way

**.fjl** 11:48
our idea is to have a somewhat minimal API in the beginning, and then expand it to cover more cases

**.fjl** 11:49
I see it as a way out of the problem that the RPC API has so many different implementations in different contexts

**.fjl** 11:50
but it's also important to realize the ecosystem will likely not move away from the JSON-RPC anytime soon, since it is so pervasive

**inspector.butters** 11:55
another proposal to reach trustlessness (on both CL & EL) is this one: https://hackmd.io/@etan-status/electra-lc#SSZ-query-language
although it requires extending SSZ to EL transactions/receipts/withdrawals/etc (EIP-6404/6466/6465/7807)

what do you think about it as compared to Geth's idea?

**.fjl** 12:07
it sounds a bit like GraphQL-for-SSZ to me

**.fjl** 12:07
thing is, we have GraphQL already, but it's not used much

**.fjl** 12:08
Etan's proposal is orthogonal to the API we are thinking about in Geth

**.fjl** 12:08
We just want to clearly define the interface to the execution layer, in a trustless way


### 2025-01-14

**frangio_** 19:15
where do you see RPC methods related to keys and signatures fit if out of scope of this effort? standardization of those is a huge challenge. there are current gaps i've identified and there is no clear place to address them

**frangio_** 19:19
just saw the note about that at the end of the doc. not sure wallet APIs should be part of this spec but i do think we're missing coordination mechanisms for them

**robocopsgonemad** 19:41
cool stuff, a couple notes on first review:

**robocopsgonemad** 19:45
1) the concept of trustless apis is interesting, but i don't see a need for it outside the section o n lightclients. I would propose that be it's own namespace, instead of spreading the need for trustlessness across the entire api.

2) the idea of switching to a REST api (fine) but also requiring versioning (wat) is problematic. One of the key points of a REST api is to avoid versioning, since there isn't great ways to do it. This is a known controversy among API architects.

3) no mention of callbacks/subscriptions. i think wallets care a lot about these types of apis, and i think we should plan to make this sub-domain more robust and richer as we plan a refactor.

**.fjl** 20:53
I realize now that it may have been a bit too much, putting that outlook for the new API in there

**.fjl** 20:53
I really just want to improve the JSON-RPC situation right now

**.fjl** 20:54
We are going to be working on that new API, and will be taking feedback around that, but it should not distract from the RPC

**.fjl** 21:19
I see this covered by the idea to add 'profiles' to the spec

**.fjl** 21:19
So we would define wallet-specific methods in their own profile

**.fjl** 21:22
The idea with building a new EL node API also solves this, in a way. If we move on from RPC in the nodes, the wallets have RPC to themselves and can define whatever functionality they want in there, as long as it is implementable on top of the node API

**robocopsgonemad** 22:03
well not really, we want RPC providers that serve wallets to also benefit from client diversity. we should be aligned on that.

**robocopsgonemad** 22:05
so sure, it can be its own namespace, thats fine, but i would still want that aligned

**ryanleeschneider** 22:36
I really like the idea of a "core" provable REST/RPC API that all the clients provide and then the providers can further diversify (codebase wise) over that.  I think there'd still be a successor "user level" API spec that all the providers would adhere to, since thats probably what wallets and dapps would talk to, but the logic could be implemented outside of the core clients (like Helios as mentioned in the doc) and the large RPC providers could more easily focus on delivering those APIs "at scale" without having to customize whole clients.

This only works though if the core API is cacheable and built for that use case though: Helios atm actually places more load on the "backing node" since generating the access list requires the backing node to run the full eth_call anyways, plus then generating the proofs.


### 2025-01-15

**robocopsgonemad** 14:36
path-based database storage systems will not be able to proof everything all the time. thats the tradeoff we made with Bonsai for instance

**.fjl** 14:37
It's the same with Geth

**robocopsgonemad** 20:10
to elaborate a little bit on my point 3 above, see this feature request:  https://github.com/ethereum/execution-apis/issues/615

**.fjl** 20:12
yes I agree we should have something related to subscriptions

**.fjl** 20:12
see also https://github.com/ethereum/execution-apis/issues/496

**.fjl** 20:13
OpenRPC can't specify eth_subscribe right now

**.fjl** 20:14
the feature request you linked kind of matches one of the points I tried to raise in the doc: there will sometimes be feature requests which are really hard to implement without some sort of deep indexing in the client. for this particular one, in geth, we would need to attach a tracer to all block processing to catch these updates

**robocopsgonemad** 20:22
pretty much same here, but thats just a plugin for us

**robocopsgonemad** 20:23
would receipts filtering and subscription be easier to implement?

**robocopsgonemad** 20:23
alchemy for example provides this: https://docs.alchemy.com/reference/alchemy-minedtransactions

**.fjl** 20:40
yeah that's easier because we already have a system for receipt events (the log filtering)

**.fjl** 20:49
for purposes of standardization, requests which are hard to implement can be a problem. I don't think we'll ever agree among all clients on the details of a new subscription like this. It's just too much.

**.fjl** 20:50
that said, we have gotten pretty far already with what's there

**robocopsgonemad** 20:59
in that case, i think there might still be value in spec'ing it out but leaving it as optional. that way RPC providers can rely on all clients that DO support it, doing so consistently, and they can just route around the ones that don't.

**.fjl** 22:07
so you would say the profiles are a good idea?

**.fjl** 22:08
then there would also be the question who gets to decide on these proposals

**robocopsgonemad** 23:38
yes, i like the idea of profiles. would like to hear more about how they differ from a namespace


### 2025-01-16

**robocopsgonemad** 15:46
let the bidding begin for scheduling the first RPC breakout room! opening offer is: 3pm UTC on Jan 20th, right after the Pectra interop call.

**robocopsgonemad** 15:48
Agenda:
- problem definition
- define client team goals
- how to best engage with non-client stakeholders such as L2s, RPC providers, wallet devs, dapp devs.
- ???

**jochembrouwer** 18:14
I would suggest to open a draft issue on `ethereum/pm` as well. Reserve 1h for the call I would suggest

**jochembrouwer** 18:17
I think Felix' comments here are a great start regarding the problem(s) definition(s): https://github.com/ethereum/pm/issues/1227#issuecomment-2574829096

**jochembrouwer** 18:31
I have some general ideas/comments regarding this RPC topic:

I think the RPC is generally less conceived as critical, since it is not part of the (critical) protocol spec (like EVM changes). I would also not perceive this as critical firsthand, but when thinking about it I realized it is more critical than I would initially think. 

I think the post by Felix here https://notes.ethereum.org/@fjl/rpc-standards-2025-01 describes the situation very good and shows the relevance and the value of standardizing RPC.

I think that the RPC is thus conceived as less critical than it is and should definitely get more love. Maybe a good start would be to start raising awareness that a standard and the compliance with this would be more than just a nice-to-have. This would prevent disasters in the future where two clients have slightly different implementations and it would also help if we would setup more trustless methods. It also helps a lot if we start now (and we should likely have started much earlier 🙂 ) on this by the points raised by Felix about L2 clients forking our software and thus duplicating the ideas we now have / we will get in the future.

**.fjl** 19:07
I'm available at that time

**.fjl** 19:08
<@552133098075193354> can you please create an entry in the protocol calendar for this call on Jan 20, 3pm UTC


### 2025-01-17

**timbeiko** 17:43
I can, yes. <@827653956955406406> <@194432762315407360> do either of you want to create a Github /pm issue with the agenda? If I do so, you won't be able to edit the agenda. https://github.com/ethereum/pm/issues

**timbeiko** 17:47
I created a calendar event, and added an auto-recording zoom link there: https://ethereumfoundation.zoom.us/j/83532435324?pwd=4qaSPhYNbPRup4KP53ViBKdr617Xgb.1

**.fjl** 17:56
Thanks!

**.fjl** 18:02
I have created the issue: https://github.com/ethereum/pm/issues/1252

**timbeiko** 19:45
Linked on the calendar 🙂

**robocopsgonemad** 20:35
ty both

**jochembrouwer** 22:47
I'm trying to run RPC-compat tests on hive with EthereumJS, the hive test runner on ethdevops complains about client not starting: https://hivetests2.ethdevops.io/suite.html?suiteid=1737107264-b2dfa7c28eded52e1695a772c8043565.json&suitename=rpc-compat#test-1

I cannot reproduce this on the latest hive version with both the Dockerfile and Dockerfile.local. What config does ethdevops use?


### 2025-01-20

**robocopsgonemad** 14:38
JSON-RPC Standardization Breakout call in 22 minutes!

- Agenda: https://github.com/ethereum/pm/issues/1252
- Zoom: https://ethereumfoundation.zoom.us/j/83532435324?pwd=4qaSPhYNbPRup4KP53ViBKdr617Xgb.1

**jochembrouwer** 16:02
I ran the RPC-compat hive tests 3 days ago and they ran (with some fails), but hivetests2 reports client failing on all occurences, so not sure what's going on there? https://hivetests2.ethdevops.io/suite.html?suiteid=1737107264-b2dfa7c28eded52e1695a772c8043565.json&suitename=rpc-compat#test-1
[attachment: image.png]

**.fjl** 16:03
interesting

**.fjl** 16:03
I have redeployed hive2 today, so maybe we just have to wait a bit to see new results for ethereumjs

**jochembrouwer** 16:07
Think it just re-ran (2h ago?) https://hivetests2.ethdevops.io/suite.html?suiteid=1737381635-cd5afeaa8d5473a09954ed8f37b2d201.json&suitename=rpc-compat

What ethjs does it run? If it runs from unchanged hive repo then I also cannot reproduce locally (pulls ethjs from latest master, builds it, then runs)

**jochembrouwer** 16:07
For `rpc` tests it runs the tests (but fails most) https://hivetests2.ethdevops.io/suite.html?suiteid=1737381455-80f6c50a26f91270f9dae5d7b17407cd.json&suitename=rpc

**.fjl** 23:36
It says version 10.8.2

**jochembrouwer** 23:45
Oh right I had not noticed that 😅  We only don't have a version 10.8.2, so the version looks wrong. Where does it pull the version from? 🤔  Would be nice to reproduce locally to figure why the tests don't run in the cloud. If you have some runner scripts somewhere to launch `hivetests2.ethdevops.io` then I could take a look at the specific config there (and hopefully collect more output)


### 2025-01-21

**.fjl** 12:30
It doesn't do anything special, just runs hive like you also would

**.fjl** 12:31
ahh, I have a suspicion why it's not working

**.fjl** 12:31
the ethereumjs dockerfile builds from source

**.fjl** 12:31
this means Docker will cache the results and won't update

**.fjl** 12:32
version is created here: https://github.com/ethereum/hive/blob/master/clients/ethereumjs/Dockerfile#L15

**jochembrouwer** 13:46
Ohhh ok 😮 That would make a lot of sense. I'll locally retry with `-docker.nocache ethereumjs`

**jochembrouwer** 13:49
If I use `docker.nocache` then it seems that it rebuilds ethereumjs but I still get the tests to run (do not run into the hive error)

**jochembrouwer** 14:17
Can finally reproduce! Had to run with `docker.pull` and `docker.nocache`

**jochembrouwer** 18:44
<@194432762315407360> we are currently figuring out why EthJS immediately exits the client. The problem is the initial blockchain import. We import all blocks just fine, but the block created from the genesis file does not have the hash which is pointed to by the first blocks' `parentHash`. I believe this is because the supplied genesis has:

```
...
[27cf5c8a]     "londonBlock": 0,
[27cf5c8a]     "arrowGlacierBlock": 0,
[27cf5c8a]     "grayGlacierBlock": 0,
[27cf5c8a]     "mergeNetsplitBlock": 0,
[27cf5c8a]     "shanghaiTime": 0,
[27cf5c8a]     "cancunTime": 0,
[27cf5c8a]     "pragueTime": 0,
[27cf5c8a]     "terminalTotalDifficulty": 131072,
[27cf5c8a]     "depositContractAddress": "0x0000000000000000000000000000000000000000",
[27cf5c8a]     "ethash": {}
[27cf5c8a]   },
```

(So the genesis block is a Prague block)

The original genesis file (that is: the file before being passed to `jq`) also has:

```
[27cf5c8a]   "excessBlobGas": null,
[27cf5c8a]   "blobGasUsed": null
```

So this does not seem correct to me, for a Prague genesis (or: a Cancun genesis) we should want that those fields are present and set, right?

I think when these tests were written, we were at a fork like London, but it seems like genesis files get auto-updated to include things which affect blocks like Blobs.

**jochembrouwer** 18:51
Ok, nvm, just checked on hive2 https://hivetests2.ethdevops.io/suite.html?suiteid=1737473064-9e2ade400af4bc95185d02c24b7fe880.json&suitename=rpc-compat#test-33

Geth returns Prague blocks here, `"requestsHash":"0xe3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"`

I think we might have a problem specifically in the genesis block import

**jochembrouwer** 19:08
False alarm, just found a Prague-specific bug in our implementation 🙂 In our blockchain, specifically at the genesis handler, we used the sha256 hash of 0x000102 for the default (old version of requests hash), it should be sha256(). We can now run the tests 😄

**.fjl** 19:16
Very nice!


### 2025-01-22

**__flcl** 08:52
<@194432762315407360>  Do you guys count on this field in any way? https://github.com/ethereum/execution-apis/blob/869b7f062830ba51a7fd8a51dfa4678c6d36b6ec/src/schemas/transaction.yaml#L493

**.fjl** 08:53
wdym?

**.fjl** 08:53
as in, do we use it to determine the tx type?

**.fjl** 08:54
I checked, and go-ethereum does not use it

**.fjl** 08:55
https://github.com/ethereum/go-ethereum/blob/master/internal/ethapi/transaction_args.go#L478-L488

**.fjl** 08:55
we use these rules to determine the tx type from the args

**.fjl** 08:55
but I think it should use the type if it's specified

**__flcl** 09:27
Thanks, yep we are deciding whether we should rely on this field in any sense or not. I guess it should be stay considered


### 2025-01-23

**nc1234** 23:05
<@654267572107083777> What client code does Nimbus EL return for `engine_getClientVersionV1`? A quick search looks like both Nimbus and Nimbus EL go by `NB` which is a little confusing but I guess it works. Would probably be clearer if Nimbus EL returns another code something like `NE` and update this list https://github.com/ethereum/execution-apis/blob/main/src/engine/identification.md#clientcode what do you think?


### 2025-01-24

**closer__** 12:41
<@194432762315407360> we started failing `eth_feeHistory` rpc tests after some recent changes. for example 
```
    "blobGasUsedRatio": [
      -- 0.0 ++ 0
    ],
```
seems like nethermind similarly fails the test due to the mismatch above and different precision. anything we could do to help mitigate these? 
https://hivetests2.ethdevops.io/suite.html?suiteid=1737705701-a9e3f829566e6ec77024817379e0b2a1.json&suitename=rpc-compat#test-28

**.fjl** 14:49
I will change the JSON comparison in the test to allow for this

**.fjl** 14:50
It's totally acceptable and the diffing is just too dumb to see these as equivalent

**.fjl** 15:04
Should be fixed for next run on hivetests2

**jochembrouwer** 22:04
I was thinking a bit about the comments on the spec visualizer https://ethereum.github.io/execution-apis/api-documentation/ being not super user-friendly to use (too many clicks to get to the info you want). I was thinking about the docs which providers such as metamask gives us: https://docs.metamask.io/services/reference/ethereum/json-rpc-methods/eth_call/. Would this be a good basis? We could try to add a new style to the OpenRPC visualizer which matches such layout

**.fjl** 22:54
yeah that would be great

**.fjl** 22:54
if you can make that work

**.fjl** 22:54
alternatively, the existing app could be improved to show the information in a more condensed way with less clicking

**jochembrouwer** 23:07
Cool yeah will do some experimenting 🙂

**jochembrouwer** 23:14
Side-note, seems that the auto-deploy of the spec pages doesn't work currently https://github.com/ethereum/execution-apis/actions/runs/12901090915

**tersec** 23:56
Seems reasonable

**tersec** 23:56
Those codes should identify the software-as-such


### 2025-01-28

**jochembrouwer** 03:01
A small note regarding the output validation: the order of the access list entries should not matter (in the JSON) 🙂 (Hope I interpreted this diff correctly 🙂 )
https://hive.pectra-devnet-5.ethpandaops.io/suite.html?suiteid=1738016875-368618476121dd34f68670d0d5da257f.json&suitename=rpc-compat#test-22
[attachment: image.png]

**jochembrouwer** 03:17
The JSON check seems to be rather strict:
`diffStatus, diffText := jsondiff.Compare([]byte(resp), []byte(expectedData), opts)`

Where `jsondiff` = `"github.com/nsf/jsondiff"`. I think in this case, the order of the access list storage items is optional. (But no obvious way to program this, otherwise I'd have created a PR 🙂 )

**pnowosie** 14:40
Before I noticed your message I've already opened an issue in the hive repo regarding storage keys ordering.
https://github.com/ethereum/hive/issues/1231


### 2025-01-29

**robocopsgonemad** 20:49
hmmmm docusaurus. very popular. we use it for Besu too!


### 2025-02-03

**robocopsgonemad** 13:56
reminder: RPC breakout session in 60 mins

**robocopsgonemad** 13:57
agenda: https://github.com/ethereum/pm/issues/1261
zoom:  https://us02web.zoom.us/j/82493935220?pwd=wSMSN54Tozw2nB6zrHt5OViZPHmaQM.1

**lightclient** 14:28
🔥

**robocopsgonemad** 16:08
re: the confusion on infura docs

**robocopsgonemad** 16:08
it's actually the correct link, but the branding is for "metamask services"

**robocopsgonemad** 16:09
i have shared teh confusion with my corporate overlords

**robocopsgonemad** 16:15
Error Codes: use of and interest in error codes is not universal, and today we spec them only when necessary. Improvements to error code specs will be per-rpc-call and not universal across the entire suire of RPCs.

Don't assert on error messages! If more precision is needed, specs may combine an error code with sub-codes for situations that require it, via a generic data field in the error response.

TODO: collect list of libraries/frameworks/test suits that may be asserting on messages, and involve them in the process to adapt to the coming updated specs that will fix this.

Conventions- some situations are not errors, but rather vaguely defined conventions like returning null on an empty search, when an empty list could also be plausible. This likely warrants documentation, but current means of specifying it are sufficient.

**robocopsgonemad** 16:17
Data Fields: collecting mis-alignments across clients should be evident via rpc-compat test failures. There are likely a handful of situations where tests have clien-specific assertions to cater to these, and they should be collected and considered for either grandfathering in, or retroactive revision in each client. No strong opinion on the call.

**robocopsgonemad** 16:18
Vertical Spike: introducing `eth_fillTransaction` and deprecating `eth_sendTransaction` discussion ongoing and to be continued

**robocopsgonemad** 16:19
PSA: keep an eye out for prbot preventing merges, and raise to Pooja

**parithosh** 16:19
Would it also be prudent to advertise these calls to the community in the future? Or perhaps something like the mev-boost community call series can be a thing? 

I'm mainly asking as there has been a ton of feedback from RPC providers requesting for some place to air grievances or atleast bring up issues they've noticed. We could also just use it as a session at devcon if in person is better for the format.

**robocopsgonemad** 16:19
absolutely, we had Infura staff on this one.

**jochembrouwer** 17:10
I think getting more people on the call, especially from the community side, is a very important action point 🙂 We'd need user feedback on the spec also 😄

**poojaranjan** 19:15
**RPC Standards Call 0**
https://www.youtube.com/watch?v=uRVG6wkiyqs


### 2025-02-05

**robocopsgonemad** 12:57
thanks Pooja! can we get the next one on the calendar please?  
https://github.com/ethereum/pm/issues/1276


### 2025-02-11

**.fjl** 11:36
hi guys, just a quick heads-up: I have updated the rpc-compat tests for devnet-6 spec compliance (new system call addresses, etc.)

**.fjl** 11:37
Also have added some more tests for `eth_getBlockByNumber` with block requests at block heights with different forks. This is supposed to check for client errors where fields from a future fork are returned before the fork activates.


### 2025-02-15

**tersec** 01:10
https://github.com/ethereum/execution-apis/pull/628 cc <@&688101493978562687>

**funnygiulio** 11:25
I dont think we have that yet

**funnygiulio** 11:25
+ why should it be non-optional?

**funnygiulio** 11:26
+getBlobsV1 does not really necessairly decrease bandwidth nor allow for an increase in blob count (worst case stays the same)

**tersec** 11:51
then this should be surfaced in blob discussions

**tersec** 11:56
well, the PR articulates why (and the TOCTOU issues is real, it's really difficult to use optional endpoints in a reliable way except just trying them, which, ok, that's what Nimbus will do).

But if it's not useful for blob count, not necessarily by you, just in general; right now I've repeatedly been told that, oh, it's fine because getBlobs. So is this documented somewhere?

**funnygiulio** 12:29
Not sure who told you but if your EL does not have well connected peers (worst case), it might not have blobs in the txpool and thus make it innefective

**funnygiulio** 13:00
+ the public blob pool is empty nowadays so I am really unsure if there is any benefit for solo-staker or people not providing mevboost services

**ajsutton** 20:13
What evidence is there that the public blob pool is empty? I know at least OP mainnet blobs are sent to the public mempool and I’ve not heard of any chain operator using private mempools to submit blobs. 
The data I have seen posted previously suggested the hit rate for blobs via getBlobsV1 was quite good and it did show reductions in bandwidth.

**ajsutton** 20:14
If a validators node is not well connected they are not going to be effective regardless of blob count and need to fix that.


### 2025-02-16

**funnygiulio** 01:46
Still quite unclear how that increases blob count or how that makes the worst case better

**ajsutton** 04:08
As I understand it the key limitation for blobs currently is for solo stakers being able to publish a locally produced block and its blobs in time. If they’re late publishing the blobs the block with be orphaned. 
If the blobs are available to other nodes via the EL mempool already the solo staker, having used their own local mempool to create the block, will very likely not be impacted by their upload bandwidth limits slowing down blob publication because the blobs are already widely available.

**funnygiulio** 09:31
They would still be tho

**ajsutton** 09:55
Would still be what? They may still be slow publishing the blobs but it wouldn’t matter because they are already available via the mempool.

**funnygiulio** 10:03
Yeah what I am saying is that those blobs are not neccasairly in everyone blob pool

**funnygiulio** 10:04
It is just very loosely scaling and tbf gains are not even that high from the optimization

**m.kalinin** 12:14
ELs not yet supporting blobs retrieval from the mempool can return empty array as a default implementation of `getBlobsV1`

**funnygiulio** 15:05
in any case I think it is late now to include it by pectra

**tersec** 15:31
I'm ok with indicating Fusaka somehow

**funnygiulio** 15:47
indicate fusaka then

**tersec** 17:29
ok, done. I wasn't sure the best way to phrase it, open to suggestions in general, since there's no "Osaka" page to yet create an update list of changes, or really mention of Osaka in any way

**tersec** 22:07
alright, changed that PR as-is back to Pectra nonoptional. If we want to go for Fusaka-nonoptional, that can wait longer, so less concerned re that PR. But, the TOCTOU thing is really problematic to the point where if at all possible I do not want Nimbus to depend on capabilities-probing

**funnygiulio** 22:11
I just think it is a bit late to voice this

**funnygiulio** 22:12
But we will get it done asap

**tersec** 22:15
I mean, I'd be happy with this even personally

**tersec** 22:15
CLs already have to handle empty-response case

**tersec** 22:16
the point really is to have the existence of the endpoint itself not be in question

**tersec** 22:16
I agree it's late for a "full" implementation

**tersec** 22:17
(including testing, etc)

**funnygiulio** 22:29
Its late for anything


### 2025-02-17

**robocopsgonemad** 14:00
RPC Standards call #1 in 60 minutes!
Agenda: **Empty, lets fill it up!** https://github.com/ethereum/pm/issues/1276
Zoom: Join Zoom Meeting https://us02web.zoom.us/j/82493935220?pwd=wSMSN54Tozw2nB6zrHt5OViZPHmaQM.1


### 2025-02-18

**killari.** 09:11
Hey, as type 4 transactions are being added. There's currently no way to simulate them without knowing the right signatures (which is impossible if you don't hold the right keys). Methods `eth_call`, `eth_estimateGas`, `eth_simulateV1` and some tracing methods would need a way for that.

What do you think about adding `authority` field to `authorizationList` elements as follows:
```
"authorizationList": [
  {
    "chainId": "0x1a5887710",
    "address": "0xb87f956451c68a700e5d70d8f3f6856cbf7614c5",
    "nonce": "0x0",
    "authority": "0x...."
  }
]
```
If you add this field, then you don't need to add fields `y_parity`, `r` and `s`, as that address would be used and the signature check is skipped. However if you add all:
```
"authorizationList": [
  {
    "chainId": "0x1a5887710",
    "address": "0xb87f956451c68a700e5d70d8f3f6856cbf7614c5",
    "nonce": "0x0",
    "authority": "0x....",
    "r": ...,
    "s": ...,
    "y_parity": ...
  }
]
```
Then I feel signature should be checked and compared to the authority field. If the authority fields address does not match, it should be an error

**mpaulucci** 15:13
Also have added some more tests for `eth


### 2025-03-14

**robocopsgonemad** 15:38
yo!

**robocopsgonemad** 15:38
lets talk about RPC standards next monday!

**robocopsgonemad** 15:38
https://github.com/ethereum/pm/issues/1382

**robocopsgonemad** 15:38
Agenda is TBD, everyone pile in!

**robocopsgonemad** 15:43
now I coulda swore there was an issue or a PR asking to standardize all numbers as decimal integers, and reserve hex for binary data.

**robocopsgonemad** 15:44
Can't find it, so maybe i hallucinated it....

**jgm** 15:47
Quoted decimal integers, yes?  Otherwise large numbers will be mangled.

**robocopsgonemad** 15:48
yes!


### 2025-03-17

**macfarla** 05:20
minor PR to make example blockResult match the spec (remove totalDifficulty) https://github.com/ethereum/execution-apis/pull/637

**robocopsgonemad** 12:23
RPC Standards Call #2 in 2 hours 40 mins.
Agenda: https://github.com/ethereum/pm/issues/1382
Zoom: https://us02web.zoom.us/j/82493935220?pwd=wSMSN54Tozw2nB6zrHt5OViZPHmaQM.1

**robocopsgonemad** 14:56
call starts in 5!

**kclowes** 15:47
As discussed on the call, this is the EIP I was thinking of: https://github.com/ethereum/EIPs/blob/master/EIPS/eip-1474.md it looks fairly stale, but may be worth resurrecting. I know there is also this reference which may be a better place to make PRs if there are more eyes there? https://ethereum.github.io/execution-apis/

**lightclient** 16:02
right we've move to `ethereum/execution-apis` for the rpc specs - would definitely send PRs there

**s1na** 16:05
The PRs on `ethereum/execution-apis` are not getting a lot of love. I do think substantial changes to the API specs would benefit from the EIP format.

**s1na** 16:07
Plus execution-apis has no good way to convey semantics. This is why for eth_simulateV1 we had to add a md doc to express a lot of nuances
https://github.com/ethereum/execution-apis/pull/484/files#diff-1e4727bbfb75c5cc85054abbf972a1cd472e9e512a9d8bbc8152210a0062182b

**lightclient** 16:10
EIP PRs also aren't getting a lot of love 😅  I really dont think EIP format makes sense for APIs because they change and once you start layering the changes on, it's difficult to tell what the latest state is. That's why we've moved to specs-style definition with consensus-specs, execution-specs, execution-apis, etc. 

I think the execution-apis repo can definitely use love, but im not sure how we can better specify complex rpcs like eth_simulate without some executable spec.

**s1na** 16:20
Hah need more love to go around. So taking the engine API as an example, in the paris version there was quite a lot of semantics documentation. In following forks it is more barebone, mostly adding fields. I think a similar model can make sense where an initial document outlines the rationale and semantics and after that the specs-style definition is kept up-to-date. It is after all something that clients have to agree on, unlike say something like a flag.

**kclowes** 17:28
Are you suggesting maintaining an EIP-style repo and the current spec definition once things have been agreed on?

**s1na** 17:35
I don't think another repo people have to watch out for is productive. I am suggesting an EIP for substantial new methods with rationale and semantics to reach consensus between clients and formalizing it in openrpc for future changes. It is not every day that we add a new method outside the scope of a consensus change.

**poojaranjan** 18:56
**RPC Standards Call 2**
https://www.youtube.com/watch?v=WcFNYCEDHqs


### 2025-03-21

**yerke0825** 06:21
Hi! Recently in Nethermind we faced an [issue](https://github.com/NethermindEth/nethermind/issues/8316):
when not specifying "gasPrice" in params then by default it is 20GWei in Nethermind which caused the above issue. In geth it is 0 by default. We are thinking while sending transactions we should default to something that eth_gasPrice returns, the most correct behaviour of eth_estimateGas would be something closer to real on chain current prices so eth_gasPrice. What do you think?


### 2025-03-26

**lukaszrozmej** 08:28
we got a report about abusing eth_getProofs, we will be including storage key de-duplication and a hard limit on them. What do you think should be cross-client limit?


### 2025-03-31

**robocopsgonemad** 14:50
RPC call in 10 mins!

**robocopsgonemad** 14:50
Agenda: https://github.com/ethereum/pm/issues/1413

**robocopsgonemad** 14:50
Zoom: Join Zoom Meeting https://us02web.zoom.us/j/82493935220?pwd=wSMSN54Tozw2nB6zrHt5OViZPHmaQM.1


### 2025-04-03

**robocopsgonemad** 17:52
Next actions from the last meeting:

- determine how widly the problem of Null vs. Not Found is across the spec.
- make totalDifficulty optional, so that it can remain for pre-merge blocks, but may be omitted in post-merge blocks.

@here we could also use attendence from anyone with committer permissions on https://github.com/ethereum/execution-apis/pulls


### 2025-04-04

**macfarla** 00:50
follow up on 0x empty for storage slot key - further investigation reveals that 

* `0x` empty is used for the storage root, so it does have meaning in this context to have 0x as a key.
* usage of leading zeros is commonplace for storage slots

Closed PR https://github.com/ethereum/execution-apis/pull/641

however - maybe something of this context should be added to the spec itself for clarification
https://github.com/ethereum/execution-apis/commit/28e82b4c13a3c82b09703cf968a5c87e29f7612c

> Note the slot parameter of eth_getStorageAt had to be relaxed to bytesMax32, since the
> new uint256 pattern disallows leading zero, but usage of leading zero is commonplace
> for storage slots.


### 2025-04-07

**robocopsgonemad** 13:51
greetings all, I will be unable to run the RPC meeting next Monday, could someone else drive?


### 2025-04-14

**poojaranjan** 15:07
In absence of host (and an agenda), I've requested Keri &  team to share any update here and deleting the meeting from today's calendar. See all in 2 weeks.


### 2025-04-18

**shiziwen** 03:57
Hi, I have questions about the archive node? Is there any docs about the performance Test? such as the QPS, benchmark tests.


### 2025-04-21

**alleysira_81649** 03:25
Hi there, I'm currently exploring Ethereum RPC implementations and had a question regarding the `execution-apis` specification. I would like to know why `web3_methods` and `net_methods` are not included in the specs. I checked issues related to these two type of methods were closed  in 2021-05-19 by Alita Moore without explanation. Are these methods not standard APIs? But the docs in https://ethereum.org/en/developers/docs/apis/json-rpc/#json-rpc-methods list several `web3_` and `net_` methods. I would like to know the consideration here, thanks.


### 2025-04-30

**acolytec3** 18:39
Are we going to have a call in two weeks? I'm assuming this past Monday didn't happen because of the testing call that I think a lot were attending

**boma_naps** 19:20
This is the link to eth_simulate tg channel https://t.me/+Th3vqWSnIllhZTlh


### 2025-05-12

**robocopsgonemad** 01:12
RPC Standards call is a go for tomorrow!

**robocopsgonemad** 01:12
Agenda: https://github.com/ethereum/pm/issues/1529

**boma_naps** 10:44
Sorry I was thinking this was merged with eth_simulate call, if not so I need to redirect the devs I told about the merge

**boma_naps** 10:46
Hello <@403636673914863626> the call is back independently 🥲

**robocopsgonemad** 13:35
is anyone who is a maintainer on the `execution-apis`repo going to be attending today?

**jochembrouwer** 15:06
Is there a zoom? Or is no one here? 😅

**jochembrouwer** 15:09
https://us02web.zoom.us/j/82493935220?pwd=wSMSN54Tozw2nB6zrHt5OViZPHmaQM.1

**.fjl** 15:45
damn, I missed this one again

**.fjl** 15:45
so sorry

**lightclient** 21:51
i listened to some of the recording, sorry i didn't make it either. there is clearly demand to revamp the execution-apis and i for one am very interested and excited in having some other step up into a maintainer role!

reposting what i posted elsewhere, but unfortunately the execution-apis repo hasn't been my highest priority for the last year or so. i've tried in the past to find someone to elevate to maintainer status as i have not been as active on the repo as the repo needs, but have not found anyone to do this.

there is definitely more work here than just merging the PRs, there are several moving pieces, e.g. hive, rpctestgen, the spec frontend, and engaging client teams. i think to do this right it is at least a part time job, at least in the beginning.

anyone interested in stepping into this role, feel free to dm and we can chat. 

i think prio #1 for the repo is to get the website moved over to docusaurus since the current version doesn't work well and can't really be tested locally

**lightclient** 21:52
there is also a contributing guide linked in the readme: https://github.com/ethereum/execution-apis/blob/main/docs/making-changes.md

**lightclient** 21:53
issue about docusaurus migration: https://github.com/ethereum/execution-apis/issues/431


### 2025-05-13

**robocopsgonemad** 19:21
do any client teams generate types from openrpc.json in the execution-api repo, or are interested in doing so?

**robocopsgonemad** 19:21
go, rust, and ts are supported.

**ryangoree** 19:21
Yes! I did a while back, but there were some errors, including repeated types in the output, so for now I'm not using them.

**ryangoree** 19:22
https://github.com/delvtech/drift/tree/main/packages/drift/src/ethereum

**robocopsgonemad** 19:22
interesting. java isn't supported, but it would be worth adding if other clients are using the stubs.

**robocopsgonemad** 19:23
i assumed you were using this https://github.com/open-rpc/typings to generate stubs?

**ryangoree** 19:24
Looks like I might have been using an outdated version: `npx open-rpc-typings -d "$temp_schema_out_path" --output-ts "$temp_out_dir" --name-ts "$ts_out_basename"`

**ryangoree** 19:24
Notice `open-rpc-typings` isn't scoped as it is in the readme of open-rpc/typings.

**ryangoree** 19:35
I'll try again tonight with all updated dependencies and report back 👍


### 2025-05-14

**jochembrouwer** 22:24
Hey all, at the research call today the point was brought up about the importance of RPC and running local nodes (thanks <@301186049323958275>). I think this also somewhat highlights that we should put much more love into creating and maintaing the RPC spec. Just wanted to note that here. I will also try to put more time in this to get the spec ready at "basis" level and ensure the test suite covers this.


### 2025-05-15

**ryangoree** 14:45
I was actually using the right version. The output however does include repeated types and spaces in symbol names so some post-processing is needed currently to get valid types.


### 2025-05-22

**zcstarr** 15:36
👋 Hey Zane here from Open-RPC helping with error standardization in conjunction <@809723543923064845>  from Chainlink on Error codes. 

<@809723543923064845> is looking for feedback on standardizing the error codes he has an issue in the execution-apis repo  to comment on as well as a couple PRs up. 

Execution-APIs issue:
https://github.com/ethereum/execution-apis/issues/658


Standardized Code Proposal:
https://github.com/user-attachments/files/20363196/ENG-ERC_.Standardized.JSON-RPC.Error.Codes.and.Messages-210525-082426.pdf
PR for execution Apis:
https://github.com/ethereum/execution-apis/pull/650
PR for rpctestgen:
https://github.com/lightclient/rpctestgen/pull/42

OpenRPC
https://open-rpc.org
OpenRPC Error groups Extension
https://github.com/open-rpc/tools/tree/main/packages/extensions/src/x-error-groups
OpenRPC - New Repo
https://github.com/open-rpc/tools
OpenRPC- Generator
https://github.com/open-rpc/generator

**robocopsgonemad** 15:37
huge! thanks for showing up here

**smimz** 15:38
Thank you Zane, Would really appreciate some feedback from Clients on this. We have already done some Prototyping & validations, just need to settle on the error codes grouping based on feedback, this is going to help the community massively

**zcstarr** 15:40
Hey <@827653956955406406> that was a nice PR for the docusaurus, but actually we don't recommend you use that plugin, but instead bump to the generator 2.x.x which should be able to be run locally or you can attempt to migrate the one from metamask, it's not in great shape, and we don't have access to update it to make into good shape. It was in better shape than the generator one , but is now behind the new 2.x.x version which is still gatsby but modern deps up and down. 

If you stay on the open-rpc/generator package we'll be able to maintain it and add updates especially since the mono repo overhaul we did and ecosystem update.

**robocopsgonemad** 16:02
<@403636673914863626> ^^^

**zcstarr** 16:18
<@403636673914863626> I wrote a quick issue about it here https://github.com/ethereum/execution-apis/issues/660 sorry I missed the pr discussion on it earlier

**acolytec3** 16:31
I'll take a look at it and see what it will take to switch again, since we just merged the docusaurus one 😕

**acolytec3** 19:38
Seems like it's pretty painless to update - https://github.com/acolytec3/execution-apis/pull/2

**zcstarr** 21:40
🤞  I tried to keep the execution-api's repo in mind when updating it(tested it a few months ago), looks like the minimal set of required changes to me

**zcstarr** 21:40
thanks for tire kicking the changes for v2 generator 😄

**acolytec3** 23:43
Yeah, it builds and loads fine. will get some input from others whether it's okay as is or is they want some tweaks to how the layout looks


### 2025-05-26

**robocopsgonemad** 14:03
RPC Call in 1 hour:  https://github.com/ethereum/pm/issues/1544

**zcstarr** 15:00
link ?

**robocopsgonemad** 15:02
https://us02web.zoom.us/j/82493935220?pwd=wSMSN54Tozw2nB6zrHt5OViZPHmaQM.1

**robocopsgonemad** 15:02
hmmmm it's not on the ethereum calendar is it

**acolytec3** 15:06
I won't be able to attend today due to a conflicting call.  Will continue my work on the execution-apis repo stuff async


### 2025-05-27

**poojaranjan** 10:43
When I didn’t see a meeting on the calendar, I assumed it was skipped due to Memorial Day — but it now looks like it was an error. 
Apologies for my absence. I’m glad the meeting was recorded — I’ve just uploaded it here: https://youtu.be/iZx1yYjIPfI
 Sincere apologies for the inconvenience!

**chanderprakash20** 11:35
<@642887713246150666> could share the meeting calender of all ethereum meeting that happens for core dev and Researcher I did not find it please share with where I can join each meet and give valulable contribution to ethereum

**poojaranjan** 11:37
https://calendar.google.com/calendar/u/0?cid=Y191cGFvZm9uZzhtZ3JtcmtlZ243aWM3aGs1c0Bncm91cC5jYWxlbmRhci5nb29nbGUuY29t

**chanderprakash20** 11:43
but there no rpc meeting into it and means lots meeting links it does not have ?

**poojaranjan** 12:06
It looks like the bot missed trggering the calendar update for the last meeting and the meeting wasn't updated. We hope it to be resolved and it will be added with the next agenda.


### 2025-05-28

**s1na** 14:57
Request: It will be very nice is to have different agenda items marked on the YT video for easy search

**poojaranjan** 15:01
Thanks for the feedback. I'll share it with the team.

**acolytec3** 18:07
<@489914064919855114> I listened to the recording of the call and you mentioned something about the generator tool supporting markdown files in the gatsby template so I was going to play around with this in my local branch with the generator v2.  Is there any guidance on where to put markdown files so they picked up by gatsby and rendered in the docs or is that additional code that would need to be added to the generator code base to make this happen?


### 2025-05-30

**zcstarr** 02:46
<@403636673914863626> it should, I tried just putting together a quick example, but then it didn't work, I might have broken something when I did the major version upgrade on some of the deps, in the gatsby theme.  Let me play with it and I'll try and get back to you soonish to unblock you, early next week at the latest 😄

**acolytec3** 10:35
ok, i haven't found anything obvious that worked.  The robots and I managed to put together a set of hacks that made it work but required me injecting some additions to the gatsby configurations prior to running the `generate-clients` script that aren't pretty to say the least


### 2025-06-02

**.fjl** 14:50
I have merged `eth_simulateV1` to execution-apis and have also added the generated tests.

**.fjl** 14:50
I decided to do this since the effort to add it has been such a long one, and we just need to ship it.

**.fjl** 14:51
There are some failing tests in clients, as discussed on the last eth_simulate call, but it should be possible to resolve them

**.fjl** 14:52
If you think a specific test is wrong, please yell here and we can adapt it.


### 2025-06-03

**robocopsgonemad** 20:52
uhhhhh link to the pr? i'm not seeing it in `execution-apis` repo


### 2025-06-04

**.fjl** 13:28
https://github.com/ethereum/execution-apis/pull/484

**.fjl** 13:29
The tests I just pushed afterwards, couldn't update the PR because the branch was on an org account


### 2025-06-05

**zcstarr** 03:16
<@403636673914863626> did eventually find the bug, there was an issue with the open-rpc-gatsby-theme code, originally you're able to just add md or mdx files to src/docs directory in the generated codebase.  Then you add a menu link to it in the config and it would showed up in the sidebar. 

I have PR up that I believe will fix it , probably land tomorrow 🙂 
https://github.com/open-rpc/generator/pull/731

For more context, the OpenRPC team has been talking and we think we'll commit to doing a documentation generation overhaul to our upcoming roadmap for the year. 

We are going to target having docusaurus as a base again and  styling to be more in line with something like https://mintlify.com  docs. 

If you have any feedback or thoughts on things you'd like to see in that overhaul feel free to shoot me a DM 🙂

**acolytec3** 03:44
Great, will take a look once the new release is published!


### 2025-06-07

**trent_vanepps** 16:10
https://x.com/sam_battenally/status/1930230621605113912


### 2025-06-08

**smoothbot** 15:12
This is being added to reth btw 
https://x.com/gakonst/status/1930998691806232841?s=46

**smoothbot** 15:12
Where can I catch up on the rpc calls?

**acolytec3** 17:36
https://github.com/ethereum/pm/issues/1560


### 2025-06-09

**smoothbot** 04:25
Great, thanks

**zcstarr** 15:01
call link?

**zcstarr** 15:07
is this the link Join Zoom Meeting
https://us02web.zoom.us/j/82493935220?pwd=wSMSN54Tozw2nB6zrHt5OViZPHmaQM.1 ? nabbed it from the calendar

**boma_naps** 15:10
Hello <@827653956955406406> <@403636673914863626> are you guys joining

**mariusvanderwijden** 15:10
I think today the call will be skipped

**robocopsgonemad** 15:13
I’m on the way,


### 2025-06-10

**acolytec3** 12:33
Did the call happen in any form yesterday?  Any notes?  Sorry I couldn't attend this week.  Had a scheduling conflict

**boma_naps** 12:37
I've been checking through the bot, and I think it didn’t pick up the meeting summary. I also can't find the video. So, if it’s not too much to ask, did anyone record the call yesterday, or did anyone’s AI note-taker join the session? Or maybe someone jotted down some notes? I’m trying to go through some of the things we discussed, but I’m not sure I have everything off head.

**boma_naps** 12:39
Yes it did but I can’t find the meeting summary or video

**boma_naps** 13:30
https://us02web.zoom.us/rec/share/KdR00ZR9mdsdP10GAs91n2htY82tzZsALEaTbwuycsDIivKqFiuvsqcRDoPdLvjh.SjNQrdfiZOeGF4nW

**boma_naps** 13:31
Passcode: W2pb*+f2
<@724890246399000576> to the rescue thank you 🙏


### 2025-06-11

**acolytec3** 11:21
just listening to the call now.  My PR (against my own repo - not against main execution-apis repo at present) isn't 100% done but it adds the necessary hacks to allow v2 of the generator to build and imports any markdown

**acolytec3** 11:22
still have a few improvements to make but it ought to be close to ready to merge

**boma_naps** 19:02
Hello, so I did run <@403636673914863626> ’s PR and these are the comparison results. Although the Docusaurus version looks a lot nicer from a UI perspective (just my opinion though), since <@403636673914863626> isn’t completely done with the v2 migration, there’s still some room to tweak it a little bit. Maybe when this PR gets finalized/merged, I can replicate the namespace modification I previously did for Docusaurus to Gatsby.
First image is docusaurus and the second image is gatsby
[attachment: Screenshot_2025-06-11_at_19.15.51.png]
[attachment: Screenshot_2025-06-11_at_15.05.25.png]


### 2025-06-12

**acolytec3** 00:47
I will try and get the CI working and then it should be ready to merge. I'm not touching the style at all and just added build scripts to copy any markdown to the Gatsby build and then update the config to adjust the links on the sidebar. I also much prefer the docusaurus visuals but didn't want to invest energy in that on this PR

**boma_naps** 01:00
Thanks for the update! Really appreciate you getting the CI sorted and all the work you’ve done so far ❤️. Once this PR lands, I’m happy to help port over any useful changes from the previous Docusaurus work, like the namespace tweaks and potential UI improvements. Let me know if there’s anything I can help test or review in the meantime!


### 2025-06-13

**boma_naps** 13:36
Hello <@489914064919855114> and <@809723543923064845> I left you a DM in regards to JSON-RPC error codes


### 2025-06-15

**acolytec3** 21:11
Have been having trouble getting it to deploy to GitHub pages with my revised ci job so will keep working on it tomorrow.


### 2025-06-18

**acolytec3** 02:39
Finally got CI deployment working.  Will merge in the latest changes and draft a new PR against master on the docs and then we can go from there

**boma_naps** 05:10
Awesome 🤩

**acolytec3** 15:19
https://github.com/ethereum/execution-apis/pull/667

**acolytec3** 15:21
I don't see an issue for the next JSON-RPC standards call yet so we can at least look at it here.  <@962726279336046633> <@543900561460822016> <@300026497274478592> <@489914064919855114>  ^^

**lightclient** 16:08
i have a conflict during the rpc call this week unfortunately

**boma_naps** 16:42
We don’t have till next week Monday, it’s usually bi weekly

**lightclient** 16:43
sorry next week is what i meant, this coming one

**boma_naps** 16:46
Oh okay


### 2025-06-19

**thnhnv** 01:30
Re this, we recently polished it into an EIP ([EIP-7966](https://github.com/ethereum/EIPs/pull/9890)). Keen to get more comments and discussion on this.

**smoothbot** 11:40
And thanks for the review on this <@962726279336046633> 🙏


### 2025-06-22

**robocopsgonemad** 13:01
RPC call tomorrow:  https://github.com/ethereum/pm/issues/1585


### 2025-06-23

**sky.cactus** 12:28
<@543900561460822016> https://github.com/ethereum/execution-apis/actions/runs/15736706956/job/44351275429?pr=667
I think this failed on the PR *after* we merged `eth_simulateV1` when the next person submitted a PR.  This suggests that the `lint-and-check` job is running against `main` rather than the PR that triggered the run, so it will always fail on the next PR after a merge that introduced a bug.
cc <@137094067015122944> <@962726279336046633>

**sky.cactus** 12:28
This is my suspicion from the symptoms, though I glanced at the CI job and didn't see any obvious mistakes like this.

**sky.cactus** 12:30
CI job: <https://github.com/ethereum/execution-apis/blob/main/.github/workflows/test.yaml>

**sky.cactus** 12:31
The error is an accurate error (it should be complaining as it is), what is surprising is that it was totally happy to let us merge `eth_simulateV1` and then when some unfortunate dev came along after us trying to suggest a completely unrelated change their PR failed.

**killari.** 12:43
<https://github.com/ethereum/execution-apis/pull/670>

**killari.** 12:43
added a non-tested fix

**thnhnv** 14:32
Hi, can I get access to the Zoom link?

**boma_naps** 15:02
https://www.google.com/url?q=https://us02web.zoom.us/j/82493935220?pwd%3DwSMSN54Tozw2nB6zrHt5OViZPHmaQM.1&sa=D&source=calendar&usd=2&usg=AOvVaw0a00S6vCdNHf9vzYjfHtn9

**thnhnv** 16:04
Thank you for letting me talk today regarding this newly proposed EIP. We would love to get more comments from the community, node implementers, wallet and library maintainers. Also added the slides (cc <@827653956955406406>).
[attachment: EIP-7966__eth_sendRawTransactionSync.pdf]

**acolytec3** 17:25
OpenRPC generator v2 PR

**kclowes** 19:49
Is there a recording from this morning? I couldn't make the call


### 2025-06-24

**boma_naps** 20:05
https://youtu.be/4Z_2QQfPnbA?si=jLAvQ67UJE453tMm


### 2025-06-26

**boma_naps** 11:07
Hello <@827653956955406406>  so I did looked into rpctestgen and the problem of spec-disconnected, client-biased test validation is already solved. The .io test files are validated directly against the OpenRPC spec for structural correctness, using a client-independent tool (cmd/speccheck), ensuring spec-conformant tests

**boma_naps** 11:10
The only thing I can see/ suggest is that we wire up cmd/spec heck to run automatically after test generation so we need to extend its features

**boma_naps** 11:10
I guess this is the reason we had this issue, we need to make it run immediately after the test generation

**boma_naps** 11:14
Either we have it in the CI which am not sure how the CI work flow currently works or as a pre-commit hook

**boma_naps** 11:15
But I think we should have it integrated directly into the test generation process for instant feedback(this makes most sense)

**robocopsgonemad** 16:13
great work! glad to hear it is present, just broken. I'll add that as a discussion point for next meeting - in my opinion, having the speccheck run as early as possible AND as part of CI would be ideal.

**boma_naps** 16:16
Alright


### 2025-07-06

**robocopsgonemad** 21:36
Agenda for call tomorrow:  https://github.com/ethereum/pm/issues/1605


### 2025-07-08

**robocopsgonemad** 19:35
per our last call, both claude and I have searched through ethereum/pm issues and comments to see if the matter of timestamps in log receipts had been addressed, but didn't find anything.


### 2025-07-15

**robocopsgonemad** 17:21
folks, I will not be available next Monday for our regularly scheduled call. will need someone else to drive it, or skip this week.


### 2025-07-18

**boma_naps** 08:36
Sure, I can take the wheel if there's anything we’d like to discuss. Happy to step in!

**acolytec3** 14:27
Beat me to it, but will be on for sure.  Can report on some of the work/research with speccheck that <@543900561460822016> and I have done

**boma_naps** 19:10
Let me create create an agenda for it then

**boma_naps** 19:11
Yeah, I saw the schema update pr

**boma_naps** 22:17
Agenda for Monday’s Call: https://github.com/ethereum/pm/issues/1630


### 2025-07-21

**boma_naps** 14:57
Call link: https://www.google.com/url?q=https://us02web.zoom.us/j/82493935220?pwd%3DwSMSN54Tozw2nB6zrHt5OViZPHmaQM.1&sa=D&source=calendar&usd=2&usg=AOvVaw0a00S6vCdNHf9vzYjfHtn9

**acolytec3** 15:02
Be on shortly

**boma_naps** 15:02
Hello <@403636673914863626> <@489914064919855114> are you guys joining

**acolytec3** 15:06
Trying to get in

**zcstarr** 15:07
https://us02web.zoom.us/j/82493935220?pwd=wSMSN54Tozw2nB6zrHt5OViZPHmaQM.1#success

**zcstarr** 15:08
I had a weirid iisisue wih teh copy pasta of the link earlier as well

**boma_naps** 15:35
https://elderly-manuscript-f50.notion.site/Project-Plan-rpc-request-validator-21b04bf8b9ac80d0acdff1af9f92ef29

**boma_naps** 15:36
I can’t send you a Dm


### 2025-07-22

**poojaranjan** 11:22
Recording
https://youtu.be/7Roclxym6VM


### 2025-07-29

**killari.** 06:16
Hey, could this be merged? <https://github.com/ethereum/execution-apis/pull/681> should be easy one as its mostly code removal refactor

**mrdicekel** 06:52
Hey

**boma_naps** 07:26
Best tag would be <@543900561460822016>

**killari.** 07:40
yeah, he seem to be out of office


### 2025-07-30

**eth_pooly** 23:04
<@137094067015122944> watch out

**eth_pooly** 23:04
***ALL DM AND FAKE INVITE TICKET IS SCAM**


### 2025-07-31

**acolytec3** 19:20
<@489914064919855114> <@504282618372554752> <@962726279336046633> https://github.com/ethereum/execution-apis/pull/683  Here's another docs related update that could use a review


### 2025-08-03

**boma_naps** 20:48
Hello everyone, how are you all doing?
I'm about to create an issue for tomorrow’s call, but I need to be sure, do we have any needs, pending discussions, or anything we’d love to bring to our attention? Maybe pending PRs, EIPs related to the Execution API, or anything else?

**boma_naps** 20:48
<@403636673914863626> <@504282618372554752> <@489914064919855114>


### 2025-08-04

**boma_naps** 08:53
Agenda for call today:

https://github.com/ethereum/pm/issues/1657
Am keeping it open just incase.

**acolytec3** 09:09
Nothing from me. Just waiting on final reviews of my latest docs PR

**boma_naps** 15:01
Okay, pinged <@504282618372554752> to some Pr also


### 2025-08-08

**nero_eth** 07:12
I was wondering, what is the behavior clients implement when it comes to debug_traceTransaction with the prestate tracer using diffMode False with regards to handling 2930 access lists.

<@465903001156976682> and me compared results from Reth and Erigon and found that Erigon (correctly?) excludes addresses and stroage keys that were on an 2930 Access Lists but were not actually touched by any transaction. Reth on the other hand includes those in the result of the prestate tracer.
Curious what other clients do?
<@360491619402776577> <@194432762315407360> <@300026497274478592> <@218935358878908416>

**mirgee** 07:36
Opened a tracking issue on reth: https://github.com/paradigmxyz/reth/issues/17761

**mirgee** 10:52
Another tracing-related issue on reth: https://github.com/paradigmxyz/reth/issues/17765

Do we agree on the expected behavior here?

**draganrakita** 22:49
prestate on oog on sload


### 2025-08-12

**pcaversaccio** 08:54
Hey I saw that you updated the JSON-RPC website; what sucks is that I cannot have a direct link to a specific method now, eg https://ethereum.github.io/execution-apis/api-documentation#eth_estimateGas. Direct links to a method is super valuable for sharing and also for docs. Would it be possible to add support for links directly to methods

**acolytec3** 12:20
^^ <@489914064919855114> this could be something to consider on the near term for the generator code. Not sure how hard that would be to add

**zcstarr** 14:40
<@840207942581747712> thanks for the feedback and <@403636673914863626> thanks for the ping. Tbh we're looking at an upcoming refactor of the docs to be more modern , which will have all the direct method link bells and whistles , as well as some other things to make it nicer.  We're looking at being able to replicate some of the functionality and flow of mintlify, so that would be including guides, method linkability , theming, and curl preview + the existing hit an rpc endpoint of your choosing support. We think that's what would have an imm. impact on the devex , speaking from the OpenRPC perspective. Are there other things you'd like to see happen with the docs as well?

**pcaversaccio** 14:47
sgtm - I think having some swagger integration for experimenting could be useful, similar to e.g. this: https://safe-transaction-mainnet.safe.global/


### 2025-08-13

**zcstarr** 15:50
Docs improvements


### 2025-08-14

**m.kalinin** 15:32
<@755590043632140352> can we engage Arbitrum into the `safe` block discussion please?

**potuz** 15:34
I can, but also probably I or <@363800010518822915> can represent them. cc  <@589001195444502528>

**potuz** 15:35
In short: Arbitrum will be happy to have fast confirmed block available by RPC cause we want to consume it for things like deposits and the such. But still need some longer safe block that does not rely on synchrony conditions on the chain for execution consumption. Perhaps that can be finalized anyway so it should be in principle fine

**m.kalinin** 15:35
the question is: if we switch `safe` head from [unrealized] justified block to fast confirmed block, will that break anything on their side?

**terencechain** 15:37
the concern is reorg

**m.kalinin** 15:37
> But still need some longer safe block that does not rely on synchrony conditions on the chain for execution consumption

I should say that justified block relies on synchrony conditions. Because in the case of asynchrony, a justified block can be reorged out, at least in theory, not sure if such reorg is allowed by the implementations

**terencechain** 15:38
but as a quick update, I've been testing arbitrum nitro node with prysm running safe head
not as a sequencer, but a node following a chian on mainnet (it's a bit useless testing)
the real testing is to run arbitrum sequencer with safe head that following a parent chain like holesky

**m.kalinin** 15:39
yeah, holesky would be a good test for the conf rule

**m.kalinin** 15:39
are there still many reorgs on holesky?

**potuz** 15:41
A good confirmation rule would not go back even in a chain that is reorgling a lot. The good test would be under asynchrony in which the confirmed block would go back. Anyway having said so I *think* Arbitrum no longer relies on "Safe" so it may not be an issue.

**m.kalinin** 15:49
> A good confirmation rule would not go back even in a chain that is reorgling a lot. 

I agree, however, synchrony is one of the assumptions of the fast confirmation rule. And if there is a reorg due to a period of asynchrony it can also affect a confirmed block. It should be quite rare event tho

**terencechain** 17:45
I think batch posting and delayed mesage consuming *by default uses safe head*. It's a parameter that can be configured to using latest or finalized.
https://github.com/OffchainLabs/nitro/blob/743a7807d11ea0aa24359915332e42f91c6c1059/arbnode/batch_poster.go#L1464-L1463
https://github.com/OffchainLabs/nitro/blob/58945f3688fa2e198eb4dc6ac15596ff3372c48b/arbnode/delayed_sequencer.go#L119-L118


### 2025-08-18

**kclowes** 14:40
I am not able to make the call today but will watch the recording later. I saw <@962726279336046633> pinged me on some PRs and hope to get to those this week. Let me know if there is anything else I should look at in addition


### 2025-08-19

**cindylooo** 09:11
Hello


### 2025-08-28

**mqlll** 14:23
Hey, I've been looking into how different clients (Geth, Besu, Erigon, and Reth) implement the eth_getLogs filter. While the blockHash property seems consistent (perhaps due to the details in EIP-234), the fromBlock and toBlock behavior is not, especially when they exceed the node's chain head.
Here's a breakdown of the responses I've observed:
- Geth: Returns an "invalid block range" error.
- Erigon: Returns an empty array ([]).
- Besu: Returns an empty array ([]).
- Reth: Replaces the condition with the node's chain head. I've raised an issue about this, but it still creates a discrepancy with Geth.
Furthermore, how clients handle cases where only toBlock or fromBlock is specified also varies significantly.
Issue https://github.com/ethereum/execution-apis/issues/534 attempted to address a part of it but hasn't seen progress. I'm wondering if updating the API spec would be the best way to tackle this. How much is the specification considered the source of truth for parameter validation? In case of the issue 534, how can we describe the result of a filter with a fromBlock > node's chain head from the spec ?
And finally, I opened https://github.com/ethereum/execution-apis/pull/693 to add blockHash into the Filter schema. Specifying the required fields could be a way to enforce consistent behavior (the fact that fromBlock and toBlock are optional leads to different behavior).


### 2025-09-01

**boma_naps** 09:29
Reminder: RPC Standard Call Today!

Hello everyone,

A friendly reminder that our RPC standard call is happening today. We have a few important topics to discuss, so your presence will be highly appreciated. https://github.com/ethereum/pm/issues/1709

**boma_naps** 09:30
Zoom link is on Ethereum calendar but here just incase-https://www.google.com/url?q=https://us02web.zoom.us/j/82493935220?pwd%3DwSMSN54Tozw2nB6zrHt5OViZPHmaQM.1&sa=D&source=calendar&usd=2&usg=AOvVaw0a00S6vCdNHf9vzYjfHtn9

**boma_naps** 15:15
Hello <@489914064919855114> and <@489914064919855114> will you guys be joining the call?


### 2025-09-04

**kclowes** 14:47
<@962726279336046633> do we have recordings for the last 2 calls available?

**boma_naps** 17:13
Yes, let me get the link from akash and drop it here


### 2025-09-08

**boma_naps** 10:58
https://us02web.zoom.us/rec/share/CcQPjDyogTo0A9mg9lDPrf9eQ6TG__KtH67MN1efxKczyQGCKmyIChv5AzpGm4ek.efM_DG8941m1JyBf 
Passcode: AK%$1jF3

**boma_naps** 10:58
August 18

**boma_naps** 11:00
RPC Standards #11 | September 01, 2025
https://us02web.zoom.us/rec/share/fisU605Bd_ylQGKqWpgI7vA3BW3AdOABQhDFPQtMByL7Z0iWkazoU4-OXIn12kVc.e5cBVNAKpA0KGHWO 
Passcode: !!4$@1yD


### 2025-09-14

**boma_naps** 13:16
Hi all, I’ve created the issue for tomorrow’s RPC Standards call: https://github.com/ethereum/pm/issues/1724

Agenda point: handling open PRs and issues especially stale ones and agreeing on a good structure to maintain them.

**boma_naps** 13:17
<@504282618372554752>


### 2025-09-23

**marekm3498** 16:29
I am reviewing rpc combat tests https://hive.ethpandaops.io/#/test/generic/1758596210-fdde7f4f76a8c6e76c567698d9d4bde5?testnumber=28, and I have questions/suggestions.

 Test: eth_estimateGas/estimate-successful-call 

Should we assume that clients return the same value in estimates, or is the test checking something else? As long as tx can be executed, it should be fine. The exact value for eth transfers makes sense, though

Test: eth_feeHistory/fee-history 
Can we add some precisions here? For context, please check the screen
[attachment: image.png]

**lightclient** 16:31
I think we can remove the estimate call test, or change the verification of it since i don't expect all clients to return the same estimate value

**lightclient** 16:31
for the fee history, adding some precision seems fine to me

**marekm3498** 16:32
Same, but estimate gas for Eth transfers it makes sense though (
eth_estimateGas/estimate-simple-transfer), we will fix it in NMC

**marekm3498** 16:34
<@543900561460822016> If we have estimateGas, we should test whether it was sufficient to execute the transaction without reverting. Those tests would be very useful, but checking the exact gas number doesn’t make sense.

**marekm3498** 16:37
<@543900561460822016> qq about eth_getLogs, tests complain that Nethermind doesn't return "blockTimestamp". I am wondering if we should add this field (probably yes). Have you been asked by users for this? I see that Geth, Reth returns it while Nethermind, Besu not

**s1na** 16:38
This has been a long requested feature: https://github.com/ethereum/execution-apis/issues/295

**marekm3498** 16:38
Thx, we will add it then! 🙂


### 2025-09-24

**s1na** 10:25
<@&836981603216654336> <@&688101493978562687> <@&652918665943056397> <@&1070471163219824730>  who would be a good point of contact for rpc-related issues from your team?

**mattsse** 10:26
me for reth

**__flcl** 10:27
Depends on api, just ping nethermind. If it's a DM, write to me I will find people

**yperbasis** 10:32
<@745384946310578317> for Erigon

**lu_pinto** 11:09
add me to the DM if you're opening one and I will find ppl as well

**.j8j** 11:18
Hi <@806184091690598420> <@259648573401071617>  I’ve submitted the engine get blob v1 fix, PTAL

**mattsse** 11:19
ah nice, I just created an issue for this after this was flagged in sherlock

**robocopsgonemad** 14:11
me for besu

**.fjl** 14:47
<@543900561460822016>  <@758579010027782144> actually we have a flag for tests which are supposed to be 'spec-only'

**.fjl** 14:47
for these tests, we should not expect the value to be exactly the same

**.fjl** 14:47
it should just match the type of the response from the spec

**.fjl** 14:48
unfortunately this is not implemented in the hive simulator so far, because it does not have access to the spec types

**marekm3498** 16:15
Test: eth_getBlockByNumber/get-block-london-fork

We do return totalDifficulty while we don't for post-merge blocks, I think it makes sense, and test complains about our behaviour here

cc: <@628018527470616606>

**.fjl** 17:04
I refilled the tests after removing TD in Geth

**.fjl** 17:05
We can't return TD anymore because we don't store it in the database

**.fjl** 17:05
The field has also been removed from the spec AFAIK

**kclowes** 17:06
Is there a reason we shouldn't make the check for TD optional?

**.fjl** 17:10
Yes. So first of all, we can't make it optional in tests because we'd have to rewrite the comparison logic in the tests to be type-aware (like if there is an optional field in an object in an array, we'd need to allow presence/absence of that field). But more importantly, we want the clients to be aligned for all APIs as much as possible.

**.fjl** 17:12
One could argue it doesn't hurt to have additional outputs in responses, but I feel it's important that we finally get to a state where all clients agree on outputs for all basic calls like getBlock etc.

**.fjl** 17:13
Once we reach that stage, we can carefully expand the scope of the API and evolve it together by adding more fields, more methods, etc.

**s1na** 17:18
Just linking the spec PR for td being remved: https://github.com/ethereum/execution-apis/pull/570

**kclowes** 17:32
All right, the issue convinced me since it has such widespread consensus to remove. I do find it counterintuitive though that the test is for the London fork where totalDifficulty was returned at that time. I was looking at fails last week, and I think Besu returns TD too, but has a stale PR [here](https://github.com/hyperledger/besu/pull/8430) to remove

**.fjl** 18:31
Something else entirely: I have a little proposal that we could discuss. I'd like to add an RPC endpoint that gives information about long-running tasks which are being performed on the node.

For Geth, after syncing the chain from the network, we have to perform some indexing in order to get the node into a fully functioning state. We may also need to convert the database to a newer version sometimes, or rebuild indexes after an upgrade. 

At this time, we have the `eth_syncing` endpoint, which returns `false` or an object containing arbitrary keys and values. If an object is returned from `eth_syncing`, the intended meaning is that the RPC endpoint may not be fully ready, so it shouldn't be used by load-balancers, for example. I always felt this interface is a bit limiting, since the output fields in `eth_syncing` are client-specific and thus can't really be interpreted.

In Geth we report some indexing progress through `eth_syncing`, but not for everything.  I'd be curious how other clients deal with this issue. 

For my proposal, I'd want to standardize on an endpoint like `eth_nodeStatus` or something similar, that returns a JSON array of ongoing maintenance tasks. While the details would need to be figured out, I'd say at minimum we want to know the name of each task, some indication of progress, perhaps even an estimate of the remaining time.

Ideally, there would be a way for the consumer of the method to know how each task impacts the readiness and/or performance of the API. Let me give an example: geth has an index for `getLogs` that takes some time to build. You can call `getLogs` even while the index is still being created, but it will fall back to unindexed search. For some users, the logs index being built does not impact API readiness status, since they may not be using `getLogs` much. Other users may want to take their node out of the load-balancer while the index is building.

**lukaszrozmej** 21:08
We might finally phase it out, but in theory we still support AuRa and Clique and we know some exotic networks use them, they still need total difficulty. We stopped serving it for blocks after the merge. Would be good for tests to be actually mindful of some nuances rather than blindly following Geth in those regards, especially when changes are basically retcons like with TD.


### 2025-09-25

**antonydenyer** 12:28
Bit of random one (apologies if this has already been discussed), additional info being added to eth_getTransactionReceipt does not appear to have been considered during the 7702 implementation. 

Theres no way to confirm with the node if an authorization(s) was successful/valid.  For a given transaction you need to get the receipt, then get the block with hydrated transactions, filter to your transaction, calculate the authority and get the users nonce at that point in time then see if it's valid. This assumes you know what you're doing (which you probably don't because what you want to do is check you've done something right!). Whilst not impossible it's rather a lot of faff! 

Does anyone know the reason why the "validity" was not returned as part of the receipt or in the hydrated block?

p.s for context https://x.com/_prestwich/status/1969144473977569558

**s1na** 15:17
Out of curosity, why is it important to know at the transaction level if a authorization succeeded? eth_getCode can tell you at the block level if account is delegated, or at least it can tell you the last authorization within the block

**lightclient** 15:59
I assume because do filters for receipts instead of polling for an update to the code?

**antonydenyer** 16:09
The other thing (bug admitedly) is most the RPCs aggressively cache get code, presumably because it never use to change

**lightclient** 16:12
interesting! i guess that makes sense


### 2025-09-26

**smimz** 15:27
Hello Folks <@962726279336046633> <@489914064919855114> <@827653956955406406> , 
Added a Readme file for making it easier for folks to review the Error codes standardization implementation [PR](https://github.com/ethereum/execution-apis/pull/650/files)
https://github.com/simsonraj/execution-apis/blob/527bb9af49ba12bbed37cc36d4cfe42048cd114e/src/extensions/README.md
please review when you get a chance and we can discuss more in the next RPC call

**.fjl** 18:39
But getCode takes a block parameter like all other state access. So providing a value for the block should give you an up-to-date value. If it is cached incorrectly, it's a bug.

**antonydenyer** 18:58
At the node level it's probably fine, but some different RPCs cache get code differently. No doubt for historical reasons. The other issue is if your trying to build a history of delegations and their validity you're going to need an archive node (either using get code or transaction count).

Jumping through hoops to get the status of something that potentially changes the state of something just feels janky. 

The status/validity should be on the transaction at the block and receipt level imo

**boma_naps** 19:45
Great, I will take a look at it


### 2025-09-29

**boma_naps** 12:39
Created an issue for today’s call:

https://github.com/ethereum/pm/issues/1746
please add agenda if you have any

**boma_naps** 12:40
<@403636673914863626> <@809723543923064845> <@489914064919855114> <@504282618372554752>

**boma_naps** 15:00
https://ethereumfoundation.zoom.us/j/87943719720?pwd=vq7rARW8AjizhE2bj1ds3oQM0OWDyQ.1


### 2025-10-06

**m.kalinin** 12:45
FYI, Amsterdam Engine API initialized with BAL is now in the main branch of the execution-apis repo: https://github.com/ethereum/execution-apis/pull/691
Credits to <@792404665068158998>

**jochembrouwer** 14:32
This EthResearch thread got brought up during ACDT: https://ethresear.ch/t/ethereum-needs-standards-punk/23151
I feel it is very relevant for here, and or the RPC standardization calls 🙂

**.fjl** 15:36
Yes it is relevant

**.fjl** 15:39
We have some hive tests for getLogs, and besu is failing them. The other clients are passing though. So I am not yet sure what he means exactly regarding the missing logs.

**tersec** 23:23
More broadly, https://eips.ethereum.org/EIPS/eip-7919 addresses this point in a way which doesn't rely on trusted bug fixes/ELs, e.g., via incorporating https://eips.ethereum.org/EIPS/eip-7745 or https://eips.ethereum.org/EIPS/eip-7792, https://eips.ethereum.org/EIPS/eip-7708, and https://eips.ethereum.org/EIPS/eip-7799


### 2025-10-07

**macfarla** 02:28
besu needs blockTimestamp added to logs https://github.com/hyperledger/besu/issues/9276


### 2025-10-08

**s1na** 10:57
Another complaint I heard recently about eth_getLogs is that it silently omits results for non-existent blocks. E.g. if I query logs for block 5 to 10 and the node's head is at 9, users get logs for 5-9 and they might not realize that 10 was omitted because node hasn't seen it yet.

**tersec** 11:41
e.g., https://pureth.guide/log-value-index/ (EIP-7745 and other parts of EIP-7919) address this

**s1na** 12:37
Yes 💯  I'm a big fan of protocol "log reform". In the meantime, we can agree on stopgap measures like rejecting a query if it goes beyond the head which the node recognizes.


### 2025-10-13

**macfarla** 02:22
this is fixed now in Besu

**macfarla** 02:24
Re standardization of RPC error codes - is there any update on this PR https://github.com/ethereum/execution-apis/pull/650 ? We are holding off on changing error codes in Besu until this PR is merged.

**boma_naps** 08:30
This is still a work in progress, but I think we’re at the stage where we can actually reach finalization. During the last RPC call, <@809723543923064845>  mentioned that he’ll be conducting more extensive testing of error codes across different clients, focusing on execution-based error cases and on feedback highlighted by <@628018527470616606> . We’d appreciate it if client teams could take a look at the proposal and share any feedback that might be helpful.

**boma_naps** 14:11
Hey everyone 👋
We’ll be having our call today! There’s currently nothing on the agenda, so it’ll be an open session

https://github.com/ethereum/pm/issues/1758

**lukaszrozmej** 17:09
<@194432762315407360> reminding about that eth_getLogs fuzzer

**.fjl** 17:19
<@628018527470616606>  it's here: https://github.com/ethereum/go-ethereum/pull/31613

**.fjl** 17:19
we still need to merge that

**.fjl** 17:19
mostly we used it to check the results of the new log index

**.fjl** 17:20
I can just merge it now, one sec

**.fjl** 17:21
done

**.fjl** 17:21
the command is a part of the "workload" tool

**.fjl** 17:21
https://github.com/ethereum/go-ethereum/tree/master/cmd/workload

**.fjl** 17:22
it's a tool that runs against a live mainnet or testnet node, which performs some RPCs as a regression test

**.fjl** 17:22
it can also be used to benchmark the log filtering

**.fjl** 17:26
btw, you pre-announced on ACDT that Nethermind will have a new log index?

**.fjl** 17:26
I think we should really talk about this more

**.fjl** 17:28
the thing is, we want to include the log index into consensus for several reasons. the first reason that got us here is being able to prove the results of log search. but for the future, we want to extend the index to auto-log eth transfers and also to have an in-consensus transaction hash index.

**.fjl** 17:28
these are very important steps for UX

**.fjl** 17:32
there are many RPC operations which are currently impossible to prove

**.fjl** 17:33
for the future, we want to get to a world where the execution node will provide a fully trustless API

**.fjl** 17:34
in order to make that useful, we need to prove:

- log search results
- tx hash lookup
- account eth balance changes from incoming transfers ("internal transactions")

**frangio_** 19:55
can `eth_simulateV1` replace `eth_estimateGas` for applications?

**frangio_** 19:58
hm, i don't think it can. but it would be useful to have all of the same "override" capabilities for `eth_estimateGas`

**marekm3498** 20:48
<@194432762315407360> qq about this test: eth_getTransactionReceipt/get-legacy-input

Is there any reason why status shouldn't be return? We do return status for legacy txs, while geth doesn't?

**.fjl** 21:43
We have it in Geth, as an extension. Also there is an active proposal somewhere for a version of eth_simulate that does gas estimation

**.fjl** 21:51
The underlying receipt can either store the post-state `root` or the `status` but not both. It was changed in EIP-658 (Byzantium fork). When `root` is set, before byzantium, the `status` is meaningless, because it is not defined by consensus.

**frangio_** 22:15
that would be nice, do you know where i can find that proposal?


### 2025-10-14

**marekm3498** 11:18
The underlying receipt can either store


### 2025-10-15

**lukaszrozmej** 09:41
<@194432762315407360> can you check if geth is folowing the standard of https://github.com/ethereum/execution-apis/pull/600 in `eth_createAccessList`? There is no hive test for it and we are not sure about it.

**lukaszrozmej** 09:43
will ping you with my feedback  when we make comparision between geth and neth performance, we don't have provability now but I think we can have order of magnitude better perf.

**lukaszrozmej** 09:53
eth: add official revert error code for ...


### 2025-10-16

**killari.** 12:27
I don't think such proposal exist. But it might make sense to create it, if there's enough interest from people that it shoud exist. It has been discussed before tho

**killari.** 12:30
What is your usecase for it?


### 2025-10-17

**macfarla** 01:24
Something for the agenda if it isn't already - regarding what to do if block not found.

There’s hive tests for eth_getBlockReceipts
but fixing these hive tests broke hive tests for eth_simulate that use a future block, since besu has have common error handling for RPCs. 

Is it expected that we would want different behavior here or should eth_simulate also return null if the requested block is not found?
more context here on this draft besu PR https://github.com/hyperledger/besu/pull/9303

(also this indicates there’s a gap in rpc-compat hive tests for error handling for other RPCs eg eth_getBalance, eth_getCode that will have the same issue/question)

**s1na** 11:53
It looks like geth nethermind reth are all returning an error here, just with different error codes. I can see both points: stick to the usual approach of returning nil, but also see the point of returning an explicit error because of the complexity of eth_simulate and the many things that can go wrong.

**smartprogrammer** 15:31
Note here about nethermind. we are going with the more strict parsing for block params and hashes. There is a flag you can change to go back to the loose parsing we had previously. implementation here:
https://github.com/NethermindEth/nethermind/pull/9489

**lukaszrozmej** 15:35
Something for the agenda if it isn't


### 2025-10-20


### 2025-10-22

**frangio_** 12:55
my use case is estimating the cost of filling an order in an intent protocol. i think the current rpcs may be good enough though, as eth_simulate will give a good first approximation by looking at gasUsed, then at the moment of sending the transaction eth_estimateGas needs to be used to get the gasLimit but the overrides should not be needed at this point


### 2025-10-23

**s1na** 15:51
FYI we are fixing the error code for call reverts in eth_simulateV1. It will now be 3 which is consistent with eth_call. I noticed nethermind also returns something else (the generic execution error). https://github.com/ethereum/go-ethereum/pull/33007

**kclowes** 22:13
<@962726279336046633> Do we have an agenda for Monday yet? I would like to discuss versioning execution-apis

**macfarla** 23:37
Thanks <@259648573401071617> , will do the same in Besu. What is the process then for updating the hive tests to reflect this? The hive tests are filled from geth, right?


### 2025-10-24

**boma_naps** 07:09
I will open up an issue then you can add it up 
So far we have 2 + yours =3

**s1na** 14:17
Yes once its merged in geth we can re-fill the tests on rpctestgen and those will be picked up by hive

**.fjl** 14:26
<@962726279336046633> I have added a "triage" label on execution-apis PRs

**.fjl** 14:26
https://github.com/ethereum/execution-apis/pulls

**.fjl** 14:26
It's a suggestion that we should look at these PRs during the call


### 2025-10-25

**boma_naps** 00:55
I've created the agenda for Monday. It includes the discussion points on "block not found" (from <@680245613258211336> ), versioning (from <@504282618372554752> ), and the three PRs you just pointed out.

https://github.com/ethereum/pm/issues/1782

Please let me know if I missed anything, and feel free to add to it.


### 2025-10-27

**boma_naps** 15:02
Hello <@504282618372554752> <@680245613258211336> <@194432762315407360> <@809723543923064845> <@403636673914863626> <@489914064919855114>

**.fjl** 16:04
<@628018527470616606> sorry we didn't get to your topics in time on the call

**.fjl** 16:04
but we can also discuss it here!

**boma_naps** 17:45
I will share a list of the action items we discussed in today’s call once I’ve reviewed the recording.


### 2025-10-28

**.fjl** 14:26
<@962726279336046633> are you going to create the `eth_call` tests at future block number?

**.fjl** 14:31
And maybe also the test for `eth_config`?


### 2025-10-29

**boma_naps** 10:25
I have tests for eth-config; https://github.com/bomanaps/rpctestgen/tree/feat/eth_config.
I need to run them first, but I don’t have enough space on my local machine, and I’m currently trying to resolve connection issues on my remote instances.
As for the future block, I’m not sure how to go about testing it. This is one of the things we’re yet to finalize in our action items. But I was thinking of testing the block parameter functionality I’m not sure if that’s the right approach, so I’d like clarification on the future blocks test requirements.

**.fjl** 10:26
Just make a call with a block number which is higher than the latest block

**boma_naps** 12:09
Alright, thank you


### 2025-10-30

**s1na** 16:42
Curious why we have the `type` field on the "transaction input" structure: https://github.com/ethereum/execution-apis/blob/f910189261255eb0ebc49ee0e6f10f48562a41c3/src/schemas/transaction.yaml#L493

**s1na** 16:52
The node can infer the type and for ux can have a default type (0x2) in case it's a simple transfer

**macfarla** 22:07
<@962726279336046633> are there notes from the call?


### 2025-11-01

**lukaszrozmej** 07:43
https://github.com/ethereum/EIPs/pull/10666

**.fjl** 09:35
Add EIP: Transaction Inclusion Subscript...


### 2025-11-03

**aurelien** 13:22
Hello,
I saw this EIP of luk just above and few others and I have difficulties to be clear about the naming for each stage of transactions lifecycle. For me there is 4 stages : 
- Pending : transaction is waiting in Transaction Pool
- Included : transaction has been included in a block but not executed yet
- Executed : The block has execute the transactions and receipts are available
- Finalized : can't be subject to reorg

It seems that it's not this terms that are used because the EIP propose `transactionInclusion` but provide receipts so it correspond to "Executed" in my mind.
Is there any ressources for the exact naming for each transaction lifecycle stage ?


### 2025-11-07

**kclowes** 22:48
I'm not able to make the rpc call on Monday, but I put up a [draft PR](https://github.com/ethereum/execution-apis/pull/704) for the versioning. The idea is to be able to communicate to clients when we're going to introduce breaking changes to the rpc-compat tests in hive so they can upgrade their rpc methods accordingly. Feel free to comment there if you have any feedback!


### 2025-11-10

**smimz** 15:03
Do we have the RPC call today?


### 2025-11-12

**kclowes** 17:16
<@962726279336046633> did the RPC call happen? Is there a recording somewhere if it did?


### 2025-11-17


### 2025-11-23

**kclowes** 23:35
The RPC call didn’t happen last time and we are going to cancel the upcoming one since so many people will be traveling back from Buenos Aires. We’ll catch everyone in 2 weeks!


### 2025-11-24


### 2025-11-28

**.fjl** 12:25
I'm updating the getLogs tests so they cover more error cases

**.fjl** 12:25
One thing I'm not sure about is, what should be the error code when the specified `blockHash` is not found


### 2025-11-30

**canepat** 17:00
eth_getLogs error code for blockHash not found


### 2025-12-01


### 2025-12-07

**boma_naps** 20:36
RPC Standard Call #16 
Please add an agenda if you have any.

https://github.com/ethereum/pm/issues/1836

**boma_naps** 20:36
<@504282618372554752> <@809723543923064845> <@489914064919855114>


### 2025-12-08


### 2025-12-09

**smimz** 01:24
Sorry I couldn’t make it to the call.
I’d appreciate another review on the Error codes PR async, so I can get try and make some progress on it before our next call. Just need input from the clients dev to be able to wrap this up at this point 🙏🏽

https://github.com/ethereum/execution-apis/pull/650

cc <@962726279336046633> <@504282618372554752> <@194432762315407360> <@628018527470616606>

**sky.cactus** 05:12
<@&595685821026271242> Pretty sure https://discord.com/channels/595666850260713488/804019759934078987/1447807154588225647 is some kind of spam or scam.  Definitely off topic for this server.  `1357124145292378264`

**boma_naps** 09:03
JSON Error Code Standardization


### 2025-12-12

**.fjl** 12:40
Milestone achieved! We have two clients passing all tests!
[attachment: Screenshot_2025-12-12_at_13.40.10.png]

**.fjl** 12:41
It can only get greener from here

**.fjl** 12:43
erigon is also very close

**.fjl** 12:44
the main bug in <@&688101493978562687> for rpc-compat is that old receipts should not have `status` field, but `root`.

**.fjl** 12:44
also it has an encoding bug in `debug_getRawReceipts`


### 2025-12-14

**sanleo** 05:48
Some input from me as an app dev, not a researcher

Possible error code to standardise for `rpc-standard-errors` is that of rejection/unsupported/sanctions related errors
Some RPCs deny certain methods because they don't want to serve them (e.g. commonly `eth_getLogs`), and some RPCs even will deny certain specific RPC requests if they touch sanctioned addresses

For example, trying to use `eth_getLogs` on tornado cash on some RPCs yields:
```
RpcRequestError: RPC Request failed.

URL: https://eth.merkle.io
Request body: {"method":"eth_getLogs","params":[{"address":"0x12d66f87a04a9e220743712ce6d9bb1b5616b8fc","topics":["0xa945e51eec50ab98c161376f0db4cf2aeba3ec92755fe2fcd388bdbbb80ff196"],"fromBlock":"0x8b1d26","toBlock":"0x8b1f1a"}]}

Details: sanctioned
Version: viem@2.29.0
    details: "sanctioned",
   docsPath: undefined,
 metaMessages: [ "URL: https://eth.merkle.io",
  "Request body: {\"method\":\"eth_getLogs\",\"params\":[{\"address\":\"0x12d66f87a04a9e220743712ce6d9bb1b5616b8fc\",\"topics\":[\"0xa945e51eec50ab98c161376f0db4cf2aeba3ec92755fe2fcd388bdbbb80ff196\"],\"fromBlock\":\"0x8b1d26\",\"toBlock\":\"0x8b1f1a\"}]}"
],
 shortMessage: "RPC Request failed.",
    version: "2.29.0",
       code: -32603,
       data: undefined,
```

Or on other RPCs yields some inconsistent error message about how they do not support `eth_getLogs`
But from what I can see for `rpc-standard-errors`, there's no specific code for an RPC specifically not supporting a method, only that a method is not found or has some internal error, so that might be nice to have

Another far more common footgun is having to play around to find limits, particularly on `eth_getLogs`, as basically every provider will limit the method in some way

However finding the limit is always a gigantic pain, some document it, a lot do not, I've even found cases where they incorrectly document it vs what their RPC actually supports!
Most will limit the method in these two ways, either
a) Restricting the startBlock -> endBlock range
b) Restricting the amount of logs to return
Or often both, also.

And so as an app dev for example, I might be testing my app and quickly find out that the RPC I'm using has a limit of 10k blocks, so I work around that.
However then the app gets deployed, people begin to use it and there's a 10k block range where a lot of logs are published, and then all of a sudden the RPC begins to deny requests to users and the entire app breaks in prod.
This has happened to me a few times, very painful and annoying
You could say I just need to test more, but this is a super common footgun and new devs shouldn't have to work around this ideally, it feels like something that can be abstracted away with good libraries and standardisation

So it might be nice to have some kind of standardised way to understand these limits on `eth_getLogs`, so that if something like that happens in prod the library/log utils can auto adjust block ranges or other parameters to keep the app working.

It would also probably be a nice boost for indexing/syncing libraries, e.g. Ponder. In order to have a syncing engine with user-supplied RPCs remain reliable, they have to essentially look for literally every edge case with hundreds of possible RPCs, and be able to parse and use their individual error messages, specifically for `eth_getLogs`


### 2025-12-15

**boma_naps** 11:13
Hello thank you for this but I would love us to cont this in this thread so we don't get missed up with other things here.


### 2025-12-20

**zcstarr** 01:04
<@962726279336046633> are when is the next meeting this upcoming week on the 22nd ?

**boma_naps** 12:51
yes on monday


### 2025-12-21

**zcstarr** 16:55
Is there an agenda yet? I'd like to share this https://github.com/ethereum/execution-apis/pull/725

**zcstarr** 16:56
https://github.com/ethereum/execution-apis/issues/724 is the associated issue

**boma_naps** 20:25
Yes please can you add it up here https://github.com/ethereum/pm/issues/1851

**boma_naps** 20:37
Hello everyone, we will be having our last RPC standard call for the year 2025 tomorrow. I would welcome us all to join so we can properly wrap up for this year and also make a list of possible things we would be improving or working on to start 2026.

Join the call here: https://ethereumfoundation.zoom.us/j/87943719720?pwd=vq7rARW8AjizhE2bj1ds3oQM0OWDyQ.1

The discussion issue is https://github.com/ethereum/pm/issues/1851


### 2025-12-22

**boma_naps** 15:01
<@489914064919855114> <@941650767083892737> <@809723543923064845> <@504282618372554752>

**mysticryuujin** 16:13
I created a PR to try to start the process of standardizing the response and formats for debug_trace* methods, starting with 4 small basic tests (2 blockByNumber and 2 traceCall) that clients already don't agree on (though most clients are very close)
https://github.com/ethereum/execution-apis/pull/728

I also created a PR in hive to enable the `trace` namespace on the clients that support it so we can add methods like `trace_block` and `trace_transaction` in the future
https://github.com/ethereum/hive/pull/1378

**boma_naps** 22:25
I’m not sure how this test was generated, but we also need the test in https://github.com/lightclient/rpctestgen. The idea is that when you run the test generator, it should automatically generate the .io file, which you then send as a PR to the execution-apis repo. The corresponding test case should live in rpctestgen.

**mysticryuujin** 22:44
Ok, I'll look into that tomorrow. Thanks for the explanation.

**sanleo** 23:03
Unfortunately couldn't make it, that call is 2am local time for me


### 2025-12-29


### 2026-01-05


### 2026-01-07

**boma_naps** 08:14
Hello <@809723543923064845>  <@504282618372554752> cc you guys to this https://github.com/ethereum/pm/issues/1865#issuecomment-3717763653


### 2026-01-08

**smimz** 16:30
Thanks for adding 🙏


### 2026-01-09

**macfarla** 01:07
Querying the status of allowing block number parameter as decimal integer.

This was previously on the RPC call agenda https://github.com/ethereum/pm/issues/1413 as
“standardize the API to prefer decimal integers over hex for all numbers. Hex should be reserved for raw data fields. Large integers will likely need to be quoted strings.”

There are 3 rpc-compat tests failing for Besu because we accept non-hex block number: debug_getRaw[Block|Header|Receipts]/get-invalid-number

**mysticryuujin** 03:23
Block Numbers as number type


### 2026-01-11

**boma_naps** 14:16
I’ve opened an issue ahead of our call tomorrow: https://github.com/ethereum/pm/issues/1871

It would be great for everyone to attend, as we have a few pending issues and PRs to align on and reach consensus. We’ll also discuss some missing test cases. Since this is our first call of the year, it’ll be a good opportunity to push forward this PRs such as error codes, versioning, EIP-1898, and others. cc <@372731338031366165> <@809723543923064845> <@504282618372554752> <@680245613258211336>

**boma_naps** 14:17
<@194432762315407360>


### 2026-01-12

**.fjl** 15:02
ACD-T still ongoing?

**.fjl** 15:02
I'm trying to join the RPC meeting but it hasn't started yet...

**boma_naps** 15:02
Same here am not sure why <@&595685821026271242>

**.fjl** 15:03
Aren't you the host?

**nixo.eth** 15:03
omw

**boma_naps** 15:03
Not exactly

**.fjl** 15:04
It seems Nixo is the host

**nixo.eth** 15:04
i believe <@372731338031366165> is normally the (technical zoom) host? (not the call / agenda host)

**nixo.eth** 15:05
(it needs to be someone with an @ethereum.org email address if using the EF zoom-bot for the premium zoom features)

**mysticryuujin** 15:06
Oh, I can host, it's not on my calendar, sec


### 2026-01-13

**boma_naps** 08:34
I included this to ACDE agende https://github.com/ethereum/pm/issues/1867#issuecomment-3742257592 cc <@372731338031366165> <@194432762315407360>  and also I would like a collective feedback on the website so I can open an issue and tag <@489914064919855114> on the required changes/improvements we need, thank you.


### 2026-01-19


### 2026-01-26

**boma_naps** 14:33
https://github.com/ethereum/pm/issues/1881 Our bi-weekly call begins in 25 minutes (15:00 UTC).

**boma_naps** 14:35
cc <@489914064919855114> <@372731338031366165> <@194432762315407360>  <@680245613258211336> <@809723543923064845>

**zcstarr** 15:41
<@372731338031366165> <@962726279336046633> https://github.com/ethereum/execution-apis/issues/706 this one just for reference, about the assembled spec not being produced, you could maybe even imagine tagged releases for the assembled spec (once versioned) or if one further then having the assembled spec npm packaged

**boma_naps** 15:48
is there a pr for this already or how do we get it back?

**zcstarr** 16:22
yeah its failrly simple I htink to get back

**zcstarr** 16:22
no pr for it yet

**boma_naps** 16:27
okay, can you please  help us with that, am not sure I know how to , or direct me?

**zcstarr** 16:29
I think this would work, I haven't tested this  yet but  wanted to put something up so it's easy to reference  https://github.com/ethereum/execution-apis/pull/743

**zcstarr** 16:35
it's just a restore of the original action, with an update to use actions/v4 in line with what's already there

**zcstarr** 16:37
I think it's right but it's blocked on the spec check failing

**mysticryuujin** 16:38
Patches PR should fix the CI, we just need to get it merged


### 2026-01-27

**.fjl** 13:57
I will merge the CI fixes today!

**.fjl** 13:57
Sorry for delay

**boma_naps** 14:37
Thank you


### 2026-02-02


### 2026-02-09

**boma_naps** 11:30
JSON RPC  breakout #20 call today by 15:00 UTC  ! Please add agenda if you have any: https://github.com/ethereum/pm/issues/1914

**.fjl** 15:26
Sorry for missing it! I had a conflicting appointment.

**mysticryuujin** 15:28
All good, it was a slow one, there's a few PRs that need a reviewer though.

**.fjl** 15:28
I will review. Some of the blocked PRs from the agenda seem like we can just close

**mysticryuujin** 15:29
Yes, most of them are outdated since 2023 lol


### 2026-02-10

**s1na** 15:40
Proposing `eth_getStorageValues` a batched version of `eth_getStorageAt`: https://github.com/ethereum/execution-apis/issues/752


### 2026-02-12

**nero_eth** 07:30
That's the PR defining the BAL RPC methods:
https://github.com/ethereum/execution-apis/pull/726

We have discussed those briefly in the BAL breakout call but thought it might be better to get input here, making sure everything's fine.
Feel free to comment here or directly on the PR.

**boma_naps** 10:56
Quick question please are the .io test files here auto-generated by the generator?

**boma_naps** 11:11
Since geth has eth_getBlockAccessList implemented in bal-devnet-2, would you like me to add a test to the generator to generators.go so the .io files can be auto-generated? Let me know!

**nero_eth** 11:16
Quick question please are the .io test

**nero_eth** 11:20
There were some changes (unifying the two methods into one and returning the json object instead or RLP bytes)
I updated the PR's description to reflect that correctly.

**chanderprakash20** 12:23
Hi everyone

**boma_naps** 12:40
ooh okay geth needs to be update before we can generate the .io files properly

**chanderprakash20** 12:50
Hi anyone ,  I want to contribute to the json-rpc-api repository. What contributions would be most valuable for you, and where can I help the team  please suggest and share relevant resource for it


### 2026-02-16

**mysticryuujin** 17:30
If anyone would like to comment on this proposed JSON-RPC method, please feel free, it introduces a new namespace specifically for testing and a new method `testing_buildBlockV1` - we have a go-ethereum PR and OpenRPC specs, etc.

https://github.com/ethereum/execution-apis/pull/710
https://github.com/ethereum/execution-apis/pull/747
https://github.com/ethereum/go-ethereum/pull/33656


### 2026-02-18

**boma_naps** 18:51
Hey everyone, we've opened an EthMagicians thread for the API endpoint versioning discussion we've been working on. We'd love broader community input especially from wallet devs and anyone affected before we finalize v1 please drop your thoughts there and share it with anyone who might be interested. https://ethereum-magicians.org/t/repo-endpoint-level-versioning-for-the-json-rpc-api-seeking-community/27765?u=bomanaps


### 2026-02-20

**tangymanchurian** 08:44
<@372731338031366165> have there been any benchmarks done for `eth_getLogs`. If yes, please do point me to them.

**mysticryuujin** 14:56
@Chase Wright have there been any


### 2026-02-23

**boma_naps** 06:26
JSON-RPC Breakout

  Please add agenda items if you have any: https://github.com/ethereum/pm/issues/1943

  Also adding:
  - Versioning proposal: https://hackmd.io/@bomanaps/rJiHuPFOZl
  - Eth Magicians discussion: https://ethereum-magicians.org/t/repo-endpoint-level-versioning-for-the-json-rpc-api-seeking-community/27765

**wolovim** 19:36
JSON-RPC 21


### 2026-02-25

**boma_naps** 17:33
As discussed in our last RPC standards call, I'm working to have our  stalled PR reviewed which includes txpool PR (#353)  started with documenting what already exists and also I found out that Geth, Erigon, Nethermind, and Reth already implement txpool_content and txpool_status with compatible semantics. Opened a new PR  https://github.com/ethereum/execution-apis/pull/758 for this and left a comment on the old PR https://github.com/ethereum/execution-apis/pull/353#issuecomment-3960794179 linking to it. Plan to bring this to ACDE to get visibility from other client teams and align with Besu on supporting the standard method names. cc <@194432762315407360>

**boma_naps** 17:36
Please <@194432762315407360> if this looks okay please let me know so I can include this to ACDE


### 2026-02-26

**nero_eth** 15:12
I wanted to flag this PR adding BAL methods to the json rpc:
https://github.com/ethereum/execution-apis/pull/726

First, were there any updates in the RPC standard calls, and second, what's the status of it wrt merging it?

**boma_naps** 15:20
Nothing on the call, but if you think its good to merge now then I think <@372731338031366165> <@194432762315407360>  needs to have a pass on it also am not current on whats the status on the .io files in it?

**nero_eth** 15:32
Yeah clients will have the latest of the PR implemented for devnet-3 but we wanted to make sure it's aligned with how people with more expertise on the json rpc. From the BAL side, it's ready to be merged.

**mysticryuujin** 15:41
I think rpctestgen needs to be updated to support eth_getBlockAccessList - the tests appear to be manually generated? But I think that also means we have to advance the chain in hive? Might need <@194432762315407360> help there

**mysticryuujin** 15:43
I have a PR that updates the docs to better describe the steps required to generate the tests:
https://github.com/ethereum/execution-apis/pull/759

**mysticryuujin** 15:44
We might need to merge the spec in first, and deal with the tests later 🤔

**boma_naps** 15:46
then the .io files needs to be removed

**boma_naps** 15:48
if geth has this method in already it will be nice to run the test so the .io files can be properly generated or we can skip the .io files for now and get the spec in

**mysticryuujin** 15:51
Even if geth has it merged, the hive test chain needs to have blocks in the new fork with BALs available to test to generate meaniningful .io files. So probably we just remove the test files for now.

**nero_eth** 15:56
Have to refer to <@427903869226582018> for that

**jwasinger** 16:01
yep!  it's in the devnet 2 branch

**boma_naps** 16:45
I can create this pr today

**boma_naps** 19:19
I checked this we have eth name space already but the issue is docker images get pulled from main not devnet 2 branch so am not sure of a way out

**.fjl** 21:49
Yes, the test chain would have to be updated for BAL


### 2026-02-27

**boma_naps** 00:07
Ooh okay thanks for clarifying this


### 2026-03-02

**parithosh** 15:05
could the maintainers merge these two PRs please? we discussed it at ACDT and there were no objections:
https://github.com/ethereum/execution-apis/pull/746
https://github.com/ethereum/execution-apis/pull/726

**boma_naps** 22:18
cc <@194432762315407360> <@372731338031366165> to this


### 2026-03-03

**mysticryuujin** 15:49
A PR was proposed to go-ethereum to fix an error code in the engine API:
https://github.com/ethereum/go-ethereum/pull/33918

However, I'm pretty sure the error code is wrong in the spec, so I made PRs to update and fix the spec and hive tests:
https://github.com/ethereum/execution-apis/pull/761
https://github.com/ethereum/hive/pull/1398

Since this is just an error code fix, I doubt it really affects any of the CLs, but sanity checks welcome.


### 2026-03-08

**smimz** 12:59
<@194432762315407360> <@489914064919855114> <@962726279336046633> : The[ PR](https://github.com/ethereum/execution-apis/pull/650) has been refactored to add error codes proposal with new go specgen, Please give it a review when you get a chance, Thank you!


### 2026-03-09

**boma_naps** 12:42
just looking at this is it okay  for two groups to define the same code like what I mean is If a method references both groups, which error wins?

**boma_naps** 14:44
JSON RPC breakout  https://github.com/ethereum/pm/issues/1958

**mysticryuujin** 15:12
<@194432762315407360> are you able to join?

**.fjl** 15:17
sorry!


### 2026-03-12

**m.kalinin** 09:51
Opened up a PR with the Engine API change required by ePBS: https://github.com/ethereum/execution-apis/pull/770
cc <@363800010518822915> <@755590043632140352>

**m.kalinin** 09:52
Keen to see input from EL devs 🙏

**m.kalinin** 09:58
It would be great if CL devs review it as well to ensure that this is the right solution to the problem


### 2026-03-16

**frangio_** 16:40
what is the status of this proposal?

https://github.com/ethereum/execution-apis/pull/542

**lightclient** 19:14
i think we would need to add it to the consensus receipt. we can't reexecute every tx to determine the returndata, but also can't really share the returndata over p2p if it isn't committed to by chain somehow

**frangio_** 21:12
what about other ways of getting the returndata? i wonder if something new can be done with BALs since iiuc they can describe the pre-tx state, like using them to specify state for eth_simulate


### 2026-03-17

**mysticryuujin** 14:35
We need to have these PRs merged so the hive pass rates go back to normal lol
https://github.com/ethereum/execution-apis/pull/768
https://github.com/ethereum/execution-apis/pull/763


### 2026-03-20

**mysticryuujin** 13:44
Geth, Nethermind, and Ergion are now at 100% pass rate for rpc-compat


### 2026-03-23

**smimz** 07:08
Hey <@962726279336046633> & <@194432762315407360> : the comments were addressed, would appreciate if you could try to build to validate the error groups before the call 🙏

**.fjl** 14:07
<@809723543923064845> I have merged the PR

**.fjl** 14:07
It looks good now

**.fjl** 14:08
I have limited availability today unfortunately, however I will join the call as best I can while driving.

**smimz** 14:15
Thank you 🫡

**g1.eth** 15:53
<@194432762315407360>  FYI,  the discussion thread on `eth_getTransactionBySenderAndNonce`  , which we discussed on the call today (https://github.com/ethereum/execution-apis/issues/494) !

**dionysuzx** 18:39
https://forkcast.org/calls/rpc/023


### 2026-03-30


### 2026-04-01

**mysticryuujin** 13:43
For next weeks call: https://github.com/ethereum/pm/issues/2001


### 2026-04-05

**boma_naps** 10:24
Hello <@372731338031366165> <@194432762315407360> <@504282618372554752>  I have a question in regards to the versioning we have been planning on pushing - When a user visits the website and multiple versions are available, should switching versions keep them on the same method page (e.g. staying on eth_getBalance but showing how it looked in that version), or should it take them to that version's home page? Should there be a dedicated changelog or diff view showing exactly what changed between versions  such as methods added, removed, or modified  or is the version toggle alone sufficient? And should the version selector live in the top navbar as a dropdown, or somewhere else on the page?

**.fjl** 12:47
I think it should stay on same page, yes. Dedicated changelog view, we will use GH releases or create release notes in a MD file. Version selector should be in top bar

**boma_naps** 12:52
Okay I will go with this and hopefully make the presentation on monday, thank you

**boma_naps** 13:45
Sorry two last question should a new version be triggered automatically when a git tag like v1.0.0 is pushed, or will a maintainer kick it off manually? And for the changelog, should release notes live as a markdown file inside the repo (rendered as a page on the site) or link out to GitHub Releases?

**.fjl** 14:16
We will release versions manually using GH releases

**.fjl** 14:17
The markdown files of changelog will likely be placed into the repository

**boma_naps** 14:25
Alright thank you


### 2026-04-06

**wolovim** 17:34
https://forkcast.org/calls/rpc/024


### 2026-04-07

**mysticryuujin** 15:42
It would be cool if we could get some of the EL devs to comment on this PR spec:
https://github.com/ethereum/execution-apis/pull/755

The idea being that `eth_capabilities` will return the effective pruning policy of your nodes.

We're also looking at an `admin_capabilities`, that could expose more client specific settings and configuration, but that would be optional and not part of the "spec" -  the part we need client agreement on would be the spec of `eth_capabilities` only

**boma_naps** 16:46
Maybe we can also add it to this agenda https://github.com/ethereum/pm/issues/2004

**boma_naps** 16:54
Also I have removed the txpool inspect in this pr https://github.com/ethereum/execution-apis/pull/758 and would like to please get a review also plus this pr from <@240180844130598912> https://github.com/ethereum/hive/pull/1412 cc <@194432762315407360>  thank you


### 2026-04-09

**g1.eth** 16:42
hii <@194432762315407360> , When you have time pls look into this PR on geth https://github.com/ethereum/go-ethereum/pull/33854 which closes https://github.com/ethereum/execution-apis/issues/494.   Open for feedbacks and any change too , thanks and appreciate the support !

**newmanifold000** 17:59
Hey, we've been testing the [testing_buildBlockV1](https://github.com/ethereum/execution-apis/pull/747)  fixtures against Nethermind and hit a few issues.

- The gas limit in the test fixtures seems to depend on geth's default GasCeil of 60M. Clients with different limit might fail the tests.

- For blockValue, fixture expects 0 Block Value. Spec defines it as `Expected block value`

- The fixtures include "slotNumber": null in the response, but the spec says it returns ExecutionPayloadV3 which doesn't have slotNumber (that's V4/Amsterdam). Is this intentional?

- the `from-mempool` test depends on geth's default miner.gasprice filtering. It depending on the validator's configuration

Wanted to know whether the above ar known or intentional?

cc <@1009418255913472000>

**mysticryuujin** 20:47
Add testing_buildBlockV1 RPC Method by M...


### 2026-04-13


### 2026-04-15

**jochembrouwer** 07:42
I was not aware testing_buildBlockV1 was merged, I was looking at another PR (710), thought that was the active one. I left a comment on 747 https://github.com/ethereum/execution-apis/pull/747#issuecomment-4250157265
We would like to see gas target control also on the testing endpoint 🙂

**mysticryuujin** 14:26
I was not aware testing_buildBlockV1 was


### 2026-04-20

**boma_naps** 15:02
Hello <@194432762315407360> please we need you

**.fjl** 15:07
sorry I am joining now


### 2026-04-23

**boma_naps** 04:34
Hi <@194432762315407360> , there's a case in the Hive rpc-compat simulator where checkJSONStructure does a literal case-sensitive key lookup  so when txpool_content returns address keys, the casing has to match the fixture exactly. The current fixture has checksummed address keys (0x0c2c51a0990AeE1d73C1228de158688341557508) but Besu returns lowercase, causing the missing/unexpected key errors. Since the spec schema allows both cases, should the next call be updating checkJSONStructure in Hive to normalize address key comparison, or updating the fixture to lowercase keys? so besu can do the same  more context here https://github.com/ethereum/execution-apis/pull/758#issuecomment-4294733224

**lightclient** 13:34
I think you can just make it so the simulator doesn't do case sensitive look up, as long as it follows the schema correctly

**boma_naps** 13:54
Alright thank you, I will put a pr up for this.

**.fjl** 22:09
I also talked about this on the last call. We will hit more issues like this because the content of the txpool is arbitrary and depends on prior tests. We have to implement a real schema check in the simulator instead of the `checkJSONStructure` thing.


### 2026-04-24

**boma_naps** 00:57
I replaced checkJSONStructure with real OpenRPC schema validation in this PR https://github.com/ethereum/hive/pull/1446 plase let me know if you this is better.


### 2026-04-27


### 2026-05-04

**boma_naps** 07:20
Hey all  we'll be skipping today's RPC Standards Call since people are likely still traveling/settling after the in-person meeting.

In the meantime, please weigh in async on these two PRs:
https://github.com/ethereum/execution-apis/pull/790#issuecomment-4368908549
https://github.com/ethereum/execution-apis/pull/788

We'll resume next session. Thanks!

**boma_naps** 07:21
cc <@194432762315407360> <@372731338031366165> <@504282618372554752>


### 2026-05-05

**svlachakis** 14:37
Hi all, <@1345762296873619456> here from Nethermind core team, wanted to bring up some concerns that we have with eth_fillTransaction endpoint.

TLDR: eth_fillTransaction returns both a tx object and an RLP-encoded raw. There's no binding between them, a malicious RPC provider can return a tx that matches my request and a raw that encodes a completely different transaction. A caller who signs raw is signing the attacker's tx.

Example:

Call: eth_fillTransaction({from: U, to: AccountA, value: 1 ETH})

Reply:
tx: {from: U, to: AccountA, value: 1 ETH, nonce/gas/fees: …} ← matches request
raw: RLP({from: U, to: Attacker, value: drain(U), data: …}) ← unrelated

Sign raw → drained.

Proposal: Drop raw from the response, or don't expose the method at all. Callers that need RLP can encode it locally from the verified tx object in a few lines, that's the only safe path anyway.

The filled-by-RPC fields (nonce, gasLimit, fees) are still trusted in the tx-object form, but the worst case there is failure / overpayment, not funds-to-attacker. tx-only is strictly safer than tx + raw.

I think it's a topic that should be included on our next RPC Standards call.

cc: <@758579010027782144>

**svlachakis** 14:45
One more topic for next RPC Standards call should be this issue (it's updated as we go) https://github.com/NethermindEth/nethermind/issues/11412. 

We have noticed a few discrepancies between hive tests generated by geth compared to what the endpoint specs expect for a few endpoints.

**mysticryuujin** 15:54
The fixtures get generated by geth, so probably we need PRs to fix geth

**boma_naps** 15:55
Strong agree on dropping raw  it's just rlp(tx), so callers lose nothing by computing it locally, and keeping it widens the gap between what wallets display and what they actually sign. Worth putting on the next standards call agenda.

**mysticryuujin** 15:58
cc <@259648573401071617>

**boma_naps** 16:00
This is an error mapper thingy it
  sends ErrFeeCapTooLow straight to -32602 instead of the spec's -38012, but is there way to relax the spec rather than just track the drift?

**boma_naps** 16:13
I will make a pr on the spec because  error messages are pinned to exact strings even though only the code carries meaning and also debug_getRawTransaction doesn't define what happens with a malformed hash then we can discuss further on the call?

**svlachakis** 16:35
concerning debug_getRawTransaction I think the issue is that there needs to be a generic error message not a go specific one.

**boma_naps** 16:38
Yeah messages should be  free-form, and the matcher should check codes only.

**s1na** 16:49
I think the method still makes sense. It is a helper to fill out a tx as we don't officially support sendTransaction anymore and only sendRawTransaction. Specially with the blob txes. The node is already well position to compute blob proofs etc for you.

I can get behind removing the rlp encoded tx! While generally current rpc is supposed to be trusted (e.g. can return totally wrong logs or eth balance to users), the "write" methods are even riskier as you point out.

**s1na** 16:50
will look into them

**svlachakis** 16:54
concerning ethSimulate looks like there are a lot of discrepencies, I think both geth needs fixing and spec needs improvements on codes and messages because it's not clear in a few cases

**boma_naps** 17:05
I will look into this also and make a pr


### 2026-05-06

**boma_naps** 07:03
We can follow up on this pr please leave a comment and here https://github.com/ethereum/execution-apis/pull/791

**boma_naps** 07:48
I have a question both geth and Nethermind ship a bunch of methods that aren't in the spec some overlap between them (debug_traceTransaction, txpool_inspect, eth_getRawTransactionByHash), others are client-specific. Where do we  draw the line? Should everything that ends up across multiple clients eventually get standardized, or is it fine for clients to keep their own methods  outside the spec? cc <@259648573401071617> <@372731338031366165> <@194432762315407360>

**s1na** 09:07
didn't we add spec for debug_trace*? would be cool to see the table of client-specific and overlaps

**boma_naps** 09:28
I will make that and share


### 2026-05-07

**boma_naps** 07:26
Here https://hackmd.io/@bomanaps/rJXLPhYRWl

**s1na** 14:48
Good summary. There is a lot we can achieve by just going down the list of methods that have already been implemented in most clients and specifying/adding tests for them. E.g. eth_config was proposed as an EIP https://eips.ethereum.org/EIPS/eip-7910.  There is a PR for it https://github.com/ethereum/execution-apis/pull/678. I believe most clients already agree even on details. Re tracing methods Chase is adding them: https://github.com/ethereum/execution-apis/pull/762.

**s1na** 14:53
And this inspired me to take a look at eth_subscribe again. I've attempted to specify it before (https://github.com/ethereum/execution-apis/issues/496). But the issue is OpenRPC doesn't allow me to express constraint between the parameters. However, there is a way to specify it more loosely, at the expense of some validation/readability loss:
- Take first parameter as an enum (newHead, pending txes, etc.) and second parameter oneOf on the possible parameters for all of those events. It means technically the specification could mix and match.

**mysticryuujin** 14:56
I suspect that the original author of https://github.com/ethereum/execution-apis/pull/678 is probably not going to update their PR with rpctestgen tests, so maybe we should copy it to a new PR?

**mysticryuujin** 14:57
Or a maintainer needs to force push 😅

**boma_naps** 16:01
Makes sense walking the list of already-shipping methods, and also #762 is close to landing as most clients already commented. On eth_subscribe, the enum-plus-oneOf workaround sounds fine losing tight param-relationship validation is a reasonable tradeoff to actually have it specified.

**boma_naps** 16:03
He has but with this comment https://github.com/ethereum/execution-apis/pull/678#issuecomment-4398599938  I sort agree with him though

**mysticryuujin** 16:05
They merged main but they didn't generate tests via rpctestgen, which is the current blocker, so point stands, we need a new PR or a maintainer needs to force push a patch for rpctestgen

**boma_naps** 16:21
I dropped a reply let's see

**boma_naps** 22:17
Open a new one here https://github.com/ethereum/execution-apis/pull/792 please review cc <@259648573401071617> <@194432762315407360>


### 2026-05-08

**macfarla** 02:18
eth_baseFee method - has there been discussion on this? PRs have landed on ELs eg Besu https://github.com/besu-eth/besu/pull/10457 Geth https://github.com/ethereum/go-ethereum/pull/34904
but has there been agreement on spec, naming etc?

**boma_naps** 06:25
Currently no we are just listing out methods that are in client and not in the spec and also some that has been up for discussion but has been stalled

**boma_naps** 06:25
Although I see this pr was opened 4 hours ago

**boma_naps** 06:27
I made this list please if you can go through it and leave a comment although sina suggested we start with method that are already implemented by clients and are missing in the spec then after that we walkthrough the list gradually for example this eth_baseFee I think only one client has it and it’s Reth


### 2026-05-11

**s1na** 17:17
I had a look at these. I think the difference boils than to 2 facts:
- Error messages are enforced in hive rpc tests, when they shouldn't be. error messages should be assumed to be client-specific. That's why we have the codes for.
- Order of operations is different in clients which means we return different error codes. One way to avoid it is make sure where possible tests only contain one validation issue and otherwise are fine. But in cases where that's not possible I'm not sure tbh what we can do. Use less-specific error codes?


### 2026-05-12

**macfarla** 03:54
Agree it would be nice for the error messages to be ignored. This is one attempt at ignoring the error messages in hive test result comparisons - where error messages are nested within the result json https://github.com/ethereum/hive/pull/1399

**s1na** 15:44
btw on the order of operations: one idea is for test cases to come with a set of acceptable error codes. As a way of saying the following tx has invalid gas price, too low nonce and insufficient balance. The test should pass on each of those error codes


### 2026-05-13

**boma_naps** 12:28
Hello <@372731338031366165> <@259648573401071617> <@194432762315407360> <@1345762296873619456> This is the agenda for the next call. Please feel free to add to it or ping me about anything that should be here that I might have missed. https://github.com/ethereum/pm/issues/2056

**boma_naps** 12:28
cc <@489914064919855114> <@809723543923064845>


### 2026-05-18

**boma_naps** 15:02
cc <@194432762315407360> <@372731338031366165>

**mysticryuujin** 16:33
New method is being proposed under the testing namespace: [testing_commitBlockV1](https://github.com/ethereum/execution-apis/pull/801)


### 2026-05-19

**wjmelements** 07:47
this method is now merged for every client but besu

**svlachakis** 12:28
Hello <@962726279336046633> , <@259648573401071617> <@194432762315407360> 

The Hive rpc-compat test feeds Nethermind this genesis:

`{
  "config": {
    "depositContractAddress": "0x0000000000000000000000000000000000000000",
    ...
  }
}`

But the mapper ignores that field and overwrites it with: [0x00000000219ab540356cBB839Cbe05303d7705Fa](https://github.com/ethereum/hive/blob/master/clients/nethermind/mapper.jq#L164)

**.fjl** 12:29
I can change it in hivechain

**.fjl** 12:29
we should use the mainnet address

**svlachakis** 12:29
thanks a lot! please send me the PR over if possible when you can!


### 2026-05-20

**boma_naps** 00:20
Quick check before I bump the meta-schema dep the only Go binding for OpenRPC 1.4   right now declares its module path under a personal namespace  (github.com/zcstarr/spec-types/...) even though the repo lives at github.com/open-rpc/spec-types. Are you  okay with that landing in tools/go.mod, or  should I ask zcstarr to re-tag under the canonical org path first?  cc <@372731338031366165> <@194432762315407360>

**mysticryuujin** 00:36
Quick check before I bump the meta-

**zcstarr** 01:13
I'll have a look at it must be a bug and I'll recut a release


### 2026-05-22

**svlachakis** 10:52
<@194432762315407360> any updates on this one?

**.fjl** 19:22
it will take me over the weekend to update it, sorry


### 2026-05-23

**lukaszrozmej** 09:24
<@372731338031366165> something that might interest you, we implemented direct streaming to wire from evm for debug_trace endpoints and achieved up to 99,99% memory reduction on the server: https://github.com/NethermindEth/nethermind/pull/11693 + big performance increase

The only downside is it is streaming so if something breaks in the middle (timeout, exception), user gets torn response.

**lukaszrozmej** 09:25
We will do the same for trace_ endpoints

**lukaszrozmej** 09:33
[attachment: image.png]


### 2026-05-25

**soubhiksmp77** 05:31
gm, can anyone please tell me why the data field should be absent while returning an error in the rpc-compat tests?
Like this
 `response differs from expected (-- client, ++ test):
{
  "error": {
    "code": -32602,
    -- "data": "hex string without 0x prefix at line 1 column 3"
  }`

**boma_naps** 08:31
the fixture skips data because the spec doesn't define one it's optional per JSON-RPC 2.0 and I think the  client you are running is leaking Go's parser message, and you are  hitting a diff because rpc-compat strips error.message before comparing but not error.data really a gap in the matcher over in ethereum/hive, though dropping data on your side will get you green in the meantime I think before the fix.


### 2026-05-26

**kclowes** 17:07
PSA - I opened [an issue](https://github.com/ethereum/pm/issues/2075) for next call.  The OpenRPC grant is wrapping up, so I'd like to get the PRs listed in the agenda merged after the call. The PRs have the new linter in, and tag and versioning support. I think <@489914064919855114> has demoed them already, but wanted to flag in case anyone wants to look at the code before it goes in. cc/ <@372731338031366165> <@194432762315407360> <@962726279336046633>


### 2026-05-27

**madmanu01** 15:00
**Subject: `eth_*` state methods — block param required vs default-to-latest** (ref: [NethermindEth/nethermind#11764](https://github.com/NethermindEth/nethermind/issues/11764))

Nethermind currently defaults the block parameter to `latest` when it's omitted on the 5 state-reading methods: `eth_getBalance`, `eth_getStorageAt`, `eth_getTransactionCount`, `eth_getCode`, `eth_getProof`.
The [execution-apis spec](https://github.com/ethereum/execution-apis/blob/main/src/eth/state.yaml) marks the Block param `required: true` for all of these methods, so NM's default-to-latest behaviour is non-compliant and other clients may reject requests that omit the block param.
Internally we evaluate that defaulting to `latest` is ergonomic and consistent with how NM treats several other endpoints, so some of us see it as a feature rather than a bug.
**Proposal:** relax the spec, mark the Block param `required: false` (default `latest`) for the state methods, matching the already-optional behaviour of `eth_call` / `eth_estimateGas` / `eth_createAccessList` in [`execute.yaml`](https://github.com/ethereum/execution-apis/blob/main/src/eth/execute.yaml). That would make the default-to-latest behaviour spec-legal and let other clients opt in.

**madmanu01** 15:00
Would like to discuss in the next RPC Standards call. Curious whether other teams would also prefer the relaxed default.

**mysticryuujin** 15:04
The problem with "opt-in" is that it allows developers to write shitty code that works with one client because they happen to be testing with that one client, that then doesn't work with the other 4+ clients and breaks as soon as they switch RPC providers. It's the same argument we had with Besu about accepting decimal numbers over "0x" hex strings.

**mysticryuujin** 15:07
If we specify that the default is "latest" and if omitted that we accept it as latest, and then enforce compliance via the hive tests with a test case that explicitly omits the block tag, then fine. But it can't be "opt-in" it needs to be implemented by all client.

**madmanu01** 15:56
I completely agree with you (sorry, I misused the term 'opt-in'). The proposal is to change the spec and mandate the default-to-latest behavior for all clients.

**ajsutton** 20:05
Can we support decimal numbers while we're there?


### 2026-05-28

**sky.cactus** 02:24
Yes, as long as it is standardized across clients.

**sky.cactus** 02:25
Returning decimal numbers is a bit more of a problem, especially in fields that may be larger than 52 bits.

**mysticryuujin** 02:35
The problem with decimal numbers is that "123" and "0x123" are not the same number but in this case you have ambiguous behavior. Did the user mean to send a hex but forgot the 0x prefix or did they actually mean 123? And then you also have the problem of representing large numbers and cross language support for them.

The only winning move is not to play.

**sky.cactus** 05:17
A. Numbers in JSON should **NOT** be put into strings, they should be numbers.  This is also why they should be limited to places where the value is less than 2^52.
B. The leading 0x completely disambiguates it.  If some software a user is using allows them to screw this up, that is a bug in the software, not the protocol.

**mysticryuujin** 12:33
Numbers in JSON being limited to 2^52 in an environment where we very often have larger numbers is a reason to not use them. One quick Google search will show that the most often sited "workaround" to that problem is putting large numbers in quotes.

The leading 0x removing ambiguity is another reason not to use numbers in their place.

The same software argument can be made about converting from 0x to decimal, it's trivial, do it in the software, but it prevents people from making dumb mistakes by not accepting them in the JSON-RPC body of requests the client doesn't control.

**sky.cactus** 12:47
There are some fields that I think are fine with number.  Block Number for example isn't reasonable to exceed 2^52.

**sky.cactus** 12:47
Gas limit similarly, doesn't really make any sense bigger than 2^52.

**sky.cactus** 12:48
We shouldn't allow using `number` for the `value` field.

**mysticryuujin** 12:49
Yeah, but shouldn't and someone's gonna do it anyway are not the same 😅 so by just not accepting it in the POST, you prevent silly footguns

**mysticryuujin** 12:49
I don't have an problem with numbers being returned by the API (where they make sense)

**sky.cactus** 12:49
I am assuming we are talking about building out a test suite and spec/schema that is very strict about which fields can be `number` and which must be `hex string`?

**mysticryuujin** 12:52
Yeah, pretty much, my concern mostly lies in the request schema, not the response, since we can test the responses across all clients, but we can't control the request.

**sky.cactus** 13:12
You can control the request schema that is accepted.

**sky.cactus** 13:13
Have tests like `responds with error when user provides 'value' as number`.

**mysticryuujin** 13:13
Yes, that's what we've been talking about, that's what besu was doing "wrong" and we asked them to fix it, and what started this conversation haha

**mysticryuujin** 13:15
They were accepting non 0x prefixed numbers

**sky.cactus** 13:18
For gas limit or for value?  Or all of them?

**mysticryuujin** 13:19
I think it was BlockNumber

**sky.cactus** 13:19
That one feels like number should be allowed.  If they are allowing numbers for value then I would fully agree with you that there should be compliance tests that they would fail in this scenario.

**kclowes** 15:56
Added to the agenda!


### 2026-06-01

**r.man33** 01:49
Hey there! 👋

We’re excited to announce that our company is looking for talented individuals to join our team:

Beta Tester: Earn $20-30/hour, no prior experience needed.
Moderator: Get paid $450/week.
Developer: Skilled in Rust, Python, or C++? Let's discuss your rate!
Community Manager: Make $800/week.
NFT Artist: Compensation is negotiable.
Advertisers: Pay is negotiable.
Media/Ambassadors: Let's negotiate your rate.
Interested? Drop us a DM! 🤝

And don’t forget to send a friend request!

**r.man33** 01:49
@everyobe

**sky.cactus** 02:45
<@&595685821026271242> (feel free to delete this ping)


### 2026-06-03

**mysticryuujin** 16:30
I've opened a [new issue](https://github.com/ethereum/execution-apis/issues/817) in execution-apis - we can't really move forward with Error Code Standards until we make a decision on which way to go here. I think it's important to get everyone's buy in one way or another.


### 2026-06-05

**svlachakis** 20:48
<@972869819747696693> <@372731338031366165> <@259648573401071617> <@194432762315407360> 

`eth_capabilities` hive rpc-compat fixtures need to be relaxed (speconly)

The eth_capabilities/*.io fixtures ([#755](https://github.com/ethereum/execution-apis/pull/755)) can't work as exact-match tests, because the response is inherently client/config-specific. On the same chain, retention differs per client - e.g. Nethermind reports a 128-block state window and no tx/log window, while geth ([#33886](https://github.com/ethereum/go-ethereum/pull/33886)) reports way more. Only head is client-agnostic.

The current fixtures also don't match any real node - they look hand-copied from geth's `buildCapabilities` unit-test vectors rather than generated (I think there's no testgen generator for the method):
1. head pairs number: 0x13f8e3a with the mainnet genesis hash, but geth derives both from one `CurrentHeader()`, so the pair is always consistent - impossible to produce.
2. `receipts.deleteStrategy`: window, but geth never emits a window for receipts (code and its own test).

Should these be marked speconly (validate against the schema/types) rather than exact-matched? I think exact values can't be portable across clients here.


### 2026-06-08

**s1na** 12:50
Ah yes this needs fixing. makes sense to have them as speconly.


### 2026-06-09

**soubhiksmp77** 09:04
gm, can anyone please tell me, if a precompile is moved from A to B for eth_simulate, would B be warmed ? I am seeing exactly 2500 gas  mismatch..

**s1na** 09:42
It should not be warmed, are you seeing that it is warmed?

**svlachakis** 11:14
is it planned to be fixed?

**s1na** 11:46
Chase made a PR: https://github.com/ethereum/execution-apis/pull/819


### 2026-06-11

**boma_naps** 22:17
Hi everyone! I've opened up this issue for our next call: https://github.com/ethereum/pm/issues/2120

We finally have our beta 7 release of the website 🎉

Please, if there's anything missing in here that should be added, ping me or comment on the issue.  cc <@372731338031366165> <@194432762315407360> <@259648573401071617> <@504282618372554752> <@809723543923064845> <@489914064919855114> <@1345762296873619456>


### 2026-06-12

**mysticryuujin** 14:14
<@&652918665943056397> - can you [PTAL at this issue](https://github.com/NethermindEth/nethermind/issues/11979)

**svlachakis** 14:15
sure, already assigned

**mysticryuujin** 14:19
It's entirely possible that this is actually the desired behavior, since you guys are the original implementation and we need to re-write the go-ethereum implementation but idk it seems wrong at first glance, but I'm not the consumer of the API so feedback welcome 😅

**svlachakis** 14:46
who can add me to <@&652918665943056397> btw? <@372731338031366165> can you?

**mysticryuujin** 14:54
Someone from Nethermind would have to vouch for you first, you should probably get a role in the Nethermind server first


### 2026-06-15

**boma_naps** 15:01
cc <@372731338031366165> <@504282618372554752> <@194432762315407360>

**kclowes** 16:51
I just merged support for block tags in eth_getLogs, (https://github.com/ethereum/execution-apis/pull/785) and eth_baseFee (https://github.com/ethereum/execution-apis/pull/795)

**boma_naps** 16:54
Hello <@1345762296873619456> <@628018527470616606> ,

We have this PR for `add fillTransaction`, which drops the `raw` field as per your request here: https://github.com/ethereum/execution-apis/issues/508#issuecomment-4380914492.

Could you please review this PR: https://github.com/ethereum/execution-apis/pull/803 so we can be sure the current state addresses your concerns properly?


### 2026-06-16

**smimz** 07:32
Hey <@372731338031366165> <@172932172657721344> <@194432762315407360> , apologies could not join the call yesterday to discuss the RPC error codes, I listened to the recording & happy to jump on a separate call to make progress or we could start a thread here, please let me know

**smimz** 07:38
The non standard errors are the ones defined in the [eip-1474](https://github.com/ethereum/EIPs/blob/master/EIPS/eip-1474.md), but i do think we could define these codes properly in its own category

**sambhavjain6766** 15:58
hello <@259648573401071617> <@194432762315407360>  in execution apis https://github.com/ethereum/execution-apis/blob/fd3ddbf38d16f4d2a2af12839128db25a018bce5/src/error-groups/rpc-non-standard-errors.yaml#L9 -32003 is for **transaction rejected** & https://github.com/ethereum/execution-apis/blob/fd3ddbf38d16f4d2a2af12839128db25a018bce5/src/error-groups/rpc-non-standard-errors.yaml#L3 -32000 is for invalid input but in **eth_call for errors like OOG we get error code as -32000 instead **

 In geth -32003 is mentioned for https://github.com/ethereum/go-ethereum/blob/cb387c9bc32dddad0530be795f80f0744be8a927/rpc/errors.go#L63 err response too large

**s1na** 19:46
Yes so there are conflicting error codes in some places now. -32000 is a general error code which doesn't indicate much in itself


### 2026-06-17

**boma_naps** 08:59
Add eth_fillTransaction · Issue #508 · e...

**sambhavjain6766** 18:45
<@259648573401071617> <@194432762315407360> in hive test for eth-config , the test still expect zero address for deposit contract address see (https://github.com/ethereum/execution-apis/blob/main/tests/eth_config/get-config.io) but in this recent commit it was changed to fallback to mainnet address https://github.com/ethereum/hive/pull/1530 i checked on ethpandaops it is failing for all clients

**sambhavjain6766** 18:47
a pr is already created nw


### 2026-06-22

**mysticryuujin** 02:57
Getting closer 🤣


### 2026-06-23

**yperbasis** 12:36
We're working on GraphQL conformance in Erigon. Please review https://github.com/ethereum/hive/pull/1539, https://github.com/ethereum/hive/pull/1540, https://github.com/ethereum/hive/pull/1545.


### 2026-06-26

**madmanu01** 16:05
Hello guys <@259648573401071617> <@194432762315407360> , when you have time I'd love to have some feedback for https://github.com/ethereum/go-ethereum/pull/35129#issuecomment-4718673493 .


### 2026-06-28

**boma_naps** 09:35
Hello <@372731338031366165> <@194432762315407360> is there a way to block this person https://github.com/moonrager13 as they're spamming the repo

**nixo.eth** 21:14
^ cc <@92949269501194240>

**midnite** 21:31
Done. <@194432762315407360>  let me know if any concerns with this


### 2026-06-29

**boma_naps** 15:01
https://github.com/ethereum/pm/issues/2141 cc <@372731338031366165> <@194432762315407360>

**.fjl** 15:02
I will join in 5 sorry


### 2026-06-30

**01ahmad** 14:10
gmgm all 🫡 ahmad here from the RPC standards calls on Mon.

**minage_17933** 23:53
[attachment: image.jpeg]
[attachment: image.jpeg]


### 2026-07-01

**svlachakis** 16:43
<@194432762315407360> please review https://github.com/ethereum/go-ethereum/pull/35271


### 2026-07-02

**boma_naps** 15:20
I will join in 5 sorry


### 2026-07-06


### 2026-07-13

**mysticryuujin** 15:04
https://github.com/ethereum/pm/issues/2154

**mysticryuujin** 15:22
Meeting was short but TL;DR: we want to get these merged:
- https://github.com/ethereum/execution-apis/pull/803
- https://github.com/ethereum/execution-apis/pull/801

Close this:
- https://github.com/ethereum/execution-apis/pull/787

And we need <@194432762315407360>'s help or maybe <@543900561460822016> to upgrade the hive chain tests to Osaka
Hack PR: https://github.com/ethereum/hive/pull/1567

In theory we could cut a v1.0.0 release of the repo ( <@504282618372554752> ), but go-ethereum won't pass unless we upgrade the chain:
https://github.com/ethereum/execution-apis/pull/846

**kclowes** 16:28
I suspect I’ve been booted from the org so don’t have permissions but can check in a bit. Docs are good if you have permissions and happy to answer questions/walk you through if needed


### 2026-07-20


### 2026-07-27

**boma_naps** 10:56
Hello, JSON RPC breakout #32: https://github.com/ethereum/pm/issues/2172

Please comment on the agenda for any discussion points that I missed, and also about the error codes discussion. We had some unfinished discussion on that, which we need <@194432762315407360>  ,  <@259648573401071617>  and <@809723543923064845> to guide us through the next steps to push this further.
cc <@372731338031366165>

**boma_naps** 10:59
<@654267572107083777> , could you please approve this PR one more time? https://github.com/ethereum/execution-apis/pull/848

There was an additional commit after your previous approval. We’d like to get this merged if everything looks okay. Thanks!

**tersec** 13:06
will check yeah

**smimz** 15:31
Hello <@172932172657721344>  <@194432762315407360> , Just wanted to check back in about the error codes, would be nice to unblock this so the clients can start implementing it, happy to jump a call between us to give it another discussion 
cc <@372731338031366165> <@962726279336046633>

**tersec** 16:58
looks fine


### 2026-07-30

**fab_10** 13:07
I have a question about `testing_buildBlockV1` https://ethereum.github.io/execution-apis/api/methods/testing_buildBlockV1 and its behavior when there is a hard fork, for example what should happen when the EL passes form Osaka to Amsterdam?

**boma_naps** 15:11
From my understanding, the fork follows payloadAttributes.timestamp against client's fork schedule let say for example  Amsterdam timestamp on an Osaka parent will build a full Amsterdam block blockAccessList + slotNumber, and unlike the versioned getPayload/fcU there's no V2 or -38005 error, the method  tracks timestamp fork. one thing here to note is testing_buildBlockV1.yaml is still on the V3 shapes while we have engine/amsterdam.md already defines the fields, but I believe geth and the eels/build-block simulator already expect the Amsterdam output, so the yaml just needs a PR to catch up.

**boma_naps** 15:12
cc <@372731338031366165>  <@194432762315407360>

**fab_10** 15:26
ok so it should completely ignore the chain hard fork, and decide what to do based on the input timestamp

**boma_naps** 15:34
exactly, it still uses the chain's fork schedule, it just ignores what fork the parent was on and picks the rules from the input timestamp would also like <@372731338031366165>  and <@194432762315407360>  to weigh in on this since they authored the spec.

**mysticryuujin** 15:36
I authored the spec based on the Nethermind and Geth implementations 🫣 which was written for the testing teams, so it being underspecified is not unexpected 😅

**mysticryuujin** 15:39
I don't think we have a way to write a test fixture for a test AT a fork block either 🤔

**boma_naps** 15:57
ooh alright, maybe it would  be nice if the yaml stated the fork rule explicitly, fork follows attributes timestamp, Amsterdam shapes in the schemas am not sure if this makes sense? also one idea for the AT - fork case since the test chain is pre-generated past all its forks, we could add a future dated fork time e.g amsterdamTime past the chain end to the test genesis, then a fixture calling buildBlockV1 with a timestamp after activation would capture the transition block exactly the only real dependency is geth supporting amsterdamTime in the genesis config when the chain is regenerated.


### 2026-07-31

**edgl_dev** 08:24
https://github.com/ethereum/execution-apis/pull/856


### 2026-08-03


### 2026-08-10

**boma_naps** 10:41
JSON RPC breakout #32 https://github.com/ethereum/pm/issues/2185

**boma_naps** 10:42
cc <@372731338031366165>  <@194432762315407360> <@809723543923064845>

**.fjl** 12:29
Hi, sorry I'm still OOO today


### 2026-08-17


### 2026-08-20

**joshklop** 22:30
Wanted to highlight [this](https://github.com/ethereum/execution-apis/pull/865#issue-5208428896) suggested spec adjustment that would fix an issue we (OP Labs) hit on the Plataberget testnet. Many clients already implement it.

**mysticryuujin** 22:55
Require debug_getRawReceipts to accept a...


### 2026-08-24

**boma_naps** 09:53
JSON RPC breakout #33 https://github.com/ethereum/pm/issues/2198#issue-5233046993

**boma_naps** 09:53
cc <@372731338031366165> <@194432762315407360> <@809723543923064845>

**mysticryuujin** 15:36
Last call for feedback on this PR:
https://github.com/ethereum/execution-apis/pull/801

**boma_naps** 16:18
We can cc <@&836981603216654336> <@&1498675099480363029> <@&652918665943056397> <@&688090867927482525> <@&688101493978562687> <@&1070471163219824730>

**svlachakis** 16:20
Nethermind is fine with it

**wolovim** 17:23
RPC 33


### 2026-08-25

**mysticryuujin** 14:52
I posted this in the STEEL discord but I'll post here too:

If we upgrade hivechain to glamsterdam, most clients start failing a bunch more tests:

https://github.com/ethereum/execution-apis/pull/867

There's a table and a brief AI generated summary of the new failures


### 2026-08-26

**soubhiksmp77** 14:42
We are not including slotNumber in eth_simulate result right?


### 2026-08-27

**mysticryuujin** 19:03
Currently it looks like only reth is including it, but it's not been specified yet as to the correct behavior.

Issue: https://github.com/ethereum/execution-apis/issues/868


### 2026-08-31


### 2026-09-02

**mysticryuujin** 13:20
I need additional input on the [callTracer spec](https://github.com/ethereum/execution-apis/pull/855), specifically what to do about `logs[].index` - geth counts block-globally, erigon/reth transaction-locally, nethermind omits it.

My intuition is that it should be the block's global log index matching Geth, however, it does bring into question what the index would be when doing `debug_traceTransaction` I could see the argument to go with erigon/reth style there, but I still lean towards the log index should match the block's log index.

Does anyone have a strong opinion here? I'd prefer to not have it be undefined and differ per client.


### 2026-09-04

**m.kalinin** 10:08
After Rest-SSZ spec is merged into Engine API, I am wondering how should we proceed with the maintenance of the specification. If there was a discussion around that during the dedicated calls, could anyone please share the summary of the decisions made. cc <@360491619402776577>


### 2026-09-07

**boma_naps** 14:41
JSON RPC breakout #34 https://github.com/ethereum/pm/issues/2213

**mysticryuujin** 16:05
In order for us to update the hivechain to glamsterdam we still need to solve the eth_simulateV1 spec changes. I've created a [proposed spec change PR here](https://github.com/ethereum/execution-apis/pull/881) - if you're familiar with eth_simulateV1, please review, comment, thumbs up, whatever.

This will unblock a bunch of PRs and standing issues if we can get alignment.

**wolovim** 19:08
RPC 34


### 2026-09-14


### 2026-09-21

**dhanush0512** 17:20
https://eipsinsight.com/calls/rpc/035

**mysticryuujin** 17:37
It's not urgent but I did update the callTracer standard to enforce the log index behavior across clients and opened draft PRs against each client to align - they're in draft but in theory they can be merged - my hope is to just get a few more eyes on it.

**wolovim** 18:00
https://forkcast.org/calls/rpc/035/?summary=notes


### 2026-09-23

**milonite** 15:28
https://x.com/typedarray/status/2102466962110492679 nice endpoints from monad


### 2026-09-24

**boma_naps** 12:57
I have this opened https://github.com/ethereum/execution-apis/pull/900


### 2026-09-25

**lukaszrozmej** 20:46
Trustless?


### 2026-09-28


### 2026-09-29

**wighawag** 10:56
Heads-up on EIP-8037 and RPC: in geth master, eth_call / debug_traceCall / eth_simulateV1 (non-strict) get only 2^24 - intrinsic gas of execution gas once Amsterdam is active, even with a 50M gas cap, because the reservoir split in initRuntimeGasBudget ignores SkipTransactionChecks. Views that compute more than ~16.7M gas (on-chain SVG NFTs etc.) work today and fail with a plain "out of gas" after the fork. Repro with `geth --dev --override.amsterdam 0` + curl: https://github.com/ethereum/go-ethereum/issues/35838. Is this intended, and should other clients do the same?

**mariusvanderwijden** 13:14
This is intended behavior, we limit the amount of regular gas to 1 << 24. Transactions larger than that will also fail today on mainnet, they only work on eth_call not when you actually send the tx


### 2026-10-05

**boma_naps** 12:24
JSON RPC  breakout #36 https://github.com/ethereum/pm/issues/2258

**wolovim** 18:21
RPC 36


### 2026-10-09

**nohnlee** 07:11
Task Brief: JSON-RPC Integration & Node Endpoint Standardization
Objective:
I need assistance reviewing, implementing, or testing updates related to Ethereum JSON-RPC Breakout Call #36 (⁠ethereum/pm#2258⁠) for our node infrastructure and interaction layer.
Scope of Work:
1. Review & Compatibility Check: Review the latest RPC standards and spec updates discussed in Breakout #36 (e.g., standardizations for diagnostic traces, execution API methods, or WebSocket subscription behaviors) against our current node/client setup.
2. Endpoint Configuration / Scripting: Ensure our Web3 provider scripts, RPC endpoints, and custom transaction execution pipelines align with the updated JSON-RPC schemas and response formats.
3. Testing & Verification: Run diagnostic tests on our custom RPC call wrappers to verify error codes, response structures, and gas estimation calls return expected formats across target execution clients.
Deliverables:
 Updated/verified RPC connection scripts or node wrapper modules.
 Brief documentation or test logs confirming compatibility with the updated JSON-RPC standard.
Next Steps & Context Needed
To help me tailor this brief specifically for your project before you assign it:
1. What specific framework or stack is your developer working with? (e.g., Ethers.js, Web3.js, Viem, Hardhat, Foundry, or direct Python/Node RPC wrappers)
2. Which execution client or RPC provider are you targeting? (e.g., Geth, Reth, Besu, Alchemy, QuickNode, or a self-hosted node)
3. Are you fixing a specific broken RPC call/error right now, or preparing for an upgrade?


## Thread: @Chase Wright have there been any


### 2026-02-20

**mysticryuujin** 14:56
I'm a bit AFK for the rest of the week so I can investigate more next week but to my knowledge, no, not really. There's generic JSON-RPC benching tools but they don't "focus" on eth_getLogs. Plus all of the benchmarking tools that exist today are not that great. And "published" results are mostly non existent. There's a handful of tools that CAN benchmark the method, but nothing purpose built.

**mysticryuujin** 14:56
Maybe the Nethermind guys have something since they just released that press release of their new index

**boma_naps** 16:16
I don’t think so too


### 2026-02-23

**abcoathup** 00:55
Nethermind apparently did some benchmarks for with /without log index.
https://www.nethermind.io/blog/speeding-up-eth-getlogs-at-scale


## Thread: Add eth_fillTransaction · Issue #508 · e...


### 2026-06-17

**boma_naps** 08:59
cc <@628018527470616606> <@1345762296873619456> sorry for the double ping


### 2026-06-18

**svlachakis** 08:20
Hi, <@962726279336046633> , looks good to me - security concern seems addressed

**boma_naps** 09:53
cc <@194432762315407360> Can we merge now?


## Thread: Add testing_buildBlockV1 RPC Method by M...


### 2026-04-09

**mysticryuujin** 20:47
For the gas, can we just update the client config in the json-rpc compact tests to set the same value on Nethermind?

For blockValue, I don't know off the top of my head

I think slotNumber it's probably not intentional, would have to double check.

And I would have to double check but I think the mempool test is SpecOnly so it just has to match the format/fields, not perfect match the values.

**newmanifold000** 21:11
Yes, we can update the client config. Should that go directly in hive's client config, or in also forkenv.json? Since this only affects rpc-compat tests, forkenv.json seems like the right place.

For blockValue, geth passes 0 for buildBlock tests [here](https://github.com/ethereum/go-ethereum/blob/master/miner/payload_building.go) so the generated fixtures all have 0.

Oh and the mempool test doesn't have the speconly comment

**mysticryuujin** 21:12
I think there's a client config file in the rpc-compat folder

**mysticryuujin** 21:12
I'm afk but can look later.

**newmanifold000** 21:17
Thanks! Is there anything i can do here to help? 

Also `SlotNumber` issue seems to be because geth shares the same struct `ExecutableData`  and doesn't omit when its null but that shouldn't exist for ExecutionPayloadV3 (pre glamsterdam)

**mysticryuujin** 21:23
We can probably update it to omit null, we'll have to check if V4 can omit or it needs more changes on the geth side.

**newmanifold000** 21:45
I think If amsterdam is active then field shouldn't be null in first place so adding omitempty should be fine, I am not that familier with geth's codebase so probably you can confirm on that later.


### 2026-04-10

**newmanifold000** 23:39
<@372731338031366165> In case you are busy I can open a PR for Geth and for execution-api fixtures if thats fine? 
Basically omit the SlotNumber, pass Effective fees for blockValue on geth's side and marking mempool test spec only in execution-apis.

I can't find the client specific config file in rpc-compat folder tho 😅

**mysticryuujin** 23:46
Sorry, I'm on PTO at the moment. That's fine by me. I'll be back Monday.


### 2026-04-11

**newmanifold000** 00:01
No worries I'll get the PRs up in the meantime. Thanks for the quick responses on all of this.

**newmanifold000** 17:46
Opened the PRs, Please take a look when you are back
https://github.com/ethereum/go-ethereum/pull/34704
https://github.com/ethereum/execution-apis/pull/783


### 2026-04-14

**mysticryuujin** 13:53
btw, Nethermind Hive config is here: https://github.com/ethereum/hive/blob/master/clients/nethermind/test.json

**mysticryuujin** 13:54
But I'm not sure there's a way to modify the config for json-rpc compat only

**mysticryuujin** 13:59
```
  Option 1: Add a custom HIVE_ env var (recommended)

  Add a new environment variable to forkenv.json and handle it in mkconfig.jq. For example, if you wanted to change a Nethermind JsonRpc setting:

  1. In simulators/ethereum/rpc-compat/tests/forkenv.json, add your custom variable:
  "HIVE_NETHERMIND_MY_SETTING": "value"

  Option 2: Set the env var directly in main.go

  Instead of putting it in forkenv.json, you can modify clientEnv in the rpc-compat simulator's main.go after loading it:

  clientEnv.Set("HIVE_NETHERMIND_MY_SETTING", "value")

  This keeps the change entirely within the simulator code.
```

**mysticryuujin** 13:59
That seems like it might work


### 2026-04-16

**newmanifold000** 03:26
Oh, https://github.com/ethereum/hive/blob/master/clients/nethermind/test.json seems to be unused by hive, i had to modify [mkconfig.jq](https://github.com/ethereum/hive/blob/master/clients/nethermind/mkconfig.jq) to enable Testing module previously.

**newmanifold000** 03:39
Yeah, the forkenv.json way should work, but I'm thinking maybe the spec should mention that 60M is the targeted gas limit, or 
perhaps we should the gas limit target as requested in another [comment here](https://github.com/ethereum/execution-apis/pull/710#discussion_r2944088614) in the test_buildBlockV1 RPC request?. Otherwise, every other client needs to change the hive configurations.

**newmanifold000** 09:37
Ohi  just saw the discussion here on target gas linit:  https://discord.com/channels/595666850260713488/804019759934078987/1493980808699183237


### 2026-04-19

**newmanifold000** 22:14
<@372731338031366165> Sorry to bother again, but do I need to tag someone else for this https://github.com/ethereum/execution-apis/pull/783 to be merged?

**mysticryuujin** 22:16
I can't merge, only <@194432762315407360> can merge, I asked him to review last week. Maybe it can be reviewed tomorrow.

**newmanifold000** 22:36
Thanks


## Thread: Hive Summary (rpc-compat) - 2026-02-08


### 2026-02-09


## Thread: Hive Summary (rpc-compat) - 2026-02-14


### 2026-02-16


### 2026-02-19

**parithosh** 15:46
<@&688101493978562687> seems like you have more failures than before, do you already know the cause?

**funnygiulio** 15:47
welp I know what to give to my agent next

**funnygiulio** 15:48
so rpc-compat fails some tests? roger

**funnygiulio** 16:25
<@199561711278227457> does hive rpc compat accout for blockTimestamp field recently added

**funnygiulio** 16:25
To tyByHash. It was added a month ago

**canepat** 16:26
yep, we have the same number of failures as geth/nethermind because hive tests are not yet updated to handle blockTimestamp field and changed error code in eth_simulateV1

**funnygiulio** 16:26
Wow the AI Agent just mogged EthPandaOps

**funnygiulio** 16:26
Brutal

**parithosh** 16:28
<@372731338031366165> How do we get rpc compat to use the newer tests? is it just missing a release?

**mysticryuujin** 17:18
afaik hive pulls from execution-apis main branch right now, and Felix merged a bunch of stuff including the timestamp checks

**mysticryuujin** 17:27
The last hive testrun I see is Feb 14th, probably just need to run it again

**mysticryuujin** 17:27
This was merged 3 days ago:
https://github.com/ethereum/execution-apis/pull/749

**mysticryuujin** 17:28
and tests were re-generated: https://github.com/ethereum/execution-apis/commit/ea551e5e29742d2bcfdfb68ec4ce76095d9f9577

**parithosh** 17:33
awesome, prolly just need to wait then!

**parithosh** 17:33
thanks for checking


### 2026-02-23


## Thread: Hive Summary (rpc-compat) - 2026-03-01


### 2026-03-02


## Thread: Hive Summary (rpc-compat) - 2026-03-08


### 2026-03-09


## Thread: Hive Summary (rpc-compat) - 2026-03-15


### 2026-03-16


## Thread: Hive Summary (rpc-compat) - 2026-03-22


### 2026-03-23


## Thread: Hive Summary (rpc-compat) - 2026-03-29


### 2026-03-30


## Thread: Hive Summary (rpc-compat) - 2026-04-05


### 2026-04-06


## Thread: Hive Summary (rpc-compat) - 2026-04-12


### 2026-04-13


## Thread: Hive Summary (rpc-compat) - 2026-04-19


### 2026-04-20


## Thread: Hive Summary (rpc-compat) - 2026-04-26


### 2026-04-27


## Thread: Hive Summary (rpc-compat) - 2026-05-03


### 2026-05-04


## Thread: Hive Summary (rpc-compat) - 2026-05-10


### 2026-05-11


## Thread: Hive Summary (rpc-compat) - 2026-05-17


### 2026-05-18


## Thread: Hive Summary (rpc-compat) - 2026-05-24


### 2026-05-25


## Thread: Hive Summary (rpc-compat) - 2026-05-31


### 2026-06-01


## Thread: Hive Summary (rpc-compat) - 2026-06-07


### 2026-06-08


## Thread: Hive Summary (rpc-compat) - 2026-06-14


### 2026-06-15


## Thread: Hive Summary (rpc-compat) - 2026-06-21


### 2026-06-22


## Thread: Hive Summary (rpc-compat) - 2026-06-28


### 2026-06-29

**mysticryuujin** 03:48
Whac-A-Mole


## Thread: Hive Summary (rpc-compat) - 2026-07-02


### 2026-07-06


## Thread: Hive Summary (rpc-compat) - 2026-07-12


### 2026-07-13


## Thread: Hive Summary (rpc-compat) - 2026-07-19


### 2026-07-20


## Thread: Hive Summary (rpc-compat) - 2026-07-26


### 2026-07-27


## Thread: Hive Summary (rpc-compat) - 2026-08-02


### 2026-08-03

**__flcl** 07:43
a couple of fixes https://github.com/ethereum/hive/pull/1585 https://github.com/ethereum/hive/pull/1581


## Thread: Hive Summary (rpc-compat) - 2026-08-09


### 2026-08-10


## Thread: Hive Summary (rpc-compat) - 2026-08-16


### 2026-08-17


## Thread: Hive Summary (rpc-compat) - 2026-08-23


### 2026-08-24


## Thread: Hive Summary (rpc-compat) - 2026-08-30


### 2026-08-31


## Thread: Hive Summary (rpc-compat) - 2026-09-06


### 2026-09-07


## Thread: Hive Summary (rpc-compat) - 2026-09-13


### 2026-09-14


## Thread: Hive Summary (rpc-compat) - 2026-09-20


### 2026-09-21


## Thread: Hive Summary (rpc-compat) - 2026-09-27


### 2026-09-28


## Thread: I was not aware testing_buildBlockV1 was


### 2026-04-15

**mysticryuujin** 14:26
Can you elaborate on how you think this would work? I don't really follow. You can pass it transactions and those txs have to be included in the block response, but it's not really clear to me what you're asking for the JSON-RPC to support?

Can you open a PR or suggest how it would work? What is being passed into the JSON-RPC request and what is the expected response change?

**mysticryuujin** 14:29
Even a mock example in an issue might help

**jochembrouwer** 14:29
This suggestion: https://github.com/ethereum/execution-apis/pull/710/changes#r2944088614
Allow testing_buildBlockV1 to set the gas target for the block (so to increase/decrease block gas limit). It would move as fastest to the target (so within the 1/1024 increase/decrease rules)

**mysticryuujin** 14:30
Yes, I kind of understand the words but I do not understand how it would function in practice

**mysticryuujin** 14:30
What key/values/objects would be passed into the JSON-RPC body, and what would the resulting JSON output look like?

**jochembrouwer** 14:31
Ok right I see. I'll draft up a PR to explain

**mysticryuujin** 14:31
The method itself doesn't change the state of the node, it just returns some JSON output back that can be used

**mysticryuujin** 14:31
Thanks


## Thread: I will join in 5 sorry


### 2026-07-02

**boma_naps** 15:20
Hello <@194432762315407360> , I dropped you a DM. Please could you check it when you get the chance? Thank you!


## Thread: It should not be warmed, are you seeing


### 2026-06-09

**soubhiksmp77** 09:49
Yes, probably a bug on our end here, will try to fix, tysm


## Thread: JSON-RPC 21


### 2026-02-23

**wolovim** 19:36
https://forkcast.org/calls/rpc/021


### 2026-02-24

**boma_naps** 06:12
wow this is really nice, thank you


## Thread: Quick check before I bump the meta-


### 2026-05-20

**mysticryuujin** 00:36
I would prefer it sits in the open-rpc repo

**boma_naps** 00:37
cc <@489914064919855114>

**zcstarr** 01:09
yes please use the canonical repo 😄

**zcstarr** 01:12
https://github.com/open-rpc/spec-types

**zcstarr** 01:48
<@962726279336046633> https://github.com/open-rpc/spec-types/releases/tag/go%2Fv0.0.3 should be good to go . Missed this floating through . Nice catch!

**boma_naps** 07:28
Hey  the fix is right but the tag name needs the full sub-path: could you re-tag commit 90f1c373 as generated/packages/go/v0.0.3 so Go module resolution can find it?

**zcstarr** 17:32
Actually yeah a few things actually popped up in the build, there was an artifact that was published with an older build system, that was still tagged on the repo which prevent us from using latest properly and just kind of mucked up the tag system, I had to bump to a greater minor version to correct things. 

Long story short I reset the tags and the versioning is now from the minor version 0.1.1 going forward 

github.com/open-rpc/spec-types/generated/packages/go v0.1.1

and then go get latest will now resolve properly as well . 

just let me know if you hit further issues.

**boma_naps** 18:27
I will check this again and get back to you if any issues


## Thread: Quick question please are the .io test


### 2026-02-12

**nero_eth** 11:16
No, the .io test files are manually written. Which generator are you referring to here?

**boma_naps** 11:20
https://github.com/ethereum/execution-apis/blob/main/tools/testgen/generators.go

**boma_naps** 11:21
when we add the test here then we run against geth to get the .io files


## Thread: RPC 33


### 2026-08-24

**wolovim** 17:23
https://forkcast.org/calls/rpc/033


## Thread: RPC 34


### 2026-09-07

**wolovim** 19:08
https://forkcast.org/calls/rpc/034/


## Thread: Require debug_getRawReceipts to accept a...


### 2026-08-20

**mysticryuujin** 22:55
I'm fine with this change, but there should be a test to go with it.

Unfortunately, ethrex can't currently import hivechain so it basically fails every rpc-compat test anyway 😅 (unrelated to the PR, just a heads up that you'll want to ask ethrex to fix on their end anyway).

**mysticryuujin** 23:06
I can generate a test for it tomorrow and push it to your PR if you want

**joshklop** 23:09
Thanks! I added the test just now.

cc <@&1498675099480363029>

**ivanlitteri** 23:31
Thanks for letting us know. I’ll look into this asap


## Thread: Trustless_


### 2026-09-25


### 2026-09-26

**boma_naps** 17:36
No still the same concern you raised in the issue


## Thread: gmgm all _ ahmad here from the RPC


### 2026-06-30

**01ahmad** 14:11
(btw pardon my semi-lurking during the calls over the past weeks in advance 😅 . I haven't been able to attend the meetings/get involved as much as I'd like over the past few months due mainly to other e.g. full-time job obligations tho am hoping to change that going forward)

**01ahmad** 14:11
anyway, figured i'd ask if anyone has any pointers/guidance on how best to get started becoming more involved with things

**01ahmad** 14:12
I've been reviewing this **discord channel history**, [gh issue archive](https://github.com/ethereum/pm/issues?q=is%3Aissue%20RPC%20Standards) and ofc the jsonrpc specs - very interested in learning more about the openrpc initiative!)


### 2026-07-01

**mysticryuujin** 01:22
The best way to get involved is to simply get involved. Review open issues, review pull requests, test, comment, identify gaps. Everything you need to get started should be in the docs, if it's not, tell us what's missing or wrong. Open PRs to fix.

It's horribly vibe coded but I have a Claude skill that you can also read yourself to teach yourself how everything works from execution-apis specs, testgen, hive, and rpc-compat

https://github.com/MysticRyuujin/rpcwright


## Thread: the fixture skips data because the spec


### 2026-05-25

**.fjl** 19:08
No it is wrong to skip matching data

**.fjl** 19:08
The error data is supposed to be machine-readable and clients must be able to rely on it

**.fjl** 19:09
The error message should be in `message`, which is skipped

**boma_naps** 19:53
I was thinking about it from the matcher side, but you're right sorry for the misinformation.


## Thread: who can add me to @nethermind btw_ @


### 2026-06-12

**ajsutton** 14:55
I can add you, just need someone from the current <@&652918665943056397> group confirm we should.

**__flcl** 14:57
Yep, it's a member of the team

**ajsutton** 14:58
Done.

**ben_a_adams** 14:59
<@1345762296873619456> you’ll have to change your picture yourself though 😉

**svlachakis** 15:04
<@316280621783580673> I'm ugly I prefer incognito but ok, done

**ben_a_adams** 15:04
Can use anything just something different than default discord pic 🙂

**mysticryuujin** 15:05
Steal an NFT

**ajsutton** 15:07
And I just realized my picture is still from my wedding nearly 20 years ago....

**ben_a_adams** 15:09
[attachment: ADD8E333-3CC3-4EA6-820E-BF95A6F697AB.png]

**kamil_chodola** 15:15
Where is a rule for that? 😄

