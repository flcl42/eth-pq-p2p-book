# #infrastructure

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2021-04-27

**atoulme** 21:22
I am looking for best practices when building Ethereum client hosting along 2-3 axis:
* Kubernetes (auto-healing, replication, load balancer)
* Secret management (Vault, HSM)
* Upgrade capability

**atoulme** 21:46
of course starting by rewatching Peter's talk https://www.youtube.com/watch?v=2I_Cfr-OUp4

**Deleted User** 22:20
nice to see this

**atoulme** 23:22
This seems to be the only up to date helm chart I can find to deploy a geth node on mainnet: https://github.com/marlowl/geth-helm

However, it doesn’t have a license, so can’t use it.


### 2021-04-28

**sky.cactus** 00:03
You generally shouldn't be holding secrets in your Ethereum client.

**atoulme** 00:04
Anything with a private key, really. It can be accounts (the keystore that is shipped with geth) or even the node key.

**atoulme** 00:05
that said, yes, you can certainly have your accounts managed elsewhere and only send signed transactions.

**sky.cactus** 00:05
You very much should not be giving private keys to the client.

**atoulme** 00:05
You may also want to have a cert for your http and ws connections.

**sky.cactus** 00:05
If it were up to me that "feature" would be removed from all clients.

**atoulme** 00:06
That's fine. Need a signer next to the client though then.

**sky.cactus** 00:06
Do you mean TLS certificate?  If so, I think this should be managed by a reverse proxy.  Do any of the clients actually support TLS natively?

**ajsutton** 00:07
Besu does.  But I think the point is more that there's a whole bunch of infrastructure around the client itself.

**sky.cactus** 00:07
In the same network perhaps, but I wouldn't put it "next to" the client I don't think (that is, not on same machine/container in most cases).

**atoulme** 00:07
The boundary of the deployment is not just the client, it's also how it can be accessed, etc.

**atoulme** 00:07
So the proxy would be part of the deployment.

**sky.cactus** 00:08
My preference is docker swarm with swarm secrets.  I wouldn't switch over to kubernetes unless you go over like 100 servers (pretty large deployment).

**sky.cactus** 00:08
Prior to that, I don't think the complexity of kubernetes is worth it.

**sky.cactus** 00:10
I like traefik for reverse proxy and load balancing, because of its native integration with docker swarm and easy management.

**atoulme** 00:10
doesn't look like it will do repudiation, access control, and rotation. Gotta need Vault.

**atoulme** 00:10
ok let me look at traefik

**sky.cactus** 00:10
I use portainer as a UI into docker swarm and it *does* have access control.

**sky.cactus** 00:11
So you wouldn't need to give direct access to the swarm to everyone, just Portainer access and then use Portainer's ACL system for limiting who can access what keys.

**sky.cactus** 00:12
Note: I haven't used this particular feature of Portainer a lot, so definitely research the limits of its capabilities.

**sky.cactus** 00:13
In my experience, dealing with malicious actors *within* your infrastructure is really hard.  I think in most situations it is more important to limit internal actors' ability to accidentally open security holes than it is to try to prevent them from being able to be malicious.

**atoulme** 00:14
yeah, looks like there is ACL with portainer: https://documentation.portainer.io/v2.0/secrets/add/

**sky.cactus** 00:14
For example, making it hard to accidentally expose keys to the internet rather than trying to prevent an internal actor from going out of their way to steal keys.

**sky.cactus** 00:15
Of course, if the amount of money at risk is high enough, the calculus changes.

**atoulme** 00:15
<@!301186049323958275> it's not really up to me how this came about. Kube and Vault are the mandate.

**atoulme** 00:16
The big selling point of Vault is that you can request a token for usage that can be rescinded without ever divulging the secret.

**atoulme** 00:16
As for k8s, well, that's standard in my world. Our ops are better equipped for this.

**sky.cactus** 00:16
I have heard good things about Vault from an Enterprise standpoint.  I never have used it personally though.

**atoulme** 00:17
same

**atoulme** 00:17
but it's hashicorp, and it's consul++ from what I get.

**atoulme** 00:18
Anyway. I'll keep your set up in mind for my own server over here 🙂

**Deleted User** 00:19
deploying in kubernetes shouldn't require referencing any external project like the helm chart above - there aren't that many things to configure - i can't see what value it would really create that you couldn't pretty easily whip up for your own use-case

**Deleted User** 00:19
saying that with 5+ years kubernetes full time as a job

**Deleted User** 00:19
vault integration would be wise - don't use kubernetes secrets directly for anything that is really sensitive

**atoulme** 00:19
oh I can do it in 5 minutes, sure.

**atoulme** 00:20
That's not really my point. In the video from Peter for example, you can see managing the health of a node is not trivial. I have picked up this little js for example that does something silly, and compare best known block to the best known block of infura: https://github.com/leapdao/eth-node-healthcheck/blob/master/index.js

**atoulme** 00:21
That's a sensible way to know if you're up to speed and can be used for querying. The besu nodes use a prometheus metric named in_sync that is set to 1 if there is less than 5 blocks to one of their peers best blocks.

**sky.cactus** 00:21
Check the latest block timestamp against now.  If it is more than `n` minutes ago the node is probably unhealthy.

**Deleted User** 00:22
that seems like a good enough approach

**atoulme** 00:22
that's also a good one, but time is not really a good indicator, if you have drift

**sky.cactus** 00:22
It lets you know when things are way off.

**sky.cactus** 00:22
It won't give you instant awareness of falling out of sync.

**atoulme** 00:22
or worse, you're on a branch, not on head...

**sky.cactus** 00:22
`n` needs to be like 5 minutes.

**sky.cactus** 00:23
A branch of mainnet is unlikely to be able to mine a block every 5 minutes.

**atoulme** 00:23
no that's not what I meant

**atoulme** 00:23
I meant - you get fresh blocks, but infura and the other nodes are on a different head.

**atoulme** 00:23
And at some point you're going to merge.

**sky.cactus** 00:24
If you have many nodes of different types, you can compare their heads against each other.  E.g., nethermind+openethereum+Geth+besu.

**atoulme** 00:24
your node is being eclipsed! 🙂

**atoulme** 00:24
even same type

**atoulme** 00:24
either way - you do need that 🙂

**atoulme** 00:25
Then there is a good amount of customization you'd want to apply in terms of security hardening, like CORS, etc. So yes, ideally, because I'm lazy, I want a helm chart that does it all for me. Please don't judge me harshly 🙂

**sky.cactus** 00:25
Are you trying to defend against a state actor level eclipse attack?  Where there is enough hashpower to move the eclipse chain forward?

**atoulme** 00:26
I wasn't very serious just now? sorry. Internet forums.

**atoulme** 00:26
So that's the requirements I have right here. I am looking for a hardened setup for a redundant set of nodes that I can guarantee will run 24/7.

**atoulme** 00:27
with max security and kubernetes.

**atoulme** 00:28
spare no expense - load balancer in front of RPC serving nodes, advanced health check and health score, backups, secret management, metrics monitoring. What y'all got?

**atoulme** 00:31
I wasn't being clear, I realize now. You do need that, you do need this script that checks the timestamp of the head block and compares it to current time. And it needs to report somewhere that is then used to know whether to use that node for traffic. Like an advanced health check.

**sky.cactus** 02:28
What do you need to be doing with these nodes?

**atoulme** 02:57
Full nodes for data analysis

**atoulme** 19:01
ah, this is cool: https://ethereum.org/en/developers/tutorials/monitoring-geth-with-influxdb-and-grafana/


### 2021-04-29

**atoulme** 23:42
This looks interesting too https://github.com/protolambda/mergenet-ansible


### 2021-05-04

**trent_vanepps** 14:38
Reminder that this **Friday, May 7 - 14:00 UTC** is the first London Readiness Infra call!

We'll be talking about JSON RPC and other needs to get ecosystem tooling ready for London. We'll be using this channel <#836712869872795658> to keep track discussions and progress.

Announcement: https://twitter.com/trent_vanepps/status/1388153403432480769?s=20
Agenda: https://github.com/ethereum/pm/issues/308

**trent_vanepps** 15:02
<@!508125616940515329> <@!829793517378863164> <@!439883507406340126> I'd love to have you all join the call for synchronous discussion, you've been in the weeds on this stuff!

**trent_vanepps** 15:02
DM me your email if you'd like to be added to the calendar invite

**jochembrouwer** 15:16
Cool 😄

**yuga.eth** 16:23
Def!


### 2021-05-07

**jochembrouwer** 15:10
Great call! 🙂

**timbeiko** 15:12
Agreed! A lot condensed in 1h 😅

**Deleted User** 15:18
Hi! I was wondering Tim, will there be any kind of summary on Twitter?

**timbeiko** 15:19
<@456226577798135808> I was going to post my notes to the agenda (in like 1h) but I can tweet it too if that's helpful

**Deleted User** 15:20
Oh, If it's not a problem, I like how you explain everything in your tweets. Agenda is good too btw.

**timbeiko** 16:35
<@456226577798135808> there you go 🙂 https://twitter.com/TimBeiko/status/1390703192153808899

**timbeiko** 16:36
GH Summary: https://github.com/ethereum/pm/issues/308#issuecomment-834584788

**Deleted User** 16:39
Thank you so much! Reading now


### 2021-05-19

**p1ge0nh8er** 15:13
Hi can anyone link me to documentation regarding the network layer for node communication?

**mariusvanderwijden** 17:16
https://github.com/ethereum/devp2p/blob/master/README.md

**p1ge0nh8er** 17:20
thanks a lot!

**atoulme** 21:46
hey everyone, I wanted to thank you all for the help along the way. We have learned a bunch from the various docs and members here. We have created a blog post with our experience putting together Geth with Splunk monitoring: https://medium.com/splunk-dlt/geth-hosting-with-splunk-62045c615ab4

Most importantly, we used the OpenTelemetry Collector to collect Geth information and hostmetrics in one pass. It all works really well.


### 2021-05-21

**obi0837** 14:00
Is it possible to setup geth with light mode and get event notification of smart contract ? or it needs to be full node ?


### 2021-05-26

**brad.decker** 15:20
Are there representatives for Trezor/Ledger in this group? Trying to get an idea for when EIP-1559 support will land on those devices. I have created a issue with ledger and <@!333694584607604738> already had one created with Trezor.

**ligi42** 15:22
<@!464858726344425472> no idea on timelines - just tried to get the ball rolling 😉

**ligi42** 15:22
https://tenor.com/view/woah-shocked-domino-gif-17459289

**brad.decker** 15:24
I'm available for assisting in any attempt to get support landed on those devices ahead of the hardfork. Even if that's just owning the communication on one of those threads. For reference https://github.com/trezor/trezor-firmware/issues/1604 and https://github.com/LedgerHQ/app-ethereum/issues/150

**brad.decker** 18:23
Related: If a dependency doesn't support EIP-1559, would it make sense to use EIP-1559 estimation and then just set gasPrice based on computed maxFeePerGas, similar to how backwards compatibility of legacy transactions is achieved? Would that potentially produce a better result (*for the user*) than using legacy txs.

**kurtwagner0937** 23:00
Thanks a lot for having us the call today . Will the recording be made public as I feel i might have missed some things


### 2021-05-27

**trent_vanepps** 02:19
yes, I will be sending out an email to participants

**trent_vanepps** 02:19
assuming you are referring to today's call and not the one on May 7?

**sky.cactus** 03:16
This will result in users way overpaying for transactions.

**kurtwagner0937** 12:47
Apologies my bad

**kurtwagner0937** 12:48
Does anyone have any links to kubernetes manifest / helm charts for running OpenEthereum?


### 2021-06-11

**p1ge0nh8er** 12:36
Hi, I'd like to start contributing to the devp2p and communication effort. Is there anyone who'd mentor me maybe once a week? I haven't gotten accepted into cohort-zero but I'm 100% interested to work towards contributions to eth core. I'd appreciate it if anyone could point me to potential resource people as well! Thanks in advance


### 2021-06-13

**seroze1** 04:31
Iam also interested in devp2p


### 2021-06-16

**pepesza.eth** 13:50
Reading go-ethereum code - it seems that mainnet boostrap nodes are all run by EF. Is it possible for other organizations to commit to keeping a boot node and get their addresses added to the list?

**pepesza.eth** 14:02
I see that OE uses a longer list of bootstrap nodes for the mainnet than geth


### 2021-06-22

**ralexstokes** 18:06
<@!548729752748294164> <@!428426502825050112> i'd check in <#843176491386667018>  (additionally, i'm happy to field any questions here if you DM me)


### 2021-07-28

**trent_vanepps** 20:21
did you ever get a followup on this? I can forward to the teams responsible at the EF if you haven't


### 2021-07-29

**daring_courgette_66218** 12:20
Hi all,
Often I find myself using Etherscan to interact (read/write) with smart contracts and I wonder if there's any other services providing advanced capabilities for this flow as well as enhanced UI/UX... I missing input validation, documentation, any way to save favorite contracts etc.
any idea?
[attachment: unknown.png]


### 2022-02-10

**.fjl** 11:31
Hi, it's possible to add more bootstrap nodes

**.fjl** 11:32
But we are reluctant to do it because in the past, other bootnodes that we had listed disappeared without notice.

**.fjl** 11:33
It's kind of a hassle to keep checking if those nodes exist

**.fjl** 11:33
Nowadays, we also use DNS-based bootstrapping

**.fjl** 11:33
And we are happy to share the responsibility of maintaining DNS node lists with others

**.fjl** 11:34
You can find more information about this in https://geth.ethereum.org/docs/developers/dns-discovery-setup

**.fjl** 11:35
If your project is running nodes, you could publish them as a DNS node list and share the `enrtree://` URL with us.

**.fjl** 11:35
We would then add it as a link in our DNS list.

**.fjl** 11:54
hehe, just realized I'm replying to a message from many months ago 🙂


### 2022-05-29

**jgm** 19:05
<@892052262787096629> Please only post in a single channel.

**.luozhu** 19:05
Okey！


### 2022-07-23

**andreolf** 21:26
After vitalik talk yesterday at ETHCC I was inspired and puzzled my first thread, let me know if you like it lol  https://twitter.com/francescoswiss/status/1550903949934227456?s=21&t=UAbNGV5o9Cf4b0UNfwTRrA


### 2022-07-24

**sky.cactus** 04:07
<@&595685821026271242> ☝️ https://discord.com/channels/595666850260713488/836712869872795658/1000514204605882378 Drive by self promotion, user hasn't said anything in this server prior to linking to their own Twitter thread.

**sky.cactus** 04:08
I'm not sure what the official policy on this is, but we have been seeing more and more of this lately.


### 2022-07-25

**protolambda** 23:25
tbh, if you're going to advertise summaries of a vitalik presentation in an obscure inactive channel, you probably not gaining many followers anyway, it's fine.


### 2022-09-13

**pandapip1** 00:29
Why is this channel not locked like all the others?

**potuz** 01:39
<@&595685821026271242> probably forgot

**trent_vanepps** 02:46
try now? i synced the permissions with the category

