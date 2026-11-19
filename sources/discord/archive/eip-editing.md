# #eip-editing

Eth R&D Discord, category: Cross-layer. Source: github.com/ethereum/eth-rnd-archive.


### 2020-08-22

**djrtwo** 03:07
Hi! We're starting with a single eip channel mapping to what we had on gitter. Lets see how things evolve. Happy to add more channels as things progress

**sky.cactus** 03:17
Moving conversation here from private group chat:
<@543900561460822016> can you fix the bug in the EIP checker regarding casing in links?  Per URL specification, only the domain is case insensitive, path, query string, and anchor is all case sensitive.

**lightclient** 05:45
Ah I see this is coming from `html-proofer`. I'm working on replacing this in https://github.com/ethereum/EIPs/pull/2890

**sky.cactus** 05:51
Is `html-proofer` something that your EIP validator uses internally <@!543900561460822016>?

**sky.cactus** 05:51
I remember seeing in your PR that swapped out the validator that you had changed a bunch of links to be lowercase.  I assumed that was the same issue as <@!683653554631868440> brought up.

**lightclient** 05:53
Hmm, I'm not sure if I recall changing any links to lowercase. `html-proofer` has been a part of the CI for a while, unrelated to the EIP validator. It checks the static html pages jekyll exports before its deployed to github pages

**sky.cactus** 05:55
Oh, I must be mis-remembering, just re-reviewed your PR and I don't see what I claimed to have seen.  😬

**sky.cactus** 13:25
<@!543900561460822016> any idea what these failures are about?  https://travis-ci.org/github/ethereum/EIPs/builds/686515567


### 2020-08-24

**poojaranjan** 14:35
The first episode of Peep an EIP is available - 'Writing an EIP' with <@!543900561460822016> 
https://www.youtube.com/watch?v=Vnu4m4bBqCs

**poojaranjan** 14:35
EIPIP Meeting 15

Date and Time: Wednesday, Aug 26, 2020, at 15:00 UTC

Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/29

**sky.cactus** 16:05
<@!683653554631868440> FYI: The EIP bot was recently rewritten by <@!543900561460822016> (no longer Nick's Ruby tool).  I'm surprised they didn't jump in and correct you on the call.  😬

**gcolvin** 23:00
Now I know.  Thank you, <@!543900561460822016>!


### 2020-08-26

**poojaranjan** 13:03
EIPIP meeting in 2 hrs.

**poojaranjan** 13:03
Join Zoom Meeting
https://us02web.zoom.us/j/86150029954?pwd=eDFLZGpXQTNTb3R0bzEwUWhFb3dCQT09

Meeting ID: 861 5002 9954
Passcode: 952677

**lightclient** 15:02
anyone else having trouble connecting?

**sky.cactus** 15:02
Nope.  Worked for me.

**lightclient** 15:02
😦

**sky.cactus** 15:02
Clicked link, browser page opened, it told me to download, I clicked download and then immediately cancelled, then clicked join via browser.

**sky.cactus** 15:03
Put in my name, joined.  Took a bit to actually join and get audio connected, but it eventually worked.

**lightclient** 15:04
joined as phone

**sky.cactus** 15:04
You own a phone?

**lightclient** 15:18
don't tell anyone

**sky.cactus** 15:33
<@!642887713246150666> Let me know if there is a better way for me to participate without voice than Zoom chat.  I usually don't have a mic at this hour because my household is asleep (sometimes I am as well).

**sky.cactus** 15:35
<@!543900561460822016> I *suspect* that the EIP is just political grandstanding and/or internet trolling given that the author hasn't returned to address your comments, despite being on Twitter talking about their contribution.

**sky.cactus** 15:36
If you wanted to press the issue, you could reply to https://twitter.com/JohnLilic/status/1298142560981065728 and tell them that it is unlikely anyone will take them seriously until they have a valid draft EIP.

**poojaranjan** 15:41
> <@!642887713246150666> Let me know if there is a better way for me to participate without voice than Zoom chat.  I usually don't have a mic at this hour because my household is asleep (sometimes I am as well).
<@!301186049323958275> I am glad to see you on the call, though it is at an inconvenient time for you. I read out your comments from the chatbox to share what you've to say, without using a microphone. Other than that, I think a comment in the Agenda is one of the options of sharing your thoughts. 
Also, I am open to a change of meeting time to increase convenience/participation, if it helps.

**poojaranjan** 15:41
Thank you <@!301186049323958275> and <@!543900561460822016> for actively joining the EIPIP meeting.

**sky.cactus** 15:51
Nah, don't worry about changing the meeting time on my account.  I don't really like voice meetings anyway.  😉


### 2020-08-28

**sky.cactus** 11:33
<@!425279588009246720> just brought up in an issue that they believe that links to EIPs within EIPs should be absolute paths to `eips.ethereum.org/EIPs/eip-#.md`.  I have been told in the past (long time ago) that they should be relative paths like `./eip-#.md`.

**sky.cactus** 11:33
I also believe pretty strongly that we **SHOULD** be using relative paths, as it means the page works in GitHub, forks of GitHub, the EIPs page, if the EIPs page moves, in mirrors of the EIPs page, etc.

**sky.cactus** 11:33
Do others have an opinion on the matter and/or is there an official stance written out somewhere (e.g., EIP-1 or something)?

**sky.cactus** 11:35
Hehe, glancing at EIP-1, it internally uses `[EIP-#]` which on the EIPs site renders as a link to GitHub.  😬

**sky.cactus** 11:36
EIP-1 does explicitly say to use relative paths for asset links: https://github.com/ethereum/EIPs/blob/master/EIPS/eip-1.md#eip-formats-and-templates

**sky.cactus** 11:37
However, it doesn't mention whether to use relative paths for other EIPs or not.

**axic3354** 11:37
Images are handled differently by Jekyll than other links.

**sky.cactus** 11:37
Just trying to gather available info at the moment to facilitate discussion, didn't mean to imply that that was a strong argument.

**axic3354** 11:37
Here's the context (and I added more comments there): https://github.com/ethereum/EIPs/pull/2488#discussion_r479080345

**sky.cactus** 11:39
<@!425279588009246720> Do you remember what the argument for absolute paths was?  Generally speaking, relative paths are preferred in most web contexts (and often in desktop contexts as well), so I'm surprised that a discussion would result in absolute paths for this sort of thing as it breaks a lot.

**axic3354** 11:40
Not entirely, but one driving force was to ensure people consider the rendered version on eips.ethereum.org as the "absolute truth". As you've uncovered above, with relative links sometimes the rendered version moves people off the rendered version back to github. This may be a shortcoming in Jekyll, or the settings we use for Jekyll.

**sky.cactus** 11:41
Ah, so I definitely agree that eips.ethereum.org shouldn't be directing people to GitHub, but having relative paths wouldn't cause that I don't think?

**sky.cactus** 11:41
Let me see, I have merged some PRs recently that had relative paths, so should be easy to verify.

**axic3354** 11:41
I've spent quite a bit of time improving the Jekyll configuration in the past 2 years so maybe it is not an issue anymore, but I haven't specifically spent time on this issue.

**axic3354** 11:43
Btw, I wish the repo is kept consistent and changes like this are done at once with consensus.

**sky.cactus** 11:43
At the moment, Jekyll appears to do the right thing.
<https://eips.ethereum.org/EIPS/eip-2711>
<https://github.com/ethereum/EIPs/blob/master/EIPS/eip-2711.md>
Look for EIP-2718 on that page and note that it links to ethereum.org in the first and github.com in the second.  Uses relative paths internally.

**axic3354** 11:43
This means I'd prefer we keep using absolute paths (including those recently merged ones), and do a once-off sweep to relative paths, if that is agreed on.

**sky.cactus** 11:44
> Btw, I wish the repo is kept consistent and changes like this are done at once with consensus.
<@!425279588009246720> I agree with the consistency angle, which is why I wanted to discuss.  I have been merging stuff with relative paths lately (and advising users on relative paths) because that is how I was trained years ago.

**sky.cactus** 11:45
My vote is strongly in favor of relative paths for the reasons mentioned above.  **IFF** we come to consensus on that I'll do a PR that updates everything to relative paths repository wide.  **IFF** we come to consensus on absolute paths, then I'll approve a PR that updates everything to absolute paths (and I'll start recommending such to authors going forward).

**axic3354** 11:45
Oh I think another reason for linking to actual EIPs with absolute path was that if someone is looking at a github fork for a given EIP, they may see an outdated version of the linked EIP.

**sky.cactus** 11:46
They will still see an outdated version of the EIP even if that EIP has an absolute link.

**axic3354** 11:46
Why? The absolute link goes to the official repository.

**sky.cactus** 11:46
I feel like the set of people who will end up on a random fork and then navigate to the latest via link and then continue browsing is a pretty small set.

**sky.cactus** 11:46
That is, I don't know anyone who just "browses around EIPs" like Wikipedia.

**sky.cactus** 11:47
Maybe there exists some set of users who do this?  Are they users who are *also* likely to start off looking at some outdated fork?

**axic3354** 11:48
Some large EIPs had the tendency to link to their fork of the EIP repository for discussions. It is an edge case and not something we should be a proponent of, anyway.

**sky.cactus** 11:48
I'm looking through all PRs by fulldecent, I'm not seeing anything that mentions `absolute` or `relative`.  Any hints on keywords for finding the previous discussion?

**sky.cactus** 11:49
Also tried `paths`.

**axic3354** 11:50
He used the term canonical most of the time, iirc.

**axic3354** 11:53
The initial PR: https://github.com/ethereum/EIPs/pull/1192 
The first URL changing PR (there are ~10 of these): https://github.com/ethereum/EIPs/pull/1730

**axic3354** 11:53
And there's one other reason listed.

**axic3354** 11:54
Ok, I'm out for now 🙂

**sky.cactus** 11:57
Ah, I found that first link (which just defined the canonical URL), but wasn't able to find the others.  Thanks!  I'll review them.

**axic3354** 12:01
As you can see there was a mixture of styles prior, this one changed absolute github urls: https://github.com/ethereum/EIPs/pull/1808

**axic3354** 12:01
Here's more discussion about absolute vs relative: https://github.com/ethereum/EIPs/pull/1733#discussion_r261831292

**poojaranjan** 14:51
https://youtu.be/y6LBpY6byd0

**poojaranjan** 14:51
https://youtu.be/al4YpfDVmS4


### 2020-08-29

**sky.cactus** 04:32
<@!425279588009246720> had a good day, my inbox is full of GitHub emails from you!


### 2020-08-31

**poojaranjan** 15:05
https://youtu.be/jiR_vftP9WA

**Deleted User** 15:09
i am actually listening to this now 🙂

**Deleted User** 16:27
I actually now think these series are really good idea

**Deleted User** 16:28
I am going to watch the previous one too very soon

**poojaranjan** 16:31
Thank you for your kind words. The list of already recorded episodes and in progess is available at https://github.com/ethereum-cat-herders/PM/projects/2


### 2020-09-01

**sky.cactus** 16:28
<@!543900561460822016> re: https://github.com/ethereum/EIPs/pull/2929#pullrequestreview-479896831
> I left a few style related comments here, but looks like I was too late
when I review and merge like that, I would *rather* leave it to the author to merge when they are ready.  This allows me to leave optional feedback, as well as gives time for other editors to leave a review.

**sky.cactus** 16:29
Would be nice if the auto-merge bot could be setup such that once I approve the PR, then the author can (at their leisure) tell the bot to merge (either via command or approval or something).

**sky.cactus** 16:30
If you have ideas on how to do that as the EIP bot master that would be awesome.  😬

**lightclient** 16:31
That’s possible with a bors-like system! You basically just yield merge control to the author via a comment

**sky.cactus** 16:38
<@!543900561460822016> Can we get the EIP validator to automatically check this?  <https://github.com/ethereum/EIPs/pull/2930#discussion_r481279214>

**lightclient** 16:39
will fix

**axic3354** 16:55
Was the question regarding ordering of the requires field resolved?

**axic3354** 16:56
Some used it as incrementing order, others as importance.

**lightclient** 16:56
i'm not sure what the result of that conversation was, but `eipv` requires they are in ascending order 🤷‍♂️

**lightclient** 16:56
happy to remove if that is desired, my preference is ascending order though

**axic3354** 16:57
good with me 🙂

**lightclient** 16:57
<@!301186049323958275> the file `2930.md` is in the root dir rather than `EIPS`, that's why the validator didn't fail on the malformed requires

**axic3354** 16:58
That's a common mistake in today's "rapid merge" environment :trollface:

**lightclient** 16:58
this could be quickly checked via CI, i'll see if I can make a PR to address this

**axic3354** 16:59
What exactly would you check?

**lightclient** 16:59
I'm thinking doing a check if any files in the root dir match `eip-x.md` format, except the template

**axic3354** 17:00
Oh, perhaps just sweep every directory recursively and if there's a frontmatter consider it an EIP.

**axic3354** 17:00
And then add an exception for the template.

**lightclient** 17:00
that works too!

**axic3354** 17:07
Btw, I think I would personally prefer to give a few days for each new PR before it is merged, to get some initial feedback. In many cases authors will keep pushing tiny changes, and this early merge results in number inflation... I know, we should just move off this number assignment system, I have been complaining about it since forever.

**lightclient** 17:10
<@!425279588009246720> any thoughts on a separate repo / folder for "early drafts", similar to how "internet drafts" come before "RFCs"?

**axic3354** 17:11
I thought about just prefixing drafts with `D` and have their of numbering.

**axic3354** 17:12
And they would be independently numbered (and not just dropping the prefix upon finalisation) so if someone keeps referring to `D77` that is fine, but indicates to the reader they are referring to some incomplete stuff.

**axic3354** 17:14
The naming adopted by RFCs/ICPs is quite long and I think the whole process is quite different to what EIPs try to do.

EIPs try to nurture a rapid innovation process, preferring tiny adjustments over large changes.

RFCs on the other hand tend to cover large bodies of specification designed over a long period of time, as opposed to smaller incremental changes.

**axic3354** 17:18
Honestly I think having some kind of a WYSWYG markdown editor integrated into some "EIP" website is the ultimate solution. Would also keep "pro access" for those who feel confident avoiding the interface. One which takes care of the process. Otherwise, as is currently, no matter how we twist the rules, people will struggle with git, formatting, where to put discussion URLs, etc.

**sky.cactus** 17:21
> we should just move off this number assignment system
<@!425279588009246720> What number assignment system?  The EIP number?

**axic3354** 17:21
Especially as all this revolves around a github repo, it seems to be commonplace (and I have been guilty of it) that people fork the repo, put in the file, maybe open a PR or maybe not, but link to their repository for a proper rendered version. And open multiple discussion URLs. And discussions also happen on each of the PRs. A complete nightmare.

**sky.cactus** 17:21
We aren't going to run out anytime soon...

**axic3354** 17:22
> <@!425279588009246720> What number assignment system?  The EIP number?
<@!301186049323958275> Yes, I proposed the number could be assigned manually (not based on PR number) or by a contract.

The latter option is not the best in today's atmosphere 😉

**axic3354** 17:22
I really despise the race for vanity numbers, and number inflation to a smaller extent. There have been so many people doing it...

**sky.cactus** 17:23
🤔  I believe I'm ambivalent to how numbers are chosen.  I have only seen a few vanity number grabs, and I wouldn't mind just shutting those down when they happen by skipping the number or something.

**axic3354** 17:24
Would be also okay codifying some kind of "retorsion" for those committing inflation for vanity numbers 🙂

**sky.cactus** 17:25
> I think I would personally prefer to give a few days for each new PR before it is merged
> 
> any thoughts on a separate repo / folder for "early drafts", similar to how "internet drafts" come before "RFCs"?
My concern is that we don't have a good process for making sure EIPs *actually* get looked at.  I follow the repository via email, for example, and if I don't deal with an EIP when it hits my inbox the chances of me merging it later are very low.  If we had some mechanism for "approve today, merge later" I would be OK with a delay though.

**sky.cactus** 17:25
That being said, it is unclear to me what problem we are solving.  I really don't see a problem with EIP numbers being 5 or 6 digits, and I don't think waiting a few extra days to merge is going to change that either.

**axic3354** 17:26
I don't use email notifications, only the notification interface on github, so I'm not affected by this. Also tend to do a sweep every now on then instead.

**axic3354** 17:27
The numbering is maybe just a personal pet peeve, and it may not be important.

**sky.cactus** 17:27
Historically (and a big part of the reason I accepted the offer to become an editor) EIPs have sat untouched for very long periods of time unless the author pestered the editors.  I really want to make sure we avoid getting into that state again, which is a big part of why I have taken a pretty aggressive approach to merging changes.

**axic3354** 17:27
If the repo keeps increasing its popularity, it will get to 5 digits soon-ish though.

**sky.cactus** 17:27
I had a couple EIPs that sat waiting for draft merge and waiting for last call for something like a year.  😬

**axic3354** 17:28
I thought the only pending PRs waiting for a long time were those where authors did not respond in due time.

**axic3354** 17:28
That is, after the initial "aging time" they suffered during 2016-2018 🙂

**sky.cactus** 17:28
If I feel confident that we won't fall back into that state, then I don't mind backing off the aggressive merging a bit.  At the moment, I'm concerned that we will fall back into that state if I stop aggressively merging because I know that I won't likely be merging (since my workflow only functions if I respond immediately, no delay) and Axic is the only other editor and I'm not confident at the moment you can keep up solo.

**axic3354** 17:30
When I had a streak trying to get things in order, I managed to go from ~170 to ~110, then NYE happened. And now we're up over 200 ugh.

**sky.cactus** 17:30
<https://github.com/ethereum/EIPs/pull/2073> sat waiting for merge to Last Call for over a year.

**sky.cactus** 17:30
You approved it almost immediately, then it just sat.

**axic3354** 17:31
I'm not sure what happened there tbh.

**sky.cactus** 17:31
It wasn't the only one.  😢

**axic3354** 17:34
But I do have an aversion to Last Call, because I'm uneasy with the process, or what we are trying to accomplish.

I know we are trying to provide a way to establish if a body of text is changing (Draft) or not (Final), but we do not ascertain that it is of any quality or a sufficient* number of eyes have seen it. I think this is what I miss the most, and the Last Call as-it-is is not trying to accomplish any of those goals. As long as it "sat through" the 2 weeks it is final, without anyone ever had a look at it.

In short: it would be nice to enforce some kind of other metric on EIPs getting to the final stage.

**axic3354** 17:35
Apart from a few examples I could count on my hands, none of the EIPs had any reviews at all when they sat through the last call process.

**axic3354** 17:37
Not sure if there is any way the above could be accomplished objectively and without requiring way too many resources.

**sky.cactus** 17:37
I also worry about it not being achievable for a lot of EIPs, and that fact could result in a political problem.

**axic3354** 17:37
One idea was that the `resolution` field would link to some resources "proving" it.

**sky.cactus** 17:38
Someone creates some random standard that they believe strongly in but no one else cares about.  They aren't likely to get any eyes on their EIP.

**sky.cactus** 17:38
If we *require* eyes on EIPs I'm worried we'll end up with people shilling, buying eyes, etc. which is counterproductive.

**axic3354** 17:38
So for example link to a place where last call discussion was conducted and if it has X number of respondents, then it is deemed to be "interesting enough".

**sky.cactus** 17:38
Also, if Last Call requires "consensus" then we end up with the opposite problem of people shilling against an EIP to prevent it from being merged.

**sky.cactus** 17:39
By saying that the author basically gets final say on whether the EIP is done or not, we sidestep having to solve the really hard problems of consensus, quorum, etc.

**axic3354** 17:39
Btw I think all this goes back to another discussion, which keeps coming up every single time: there should be a Ready or Review state between Draft and Last Call.

**axic3354** 17:39
Drafts are too fluid, Last Call is "too short".

**axic3354** 17:40
Or one could argue "major" changes would warrant a new EIP number -- looking at you EIP-1559.

**sky.cactus** 17:40
Ugh, then we just end up with hundreds or thousands of abandoned EIPs.

**sky.cactus** 17:41
If your pet peeve is number inflation, my pet peeve is abandoned EIPs living forever.  😛

**axic3354** 17:42
As a person trying to implement core EIPs it is always insanity trying to find what is the current version, what is a given example using, what version are the tests using, etc.

**axic3354** 17:43
Perhaps one way this could go is that drafts have their own number, a major change warrants a new draft number, once something is finalised it gets a final EIP number.

**axic3354** 17:43
And drafts are placed in archive, not shown prominently.

**sky.cactus** 17:43
Draft EIPs do get a unique number per iteration, but it is a number that has a serious number inflation problem... the git commit hash.  😉

**axic3354** 17:45
I'm mostly thinking out loud here.

**sky.cactus** 17:45
On a more serious note, I think the root of that problem is that people are trying to use draft EIPs as a coordination mechanism, which I don't think is the right place for that.

**sky.cactus** 17:46
IMO, EIPs are long-term technical standards, not a coordination point for implementers while they iterate on changesets.  I am of the opinion that EIPs should represent what the *author* wants the final spec to look like.

**axic3354** 17:46
> On a more serious note, I think the root of that problem is that people are trying to use draft EIPs as a coordination mechanism, which I don't think is the right place for that.

That is the exact reason the PR number assignment, discussion URL, and quick merge was instituted, to be the coordination mechanism for drafts.

**axic3354** 17:46
Discord is terrible at handling quotes..

**sky.cactus** 17:46
It is better than it used to be, when it had no quotes.  😬

**sky.cactus** 17:49
> That is the exact reason the PR number assignment, discussion URL, and quick merge was instituted, to be the coordination mechanism for drafts.
I guess when thinking about this more I'm not actually as hardline against it as I came across above.  I think what I want is to just not have even more process/bureaucracy around iterating on Draft changes than we already have.

**sky.cactus** 17:50
If people want to coordinate and iterate on the EIP in tandem that is fine, but I dislike this idea of "lets have multiple versions of the same EIP, only one of which will actually make it to final" or the idea of "lets stop updating the EIP with changes that we all agree should happen until everyone catches up with implementations".

**axic3354** 17:53
[attachment: Screenshot_2020-09-01_at_18.53.17.png]

**axic3354** 17:53
This was an EIP goal document from December I wrote 🙂

**sky.cactus** 17:54
I'm a fan and in agreement with all of those goals.

**axic3354** 17:54
Opened up hackmd to start typing "problems with EIPs" based on the past 30 mins, and this document just came across (also had the decouple specs vs. network deployment charts in it).

**sky.cactus** 17:54
Sadly, I don't have the time to actually make them happen on my own.  😕

**axic3354** 17:57
Here it is, feel free to edit: https://hackmd.io/issXMJfhSCqvlffu3NHxbA

**axic3354** 17:58
I think collecting and sorting these issues could help with coming up with a solution, what the process should look like.

**sky.cactus** 18:24
<@!425279588009246720> Should I make comments similar to the ones I made above for posterity, or leave them out and just keep them in here?

**axic3354** 18:25
Feel free to edit the document as you wish, as long as the points remain. We could chat about the list in a few days to take it forward?

**sky.cactus** 18:26
I feel weird editing your list with my arguments, so I'll just leave them in this chat for now.

**axic3354** 18:26
You can add a "Micah's unrestricted opinion" section after the list

**sky.cactus** 18:26
Like, "I don't agree that EIPs should have a quality check or require a certain number of eyes".  We simply disagree on this (which is OK).

**sky.cactus** 18:27
Also, I'm about to head off for the night and will probably forget by morning.  😬

**axic3354** 18:27
Yes, I do not agree with all the points listed there, it is just what came up here from either side and what I remember seeing on the repo as comments.

**sky.cactus** 18:27
Ah, a sort of "list of discussion topics"?

**axic3354** 18:28
It would be nice just to collect all these views, and then spend a bit of time to select some important ones, come up with a solution to those, and implement it.

**sky.cactus** 18:28
(looks like I can only comment, not edit)

**sky.cactus** 18:29
Nevermind, I just don't know how to use HackMD.

**axic3354** 18:29
> (looks like I can only comment, not edit)
<@!301186049323958275> It says write "signed-in users" and you do seem to be signed in

**sky.cactus** 18:29
(first time using HackMD, just signed up, total newbie)

**axic3354** 18:30
hackmd is actually quite a good place to coordinate a draft 😬

**axic3354** 18:30
that's how we write our drafts, before it hits the repo


### 2020-09-03

**axic3354** 22:52
Can we add a stale PR bot on the EIP repo? 🙂


### 2020-09-04

**sky.cactus** 00:09
<@425279588009246720> re <https://github.com/ethereum/EIPs/pull/2699>
That EIP does too much in a single EIP which is why I created 3 separate EIPs that define each of the individual new standards.  I don't think 1193 should be moved to final, as it is just a monolithic duplicate of those other 3 essentially.

**sky.cactus** 00:09
However, as an editor it is only my job to advise, so it is up to the authors to decide whether they agree or not, and I haven't heard back from them.

**sky.cactus** 00:10
If we hear nothing from the authors, I think we should mark as abandoned, not final.

**axic3354** 00:28
Not that I am happy with 1193, but the rules around final are vague, as discussed earlier this week. It seems mostly it covers that the text will not change, but nothing more. Following that they should be allowed to be final.

**sky.cactus** 00:29
I agree they should be *allowed* final and if the authors want it I definitely don't think we should stop them.

**axic3354** 00:29
I wish we would review these rules and come up with something better before, and halting non-draft merging til it is resolved.

**sky.cactus** 00:29
However, last I spoke with them they are unsure if that is what they want (was in Discord).

**axic3354** 00:30
Can you please leave that as a comment?

**axic3354** 00:31
I think 1193 should have left in its broken state and better standards be provided. I had some ideas/suggestions myself, but did not submit anything due to lack of time, more aligned with what you ended up doing.

**axic3354** 00:31
It is annoying typin on a phone for discord, this text field is tiny

**axic3354** 00:32
Anyway got pending PR count below 200 so I am happy

**sky.cactus** 00:32
Well done!

**sky.cactus** 00:38
Re: 2827 and 2828, I was *hoping* to get them marked as Withdrawn since it sounded like we wanted to move that direction.  <@!425279588009246720> do you think it is unrealistic for me to wait for that status?

**sky.cactus** 00:38
Alternatively, if the goal is to get PR count down I could close the PRs and wait for the editors to agree on the Withdrawn status just so we don't have outstanding PRs.

**axic3354** 00:40
I had a lenghty debate regarding these statuses in May on a call. I have a proposal with that convo in mind, will post tomorrow (~10 hrs from now).

**axic3354** 00:41
I need to switch off now :)

**sky.cactus** 00:41
Is it reasonable for me to wait to hear your proposal before addressing your request to change those PRs to abandoned?

**axic3354** 00:42
At this point leaving that PR open for another few days makes no difference

**sky.cactus** 00:43
I support your desire to cleanup open PRs, so I'm willing to commit to either closing the PR or switching to abandoned or merging the PR after I hear your proposal tomorrow.  🙂

**sky.cactus** 01:25
If none of the other authors reply to my comment on https://github.com/ethereum/EIPs/pull/2699 feel free to merge it tomorrow.  It hurts my soul a bit to have a monolithic duplicate like that but I think sticking to the process is more important in this case (where the process is that the EIP authors get to decide, not editors).

**sky.cactus** 01:27
I don't *think* ryanio understands why I'm objecting, but I have *really* struggled to get engagement from the authors of that EIP over the last several months so I think waiting on more replies is unlikely to result in any progress.

**sky.cactus** 01:57
<@!543900561460822016> Can you help me understand <https://github.com/ethereum/EIPs/pull/2934>?  I feel like I must be missing something, because I don't understand why you opened up a duplicate EIP here, especially if you don't plan on pursuing the EIP yourself.

**sky.cactus** 01:59
It makes sense to press for 2751 to be merged as a draft (and I agree it should be), but I don't understand why you opened a separate EIP.  Is the issue that you believe that the author has abandoned 2751?

**sky.cactus** 02:19
<@456226577798135808> Can you address the PR review from lightclient here https://github.com/ethereum/EIPs/pull/2751#pullrequestreview-439253388 so we can merge that PR?  Keep in mind, Draft EIPs do not have to be finished, the idea is that once you have the basic idea and the structure of the document is correct it gets merged as draft and then you iterate on it over time.  Alternatively, if you are no longer interested in pursuing the issue at this time can you close the PR?

**lightclient** 03:26
I don’t have write access, so to fix the spelling errors I needed to create a new PR. The desire to remove selfdestruct has been increasing lately and I didn’t want to bother <@456226577798135808> for a few small edits

**sky.cactus** 03:44
Eh, it doesn't take much effort to click the commit button on those nifty little \`\`\`suggestion things you do.  My general opinion is that all EIPs should have a champion as an author who is willing to put forth some effort to push the EIP forward.

**sky.cactus** 03:47
If Alexey doesn't want to pursue it, then I think we need to find a new champion, rather than merging in an EIP without a champion.

**sky.cactus** 07:05
I feel like there are a number of EIP "rules" in the template that I don't get the *impression* that any of the current EIP editors actually agree with, yet we continue to follow them because "thems the rules".  I think it is fine to follow the rules until we make a change, but it is unclear to me why making a change to the rules is taking so long when from what I can tell there isn't any disagreement with the change.

**sky.cactus** 07:06
I *suspect* the issue is because we are trying to revamp the entire EIP process in one monolithic push, and all of the agreeable changes that we want are getting blocked for extended periods of time because we do disagree on few points in the monolithic change set.

**sky.cactus** 07:07
I wonder if there is a path we can follow where we can knock out some of the agreeable changes (or find out that there is real disagreement among the editors) and then take the longer approach to dealing with the more contentious stuff.

**axic3354** 13:41
I'm all for being more agile and applying rule changes, to get us out from this deadlock.

**axic3354** 13:44
Been late today, but did not forget the abandoned/withdrawn question 🙂

**axic3354** 14:06
Here's some rough idea: https://github.com/ethereum/EIPs/issues/2941

**axic3354** 16:33
<@!301186049323958275> if you have time today, would be interested to get your feedback on #2940 and #2941 ^^, but it is fine next week too.

**sky.cactus** 16:34
Today == tomorrow, but yeah.  I have a list of emails to get through in the morning, including yours.

**axic3354** 16:35
Was looking for a thanks emoji, but it does not seem to exists 🤷‍♂️

**sky.cactus** 16:37
🙏 👍 are what I see used most often.

**sky.cactus** 16:37
Though, you should really ask a teenage girl (not me) about such things, it is well established that language evolution is sourced from them, and I think that includes emojis.


### 2020-09-05

**sky.cactus** 09:05
<@!543900561460822016> Your recent validator change already protected me from merging an EIP into the root directory.  😬

**sky.cactus** 17:31
What do we need to do to make it so the eip-automerge bot doesn't run against every repository in all of GitHub?  <https://github.com/vorot93/EIPs/pull/97>


### 2020-09-06

**sky.cactus** 03:07
So when I went to make a PR to propose a change to use `./eip-x.md` for linking, I found this gem in the readme:
> The canonical URL for a EIP that has achieved draft status at any point is at https://eips.ethereum.org/. For example, the canonical URL for EIP-1 is ./eip-1.md.

**sky.cactus** 03:07
Which suggests we *did* in fact have a rule, it was just written in the wrong place.  😛

**sky.cactus** 13:29
<@!425279588009246720> Was there a reason you pinged me on 2649?

**sky.cactus** 13:29
Looks like just adding assets to a draft, which the automerge bot doesn't merge at the moment only due to lack of the feature being implemented.

**axic3354** 22:07
I was in a rush and forgot to write the message, but was unsure about copyright implications since those images had screenshots of facebook, etc.

**axic3354** 22:08
Added a bunch of things to the validator wish list: https://github.com/lightclient/eipv/issues

Probably I should have opened some of these issues (the HTML ones) directly on the EIP repo to discuss, but perhaps we can discuss them there.

**lightclient** 22:17
thanks <@!425279588009246720> , lots of great ideas to implement in `eipv`

**axic3354** 22:32
This was discussed multiple times, but no real process proposal was made so far. Here's one for automatically withdrawing stalled PRs: https://github.com/ethereum/EIPs/issues/2941#issuecomment-687919486

**axic3354** 22:33
It would be nice to reduce the pending PR count to below 100 (hopefully https://github.com/ethereum/EIPs/pull/2949 helps with this) and reduce the number of drafts by at least 50% this year.


### 2020-09-07

**sky.cactus** 01:31
> I was in a rush and forgot to write the message, but was unsure about copyright implications since those images had screenshots of facebook, etc.
I'm pretty sure it falls under fail use.  I don't mind taking responsibility for merging that one.

**poojaranjan** 17:06
EIPIP Meeting 16
Date and Time: Wednesday, Sep 09, 2020, at 15:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/30


### 2020-09-08

**axic3354** 09:26
https://github.com/ethereum/EIPs/pull/2949#issuecomment-688732666

Brace yourself, hopefully massive amount of comments incoming from the bot 🙂

**axic3354** 09:28
It runs every hour, so 32 minutes until first impact.

**axic3354** 09:30
<@!301186049323958275> could you review and merge https://github.com/ethereum/EIPs/pull/2939 though ?

**sky.cactus** 09:32
Already approved, if you are good to go I can click the button for you.  🙂

**axic3354** 09:33
Well I removed those comments from all the files afterwards, so would prefer that gets a second look

**sky.cactus** 09:33
Ah, I already did, just left my approval in there.  I guess I should have re-approved to make that more clear.  My bad.

**axic3354** 10:05
I guess it did not trigger 😦

**axic3354** 10:05
Even though the cron looks good and this is the config Github's "action wizard" is spitting out

**axic3354** 10:17
<@!187490121698770945> all of these are waiting for you, would be nice to hear your feedback if you get a chance:
- https://github.com/ethereum/EIPs/pull/2874
- https://github.com/ethereum/EIPs/pull/2710
- https://github.com/ethereum/EIPs/pull/2545
- https://github.com/ethereum/EIPs/pull/2605

**sky.cactus** 11:21
<@!425279588009246720> Maybe the first trigger will happen 60 days after you turn it on?

**axic3354** 11:28
I hope not, I think it should work based on "last touched" according to github vs. maintaining its own database for it.

However, even if that is the case, the attempted executions runs should show up here: https://github.com/ethereum/EIPs/actions?query=workflow%3A%22Mark+stale+PRs%22

**sky.cactus** 11:29
Oh.

**poojaranjan** 11:48
EIP-2666 with <@!381789485777682434> https://www.youtube.com/watch?v=aGxe5XneLFo

**sky.cactus** 11:52
<@!642887713246150666> If you put an `https://` in front of that it will get an inline preview.  🙂

**poojaranjan** 12:02
Ah! thanks for the catch.

**axic3354** 15:58
T-2 until hopefully the EIP "stale PR" bot kicks in.

**axic3354** 16:04
Well, it did not work 😦

**lightclient** 16:05
ugh

**axic3354** 16:20
Oh wow it is **alive**!

**axic3354** 16:20
[attachment: Screenshot_2020-09-08_at_17.20.54.png]

**axic3354** 16:21
Not sure how "on the hour" became 20mins past, but at least it works.

**lightclient** 16:21
woohoo!

**axic3354** 16:21
And it marked a bunch of things

**axic3354** 16:22
Here's the log: https://github.com/ethereum/EIPs/runs/1086947631?check_suite_focus=true

**axic3354** 16:28
These are the 43 PRs it marked: https://github.com/ethereum/EIPs/labels/stale

**axic3354** 17:25
<@!187490121698770945> <@!191378736254287874> since there appears to be an eth1.0-specs repo, are these things still needed / used: https://github.com/ethereum/EIPs/projects

**axic3354** 17:43
```
Found issue: issue #2619 - EIP 2619 - Geotimeline Contact Tracing Data Standard last updated 2020-09-08T16:20:15Z (is pr? true)
Found a stale pr
Checking for label stale on issue #2619
Issue #2619 marked stale on: 2020-09-08T16:20:15Z
Checking for comments on issue #2619 since 2020-09-08T16:20:15Z
Comments not made by axic or another bot: 0
Issue #2619 has been commented on: false
Issue #2619 has been updated: true
Stale pr is not old enough to close yet (hasComments? false, hasUpdate? true
```


"Comments not made by axic or another bot", wait what, am I a bot now?

**axic3354** 17:43
Github is onto something 🤖

**axic3354** 17:44
```
Stale pr is not old enough to close yet (hasComments? false, hasUpdate? true
##[warning]Reached max number of operations to process. Exiting.
```

And it also lists this, so I think we just have too many open things and it will take a while until a bot can complete its job.

**hudsonjameson** 18:31
<@!425279588009246720> We probably don't need those project boards anymore, but I'll let <@!187490121698770945> have the final word.


### 2020-09-09

**sky.cactus** 06:12
Can I get some editor feedback on https://github.com/ethereum/EIPs/pull/2494 ?

**sky.cactus** 06:25
<@!425279588009246720> it sounds like you are able to confirm that `xlab` is one of the authors for https://github.com/ethereum/EIPs/pull/2765 so I'll leave it to you to merge that (and I recommend helping the user update the email address to GH username as well).

**sky.cactus** 06:28
We *really* need to get the EIP bot to not listen in on forks.  Does anyone have any idea how to fix that?  The bot just recently pinged like 30 people: <https://github.com/vorot93/EIPs/pull/104> because someone merged master into their fork (essentially).

**hudsonjameson** 06:53
<@!301186049323958275> Left a comment on 2494.

**sky.cactus** 07:29
I'm re-opening basically all of the auto-close-warning issues <@!425279588009246720>.

**sky.cactus** 07:45
I realize now that this bot's job was to trick me into addressing all of these Draft EIPs by putting them in my inbox.  😢

**sky.cactus** 07:45
So much for getting real work done today...

**axic3354** 08:30
Why are you reopening them?

**axic3354** 08:31
My takeaway is that we should have enable the bot once eipv has stronger checks in place, like checking for missing sections 🙂

**axic3354** 08:31
Because that is one the notorious issues with all the pending drafts.

**axic3354** 08:33
<@!301186049323958275> I do not think you should review all the stale marked ones before the author pings that they are still interested. Otherwise this defeats the purpose.

**sky.cactus** 08:35
> Why are you reopening them?
<@!425279588009246720> I'm "touching" them because no editor actually asked for any changes originally, and so the bot's suggestion to close them or "fix the suggested edits" isn't reasonable.

**axic3354** 08:35
The majority of them fail on CI, so they were not even valid before editor comments.

**sky.cactus** 08:35
> I do not think you should review all the stale marked ones before the author pings that they are still interested. Otherwise this defeats the purpose.
<@!425279588009246720> Hmm, you think we should just leave them with no editor feedback and just the bot telling them to respond to the editor feedback?

**axic3354** 08:36
I feel like there should be a bot complaining that "hey look, this fails ci, no editor will respond until that is fixed"

**sky.cactus** 08:36
Ah, true.  I guess I could limit my commentary to EIPs that at least pass CI.

**sky.cactus** 08:36
I think you get an email from Travis if you fail CI?

**sky.cactus** 08:36
Oh, probably only if you have a Travis account...

**axic3354** 08:36
Though one peculiar problem is that CI fails in every case because of the filename and missing number field, but I usually ignore that CI error and still comment, unless there are other major CI errors.

**axic3354** 08:37
So there's no good solution apart from making eipv check for sections, etc. and making a bot which displays the findings of eipv as comments on the PR.

**axic3354** 08:40
Should we disable the bot for the time being?

**axic3354** 08:49
Also I think using the github suggestions is a two edged sword: it makes it easy for submitters to click merge and hence making merging easy. In many cases they would not go to actually do the change themselves if they were only comments, which begs the question whether they will follow up after it is merged as a draft 🤔

**sky.cactus** 08:54
> Should we disable the bot for the time being?
<@!425279588009246720> No, I don't think so.

**sky.cactus** 08:55
> Also I think using the github suggestions is a two edged sword: it makes it easy for submitters to click merge and hence making merging easy. In many cases they would not go to actually do the change themselves if they were only comments, which begs the question whether they will follow up after it is merged as a draft 🤔
<@!425279588009246720> If the user has been ignoring feedback I probably won't merge.  My suggestions and intention to merge after suggestions applied are for the ones where the user did everything right and the only reason their EIP isn't Draft is because *we* (editors) didn't do the right thing and give them prompt feedback.

**sky.cactus** 08:56
As someone who has had an EIP sit waiting on editors for over a year, I can appreciate their frustration at following all of the rules and still getting no progress.

**axic3354** 08:58
It is frustrating from all parties. People seriously struggle with git, and in many cases it takes them weeks to follow up (even when responding promptly at the time of submission, in my experience), and a handful of back and forth comments to get the validation to pass. My frustration is that almost nobody looks at the red CI mark, likely because they are unfamiliar with git -- hence we should have a bot post the issues from eipv.

**axic3354** 08:59
And because of this delay of them responding, it is often forgotten when they respond given the hundreds of other notifications. It is just really hard to manage this at 200 open PRs.

**axic3354** 08:59
Well, I definitely struggle 🙂
[attachment: Screenshot_2020-09-09_at_09.59.33.png]

**axic3354** 09:00
I've looked at "botifying" eipv, but it is painful because it is in Rust (<@543900561460822016> 👀). Could not find a working github actions / API crate for rust, while all of them exists for python / js / ts / ruby.

**axic3354** 09:03
> <@!425279588009246720> it sounds like you are able to confirm that `xlab` is one of the authors for https://github.com/ethereum/EIPs/pull/2765 so I'll leave it to you to merge that (and I recommend helping the user update the email address to GH username as well).
<@!301186049323958275> I asked him to include the username or mark it abandoned, but he was reluctant to add the username and asked not to abandon it 😕

**sky.cactus** 09:04
Is @xlab in GitHub the same as one of the authors?

**sky.cactus** 09:05
(I don't know them, so I cannot confirm personally)

**axic3354** 09:05
The way I look up the username is the following (and I **should not** be doing this):
- `git blame` the file to check its commit hash
- `get show <hash>` and see what was the PR number
- check the PR on github and see what was the username originally submitting the EIP
- and usually ping that username

**sky.cactus** 09:13
Ah, and that process revealed this user is in fact one of the authors?

**sky.cactus** 09:13
If so I'll propose a suggestion to update the appropriate author to GitHub username.

**axic3354** 09:13
Well that user submitted the EIP in the first place 🙂

**axic3354** 09:13
So I assume must be the author?

**sky.cactus** 09:13
Do we know which author is them?

**sky.cactus** 09:13
Oh, GitHub tells me their name.

**axic3354** 09:14
The first one, if you click on the username you get the name

**sky.cactus** 09:15
Got it, thanks.

**axic3354** 09:16
Since we rely on github, the automerger, etc. I think we should just require github username (at least one per EIP) and discourage emails as this is getting rather tiresome in many cases.

**sky.cactus** 09:16
I support that.

**axic3354** 09:16
Even if someone responds to an email request, how is the editor supposed to prove that? Copy paste the email verbatim into the PR?

**sky.cactus** 09:16
Yeah, I agree with the "one GitHub author per EIP minimum".

**axic3354** 09:17
And no way I have the time to reach out on email pinging people.

**axic3354** 09:18
> We *really* need to get the EIP bot to not listen in on forks.  Does anyone have any idea how to fix that?  The bot just recently pinged like 30 people: <https://github.com/vorot93/EIPs/pull/104> because someone merged master into their fork (essentially).
<@!301186049323958275> I have no idea how the automerger was triggered there

**sky.cactus** 09:18
I don't have any idea where the automerger lives or runs, but I'm almost positive the issue is that it is watching all EIP repository forks.

**sky.cactus** 09:19
My *guess* is that it is run by CI in a file in the EIPs repository (e.g., Travis) and then when a fork is created Travis sees that fork and starts running CI against it.

**axic3354** 09:19
It is pinged by travis and apparently there's no check for repo in the automerger: https://github.com/eip-automerger/automerger/issues

**axic3354** 09:20
Btw it is linked in the EIPs repository README 🙂

**sky.cactus** 09:21
I can't be bothered to read fluff material like the README!  😛

**axic3354** 09:24
Anyway good job on the reviews! Hopefully it is sustainable haha

**sky.cactus** 09:31
I think once we get the PR count down it will become more sustainable.

**sky.cactus** 09:32
Especially with the auto-close thing you setup.

**axic3354** 09:35
Actually on the autoclose, I think we may want to tune it: https://github.com/ethereum/EIPs/pull/2949#issuecomment-689032064

**axic3354** 10:01
Now we need a full time person implementing the fixes for eipv/automerger 🙂

**sky.cactus** 10:04
We do need someone on-"staff" who *can* fix the automerge bot.

**sky.cactus** 10:05
<@!425279588009246720> Am I incorrect that the whole process starts over from 0 days as soon as anyone comments on the EIP?

**axic3354** 10:05
I did an automerger fix myself last year (to include the PR number in the commit log), but that was enough python for me.

**axic3354** 10:06
> <@!425279588009246720> Am I incorrect that the whole process starts over from 0 days as soon as anyone comments on the EIP?
I think that's how it works, that's why I suggested different time limits. Although it ignores comments from bots apparently.

**sky.cactus** 10:07
I support your suggested limit changes.

**sky.cactus** 10:07
Looks like lightclient as well, I say YOLO it.  😉

**axic3354** 10:08
If you scroll up to yesterday, I posted some logs from the stale bot. And it seems to think I'm a bot too, so perhaps ignores my comments 🤷‍♂️

**axic3354** 10:09
Beware you may be considered a bot soon too, and be ignored by the stale bot haha

**axic3354** 10:21
After reviewing a bunch of ERCs what I miss in many drafts is a description of a flow how the interface is supposed to be used. It seems to be a recurring issue.

**axic3354** 10:23
I mean those which practically define state machines.

**sky.cactus** 10:24
Most ERCs are terrible IMO.

**sky.cactus** 10:24
I *really* want to get them out of the EIPs repository.  😖

**sky.cactus** 10:24
Like 90% of them IMO are just someone defining their app's API or just describing their app.  They have no need to be standardized.

**axic3354** 10:25
It is a good way to shill 🙂

**sky.cactus** 10:25
Yeah.  😕

**sky.cactus** 10:26
So I'm starting to get into the EIPs that are pretty old (from last year)... I'm really hesitant to touch them and reset the bot timer, but at the same time I really hate that the bot's message says "please respond to the editor feedback" when there was no editor feedback...

**sky.cactus** 10:26
In hindsight, I wish I would have thought about that before suggesting the bot message wording I did.  😢

**axic3354** 10:26
Should have just kept the vague one I had 🙂

**sky.cactus** 10:38
Like this one, EIP has no feedback on it, and then a year later it is marked as stale: <https://github.com/ethereum/EIPs/pull/2368>

**sky.cactus** 10:41
Also, this one had discussion and comments and is green in GitHub and ready for merge, but for some reason it just never was merged: <https://github.com/ethereum/EIPs/pull/2348>

**axic3354** 11:22
https://github.com/ethereum/EIPs/pull/2444 and https://github.com/ethereum/EIPs/pull/2467 are good examples are ERCs lacking clarity on the specification front

**sky.cactus** 12:30
Re: <https://github.com/ethereum/EIPs/pull/2467#issuecomment-689505234>
I dislike that style, but understand why it is used.  I really wish Solidity would have put visibility and modifiers before the parameter list.  😢

**axic3354** 12:31
I dislike using solidity in ERCs but there's no better alternative (I proposed one, but it is not as "expressive" and "accessible").

**sky.cactus** 12:33
Meh, Solidity doesn't bother me.  People use C++, or Python, or even JavaScript in specifications all the time and I think it makes it appeal to a *much* wider audience that way than some esoteric language that no one knows.

**sky.cactus** 12:34
I am truly torn on whether to just archive all of these email notifications, or try to work my way through them.  I was planning on rewriting 2718 plus a few other EIPs today and ended up spending all my free time today just doing EIP reviews from the bot's mass closure list.

**sky.cactus** 12:35
After realizing I was only on page one of two... I'm starting to think I should just archive all and wait for people to comment.

**sky.cactus** 12:37
Also, there are a bunch that I *hope* the author doesn't pursue...

**axic3354** 12:37
I share the sentiment, I would rather not spend time on reviving dead endeavours, unless someone is persistent.

**axic3354** 12:38
btw, that was ruthless on #2467, but needed 🙂

**sky.cactus** 12:38
I'm surprised you kicked 2430 down the road.

**sky.cactus** 12:39
> btw, that was ruthless on #2467, but needed 🙂
😬  I did feel bad writing it, the person has put some effort into writing the spec and trying to follow all of the rules.  But at the same time, I really feel like (along with most ERCs) it doesn't need to be standardized.

**sky.cactus** 12:40
Trying to standardize good ideas via EIPs is my pet peeve.

**sky.cactus** 12:40
I actually generally like that idea too (which is more than I can say for most ERCs I read).  Just not as a standard.

**sky.cactus** 12:41
I actually went to the website and looked into the app even, I potentially could use this for paying my employees.

**sky.cactus** 12:42
(assuming it isn't full of backdoors and upgradability like 95% of apps on Ethereum)

**axic3354** 12:44
Most regard "upgradeability" as a feature and not as a bug.

**axic3354** 12:45
I would say it is mostly a "new guard" vs. "old guard" thing in terms of philosophy.

**sky.cactus** 12:45
Surprisingly, the contract code for this actually looks reasonably good.

**sky.cactus** 12:45
You mean "people who get censorship resistance" and "people who don't"?  🚎

**axic3354** 12:45
Instead of building resilient interfaces/design, they resort to the seemingly easiest route: lets upgrade the code if something goes wrong.

**axic3354** 12:48
Surprisingly many people respond to the ping from the bot

**sky.cactus** 13:30
I should probably go through the list and look for my own PRs at least...

**lightclient** 13:43
> I've looked at "botifying" eipv, but it is painful because it is in Rust (<@!543900561460822016> 👀). Could not find a working github actions / API crate for rust, while all of them exists for python / js / ts / ruby.
<@!425279588009246720>, what sort of things were you wanting to "botify"? I was thinking that the existing bot could read the result of `eipv` and just post the errors to the PR?

**axic3354** 13:46
There is no existing both, or do you mean the automerger?

**axic3354** 13:46
I was thinking about making use of github actions as it seems to be working well and there are frameworks to write them -- except for rust. Then I'd run the validator and create individual comments for those using github actions.

**lightclient** 13:47
yes the automerger

**axic3354** 13:47
The problem with the automerger is that both the repository and the deployment (on google appengine) is controlled by Nick and he's just busy with other things.

Actually thought about rewriting the automerger as a github action too, as then it would be completely controlled via the repository and removing the need for this external trigger.

**lightclient** 13:49
yep, makes sense

**axic3354** 13:50
And created an org (github.com/eip-guard) we could use to collect all these bots and sources should we wish to proceed.

**lightclient** 13:50
excellent

**lightclient** 13:51
i'm happy to move over eipv

**axic3354** 13:54
Would be cool! Though I think better to agree on next steps to avoid extra work/hassle for everyone

**axic3354** 13:54
Wondering if we could bounty out some of this work on gitcoin?

**lightclient** 13:55
i have no problem with that, would be happy to guide / review any work

**axic3354** 13:56
Manually reviewing and commenting on formatting stuff is just not the best use of time for editors (or anyone really)

**axic3354** 14:10
<@!301186049323958275> before you sign off it would be nice getting an answer from you on these (I think it should take 2 minutes each):
- https://github.com/ethereum/EIPs/pull/2942
- https://github.com/ethereum/EIPs/pull/2867
- hm, i thought there was something else I deferred to you because you had comments

**sky.cactus** 14:14
Why didn't the bot catch a missing discussion-to?

**sky.cactus** 14:14
cc <@!543900561460822016>

**sky.cactus** 14:14
https://github.com/ethereum/EIPs/pull/2942

**lightclient** 14:15
<@!301186049323958275> `eipv` ignores `discussion-to` errors at the moment, because many lower number EIPs do not have the field

**sky.cactus** 14:15
How hard would it be to just have the bot only check for EIPs number `>=n`?

**sky.cactus** 14:16
Just as a quick-fix until we can backfill?

**lightclient** 14:17
it would be easy, and i will probably follow <@!425279588009246720>'s recommendation here https://github.com/ethereum/EIPs/pull/2917#issuecomment-683444423

**sky.cactus** 14:18
Bleh, thought I reviewed 2867 already, but apparently not...

**sky.cactus** 14:18
Missing Security Considerations section at least.

**axic3354** 14:18
Damn, you're right.

**poojaranjan** 14:28
Topic: EIPIP meeting #16
Time: Sep 9, 2020 11:00 AM Eastern Time (US and Canada)

Join Zoom Meeting
https://us02web.zoom.us/j/85635236790?pwd=cEt0TUd2NHJGcit0Wk1HOWZKK1RZUT09

Meeting ID: 856 3523 6790
Passcode: 874781

**poojaranjan** 14:44
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/30

**sky.cactus** 14:48
<@!642887713246150666> Is that in 15 minutes?

**sky.cactus** 14:48
(relative times would be valuable, for those of us not in eastern US/Canada 😄 )

**poojaranjan** 14:52
yes

**poojaranjan** 14:52
> (relative times would be valuable, for those of us not in eastern US/Canada 😄 )
<@!301186049323958275> Sure, will try to keep it in UTC

**sky.cactus** 14:52
Eh, UTC wouldn't really help that much (unless you happen to live in central Europe).  😄

**sky.cactus** 14:53
Though, it is *slightly* better since it doesn't have daylight savings time.

**sky.cactus** 16:16
<@!425279588009246720> The EIPIP call mentioned above by Pooja.

**axic3354** 16:25
Okay, I did not see this as I was off.

**axic3354** 16:26
> <@!187490121698770945> all of these are waiting for you, would be nice to hear your feedback if you get a chance:
> - https://github.com/ethereum/EIPs/pull/2874
> - https://github.com/ethereum/EIPs/pull/2710
> - https://github.com/ethereum/EIPs/pull/2545
> - https://github.com/ethereum/EIPs/pull/2605

<@!187490121698770945> it would be cool if you could respond to these as well as https://github.com/ethereum/EIPs/issues/2941

**axic3354** 16:32
<@!301186049323958275> when you say "as statuses as previously proposed", what do you mean?

**sky.cactus** 16:33
Someone posted a link in the meeting (which is now lost)....

**sky.cactus** 16:33
There was a nifty little flow chart of statuses.

**axic3354** 16:33
[attachment: HIrSNod.png]

**axic3354** 16:33
Do you mean this?

**sky.cactus** 16:34
The one I saw was horizontal, but that one looks similar.  No superseded I was told though.

**sky.cactus** 16:34
Oh, and I think Active wasn't in it.

**sky.cactus** 16:34
"Living" was the word I think?

**axic3354** 16:35
How do these things reach consensus? I rarely get feedback to stuff I post 😦

**sky.cactus** 16:36
Asking in the call if anyone objects and receiving no negative feedback.

**axic3354** 16:36
The above chart is what I proposed months ago, I know <@!187490121698770945> had a different version with both Withdrawn and Abandoned, and Inactive.

**axic3354** 16:36
What call exactly?

**sky.cactus** 16:36
The EIPIP call.

**sky.cactus** 16:37
I would *personally* prefer it if we could have more discussions async via text, but I will admit that getting people to show up to such discussions has proven quite difficult.

**axic3354** 16:38
I'd prefer if we had singular issues like the ones I opened on the EIP repo recently to agree on a single topci.

**axic3354** 16:38
As I found that on calls people usually struggle getting the point across

**sky.cactus** 16:38
My vote on the call was in favor of the previously proposed labels because I think either those or your proposed labels are better than the current ones and getting agreement on your proposal (which I did mention) looked like it would delay *any* change.

**sky.cactus** 16:39
I agree with you that smaller changes are generally better.

**axic3354** 16:39
Well I guess I will see what this secret proposal is when it is enacted by someone on the repo

**sky.cactus** 16:39
But I'll still take *anything* over *nothing* (even if that means monolithic change on this topic).

**sky.cactus** 16:40
It isn't a secret, I just don't know where it lives.  🙂

**sky.cactus** 16:40
I think there is a HackMD somewhere with it or something?  Maybe a GitHub issue?  ~~Maybe on the EIPIP repo?~~

**sky.cactus** 16:40
(not no EIPIP repository)

**sky.cactus** 16:45
My recommendation <@!425279588009246720> is that as soon as the status change PR is merged, submit a PR that proposes moving to Abandoned with reason.  That way we aren't hold back *all* changes, and we can have a more focused discussion around just the Withdrawn vs Abandoned thing.

**axic3354** 16:45
The last I heard about this withdrawn/abandoned is in this notes: https://github.com/ethereum/EIPs/issues/2941#issuecomment-689664324

**axic3354** 16:46
> submit a PR that proposes moving to Abandoned with reason

?

I do not propose we keep abandoned, I propose we **rename** abandoned to withdrawn.

**sky.cactus** 16:47
Ah, for some reason I thought you were proposing keeping only abandoned and rolling withdrawn into it (it is late here).

**axic3354** 16:47
**and** introduce a `reason` field.

**sky.cactus** 16:47
I'm fine with either.  I think a reason field is reasonable and withdrawn/abandoned are functionally the same so having a single status is reasonable.

**sky.cactus** 16:47
That is, there isn't really any good reason to list abandoned and withdrawn separately in most cases.

**axic3354** 16:48
Yes, that is my point, I think there are more than 2 reasons something ends up in that status and then either we have all those as top level states or a single state with a reason.

**sky.cactus** 16:49
You have my support if you submit a PR after the broader status changes are made.  If you try to block the broader status changes then you probably won't get my support.  😬

**axic3354** 16:49
I should have just made a PR with the above chart back in December and merged it.

**sky.cactus** 16:50
I think the current statuses are terrible and think both James's proposal and your proposal are both significantly better, and since James was on the call and you weren't his proposal ended up winning in the "consensus on the call", so that is now what I back just so we can get *something* in.

**poojaranjan** 17:07
> Well I guess I will see what this secret proposal is when it is enacted by someone on the repo
<@!425279588009246720> For reference - New EIP Statuses are listed here - https://hackmd.io/TKGYSvz9Rt6v5VaNpGaWHw#EIP-Status-Definition-v2

**axic3354** 17:11
Thanks <@!642887713246150666> !

This feels a bit unclear to me because the graph vs. the text below it does not 100% match up?

**sky.cactus** 17:16
Would be nice to sync those, though I'm also fine learning what the new stages are once a PR is out as I'm generally OK with either the text or the image with the exception of superseded which I was told wouldn't be included.

**sky.cactus** 17:16
I have my preferences, but nothing that I think is worth holding up the general change.

**sky.cactus** 17:19
<@!425279588009246720> Do you oppose the merge of #2947?  If not I'm going to merge now since I managed to fix the one broken link the bot was complaining about (it was correct to complain).

**sky.cactus** 17:19
Also, the bot just @mentioned everyone who has ever submitted an EIP so I have a mild preference to merge now rather than tomorrow to limit the amount of time people waste on reviewing it.

**sky.cactus** 17:19
(alternatively, I can comment on the EIP telling people to not waste their time)

**axic3354** 17:21
**I oppose**, if it does not have a change to EIP-1, README, and index.html.

Have to review it briefly.  And assume it actually works 🙂

**sky.cactus** 17:21
It works.

**sky.cactus** 17:22
It updates EIP-1.

**sky.cactus** 17:22
Not sure what changes you want to see in index.html?

**sky.cactus** 17:22
Also curious what changes you want to README?

**axic3354** 17:22
Remove any opposing statement.

**axic3354** 17:23
EIP-1, README.md, and index.html each have their own weird set up rules remnant from old times. Honestly all of that should be cleared and left to EIP-1. I think I said that a few days ago.

**sky.cactus** 17:23
I would support a PR that did such a cleanup.

**axic3354** 17:23
You mean PR?

**sky.cactus** 17:24
And I think on the call someone else indicated the same and there was a murmur of consent.

**axic3354** 17:24
I started doing that a few times, but then given up.

**sky.cactus** 17:24
I don't see a conflict in README...

**axic3354** 17:24
If you have an itchy finger I can definitely push a PR removing everything 🙂

**axic3354** 17:25
While you're at it, could fix "EIP 1712" to "EIP-1712" in eip-2327

**sky.cactus** 17:25
I generally prefer smaller iterative changes, but I also like "getting things done" rather than waffling forever on minutia.

**axic3354** 17:25
I'm randomly clicking on a local jekyll run on your branch to see if linking works

**sky.cactus** 17:26
I'll do you one better and delete the reference to 1702 in 2327.

**axic3354** 17:26
It seems to be working. I was preferring the relative linking as evidenced in some old PR.

**sky.cactus** 17:26
(1702 isn't even a draft PR)

**axic3354** 17:26
1712 apparently

**sky.cactus** 17:26
That is what I meant.  😬

**sky.cactus** 17:26
(and what I deleted)

**sky.cactus** 17:27
https://eips.ethereum.org/EIPS/eip-1712 (404)

**axic3354** 17:27
It goes to a closed PR link 🙂

**sky.cactus** 17:27
Right, which isn't a valid thing to point at in an EIP.

**sky.cactus** 17:27
Hence, I deleted it.

**sky.cactus** 17:27
> Additionally, it paves the way for suggestions such as disallowing unused opcodes, jumptables [EIP-615](./eip-615.md) and speculative proposals to disallow for deployment of contracts with stack usage violations.

**axic3354** 17:27
I'd rather not make material changes in that PR

**sky.cactus** 17:28
Ah, I did a number of such changes (see my PR description)

**axic3354** 17:28
Let the bot withdraw these proposals 🙊

**sky.cactus** 17:28
Without those changes, the EIPs end up invalid essentially (dead links).

**sky.cactus** 17:28
And the bot will refuse to merge.

**sky.cactus** 17:29
Or we end up with a random mix of GitHub links and relative paths, which means we haven't really fixed anything.

**sky.cactus** 17:29
Also, our current policy (I believe) is to not allow linking to GitHub PRs in new EIPs, so applying that retroactively I think is reasonable.

**sky.cactus** 17:29
In all cases, I left the material content in, just removed the external link.

**axic3354** 17:30
I would have left the examples in EIP-1 untouched and would removed all those examples in a separate PR>

**sky.cactus** 17:30
You mean the examples that don't exist?

**axic3354** 17:30
Actually it could link to the category page on eips.ethereum.org for examples or just not give any of those unnecessary examples

**sky.cactus** 17:30
I feel like of all of the places where we should be strict about what is allowed, EIP-1 is the place.

**sky.cactus** 17:30
> Actually it could link to the category page on eips.ethereum.org for examples or just not give any of those unnecessary examples
I support this, as a separate PR.  🙂

**axic3354** 17:31
So can you just leave all that alone in this PR? 🙂

**sky.cactus** 17:31
Eh, EIP-1 should strictly follow the rules IMO.

**sky.cactus** 17:32
EIP-1 is the most likely EIP people will look at to get ideas from and to reference as an example of best practices for things like that.

**axic3354** 17:32
You are contradicting this then, because interfaces part links to swarm which is some go-ethereum PR.

**axic3354** 17:33
Let me fix this for you, I can push a PR removing those examples alltogether

**sky.cactus** 17:33
I do agree with ditching those links, but that feels out of scope of this specific change which is focused on relative URLs for all EIP references.

**sky.cactus** 17:33
This PR is "make all EIP links relative", which necessitates deleting some EIP links that point at non-existent EIPs.

**axic3354** 17:33
Never mind, looks like a big section and I'm lazy

**axic3354** 17:35
https://github.com/ethereum/EIPs/pull/2947/files#r485798339

**axic3354** 17:36
eipv should have another rule for `[EIP-N](./eip-N.md)` where N must be the same number

**sky.cactus** 17:36
Good question on that one.

**sky.cactus** 17:37
Excising it is trickier than the other removals I did.

**sky.cactus** 17:37
I'm not sure my search and replace failed to find that, maybe I didn't include `[EIP ###]` in my searches... let me try that.

**sky.cactus** 17:37
Bleh, sure enough, I didn't.

**sky.cactus** 17:37
Will address (and think of how to deal with that particular example)

**axic3354** 17:39
And a lot of the erc links don't have the dash.

**sky.cactus** 17:39
Ah, I didn't search for ERC.  Will address that as well.

**sky.cactus** 17:40
*grumble* thoughts on fixing 616 (references 187 pretty strongly)

**sky.cactus** 17:41
Like, a whole section of the specification depends on a non-existent EIP.

**sky.cactus** 17:41
Hmm, maybe I can just delete that line since it doesn't belong in the specification anyway...

**axic3354** 17:41
I'm sure <@!543900561460822016> is getting excited by the number of issues here: https://github.com/lightclient/eipv/issues

**lightclient** 17:42
very excited 🙂

**axic3354** 17:47
<@!301186049323958275> are links like `[1]- Per [EIP-196](./eip-196.md#gas-costs).` actually working ?

**sky.cactus** 17:47
Which part, the references or the anchor?

**axic3354** 17:47
the anchor

**sky.cactus** 17:47
Not sure, I haven't tested an anchor.

**sky.cactus** 17:47
Have an example we can easily test on the eips site and GitHub?

**axic3354** 17:47
Well, there's no anchor on the eip render, remember? There's a PR to fix it.

**sky.cactus** 17:48
Oh, right.

**sky.cactus** 17:48
Anchor links will work even if anchor doesn't exist, so I'm not too worried.

**sky.cactus** 17:48
And if we do add anchor support to the eips site in the future (e.g., merge that PR), then they'll start working (assuming anchor matches).

**axic3354** 17:48
This is a bigger issue though: https://github.com/ethereum/EIPs/pull/2947/files#r485805656

**sky.cactus** 17:49
Ah, good find.

**sky.cactus** 17:49
🤔  I wonder how I can find all of those and put them back easily...

**sky.cactus** 17:49
As soon as I'm finished dealing with ERCs I'll fix code comments.

**axic3354** 17:49
You see, getting no objection on a call is much easier than actually doing it properly haha

**sky.cactus** 17:49
I may have to just read through the full changeset.  😢

**sky.cactus** 17:50
Ah, the no-objection was just to "relative links".

**sky.cactus** 17:50
It wasn't a PR approval.

**axic3354** 17:50
> I may have to just read through the full changeset.  😢

That's what I end up doing most of the time. I became a changeset processor for years now.

**axic3354** 17:53
Two more strange ones:
- https://github.com/ethereum/EIPs/pull/2947/files#r485807683
- https://github.com/ethereum/EIPs/pull/2947/files#r485807929

**axic3354** 17:53
All this work for drafts which will be withdrawn by the bot.

**sky.cactus** 17:54
Still rather do it and put this all behind us than wait for the bot to slowly mark a bunch of drafts as abandoned (which will still stick around, even though I think they should disappear entirely).

**sky.cactus** 17:54
Heh, neither 1400 nor 1411 are actual EIPs.  😛

**sky.cactus** 17:54
Nor 1410 that was referenced...

**sky.cactus** 17:55
Nor 1404.  Basically nothing that EIP references actually exists.  😖

**axic3354** 17:55
https://github.com/ethereum/EIPs/pull/2947/files#r485809549

**sky.cactus** 17:56
Can you elaborate on that?

**sky.cactus** 17:56
If the EIP doesn't exist, it doesn't exist.

**axic3354** 17:57
Early pre-Year 2017 EIPs **exists** as issues. Some of them are a still marked as "someone should copy paste them into a markdown file".

**sky.cactus** 17:57
Until someone does that, I don't think it is appropriate to be linking to them.

**axic3354** 17:58
This is debatable, the EIP process starts from "Idea". So those are in the idea stage and have a number 🙂

**sky.cactus** 17:58
Also, that is an abandoned EIP so I care fairly little about keeping it super clean, just want the bot (or a future bot) to not choke on it.

**axic3354** 17:58
Just read EIP-1 and you'll see 🙂

**sky.cactus** 17:58
If it was a final EIP I would likely care more about figuring out a solution.

**axic3354** 17:58
Does it hurt keeping it there?

**axic3354** 17:59
I really think this PR is not stepping over what it should do, just fixing the links. Instead of that it is now trying to fix a bunch of unrelated things.

**sky.cactus** 17:59
It introduces an inconsistency that otherwise we would have across the entire repository.  The more repository-wide consistency we have, the more automation we can do.

**axic3354** 17:59
Here's another bug: https://github.com/ethereum/EIPs/pull/2947/files#r485810377

**axic3354** 18:00
I don't think we should remove large bodies of texts from drafts in a PR which does 1000 lines of other changes, **and** not give the draft authors a chance to respond.

**sky.cactus** 18:00
That is a reasonable position I think.

**axic3354** 18:00
I'm fine if you create a separate PR which purges a bunch of stuff, but give them a chance, even if it is a week only.

**sky.cactus** 18:01
🤔  on how we can both achieve the goal of moving forward with relative links everywhere, without an undue amount of effort on us editors who are already stretched very thin.

**sky.cactus** 18:01
If I just do a global replace of absolute links with relative links, the bot will choke because there are a large number of links that simply don't work.

**sky.cactus** 18:02
And I don't think we should disable the bot.

**axic3354** 18:02
Ah that's where this started..

**axic3354** 18:02
Well, can you just leave the broken ones in then?

**axic3354** 18:02
1. So do the replace, see on what the bot fails and revert those lines.
2. Merge this monster.
3. Create an even bigger monster which purges stuff and leave it open for folks to respond.

**sky.cactus** 18:03
I think that is a reasonable request, but it'll have to wait until tomorrow since it is bigger than "fix some mistakes".

**sky.cactus** 18:03
ERC links are turning out to be even worse than EIP links.  😖

**axic3354** 18:03
If/when we get more automation in and certain drafts are blocking automation we could opt to be a bit radical and mark those things as "automatically withdrawn" or "withdrawn due to formatting errors" (given the bots should ignore withdrawn files) and let the authors revive them if they wish.

**sky.cactus** 18:05
1. Normalize all `[EIP?###]` to `[EIP-###]`
2. Normalize all `[ERC?###]` to `[ERC-###]`
3. Convert all `[EIP-###](?)` to `[EIP-###](./eip-###.md)`
4. Convert all `[ERC-###](?)` to `[ERC-###](./eip-###.md)`
5. Wait for bot to run.
6. Revert everything the bot complains about.
7. Wait for bot to pass.
8. Get approval from Axic/Lightclient.
9. Merge.

**axic3354** 18:06
I could be convinced that after a year withdrawn things are moved into the archives and are not displayed on eips.ethereum.org.

**sky.cactus** 18:07
Then someone can create a separate series of PRs that deletes the remaining bad links (one PR for each EIP).  This task is going to be very time consuming.

**axic3354** 18:07
So maybe the link to eips.ethereum.org wasn't so bad 😕

**sky.cactus** 18:08
It had the same problem.

**sky.cactus** 18:08
The issue is the inconsistency and people linking to PRs rather than EIPs.

**axic3354** 18:08
Except it showed up in external link failures which nobody cares about

**sky.cactus** 18:09
How would you feel about a single PR that makes all of the dead links link out to some 404 page explicitly?

**sky.cactus** 18:09
And then leaving it up to authors to fix if they care?

**sky.cactus** 18:09
e.g., `../404.md` or something.

**axic3354** 18:09
> I could be convinced that after a year withdrawn things are moved into the archives and are not displayed on eips.ethereum.org.

Further idea: when they are moved to archives, the eip file still remains with the title, authors, date and discussion url, but the body is replaced with "this is in the acrhive, refer to x y z to find/revive it"

**sky.cactus** 18:10
I'm not the fence on that, only because EIPs *frequently* link to draft EIPs.

**axic3354** 18:10
So links are not affected, and people know what the title was, but we are not showing it for search engines

**sky.cactus** 18:10
I think we first need to stop people from linking to drafts before we can start making stuff that made it to draft go away.

**axic3354** 18:13
The greeter bot is working: https://github.com/ethereum/EIPs/issues/2959#issuecomment-689693266

**sky.cactus** 18:14
Except that is their first issue, but not first PR.  😢

**sky.cactus** 18:15
I didn't know index.html even existed until you mentioned it... why isn't this just the readme (or vice versa)?

**axic3354** 18:16
No idea. I think both should be really slim and everything should be in EIP-1.

**axic3354** 18:16
I'm fine with leaving some github instructions in the README

**sky.cactus** 18:16
So much work, so little time...

**axic3354** 18:17
So tempting to do this EIP work when one could spin up a food token and say they are contributing much more to the betterment of the ecosystem.

**sky.cactus** 18:20
I'm off.  I'll try to get that PR redone tomorrow following the steps I outlined above, and if I have time (unclear since I have to train people all day tomorrow as well) I'll work on 2718 breakup.

**sky.cactus** 18:20
And somewhere in there I'll get through my 50 email backlog (most of which likely require me to spend time actually reviewing code).

**axic3354** 18:28
I wouldn't mind not getting any EIP pings tomorrow leaving me free for actual work 😐

**sky.cactus** 18:28
Such a silly thought.

**axic3354** 20:54
Summarised all what we discussed about automation: https://github.com/ethereum/EIPs/issues/2961

**axic3354** 20:59
And here's the idea for archival: https://github.com/ethereum/EIPs/issues/2962

**axic3354** 22:15
I had this document in the works for the past weeks, and spent some time today to tidy it up (pulled out some ideas into github issues). I would appreciate any feedback, even if you all think this is the wrong time to propose this: https://hackmd.io/@axic/eip-overhaul


### 2020-09-10

**sky.cactus** 05:42
> The motivation section should explain why this needs to be a Standard rather than just a Good Idea since it isn't immediately obvious.  A standard is valuable when there is a many-to-many relationship between parties.  An example of something that needs a standard is web pages because there are many browsers that come and go over time and there are many web pages on the internet that come and go over time.  In order for all web pages to work on all browsers, we need a standard.  If you have a one to many relationship or a one to one relationship, then you don't need a standard and instead just have a Good Idea that you can implement.

**sky.cactus** 05:42
Thoughts on the wording of that?  I find myself typing it out a lot, figured I could refine it and save it somewhere.

**sky.cactus** 08:25
I would like to point broken links at some 404 page rather than a GitHub issue or pull request, any thoughts on what to put in for a placeholder?

**sky.cactus** 08:26
The goal is to make it obvious and easy to find when these old EIPs are pointing at PRs and Issues that are not EIPs.

**sky.cactus** 08:31
cc <@!425279588009246720> <@!543900561460822016> to see if you have thoughts on where these broken EIP links should point.

**sky.cactus** 08:32
Recap of the situation: People have `[EIP-123](...)` where `123` is not a valid EIP.  Usually it is just some pull request or GitHub issue that never even made it to draft status.

**sky.cactus** 08:33
I would *rather* have those link to a 404 page than link to an issue or PR, as it will make it much easier for us to find and clean them up later, and it will be more clear to users that there is a problem (hopefully).

**sky.cactus** 08:34
There are about 35 instances of this problem across the repository.

**axic3354** 12:52
> Thoughts on the wording of that?  I find myself typing it out a lot, figured I could refine it and save it somewhere.
<@!301186049323958275> looks good, you had another sentence that somethings are better documented as part of the project / proprietary product. Maybe include that too?

Ideally something like this goes into EIP-1 where it describes the idea stage.

**axic3354** 12:53
Even if something starts out as a proprietary doc, if more products adopt it, it may make sense to turn into an eip at that stage. I'd include this clarification too.

**axic3354** 12:53
What we are trying to avoid is serving as a documentation place for random projects, right?

**sky.cactus** 13:12
I don't know that people are intentionally creating EIPs as a form of documentation or advertising.

**sky.cactus** 13:12
I think some of them really don't understand that you don't have to standardize everything.

**axic3354** 13:14
I have no idea about their motivation but extending your explanation with those suggestions may help them consider it better.

**axic3354** 13:15
As long as it is put into EIP-1 and you don't need to copy it to every single review

**axic3354** 13:17
> I would like to point broken links at some 404 page rather than a GitHub issue or pull request, any thoughts on what to put in for a placeholder?

Which broken links? Wasn't the idea to revert those links to keep their long form (for now)?

**axic3354** 13:17
Or this is a question post this PR?

**sky.cactus** 13:54
In this PR I feel very bad putting bad links in.

**sky.cactus** 13:54
I agree with you that I shouldn't be changing text in this PR, but the links are (IMO) bad links to start with and by being explicit about that it makes it easier for us to find them later.

**sky.cactus** 13:54
I wonder what happens if I just do `[EIP-123]()`?

**axic3354** 14:37
Not sure how I feel about making substantial changes like marking links to issues as invalid in that PR.

**axic3354** 14:38
Why is it bad changing those instances only which are clear, and then following up with a more tedious process?

**sky.cactus** 14:43
Because the more tedious process will never be done I suspect.

**axic3354** 14:43
I think it can be done step by step via eipv, and by withdrawin/archiving stuff.

**sky.cactus** 14:43
I would rather see things hard fail, because that is more likely to be fixed by the authors, than if things just work incorrectly.

**sky.cactus** 14:44
> I think it can be done step by step via eipv, and by withdrawin/archiving stuff.
I think you are more optimistic that I am that we'll see the necessary changes to the EIP validation bot and merge bot.

**axic3354** 14:45
There's must be some money left between the cracks of yield farming to bounty this work out

**sky.cactus** 14:45
You could ask the sushi person, they have 36,000 ETH.  Maybe they want to give back?

**axic3354** 14:46
probably they have DAI/USDC/etc. by now

**axic3354** 14:47
The reason stuff never really improved because there were no "outsourceable" tasks, but I think with the automation proposal list it is possible now to get that work done

**pipermerriam** 14:47
<@!425279588009246720> thanks for the time and work you put into your EIP overhaul proposal.  I'm not likely to throw my opinion into the process but I wanted to voice my appreciation for your work on it.

**sky.cactus** 14:48
Currently, my PR has a bunch of failures due to `[EIP-123](./eip-123.md)` resulting in a 404 (expected).  There are 3 options to resolve that:
1. Excise all such links from EIPs.
2. Revert those links back to pointing at pull requests or whatever other broken thing they were previously pointing at.
3. Deadify all of the links by changing them to `[EIP-123]`

**sky.cactus** 14:49
I'm leaning toward 3.  That is what EIP-1 had prior to my PR.

**axic3354** 14:52
Thanks <@!364458974906548225>! I had it lying around, but it was time to shake it up and finish it. Feel free to put any idea/opinion at any time, should you change your mind 🙂

**axic3354** 14:54
<@!301186049323958275> I'm more in favour of (2) actually, as you can guess. Really against (1) in this PR.

**sky.cactus** 14:55
I'm convinced that 1 is not good.

**sky.cactus** 14:55
<@543900561460822016> do you have an opinion on the 3 options above?

**lightclient** 14:56
I also favor 2)

**sky.cactus** 14:56
2 to 1, I'll do 2 then.  🙂

**sky.cactus** 14:57
Some will end up as (3) since that is how they started.

**sky.cactus** 14:57
But the rest I'll revert back to whatever horribleness they were before.

**axic3354** 14:58
How about we get the bot + eipv stuff bountied out and it will annoy authors into either fixing or archiving these thing?

**axic3354** 14:58
An editor shouldn't spend 3 days on fixing working and imaginary links

**sky.cactus** 14:58
If you have bounty money lying around I support you spending it on this.  😀

**sky.cactus** 14:59
Eh, it isn't 3 days.  I just have a ton of work so everything progresses slowly.

**sky.cactus** 15:00
Maybe an hour or two total spent on this, spread out over 5-15 minute chunks to minimize my effeciency.  😛

**axic3354** 15:00
not counting the 3 hrs arguing about what is the best option? 😬

**sky.cactus** 15:00
That part is just my relaxation time.  😉

**hudsonjameson** 15:06
<@!425279588009246720> Great doc! We had a good EIPIP meeting yesterday that at least partially resolved some of the things in the document I believe.

**axic3354** 16:48
<@!191378736254287874> thanks! That's nice to hear!

**madeof_tin7509** 20:37
> How do these things reach consensus? I rarely get feedback to stuff I post 😦
<@!425279588009246720> 

Consensus on the Statuses was reached during the EIPIP meetings. We had 2 or 3 in a row where we discussed heavily. Including one you were on <@!425279588009246720>

**axic3354** 20:45
On the one call in May I presented a version of the graph, but we had to call it short because it ended up in bike shedding about withdrawn :)

And there weren't many active editors on the call at the time, so I did not assume it is some strong consensus.

**madeof_tin7509** 20:46
https://hackmd.io/TKGYSvz9Rt6v5VaNpGaWHw#EIP-Status-Definition-v2

**madeof_tin7509** 20:47
We had many meetings after and published the decisions and notes. Discussions included you, greg, hudson, and micah as editors.

**madeof_tin7509** 20:48
Image version for those following along
[attachment: 92803155-fecb2d80-f36b-11ea-99c9-e679bfa7d089.png]

**madeof_tin7509** 20:49
As well as contributors from the EIPIP meetings, catherders, lightclient etc...

**axic3354** 20:49
I'm not sure what are you trying to say?

**madeof_tin7509** 20:49
discussions over about 6 months

**madeof_tin7509** 20:50
> I'm not sure what are you trying to say?
<@!425279588009246720> I don't know what you mean by this.

**madeof_tin7509** 20:53
Consensus on the Statuses was reached during the EIPIP meetings.

**madeof_tin7509** 20:54
That is what I am saying.

**axic3354** 20:56
Will someone post a clear explanation of what those statuses mean?

**madeof_tin7509** 20:58
Draft
The first formally tracked stage of an EIP. This EIP is merged when properly formatted and is still under development.

Review
The EIP author marks an EIP as ready for and requesting Peer review.

Stagnant
Any EIP in DRAFT or REVIEW that has been inactive for a period of 6 months or greater is automaticaly moved to theSTANGNANT status.

EIP Authors are notified of any automatic change to the status of their EIP

Withdrawn
The EIP Author(s) decided to withdraw the proposal.

Living
A special status for EIPs that are designed to be continually updated and not reach a “Final” state. This includes EIP-1 and other registry EIPs.

**madeof_tin7509** 20:58
That is from the hackmd document

**madeof_tin7509** 20:58
Last call and Final is as is.

**axic3354** 20:58
And I'd sincerely ask you to consider responding properly on https://github.com/ethereum/EIPs/issues/2941 (after reading the discussion) instead of just posting this image there.

**madeof_tin7509** 20:59
I posted the image so people could see it without needing to go into the document.

**madeof_tin7509** 20:59
that is all I meant by that

**axic3354** 20:59
I do not think that image makes the discussion on that issue any clearer.

**madeof_tin7509** 21:02
> What statuses were proposed?
Those are the statuses that were proposed.

**axic3354** 21:02
I am referring to the discussion opener. The first 6 comments are relevant.

**madeof_tin7509** 21:03
Help me understand what I am missing here.

**axic3354** 21:03
Can you read this: https://github.com/ethereum/EIPs/issues/2941#issue-693206774 ?

**axic3354** 21:04
And the comments following it?

**axic3354** 21:08
What is unclear to me that your graph and explanation fails to mention anything besides the status. Are other fields just not part of the process anymore? Is there no way to tell apart why something is withdrawn/abandoned?

**madeof_tin7509** 21:12
I responded in the thread.

**madeof_tin7509** 21:13
Withdrawn and Abandoned were already merged as you suggested.

**madeof_tin7509** 21:13
Stagnant is an additon for reasoning I posted in the thread.

**madeof_tin7509** 21:23
An EIP editor marking a status as Withdrawn/Abandoned is a political decision. Which we should avoid having editors make political decisions imo.

**axic3354** 21:40
I'm phrasing this based on #2941:

And editor can only mark it `status="Withdrawn" reason="no activity"` . Hopefully if someone implements a bot, the bot can do it, but bots wont write themselves (at least not yet). I do not think this is a political step as long it is clearly stated in EIP-1.

`status="Withdrawn" reason="by author"` can only be set by the author, again not an editor decision.

**axic3354** 23:19
Thanks <@!187490121698770945> I think the only confusion here was that the actual meticulous description is yet to be done in the PR changing EIP-1, while the graph and description is just on the high level.

**axic3354** 23:19
<@!301186049323958275> this is a sad PR, as predicted: https://github.com/ethereum/EIPs/pull/2427#issuecomment-690414083

**axic3354** 23:52
Okay here's the idea how to clear up the README <> EIP-1 <> *frontpage on eips.ethereum.org* mess:
- Change EIP-1 so that it consists of clear chapters, one being "Contributing"
- Explain all the tech steps (in the readme now) in Contributing
- Merge the anchor headings PR: https://github.com/ethereum/EIPs/pull/2581
- Replace most of what the README and the *frontpage on eips.ethereum.org* with a link to https://eips.ethereum.org/EIPs/eip-1#contributing


### 2020-09-11

**sky.cactus** 02:16
Whoa, someone actually closed a Draft PR after I suggested that it was a "Good Idea" rather than a "standard".  🎉

**sky.cactus** 07:48
<@!425279588009246720> I'm curious both why the bot didn't flag https://github.com/ethereum/EIPs/pull/1297 for closure?  Any ideas?

**sky.cactus** 07:48
Oh, maybe you touched it a day or two before the bot ran.

**axic3354** 08:55
The bot only touched around 30% of the issues, it rans out of execution time. With every PR closed it gets an opportunity to mark new ones 😬

**sky.cactus** 09:14
Ah, interesting.

**sky.cactus** 09:14
So in a couple weeks it'll do another big batch presumably?

**axic3354** 09:27
There's a new addition every few days

**sky.cactus** 10:16
Re: https://hackmd.io/@axic/eip-overhaul
> During this stage it is expected that the draft is discussed at least by a smaller group of interested participants.
A great standard can be written by one passionate individual, and a really terrible standard can be written by a committee.  I'm generally against anything that requires some quorum because it is likely to result in shilling, sock puppets, and brigading.

**sky.cactus** 10:23
<@!425279588009246720> I think the EIP-overhaul document would benefit from listing the criteria for moving something from one stage to the next.  You have timeframe in there, but I think it is important to include editor criteria as well.  For example, for something to move into Draft it has to have its front matter filled out and be properly formatted.  For something to move into Candidate it has to be in the form of a specification without any open questions, incomplete sections, and written targeting the proper audience (readers 5 years in the future wanting to implement the specification).

**sky.cactus** 10:23
Same for Proposed and Final/Living.

**axic3354** 10:24
Hm, that's a great point.

**sky.cactus** 10:26
In other news, Micah would love it if all of the editors would agree with them that EIPs should have a target audience of "5-year future implementers".  😬

**sky.cactus** 10:30
>     obsoleted-by: contains a single EIP number which obsoletes this EIP
This shouldn't come as a surprise to the regulars around here, but I'm against this field.  Once an EIP is final, I am of the opinion that the author no longer has any special authority over it.  The EIP has been released into the public domain and now exists as part of public record.  It cannot be changed in any normative way by the author, and I generally feel that the author shouldn't even have special privilege when it comes to changing the non-normative parts either.

**sky.cactus** 10:30
This stance includes declaring whether a particular EIP is a "good idea" or not anymore.

**sky.cactus** 10:31
A great example of this is ERC-20.  Should the author of that EIP be able to declare that ERC-5432 is the token standard that obsoletes ERC-20, and none of the other 100 token standards that were created between ERC-20 and ERC-5432 obsoleted it?  I believe they shouldn't, and since there is no reasonable way to come to community consensus around which of those 100 tokens is the "official deprecator of 5432", there shouldn't be any way to assert that.

**axic3354** 10:32
We should have a look at how RFCs decide on obsoletion, because they make a very frequent use of it.

**sky.cactus** 10:33
I believe they have an authoritative committee, which makes a lot of problems easier.  😬

**sky.cactus** 10:33
Unless we want editors to become authorities over the EIPs repository (rather than just grounds keepers), I don't see that as a viable solution.

**axic3354** 10:37
It just works well with the errata. If there's no obsoletion then the errata process needs to be extended, by probably adding "errata only" EIPs.

**axic3354** 10:38
One of the examples of obsoletion is EIP-820+EIP-1820.

**sky.cactus** 10:38
I would be OK with an author being able to set `obsoleted-by` on an abandoned EIP, and maybe even having a `reason` for `replaced-by XXX` or something.

**axic3354** 10:39
That was another option I had 🙂

**sky.cactus** 10:39
Did 820 make it to final before 1820 was created?

**axic3354** 10:39
Yes

**axic3354** 10:39
It was final for 6 months or so ?

**sky.cactus** 10:40
Then my response to that is: Create a new EIP (1820) and live with the fact that 820 has a problem.

**axic3354** 10:40
Exactly that's what is going on, and there's a mention of this problem in 820 pointing to 1820.

**axic3354** 10:40
Errata/Obsoletion, it is a related process.

**axic3354** 10:41
I agree obsoletion should not be abused to randomly mark things which have no problems out of marketing reasons.

**axic3354** 10:53
An "easy fix" for the obsoletion is two allow it in two cases:
1. On non-Final as suggested in the doc (e.g. authors come to an agreement)
2. On Final only in case the errata can not be placed in the document (as explained in the doc)

I think this would cover both cases where obsoletion is used/useful.

**sky.cactus** 11:05
I think *everyone* agrees that ERC-20 is terrible and *should* be obsoleted.  🙂

**axic3354** 11:06
Well then they can submit an errata and reasoning 🙂

**sky.cactus** 11:07
That feels like a recipe for politics, which I'm trying to avoid.

**axic3354** 11:07
I understand your position, that especially in the case of ERC-20 there is no good choice, but at the same time I don't want to rule out useful features because of ERC-20.

**sky.cactus** 11:19
Even for the 820 => 1820 case, I don't feel like there is a clear path to making that a non-political process.

**sky.cactus** 11:19
That particular case "worked" merely because no one happened to fight it I think.

**sky.cactus** 11:20
But I also think it is an incredibly dangerous path to go down for the editors, because it turns us into curators (e.g., censors of sorts).

**madeof_tin7509** 17:16
> I'm phrasing this based on #2941:
> 
> And editor can only mark it `status="Withdrawn" reason="no activity"` . Hopefully if someone implements a bot, the bot can do it, but bots wont write themselves (at least not yet). I do not think this is a political step as long it is clearly stated in EIP-1.
> 
> `status="Withdrawn" reason="by author"` can only be set by the author, again not an editor decision.
<@425279588009246720>  

The specific reason why this won't work is because it relies on reading and understanding a technically accurate definition that conflicts with the common understanding of the word.

an Example is the definition of Accepted.

”This status signals that material changes are unlikely and Ethereum client developers should consider this EIP for inclusion. Their process for deciding whether to encode it into their clients as part of a hard fork is not part of the EIP process.”

Referring to progpow, people read Accepted and assumed into mainet. Even though the definition specifically said this is not the case. Even among core devs this was mistaken.

**madeof_tin7509** 17:18
Keeping it a ”not a politicol step if clearly stated in EIP.” won't keep politics out. Politics doesn't or doesn't care to read.

**madeof_tin7509** 17:18
A status that clearly separates from an easy human psychology perspective will.

**madeof_tin7509** 17:19
If an EIP is changed to Stangnant there is no room for confusion as to why.

**madeof_tin7509** 17:20
Also remember that politics doesn't care about being technical correct. They will bend whatever fits for them to be correct.

**madeof_tin7509** 17:21
If EIP editors can move things to stagnant, but not to withdrawn. There is a clear separation between what is what. If the editors can move a status to withdrawn that opens space for confusion, and misuse by editors.

**madeof_tin7509** 17:22
I am not saying any editor here today would, I am saying 3-4 years from now we don't know who is going to be editors and why.

**madeof_tin7509** 17:23
Protecting the process from politics is important imo.

**madeof_tin7509** 17:23
Important enough to have both Stagnant, and Withdrawn

**sky.cactus** 19:36
I agree that protecting the process from politics is important, and it is my number one goal in most things.  I'm incredibly dubious on the claim that people will read "Withdrawn", proceed to *not* read the reason that is paired with it, and then somehow start a political fight over that status.

**sky.cactus** 19:37
And even if someone did manage to do this, it is trivial to point it out to them.

**sky.cactus** 19:39
I think that in order for the EIPs repository to function we have to assume at least some basic level of reading comprehension by readers, and to me turning the following into something political crosses that lower bound:
```
status: Withdrawn
reason: Author Non-responsive
```

**sky.cactus** 19:41
Perhaps if you can give an example of how someone could misinterpret that and turn it into something political it would help me understand where you are coming from <@!187490121698770945>.

**sky.cactus** 19:43
> I am saying 3-4 years from now we don't know who is going to be editors and why
Similar argument here, I feel like there is a minimum level of competency required to be an editor, and being able to follow basic rules like "editors shouldn't withdraw an EIP with a reason 'by author'" is a minimum requirement IMO.  If they make a mistake, no big deal as we can just fix it (e.g., undo), and if they make the same mistake over and over again then they probably shouldn't be an editor.  Also, I sincerely hope that in 3-4 years we have a stagnant bot that is doing all this so editors basically never move something to withdrawn.

**sky.cactus** 19:49
To approach this from a different angle: We could try withdrawn + reason (it has the advantage of giving a single status for "no longer being worked on") and if it ends up causing a bunch of political fights we can change it.  I generally dislike the idea of adding more statuses in fear that people are going to interpret them wrong without evidence yet that they will.  Worst case scenario, we can do a find and replace and switch from `status: Withdrawn; reason: Author Non-resonsive` to `status: Stagnant` without too much difficulty (especially if we are strict on formatting in the frontmatter across the repository, which I generally advocate for anyway).

**sky.cactus** 19:50
Note: I still favor merging the stuff that was agreed on in the call first.

**axic3354** 20:11
After reading all the above, if the assumption is that people won't read the "reason" field, then it will never be possible to move something from "Stagnant" to "Withdrawn" without the explicit confirmation from the author.

**axic3354** 20:11
Because then one cannot expect that those authors who are planning to turn it "political", will not do that when it moves into Withdrawn, eventually.

**sky.cactus** 20:13
> After reading all the above, if the assumption is that people won't read the "reason" field, then it will never be possible to move something from "Stagnant" to "Withdrawn" without the explicit confirmation from the author.
I assumed this would be the case even with your proposal (can't move from withdrawn for unresponsiveness to withdrawn by author).

**madeof_tin7509** 20:13
That is fine.

**madeof_tin7509** 20:14
If it doesn't move to withdrawn then it doesn't move to withdrawn.

**axic3354** 20:14
> That is fine.

Does that mean Stagnant is pretty much a final state?

**madeof_tin7509** 20:14
That should be up to the author. Not the Editors

**madeof_tin7509** 20:14
If it stays stagnant yes.

**axic3354** 20:14
It is highly unlikely an author will ever respond to anything whose EIP becomes stagnant in the first place.

**axic3354** 20:14
So why does the chart has Stagnant -> Withdrawn then?

**madeof_tin7509** 20:15
Feels uncomfortable to me for an author to Mark something as withdrawn.

**madeof_tin7509** 20:15
Because it can go from stagnant to withdrawn.

**axic3354** 20:15
Basically you are introducing the Abandoned vs. Withdrawn split, just call it Stagnant.

**sky.cactus** 20:15
> Feels uncomfortable to me for an author to Mark something as withdrawn.
Really?  I have withdrawn several of my own EIPs.  What makes you uncomfortable with it?

**madeof_tin7509** 20:15
You can skip stagnant if you want and go directly to Withdrawn up to the authors

**madeof_tin7509** 20:16
I meant Editor. Sorry

**madeof_tin7509** 20:16
Authors would be the one to withdrawn an EIP

**axic3354** 20:16
An editor would move it to "Withdrawn due to inactivity", not "Withdrawn by the request thy author".

**madeof_tin7509** 20:16
Brb; in the middle of something.

**madeof_tin7509** 20:17
> Really?  I have withdrawn several of my own EIPs.  What makes you uncomfortable with it?
<@301186049323958275>  yes I have withdrawn a few of my own as well.

**madeof_tin7509** 20:17
That is how it should be.

**sky.cactus** 20:17
I believe we all agree on two distinct states.  The only disagreement seems to be on the way those two states are expressed within the EIP metadata.

**madeof_tin7509** 20:17
Subjective calls by Editors is not a good direction.

**sky.cactus** 20:18
> Subjective calls by Editors is not a good direction.
I believe we all agree with this statement, and I don't think any proposal on the table at the moment goes against this.

**axic3354** 20:19
Not sure how "Withdrawn due to inactivity" is subjective? It is governed by a set timeframe which must elapse without anyone touching the file, and this rule must be clearly stated in EIP-1.

**axic3354** 20:20
I do no think any Editor feels particularly empowered to act in their own ways without adhering to the rules defined in EIP-1.

**axic3354** 20:30
To make sure we are on the same page, when I say "Withdrawn due to inactivity" I mean `status=Withdrawn withdrawal-reason=No activity`, which means two fields in the EIP header.

**axic3354** 20:42
Important to mention that Withdrawn is not a terminal state, any time it can be "resurrected" and moved to Draft. The only terminal state is Final. Perhaps we should just call that Terminal? 🙂


### 2020-09-12

**madeof_tin7509** 02:51
Because people who read the repos are not that nuanced.

Separating clearly what is automated and what is manual is helpful for readers of the system.

**madeof_tin7509** 02:51
It is valuable enough information to have its own status.

**madeof_tin7509** 02:52
To make a user drill in to get the nuanced difference is not helpful.

**madeof_tin7509** 02:52
We could have every status be a subfield but we don’t.

**madeof_tin7509** 02:54
The reason we don’t is because it is a communication device to the readers of the repo.

**madeof_tin7509** 02:54
Cognitively the difference between, this concept got here because no one pushed it forward, and it got here because of the explicit request of the author is valuable information.

**madeof_tin7509** 02:57
Burying this into a field for more information is further to get that information.

**madeof_tin7509** 02:57
Functionally if we went your way we will have a huge list of many withdrawns. And most of them will be “due to inactivity”

**madeof_tin7509** 02:58
To find ones that were actually withdrawn by the author not an editor people would need to comb the list to find them.

**madeof_tin7509** 02:59
Again, there is a big difference between the ball was dropped and the someone actively withdrew an EIP.

**madeof_tin7509** 02:59
Will you force everyone to write a reasoning? Is that going to be a required field?

**madeof_tin7509** 03:00
Should we make them give a reasoning just so we can have editors be able to move things to withdrawn?

**sky.cactus** 03:00
> To find ones that were actually withdrawn by the author not an editor people would need to comb the list to find them.
What is the user story for someone looking for this list?

**sky.cactus** 03:02
The user stories I have in mind are:
* People building stuff looking for an appropriate standard to follow
* People looking at a specific EIP (by number or by link)

**madeof_tin7509** 03:02
1) I look through the list of Stagnant EIPs to see what ideas are their but didn’t get pushed forward.
2) look through the list to find which ones were actively withdrawn. For example block rewards funding.

**madeof_tin7509** 03:02
It is a clear signal to the community why an EIP is the status it is.

**sky.cactus** 03:03
These are the people I have in mind when trying to design things, and neither care about being able to browse withdrawn/stagnant/abandoned EIPs.  We keep them so links continue to work, but we don't need them in a readily available list.

**madeof_tin7509** 03:03
Which is valuable, particularly among contentious EIPs.

**sky.cactus** 03:04
Do you think users who aren't familiar with the EIP process are doing that?  That is, people who don't understand what the statuses mean.

**madeof_tin7509** 03:04
The community is also an important factor to consider.

**madeof_tin7509** 03:04
> Do you think users who aren't familiar with the EIP process are doing that?  That is, people who don't understand what the statuses mean.
<@301186049323958275>  

Absolutely, that is part of how progpow escalated when it didn’t need to.

**sky.cactus** 03:05
What do you mean how ProgPoW escalated when it didn't need to?

**madeof_tin7509** 03:05
People read the repo and make assumptions not based on a deep knowledge of the system.

**madeof_tin7509** 03:05
People read Accepted and assume it meant something it didn’t.

**sky.cactus** 03:05
I don't think people were reading EIPs in general, they got a link on Twitter telling them to brigade EIP-XXX.

**madeof_tin7509** 03:05
They saw the status.

**sky.cactus** 03:06
I agree with your view on accepted being bad due to how it signals, I disagree that the same problem will occur with withdrawn.

**sky.cactus** 03:06
Can you describe a user story for someone confused by withdrawn?  How does that turn into a brigading or political problem?

**madeof_tin7509** 03:06
Yep, let me write it out

**sky.cactus** 03:07
(stepping away for a bit, will read after I get back so take your time 🙂)

**madeof_tin7509** 03:08
Continuing in the Progpow example. Say that it moved to withdrawn. Opponents of the EIP would jump on that it is Withdrawn and politicize that move. Saying “it is no longer considered” which is not true if it is moved solely because of Inactivity. But, they won’t get the nuance and they won’t care too. The community then will be confused if someone brings it back to draft again. Sighting “why bring it it back? it was withdrawn! Don’t you know what that means”

**madeof_tin7509** 03:10
Particularly for contentious EIPs this distinction is important for the community.

**madeof_tin7509** 03:12
We will have contentious EIPs again.

**madeof_tin7509** 03:13
To avoid confusion all we need is for them to be separated so it is clear from the statuses language itself.

**alita85** 03:13
I recall Hudson was talking about a "stagnant" explanation to combat that

**madeof_tin7509** 03:13
Yes, this is what we discussed over the many calls.

**madeof_tin7509** 03:14
Stagnant clearly labels why the EIP is in its status.

**madeof_tin7509** 03:14
Without requiring readers to drill in deeper to get context.

**madeof_tin7509** 03:14
For withdrawn EIPs, great add the field.

**madeof_tin7509** 03:17
The community doesn’t read EIP-1 and live and breath what each status means and why. They just don’t. The EIP process is complex and most don’t understand it at all.

**madeof_tin7509** 03:18
We can make this easier for the community at large with the addition of one status that clearly differentiates what is automatic and what is deliberate by an author.

**madeof_tin7509** 03:18
That adds a lot of value. Enough value to warrant its own status.

**madeof_tin7509** 03:20
Sure, I get this may seem superfluous from an engineering perspective, but from a community management perspective it is a big win for this content to be easily digestible without requiring reading and understanding nuance tied to the process itself.

**madeof_tin7509** 03:21
Another example. EFI vs CFI. The eligible made it sound like it was eligible for main net. People thought the list of EFI meant eligible for Berlin. This is false.

**madeof_tin7509** 03:22
But it didn’t matter. I instead had to explain the nuance. Why make the added effort of explaining the nuance and give space for confusion when instead we can change the name to “Considered for Inclusion”

**madeof_tin7509** 03:23
“Considered” readily explains its state without any further explanation. People that read it get it immediately. No further reading necessary.

**madeof_tin7509** 03:23
Status should also be this clear.

**madeof_tin7509** 03:24
By creating a subfield that gives a very different reason why an EIP is there gives space for confusion.

**madeof_tin7509** 03:24
It’s not worth it.

**madeof_tin7509** 03:26
“It was withdrawn. Well who withdrew it? The editors? Why did the editor withdraw it? Oh the editor moved it to withdrawn with the special field for inactivity. Oh, the author didn’t withdraw it, it reached an inactivity limit.”

**madeof_tin7509** 03:27
Vs
This EIP is Stagnant. Very clear what that means.

**madeof_tin7509** 03:27
This EIP was Withdrawn.

**madeof_tin7509** 03:29
Explaining, “well the WITHDRAWN EIP isn’t withdrawn technically, the author still may be interested, but this field here tells you that an editor marked the EIP because of inactivity. It isn’t withdrawn it is just in the WITHDRAWN status.”

**madeof_tin7509** 03:35
From a community perspective it is too much, when the alternative is to have clearly understood statuses from the language itself that doesn’t require special knowledge about the EIP process to decipher the difference.

**madeof_tin7509** 03:37
If we optimized for engineers we wouldn’t need names for the statuses, we could have numbers with definitions.

**madeof_tin7509** 03:38
Let’s optimize for anyone who reads a status to understand clearly what it means. It is better for the community.

**sky.cactus** 04:50
Thanks for the explanation of your position <@!187490121698770945>!  I think our differences are sourced in a couple of places.

I'm dubious that someone who doesn't understand what `Withdrawn by author` and `Withdrawn due to inactivity` means will understand what `Stagnant` and `Withdrawn` means.  I believe that the former two are significantly more verbose/descriptive and *more likely* to result in the outcome you desire than your proposed solution.  Perhaps the issue is that you are imagining those two fields showing up separately on the EIPs page, rather than combined?  This is what I had in mind for the status field with reason field embedded:
[attachment: unknown.png]

**sky.cactus** 04:52
The other aspect is that I dislike optimizing our process around people who abuse the process.  I would rather deal with those people more directly by redirecting them elsewhere, deleting comments, banning from organization, etc. rather than spoiling our process because they refuse to take a moment to understand it (after having it explained).  I get the impression from the above that you are hoping that this change will make it so we (editors) have to moderate less, but I personally believe that there will *always* be some amount of moderation that is necessary no matter how hard we try to make the process intuitive to the casual viewer and at some point we need to stop optimizing for the lowest common denominator and instead favor optimizing for people who appropriately use the system.  To me, your proposal for separate statuses crosses that line, though I can appreciate that we disagree on where that line is.

**sky.cactus** 06:57
<@!425279588009246720> in case you don't get notifications for comments on merged PRs: <https://github.com/ethereum/EIPs/pull/2918#issuecomment-691408774>

**sky.cactus** 08:26
<@!425279588009246720> and <@!543900561460822016> can you two review <https://github.com/ethereum/EIPs/pull/2947> when you get the chance?  I don't want to mark it as Ready for Review until we are ready to merge because doing so is likely to trigger the auto-merge bot spamming a whole bunch of people.

**sky.cactus** 08:27
I redid the whole thing, so all previous comments should be made again in case I made the same mistakes again (though I tried to take all previous feedback into consideration, so the same mistakes *shouldn't* be present).


### 2020-09-13

**sky.cactus** 05:50
How hard do we want to press people on inlining test cases and and reference implementations in EIPs?

**madeof_tin7509** 05:51
Not anymore

**sky.cactus** 05:51
I can all but guarantee most of these links people put to external implementations and test cases are going to disappear some day before the EIPs repository disappears and we'll have a bunch of 404s.

**madeof_tin7509** 05:51
That was more for consideration for Accepted, which no longer exists

**sky.cactus** 05:51
I believe other standards groups require inlining.

**sky.cactus** 05:52
<@!187490121698770945> Are you suggesting we just remove those two sections from the EIP?

**madeof_tin7509** 05:52
I’m suggesting we re-evaluate now that the focus of the EIP repo has changed

**sky.cactus** 05:52
I support removing the Implementation section, though I think Test Cases is valuable, but I think it should be inlined and perhaps optional?

**madeof_tin7509** 05:53
Both sound good to me.

**madeof_tin7509** 05:54
Test cases are a good way to sure up a standard.

**madeof_tin7509** 05:54
Good ones are more likely to have them, but I don’t think it should be required.

**madeof_tin7509** 05:54
A best practice, but not a requirement.

**sky.cactus** 07:11
<@!425279588009246720> Can we adjust the text on the stale bot a bit?

**sky.cactus** 07:11
Something that indicates that if there is no outstanding feedback, then just add a comment requesting an editor review?


### 2020-09-14

**sky.cactus** 01:59
Is the PR bot broken?  <https://github.com/ethereum/EIPs/pull/2978>


### 2020-09-15

**poojaranjan** 21:39
https://youtu.be/WqvPjgzDw4s


### 2020-09-16

**sky.cactus** 14:48
I *hope* this doesn't lead to a big debate, but I suspect it is going to... <https://github.com/ethereum/EIPs/pull/2982#pullrequestreview-489698517>

**sky.cactus** 14:49
TL;DR: Me telling the ETH2 devs to go play in their own sandbox.  😬

**sky.cactus** 14:49
(note: above TL;DR is meant in jest, and doesn't reflect my actual opinion)

**sky.cactus** 17:54
I wish more people would submit EIP idea issues before drafting an EIP.  I have found that by the time a person has gone through all of the effort of writing up an EIP it is hard to talk them out of it and tell them to scrap all of that work.

**sky.cactus** 17:54
The people who discuss the EIP idea first seem to be *much* less attached to getting their idea into EIP form than the people who start with an EIP.  😖

**sky.cactus** 17:55
And I don't blame them, it is a lot of work to draft a specification and having someone tell you "you should throw this away" is massively demoralizing.

**djrtwo** 17:56
I'm open to discussing it, but I do not currently see a better path to canonicalize the phases of eth2 upgrades

living in isolation in an independent spec repo isn't going to cut it

**sky.cactus** 17:56
This seems to be especially true for all of the people who want to write a standard that is just "here is a description of my dapp".  The ones that propose an idea first I can regularly talk down, those that skip to EIP I rarely can talk down.

**sky.cactus** 17:56
Oh, wasn't referring to your issue <@!291925846556540928>.  🙂

**sky.cactus** 17:57
What is unclear to me is why you think that an EIP is necessary to canonicalize the phases of ETH2 upgrades.

**sky.cactus** 17:57
Why not just throw a file into eth2 specs, or add it to the readme?

**sky.cactus** 17:58
EIPs are just a convenient place to describe small standards, but if you have your own repository (because your thing is big enough to warrant that) then the EIPs repository seems totally unnecessary.

**djrtwo** 17:58
What is the spec repo in relation to the "formal" Ethereum governance process without an EIP?

**sky.cactus** 17:59
EIPs are *only* technical standards.  They do not even necessarily describe a change to Ethereum mainnet.

**sky.cactus** 17:59
We have specs that only apply to other Ethereum-like chains, and we have specs that have never been deployed to any chain.

**sky.cactus** 17:59
And there are changes to Ethereum mainnet that don't have EIPs describing them.

**sky.cactus** 18:00
An analogy, there are many standardized things in the world that don't have RFCs, and there are many RFCs that no one follows.  The RFC process is still useful as a place to put things that you can then point at later, especially when your thing is too small to warrant its own process/site.

**djrtwo** 18:00
> An EIP is a design document providing information to the Ethereum community, or describing a new feature for Ethereum or its processes or environment. The EIP should provide a concise technical specification of the feature and a rationale for the feature. The EIP author is responsible for building consensus within the community and documenting dissenting opinions.

I would argue that the Phase 0 EIP is precisely what is described by EIP-1

**sky.cactus** 18:01
FWIW, I think all of the editors agree that EIP-1 no longer represents reality, we just struggle to agree on exactly how to update it.  😄

**djrtwo** 18:01
"concise technical specification" <-- that being the main place to debate

**djrtwo** 18:01
haaa

**sky.cactus** 18:01
Not saying that pointing at EIP-1 is a bad argument, just to give some context on why I'm pushing back despite what EIP-1 says.  🙂

**sky.cactus** 18:02
Though, in this case I argue that your proposed EIP isn't a technical specification at all. It is just a pointer to a technical specification.

**sky.cactus** 18:03
I couldn't, for example, go implement anything useful by reading this EIP.

**djrtwo** 18:03
thought experiment: stateless ethereum has a chunk of breaking changes ready to be proposed for mainnet. These are largely described in the stateless-ethereum repo
What is the appropriate path to get them accepted and deployed?

**sky.cactus** 18:03
Ah, this may be a communication problem... the EIP editors recently extracted all of the HF coordination stuff out of the EIPs repository but I'm not sure that has been well communicated.

**sky.cactus** 18:04
https://github.com/ethereum/eth1.0-specs/ is where HF coordination happens now.

**djrtwo** 18:04
that repo seems to make it clear than an EIP is required to get into that process

**sky.cactus** 18:04
Core EIPs no longer are tied to HF coordination process, final on an EIP now just means "technically complete, will not change" and is unrelated to what goes live.

**djrtwo** 18:04
understood

**sky.cactus** 18:06
I'm of two minds at the moment:
1. We should update the ETH1.0 specification readme to say that a technical specification must exist, and recommend EIPs repository.
2. We should just special case ETH2 so as to encourage *most* people to use the EIPs repository (which for the vast majority of cases is the right place to create a specification for an Ethereum change).

**djrtwo** 18:06
okay, so if eth2 goes as currently planned. There will be two layers of ethereum mainnet -- eth2 (consensus) and eth1 (state/vm/execution). In that event we have two repos to represent canonicalness of those layers (eth1.0-specs and eth2.0-specs)

**sky.cactus** 18:07
FWIW, I actually think that ETH2 spec living in its own repository is the right choice.  I don't think trying to put it all into EIP form is appropriate, even though technically that is what is required if you follow all of the rules as currently written I think.

**djrtwo** 18:07
yeah, I see the landscape. chewing on it a bit

**sky.cactus** 18:08
I have been on a push for a while (picked it up from Nick after he disappeared) to try to get the EIPs repository to be just technical specifications, things you can read to implement a thing.  Free from politics, opinions, etc.  Very much akin to RFCs.  I have won some battles on this front, and lost some, so don't think that my opinion is the only one that matters!

**sky.cactus** 18:08
I just happen to be the loudest voice at the moment.  😬

**sky.cactus** 18:10
<@!291925846556540928> Do you see ETH 1 and ETH 2 specs "merging" at some point?  Or do you think there will always be a clear separation between the two, even after completing ETH 2 phased rollout?

**sky.cactus** 18:10
(I haven't followed ETH2 close enough to know if that question even makes sense, so I apologize if it doesn't)

**sky.cactus** 18:12
> okay, so if eth2 goes as currently planned. There will be two layers of ethereum mainnet -- eth2 (consensus) and eth1 (state/vm/execution). In that event we have two repos to represent canonicalness of those layers (eth1.0-specs and eth2.0-specs)
This sounds reasonable to me, assuming that there remains a clear separation between the layers and we don't see bleed between them over time.  I do worry that if we see bleeding between the layers this pattern (having eth1.0-specs and eth2.0-specs) could eventually lead to problems.

**sky.cactus** 18:15
I'm stepping away for the evening, but I would love to continue this discussion!  I apologize if I came off a bit strong at first, it is because I encounter 2-5 EIP draft proposals a week that shouldn't be EIPs (e.g., someone describing their dapp) so I tend to be pretty aggressive when telling people "not here please" as soon as I see not-a-technical-specification come across my desk.

**djrtwo** 18:26
I see 1.0 and 2.0 as misnomers implying a false sequentiality. What eth2 is, is essentially the replacement of the relatively simple PoW consensus mechanism for a much more sophisticated PoS mechanism. What eth1 is (when you swap out the PoW for eth2/PoS) is the user layer. The goal is to hot swap the consensus of the existing chain (becoming a shard) with a defined interface between these two layers. I think this division of consensus and user layer is natural and an ongoing split of specs will make sense

**sky.cactus** 18:34
Do you foresee PoS spec changes in the future using the EIP process, or a separate process for change control?

**djrtwo** 18:57
I suppose that's sits in this debate/discussion. The consensus layer will continue to upgrade over time to a certain extent. If these are specified in eth2.0-specs, is there reason to put them in EIPs


### 2020-09-17

**sky.cactus** 02:08
If you all think an appropriate change control process is the EIP system, then I think it is reasonable.  If you all would prefer to have a separate change control process then I think that is okay as well.

**sky.cactus** 02:10
My gut tells me that the indtdal spec won't go through the EIP process, but future changes to the spec post-release would.  The EIP process is good for small change sets, not as good for giant change introductions like ETH2.

**sky.cactus** 02:13
Another option is to treat ETH2 as a primitive.  EIPs often refer to keccak256 but the specification for that is not defined in EIPs anywhere.  So one could imagine an EIP that says "as of fork block number, the block header will be `ssz(a,b,c,d,e,f)` where `d` is calculated using using ETH2PoS" or something.  So it is a technical specification, it just refers to ETH 2 spec as a primitive.


### 2020-09-18

**lightclient** 14:55
fascinating, the greeter failed on this PR https://github.com/ethereum/EIPs/pull/2986

**sky.cactus** 15:35
And it is now blocking merge?

**lightclient** 15:53
indeed

**lightclient** 15:53
I thought @axic had shared an instance of it working successfully, i'm trying to find that now

**lightclient** 15:54
> The greeter bot is working: https://github.com/ethereum/EIPs/issues/2959#issuecomment-689693266
ah, looks like it was working for an issue

**gcolvin** 18:26
> I *hope* this doesn't lead to a big debate, but I suspect it is going to... <https://github.com/ethereum/EIPs/pull/2982#pullrequestreview-489698517>
<@!301186049323958275> 
Yeah, right.  I just asked for it to become changed to "Informational" at the least -- it does not propose any actionable change to the existing protocol.  Since it appears that nothing more is needed on the Ethereum blockchain than a contract then an ERC for that contract might be more appropriate.


### 2020-09-21

**sky.cactus** 13:07
Any chance of a review of #2947 this week <@!425279588009246720> and <@!543900561460822016>?  (PR to change everything to relative links)

**sky.cactus** 13:08
I completed the plan discussed previously with Axic to minimize the changes in this PR, so we have a bunch of bad/dead links but everything that *can* be fixed easily should be.

**axic3354** 13:42
I need to catch up with all these things here, and will likely start doing that in the afternoon. As always, the weekend was gloomy and rainy, and today there's some sun, which I want to catch a bit.

**poojaranjan** 17:37
https://youtu.be/64VfajtPGJ4


### 2020-09-22

**poojaranjan** 14:59
EIPIP Meeting # 17 
Date & Time: Wednesday, Sep 23, 2020, at 15:00 UTC (in 24 hrs.)
Agenda:  https://github.com/ethereum-cat-herders/EIPIP/issues/33

**prestwich** 16:40
hey <@!301186049323958275> are there any reasons not to merge EIP pull 2539? We'd love to get this into the main repo

**sky.cactus** 16:42
<@!619357961923330051> It sounded to me like <@!381789485777682434> wanted to copy over some content from 2537?

**prestwich** 16:42
I think he did that this morning

**sky.cactus** 16:42
Did I misread the situation?

**sky.cactus** 16:42
Ah.  I'm backed up on my emails, I haven't gotten to "this morning" yet.  🙂

**sky.cactus** 16:42
I'll take a look now though.

**shamatar** 16:42
> <@!619357961923330051> It sounded to me like <@!381789485777682434> wanted to copy over some content from 2537?
<@301186049323958275>  Yes, I’ve updated it to follow 2537 earlier today

**prestwich** 16:44
No worries. You're probably ahead of me. I'll get to this morning's emails in 3-6 weeks

**sky.cactus** 17:00
<@!381789485777682434> I can merge as draft right now, or if you want a chance to click the commit button on any of the suggestions I left then I can merge in the morning (it is late here).

**sky.cactus** 17:01
If I don't hear anything in a few minutes I'll just merge, since you can always just apply the changes by hand.

**sky.cactus** 17:01
Actually, none of them are really worth waiting on, going to merge now.  Ignore above.

**sky.cactus** 17:02
There you go <@!619357961923330051>.

**sky.cactus** 17:02
1 of 35 emails down.

**prestwich** 17:02
thanks 🙂

**samwilsn** 19:17
Would adding new bytecode prefixes for AA contracts (related to EIP-2938) be best described in a later standards track core EIP, even though it isn't consensus critical? EIP-1 seems to imply that, though I don't know how up to date that is.


### 2020-09-23

**sky.cactus** 03:03
<@!689161464829050960> What do you mean by "adding bytecode prefixes"?

**samwilsn** 03:42
<@!301186049323958275> The EIP specifies that clients only propagate AA transactions if the targetted contract begins with a standard bytecode prefix. Down the road, we'd like to expand to allow multiple standard bytecode prefixes (if the `IS_STATIC` EIP gets accepted, for example.)

Since the list of allowed prefixes only affects pending transactions, adding a new prefix wouldn't be a consensus critical change, but I think it would still warrant a new EIP?

**sky.cactus** 03:48
<@!689161464829050960> I recommend splitting up the transaction propogation rules and the consensus rules into different EIPs.

**sky.cactus** 03:48
Things tend to go smoother when you have smaller EIPs, and while one may depend on the other, the two are not inexorably tied together.

**sky.cactus** 03:48
🤔 Actually, propogation rules aren't EIP worthy in general... so maybe not.

**hudsonjameson** 03:58
<@!301186049323958275> <@!425279588009246720> <@!187490121698770945> We have an EIPIP meeting in about 11 hours if you all can make it. We will probably be discussing the Abandoned vs Withdrawn thing again.
https://github.com/ethereum-cat-herders/EIPIP/issues/33

**sky.cactus** 03:58
Has EIP-1 been updated with the new statuses yet?

**hudsonjameson** 03:59
I don't believe so. Are you talking about this PR? https://github.com/ethereum/EIPs/issues/2941

**sky.cactus** 04:00
No.  We agreed on a previous call to update EIP-1 with the proposed statuses.

**sky.cactus** 04:00
I still standby that we should do that *first*, and then discuss maybe iterating after that on withdrawn/abanddoned.

**sky.cactus** 04:00
I dislike holding up making *any* changes until we hash out this detail.

**sky.cactus** 04:02
Essentially, we have agreed to change to the following, and I think we should implement that and then Axic or Pooja can make a PR that proposes changing from there.
[attachment: 92803155-fecb2d80-f36b-11ea-99c9-e679bfa7d089.png]

**sky.cactus** 04:02
I'm a big fan of an iterative process, and we have agreement on an iteration that I think we all agree is strictly better than the current situation.

**hudsonjameson** 04:02
> I dislike holding up making any changes until we hash out this detail.

I think that detail would hold up people from making changes to existing draft EIPs or current, recent PRs as well. Or worse, they would have to change their header stuff twice if we revert or modify the decision to include extra header data.

**sky.cactus** 04:03
I will volunteer to do a mass change of Stagnant to Withdrawn if we end up going with Axic's suggestion so authors don't have to deal with it.

**sky.cactus** 04:03
There is not any loss of information between the two, so they are convertible between each other without author interaction I believe.

**hudsonjameson** 04:04
Okay. I am thinking others would volunteer to help you do the bulk changes too. I'm comfortable iterating.

**hudsonjameson** 04:04
However, I don't think those changes are in EIP-1 yet.

*goes to check*

**hudsonjameson** 04:05
`Withdrawn` is not in there.

**hudsonjameson** 04:06
Also, <@!425279588009246720>'s EIP overhaul  document doesn't seem to be up to speed with opinions from the EIPIP meeting (not to say he has to be aware or even agree with whatever decisions come from the meeting, but it would be nice to all get on the same page). https://hackmd.io/@axic/eip-overhaul

**madeof_tin7509** 04:07
Yes, we should add Axics proposal to have a reason field for withdrawn.

**sky.cactus** 04:08
So in response to your original comment, I'm totally up for discussing Abandoned/Withdrawn in todays meeting.  I just *also* think we should move forward with updating EIP-1 to match previous consensus while we hash that out (one does not need to block the other).

**madeof_tin7509** 04:08
And then we can make a proposal to deprecate Stangant after we have a chance to get something out the door.

**madeof_tin7509** 04:08
And roll it into the reason field at that time.

**hudsonjameson** 04:16
I'm good with that. Let's confirm on the meeting tomorrow, but whoever wants to can write the PR. I don't have time tonight unfortunately :/ If it isn't written tonight we will see who can do it in tomorrow's meeting.

**sky.cactus** 04:24
I'm already way behind, and will likely fall even more behind (and possibly be completely unavailable) over the next 2-4 weeks.  😢

**hudsonjameson** 04:25
Oh no! Sorry, that's no fun when that happens <@!301186049323958275>. Totes understand.

**sky.cactus** 04:25
I should be able to make the call tonight at least.

**samwilsn** 04:55
<@!301186049323958275> 

> I recommend splitting up the transaction propogation rules and the consensus rules into different EIPs. Things tend to go smoother when you have smaller EIPs, and while one may depend on the other, the two are not inexorably tied together.

I think we could split it up into a couple EIPs, but we'd lose the overarching story and it'd be harder to follow. Is that an issue?

> 🤔 Actually, propogation rules aren't EIP worthy in general... so maybe not.

How would you publish and standardize the prefixes without an EIP? I know EIP-1 is getting reworked, but it does mention `changes that are not necessarily consensus critical but may be relevant to “core dev” discussions`.

**sky.cactus** 04:59
> I think we could split it up into a couple EIPs, but we'd lose the overarching story and it'd be harder to follow. Is that an issue?
EIPs are technical specifications, not stories.  🙂

**sky.cactus** 04:59
I recommend blogs, YouTube, Reddit, GitHub repository, etc. for stories, best practices, good ideas, etc.

**sky.cactus** 04:59
EIPs are for specifications.  By the time someone is looking at the EIP they *probably* already have a plan to implement it and they are just looking for the technical details.

**sky.cactus** 05:01
> changes that are not necessarily consensus critical but may be relevant to “core dev” discussions
<@!689161464829050960> I'm *personally* a bit of a downer on Informational EIPs.  I would personally rather see the EIPs repository be purely technical specifications with strict bounds on what is acceptable.  However, not everyone agrees and the rules currently do allow for informational EIPs so I won't try to block such an EIP (just silently grumble about it to myself).

**sky.cactus** 05:02
Historically, people have used the EIPs repository for politics, good ideas, bad ideas, best practices, thoughts, pontification, etc. and I would really like to see all of that go away so we can focus the repository on purely technical standards.

**samwilsn** 05:02
To be clear, it would still be a technical specification.

**sky.cactus** 05:02
The "what to include in pending pool" is more of a "best practice" or "good idea".

**sky.cactus** 05:02
Currently, clients implement *similar* strategies but there are subtle differences and there is absolutely no requirement that all clients follow the same rules.

**samwilsn** 05:03
I can see the logic there.

**sky.cactus** 05:03
So while you could define a technical specification, it wouldn't need to be a *standard* which is the other requirement for an EIP (IMO).

**sky.cactus** 05:03
It changes it from a "Standard" to a "Good Idea".

**sky.cactus** 05:04
Good ideas are incredibly valuable!  I just dislike them in the EIPs repository is all.

**samwilsn** 05:04
It'd be a "without this the feature opens an attack vector on the network" level of good idea.

**sky.cactus** 05:04
There are entire books just about Good Ideas (e.g., design pattern books, architecture books, etc.).  But you don't see any of that show up in RFCs.

**sky.cactus** 05:04
> It'd be a "without this the feature opens an attack vector on the network" level of good idea.
<@!689161464829050960> Yeah, for that reason I *do* think it is worth mentioning in the security considerations.

**sky.cactus** 05:05
Anyone implementing this **SHOULD** be aware of the pitfalls and providing a workaround for them is a *very reasonable* thing to include in the security considerations section I think.

**sky.cactus** 05:06
Figuring out how much to include in that section is a bit of an art.

**sky.cactus** 05:06
You don't want to give people just the problem and no solutions, but at the same time you don't want to write a book in that section either.

**sky.cactus** 05:07
I think as a first step, just extracting all of the pending pool stuff from ## Specification and putting it in ## Security Considerations would be good.  From there we can take a look and see what opportunities we may have for cleaning it up/whittling it down a bit.

**samwilsn** 05:07
Not at all. The EIP currently lists one prefix (literally `if(msg.sender != shr(-1, 12)) { LOG1(msg.sender, msg.value); return }`). Further prefixes would just be discussed without an EIP then?

**samwilsn** 05:08
Thanks for the suggestion! I'll bring that up, and make a PR.

**sky.cactus** 05:08
Out of curiosity, why does that prefix help?

**sky.cactus** 05:09
Oh, is the idea that the contract cannot be called by anything?

**samwilsn** 05:09
It prevents calls into the AA contract from other contracts.

**sky.cactus** 05:09
I see.

**sky.cactus** 05:09
That feels like it makes contract wallets next to useless?

**sky.cactus** 05:09
They won't work with any ERC-223 tokens, for example.

**sky.cactus** 05:09
Nor will they work with any contract that issues a callback to the caller (like Uniswap does with its flash loans).

**sky.cactus** 05:10
You'll end up *less* capable than an EOA in terms of what you can do in some regards.

**sky.cactus** 05:10
(note: changing my hat from EIP editor to Ethereum user and smart wallet author now)

**samwilsn** 05:10
I appreciate all your hats!

**sky.cactus** 05:12
I have a smart wallet that I personally think *everyone* with large amounts of money should use (or use something with a similar feature set).  It currently won't work with AA due to the lack of access to `timestamp`, and the inability to call it from another contract castrates some of its usefulness, and it won't be able to do things like Uniswap flash loans, nor receive ERC-223 tokens.

**sky.cactus** 05:12
It *feels* like the current iteration of AA is just too limited to be of *real* value.

**sky.cactus** 05:12
It solves maybe a single niche case (multisig holding ETH), but not much else.

**samwilsn** 05:13
You could probably work around ERC-223 and flashloans with an intermediary contract.

**sky.cactus** 05:13
Oh, this isn't <#700028534114222171> maybe we should move there now?

**samwilsn** 05:13
heh, probably

**sky.cactus** 06:17
Should EIP discussion issues be closed when their EIP is final/withdrawn/abandoned/stagnant?  Example: https://github.com/ethereum/EIPs/issues/2309

**sky.cactus** 13:59
Still need feedback from other editors on <https://github.com/ethereum/EIPs/pull/1297>.

**poojaranjan** 14:07
> EIPIP Meeting # 17 
> Date & Time: Wednesday, Sep 23, 2020, at 15:00 UTC (in 24 hrs.)
> Agenda:  https://github.com/ethereum-cat-herders/EIPIP/issues/33
meeting in 50 mins

**poojaranjan** 14:07
Join Zoom Meeting
https://us02web.zoom.us/j/89425209266?pwd=MHc4QkdxZmE4dkVUdGIyakFjK3Urdz09

Meeting ID: 894 2520 9266
Passcode: 252809

**madeof_tin7509** 16:10
Updated the diagram to have explicit arrows.

**madeof_tin7509** 16:10
[attachment: unknown.png]

**madeof_tin7509** 16:10
Based on the Call today

**madeof_tin7509** 16:11
The arrows show possible state changes

**sky.cactus** 16:12
<@!187490121698770945> Stylistically, can we move Living up to the top row?

**sky.cactus** 16:13
Instead of inside that little bubble surrounded by death and failure.

**poojaranjan** 16:13
> <@!187490121698770945> Stylistically, can we move Living up to the top row?
<@!301186049323958275> I was about to say this 🙂

**poojaranjan** 16:13
I also didn't like it being captured 🙂

**madeof_tin7509** 16:14
The Diagram software sort of does what it wants automatically

**sky.cactus** 16:14
We could also move Withdrawn down to the bottom row (just shifted down some pixels).  This would give the image a sort of hierarchy along the y-axis where bottom row means "you really shouldn't be following this thing" and the top row is "this is great stuff, read and follow"

**madeof_tin7509** 16:14
But I can make a custom one.

**sky.cactus** 16:14
> The Diagram software sort of does what it wants automatically
Ah, too bad.  Not a big deal though.

**madeof_tin7509** 16:15
```graphviz

digraph EIP{
rankdir=LR
concentrate=true

Idea -> Draft; 
Draft -> Review;
Draft -> Stagnant;
Draft -> Withdrawn;
Stagnant -> Draft;
Stagnant -> Withdrawn;
Review -> LastCall;
Review -> Withdrawn
Review -> Living;
Living -> Review;
Review -> Stagnant;
Stagnant -> Withdrawn;
LastCall -> Review
LastCall -> Final;
LastCall -> Withdrawn;

}

```

**madeof_tin7509** 16:15
I can try a few things

**sky.cactus** 16:15
Does order matter?

**madeof_tin7509** 16:16
Not within no

**madeof_tin7509** 16:16
I noticed I doubled-up on one however. So that is good to catch

**poojaranjan** 16:17
<@!187490121698770945> can you also add the final diagram to EIPIP's agenda, please? It will help for people to know what we concluded on and will be easy to refer.

**sky.cactus** 16:20
<@!425279588009246720> What I learned today in the EIP-IP meeting is that the real debate we were all having (which I didn't understand previously) is whether or not there should be a negative status that has finality (cannot move backward on the flowchart).  I previously thought that you could always go back to draft from stagnant/withdrawn/abandoned, while it seems others believe that there should be a status for "dead and never coming back, this number is officially burned and will never become used".
I'm personally on the fence as to whether there is value in an unresurrectable status, but if I accept that there is then I think having a different status for unresurrectable and resurrectable is valuable.  I'm not sure if you were aware of that distinction previously or not, but wanted to share since you weren't at the meeting today.

**hudsonjameson** 16:26
> Still need feedback from other editors on <https://github.com/ethereum/EIPs/pull/1297>.
<@!301186049323958275> 

I reviewed this EIP.

**sky.cactus** 16:27
I'll give <@!425279588009246720> and <@!543900561460822016> another day or so to review, but if I hear nothing else I'm comfortable merging with 2 reviews + 2 years of waiting for reviews.  😬

**lightclient** 16:54
i'll review today 🙂

**madeof_tin7509** 17:22
PR submitted to EIP-1 https://github.com/ethereum/EIPs/pull/2996

**madeof_tin7509** 17:23
I left algorithmically moving into a state of finality due to 2-3 years of inactivity out of this as we discussed on the call. <@!301186049323958275>

**madeof_tin7509** 17:24
But I do support the idea. I feel it fits as its own PR that goes through the EIPIP process.

**madeof_tin7509** 17:29
We can work on a better image as well.


### 2020-09-24

**sky.cactus** 02:19
I think this is going to have merge conflicts with 1297.  Since that has been open for 2 years and is nearing merge I have a mild preference to merge that first.

**sky.cactus** 02:19
Oh, nevermind.  That one changes the readme.

**madeof_tin7509** 05:58
Responded to your comments and made some changes. <@!301186049323958275>

**madeof_tin7509** 05:58
Thanks for the review.
https://github.com/ethereum/EIPs/pull/2996


### 2020-09-27

**sky.cactus** 06:39
<@!543900561460822016> Any idea what this failure means?
<https://travis-ci.org/github/ethereum/EIPs/jobs/730646206>
<https://github.com/ethereum/EIPs/pull/3001>

**sky.cactus** 06:39
I suspect the issue isn't with that PR since it just changes the value of two constants.  Seems like a more general failure of EIPV

**sky.cactus** 07:55
<https://github.com/ethereum/EIPs/pull/3000/files> this feels like squatting to me.  I'm very tempted to assign that user some old but otherwise free EIP number to discourage this behavior.

**sky.cactus** 07:55
There are a bunch of numbers we could use from the past here people mistakenly opened an issue or PR when they didn't mean to.

**sky.cactus** 08:59
<@!543900561460822016> Actually, it appears that the validator is generally broken.  I'm seeing it fail on a bunch of PRs with the same error.

**sky.cactus** 09:06
<@!191378736254287874> <@!642887713246150666> For context regarding some comments I have made recently in discussions with you, this kind of EIP is why I am generally against Meta/Informational EIPs that aren't technical standards: https://github.com/ethereum/EIPs/pull/3005.  I worry that there is no clear line for "this should be in the EIPs repository" and "this should be a blog post".  By hardlining at "Ethereum technical standards", it is much easier for editors to draw a line and say "this isn't an EIP".

**lightclient** 15:29
Hmm, that’s unfortunate. Let me dig into it a bit.

**lightclient** 16:19
<@!301186049323958275> fixed with this PR: https://github.com/ethereum/EIPs/pull/3007

**lightclient** 16:24
Regarding EIP-3005, what do you consider an "informational" EIP? Although I would've liked to see 3005 be more focused on general purpose meta-txs, I think it provides valuable insight for all smart contract writers that batched meta-txs are cheaper than independent EOA txs. To me, that means it makes sense as an informational EIP. The category is woefully underutilized as it is, I think that we should continue to encourage this method of information dissemination, rather than discourage it.

**sky.cactus** 16:56
I don't like the whole concept of informational EIPs.

**sky.cactus** 16:58
I don't think the EIPs repository is the right place for "good ideas".  I think it should be explicitly for technical *standards*, which means only things that actually need to be standardized, and only technical specifications of such.

**sky.cactus** 16:59
That puts a very nice and clear constraint on what is appropriate for the repository and what isn't, while informational EIPs open the door to "whatever you feel like putting in here, up to and including your latest blog article".

**lightclient** 17:14
I guess I have a very different opinion of this. I think there are lots of things that don't fit the "technical standards" mold that are valuable to be curated and preserved by the ethereum standards org. For example, Turbo Geth has discovered a superior database layout for ethereum state. This isn't a standard per se, but it is definitely something that is valuable for new clients in the future. I think it is a prime candidate for the informational category. IMO, editors should not just be rule enforcers, but should be curators of the standards body and help direct memos in a way that is beneficial for the community. I think the constraint is fairly clear with that assumption. If every developer in the community were forced to read an informational EIP, does it provide utility for the majority of them?

**sky.cactus** 17:18
Being a curator is exactly what I don't think editors should be.  The power to curate is the same as the power to censor, and one person's curation is another's censorship.  By keeping curation out of the job, it allows editors to remain politically neutral.

**lightclient** 17:41
Curation has historically been a major part of an editor's duties across both journalism and standards organizations. It's important for there to be doctrine (EIP-1) and multiple active editors to avoid censorship. Editors already curate EIPs by deciding if they make sense as a core, ERC, interface, etc EIP. I think if we spend a little time to better codify what an informational EIP is, it won't be as political. Editors will likely always have the most power over informational EIPs because they are much less rigid than technical specifications and the most prime candidates to be subjective. I think this is okay (especially since, to date, we only have 4). If editors simply don't want to deal with them, then I think there should be a role(s) within the EIP org should be dedicated to reviewing this type of EIP.


### 2020-09-28

**sky.cactus** 02:35
It is more than I don't want someone to have the power to censor than it is that I don't want to be the censor.  While technically you are correct that editors do have some censorship powers, it is massively constrained for technical standards because the rules for validity are so clear cut.  Informational EIPs necessarily require that power to be greatly expanded.

**sky.cactus** 02:36
If given the power to censor, I will try to censor a *lot* because 95% of what comes through the EIP process is rubbish IMO.

**sky.cactus** 04:38
<@!425279588009246720> Do you have intention of reviewing <https://github.com/ethereum/EIPs/pull/2947> (relative paths in EIPs)?  If not, I'll probably just merge as is since I did at least get a tentative approval from <@!543900561460822016>.

**donschoe** 08:34
Is there any EIP for a BLS precompile on Ethereum 1.x yet?

**nishant0** 08:35
<@!557201004060213248> 
https://github.com/ethereum/EIPs/pull/2537

**donschoe** 08:36
thanks, just found it 🎉

**donschoe** 08:36
We really need this

**nishant0** 08:37
its also already been merged into geth here
https://github.com/ethereum/go-ethereum/pull/21018

**donschoe** 08:38
ok, I'm not following too closely, is this being considered for Berlin?

**nishant0** 08:41
not too sure 🤷‍♂️ , dont have the best knowledge on it. I just know that geth has support for it and that it has already been run in some short term testnets(yolo ?)

**poojaranjan** 09:29
> ok, I'm not following too closely, is this being considered for Berlin?
<@!557201004060213248> Yes, it is under discussion for Berlin. Proposals for next network upgrade can be tracked here https://github.com/ethereum/eth1.0-specs/projects/1 and clients implementation status for YOLO here https://docs.google.com/spreadsheets/d/1BomvS0hjc88eTfx1b8Ufa6KYS3vMEb2c8TQ5HJWx2lc/edit#gid=408811124

**donschoe** 12:43
<@!642887713246150666> thanks. Will Berlin happen this year?

**poojaranjan** 13:05
I am not sure, if I am the best person to answer this question but based on the last all core dev meeting and considering progress, I am hopeful  🙂

**donschoe** 13:07
ok, so if there is no block number for mainnet yet, then there is probably no fork in 2020 anymore.

**poojaranjan** 13:23
I'd hope to get some clarity in the core dev meeting, this Friday.

**madeof_tin7509** 13:27
We are working on yolov2 first.

**madeof_tin7509** 13:28
That will roll into Berlin. No need to have a block number for Berlin yet

**lightclient** 13:28
I vaguely remember some core dev calls last summer were it seemed like we'd begin focusing on a fixed number of hard forks per year at preset times and if an EIP wasn't ready it was just moved to the next hard fork. Is that still the ideal process?

**madeof_tin7509** 13:28
The focus is in Yolov2

**madeof_tin7509** 13:28
Sort of that, but without a number of hard forks

**madeof_tin7509** 13:28
Just ship when EIPs are ready

**poojaranjan** 13:29
> I vaguely remember some core dev calls last summer were it seemed like we'd begin focusing on a fixed number of hard forks per year at preset times and if an EIP wasn't ready it was just moved to the next hard fork. Is that still the ideal process?
<@!543900561460822016> AFAIK the process has changed. Now it is more EIP centric not schedule based

**madeof_tin7509** 13:29
We added the Client integration testnet as a way to focus work on getting code merged and out the door.

**madeof_tin7509** 13:30
There isn’t anything more for the clients to do except for focus on syncing with yolov2 (from hardfork coordination perspective, they of course have their own priorities)

**madeof_tin7509** 13:30
It doesn’t make sense to pick a blocks number yet before that work is done.

**donschoe** 14:02
> That will roll into Berlin. No need to have a block number for Berlin yet
<@!187490121698770945> from an Eth2 perspective, it would have been nice to get Berlin in before the Phase 0 launch but I understand that everything needs time.

**donschoe** 14:04
so, from the link above, what prevents Ethereum to release the implemented EIPs?

**madeof_tin7509** 14:05
Client integration -> fuzz testing  -> testnet -> mainnet

**madeof_tin7509** 14:06
For BLS it is fuzz testing in particular

**madeof_tin7509** 14:06
Most of the other stuff is pretty basic

**madeof_tin7509** 14:06
Any help testing that BLS is ready for mainnet will accelerate the Berlin timeline

**madeof_tin7509** 14:09
We are closer to Berlin then it looks tbh

**lightclient** 14:23
<@!557201004060213248> is that because it would be ideal to have BLS on eth1 when eth2 launches?

**donschoe** 14:24
yes, the deposit contract should be able to reject invalid signatures.

**donschoe** 14:24
I fear we will burn a lot of ether otherwise

**lightclient** 14:38
could you briefly elaborate? (not familiar with how the deposit contract works)

**donschoe** 15:53
Well, the contract is very limited what can be checked within the EVM:

```
        // Extended ABI length checks since dynamic types are used.
        require(pubkey.length == 48, "DepositContract: invalid pubkey length");
        require(withdrawal_credentials.length == 32, "DepositContract: invalid withdrawal_credentials length");
        require(signature.length == 96, "DepositContract: invalid signature length");

        // Check deposit amount
        require(msg.value >= 1 ether, "DepositContract: deposit value too low");
        require(msg.value % 1 gwei == 0, "DepositContract: deposit value not multiple of gwei");
        uint deposit_amount = msg.value / 1 gwei;
        require(deposit_amount <= type(uint64).max, "DepositContract: deposit value too high");
```

So, it basically does sanity checks:
1. lenght checks on the input data
2. value checks on the deposit amounts
3. further check on deposit data roots

On the testnets we often had invalid deposits. That was caused by either outdated or misconfigured tooling. An invalid deposit is a deposit that _went through_ the checks in the contract but still contains an invalid BLS signature.

I created a tracking ticket https://github.com/ethereum/eth2.0-specs/issues/2081

On the testnets we basically just used it to investigate why there would be invalid signatures, identified the issue and fixed the tooling. This is probably fine if we can ensure that all our tooling is battle-tested for a mainnet launch.

But then again, we saw invalid deposits for _every_ testnet launch. Now that we are nearing a mainnet launch, we should tripple-check that this will not happen. 

Back in spring I was hoping we will get the precompile before mainnet launch, eventually allowing us to do signature checks in the contract itself, rejecting formally correct deposits with invalid signatures. That would futher prevent accidentally "burning" mainnet ether.

**lightclient** 16:26
ah i see, thank you for all the details <@!557201004060213248>

**shamatar** 19:33
There is an update on gas prices that is drafted only at the moment https://github.com/ethereum/EIPs/pull/2999 I can either push it before YoloV2 (it only requires 3 constants updates in 2537) or can postpone it

**_shemnon** 19:45
Has the costing curve been validated against implementations?  How about a before/after comparison?  Sure there are tricks to speed things up, but unless the implementations are in the client it doesn't make sense to me.


### 2020-09-29

**shamatar** 09:55
Right now I use Go and Rust as reference implementations and Go already had this tricks even before, so Rust was setting a limit. If someone uses MCL then it was very fast from the beginning

**shamatar** 09:56
I would anyway need to bump per-pair cost in pairing (increase) cause I’ve made a stupid error in my previous derivations

**_shemnon** 17:20
Can you share a representative set of test cases for benchmarking?

**gcolvin** 22:38
I've only barely had time to skim all this but on the "dead and never coming back, this number is officially burned and will never become used" comment I'll point out that numbers in Github cannot be reused, and that I've long objected to removing EIPs from the repo.  (If what I just said is irrelevant please ignore.)

**madeof_tin7509** 23:30
All fits 👍


### 2020-09-30

**sky.cactus** 11:31
<@!543900561460822016> I don't know how, but the EIPV bot is broken again, in the same way as before (which you already fixed!): <https://travis-ci.org/github/ethereum/EIPs/jobs/731559071>

**lightclient** 15:36
I’m wondering if this is the issue where it runs against an old version. I don’t know why that would be the case though, it should just apply the diff to its HEAD. Will look into it more

**lightclient** 16:23
Unfortunately, it isn't clear to me why travis *isn't* testing the PR applied to master. Will continue looking, but i would recommend you manually rebase it. That should resolve the issue


### 2020-10-01

**sky.cactus** 03:52
<@!543900561460822016> You were correct, a rebase was what was needed.

**shamatar** 17:08
> Can you share a representative set of test cases for benchmarking?
<@!403707149043105803> There are some inputs for convenience in that correction to the spec https://github.com/ethereum/EIPs/pull/2999/files

**_shemnon** 23:01
Comment in github.  Parings cost went too low IMHO.


### 2020-10-02

**sky.cactus** 13:33
> the status of EIP-2711 -- it applied for CFI a few calls ago
<@!543900561460822016> I believe in a breakout session we weakly decided that the best course of action would be to add one thing at a time, and it sounds like access lists is likely first.  I would love to see sponsored transactions go in next (possibly at the same time as access lists) and I think that one has the least opposition.  Batch has the most opposition and expiring has some opposition (transactions that can "become invalid later" cause complications in pending pools).

**lightclient** 13:46
<@301186049323958275> do you mean s/attestation/access list/?

**sky.cactus** 13:49
Sorry, yes. (fixed)

**axic3354** 13:53
<@!301186049323958275> I did have the intention to review, but was severely caught up with life.

**axic3354** 13:53
And still am.

**axic3354** 13:56
> <@!425279588009246720> What I learned today in the EIP-IP meeting is that the real debate we were all having (which I didn't understand previously) is whether or not there should be a negative status that has finality (cannot move backward on the flowchart).  I previously thought that you could always go back to draft from stagnant/withdrawn/abandoned, while it seems others believe that there should be a status for "dead and never coming back, this number is officially burned and will never become used".
> I'm personally on the fence as to whether there is value in an unresurrectable status, but if I accept that there is then I think having a different status for unresurrectable and resurrectable is valuable.  I'm not sure if you were aware of that distinction previously or not, but wanted to share since you weren't at the meeting today.

<@!301186049323958275> I am also on the same understanding/opinion that one can always go back to draft.

**axic3354** 13:58
The whole point of separating hard fork discussions from the EIP process is to remove political opinion making from specification management. Currently there is the `Rejected` status which is opinionated and terminal. If we move the opinionated discussions to outside of the EIP repository then I see no point of having terminal states.

**shamatar** 14:00
> Comment in github.  Parings cost went too low IMHO.
<@!403707149043105803>  yeah, I’ve made a comment on GitHub that it should be used in conjunction with optimizations that are not yet in master. EIP itself is not yet merged too and it will happen simultaneously

**sky.cactus** 15:10
<@!598593394985533473> <@!489256758989029405> <https://github.com/ineffectualproperty/EIPs/blob/1015d6c4978cfb71572e1aacafbc2e077ed4679e/EIPS/eip-2565.md#specification>

**sky.cactus** 15:11
The two comments in that code sample needs to be addressed <@!489256758989029405>, but those pieces don't actually change from previous (I just couldn't figure out how to write them in python).

**sky.cactus** 15:31
<@!543900561460822016> The current 2711 EIP I believe suggests that the transactions are not atomic (though I believe I use that word in the EIP, I should probably just remove it).  I believe <@!211091239112671234> had a *different* problem with that though and I remember being convinced it was a real issue that needed to be addressed, but I unfortunately don't remember what that issue was.  😢

**sky.cactus** 15:32
For context, non-atomic means that each transaction executes separately and can succeed or fail separately, and the only thing the batch guarantees is order of *attempts*.

**holiman** 15:33
So if I have `[tx1, tx2]`. And `tx` sends all funds to `0`. What do I do about `tx2`? It's already invalid, and would normally never have been included in a block.

**holiman** 15:34
Then you need to first "reserve" funds for the gas of each tx, and use some additional framework to handle those txs as a set. Which is not super trivial

**sky.cactus** 15:35
Hmm, is the concern here that tx2 may have a huge calldata and thus *should* pay something for that?

**holiman** 15:35
Alternatively, charge each sender in a "txset bootstrap" phase

**sky.cactus** 15:35
Ah, yeah, that last bit rings a bell.

**sky.cactus** 15:35
One option would be to *only* allow batches to be sponsored.

**sky.cactus** 15:36
That is, there is a single gas payer for the whole batch and you cannot have individual transactions in a batch that pay their own gas.

**sky.cactus** 15:37
If you want to send your own batch, you would be your own sponsor.  You would set the gas limit at the sponsor level, as well as the gas price, and that would be deducted before anything was attempted.  Then you iterate through each transaction in the batch and if it fails for any reason (including due to a previous transaction invalidating it) that is OK because you already changed for gas for the whole batch (from the sponsor).

**axic3354** 15:37
If 2711 style batched transactions are introduced, would that mean it closes the door before rich transactions and 2733?

**axic3354** 15:37
Also shouldn't this discussion moved from there, if this channel is about EIP editing and process?

**sky.cactus** 15:37
<@!425279588009246720> Not closes the door, but it is the reason I haven't been pushing hard for 2711, I would *rather* see rich transactions land.

**axic3354** 15:38
I think it practically does closes the door because if it takes months to launch 2711, then nobody will want to deprecate (well, it can't be deprecated...) it and introduce new features.

**sky.cactus** 15:38
We don't have a channel for any of this (other than here or ACD).  😢

**sky.cactus** 15:38
> I think it practically does closes the door because if it takes months to launch 2711, then nobody will want to deprecate (well, it can't be deprecated...) it and introduce new features.
<@!425279588009246720> Certainly a risk.

**axic3354** 15:38
I wish this channel would stay as "eip editing".

**sky.cactus** 15:38
We can move to <#745077610685661265>.

**axic3354** 15:39
<@!301186049323958275> <@!191378736254287874> would it make sense renaming this channel to `eip-editing` to make it clear?

**axic3354** 15:39
I do see it is a confusing name, just as many other channel names are 🙂

**hudsonjameson** 15:41
<@!425279588009246720> Done.

**shamatar** 17:05
<@191378736254287874>  can you reopen 2999 please?

**sky.cactus** 17:09
<@381789485777682434> It has been merged, and GitHub doesn't natively support reverts.

**sky.cactus** 17:09
You would have to create a PR that rolled back your changes, merge it, and then open a new draft PR that added them back in.

**shamatar** 17:10
Yeah, rollback is done. No problem, I’ll make a fresh one


### 2020-10-04

**sky.cactus** 04:10
Is the merge bot broken?  How does one check on it?  <https://github.com/ethereum/EIPs/pull/3018> should have been automerged.

**lightclient** 04:58
I believe Nick has the auto merge bot deployed somewhere


### 2020-10-05

**axic3354** 13:59
The automerge bot is documented in the README 🙂

**axic3354** 13:59
Sometimes the bot is stuck. It could be rewritten as a github actions bot (see #2961).

**axic3354** 14:00
The reason github actions would be "easy" because they provide the bot/account aspect. With any other solution one needs to maintain some registered account to be the merging account.

**sky.cactus** 14:01
Yeah.

**axic3354** 14:01
Ideally we'd hire someone/bounty the rewrite.

**sky.cactus** 14:01
GitHub actions are powerful enough to do the job of the auto-merge.

**3esmit** 21:32
<@!301186049323958275> As you don't like Meta EIPs, let's continue the discussion about Informational EIPs here, because I think this discussion don't belongs to the EIP I'm writing. 

Where the EIP rules for Informational and Meta EIPs were discussed before? Why you think Informational and Meta EIPs are bad?

I think Informational EIP useful. For example, the EIP I created, 3023, is important to be documented in the EIP site, because it proposes guidelines for other EIP and systems that are implementing other EIPs. i.e. information directed to anyone building wallets interfaces or wallet contracts, to follow certain good practices to solve the issue in ERC20 approve and call design, which is a common mistake currently causing millions in value loss. When someone searching about ERC20 it should appears as a document that references to ERC20.

**lightclient** 23:34
<@!551157969367334912> here is a recent discussion on the topic: https://discord.com/channels/595666850260713488/746566142700814426/759812816219013151


### 2020-10-06

**sky.cactus** 01:41
<@551157969367334912> I agree, your EIP isn't the right place for the discussion.  😄

**sky.cactus** 01:43
I'm not against Good Ideas having a place to live, I just don't like them living in the EIPs repository.  Editors are way overtaxed already and anything that can be done to limit the scope of the EIPs repository and avoid introducing politics into that repository is a good idea I think.

**poojaranjan** 12:35
EIPIP meeting 18

**poojaranjan** 12:35
Date & Time: Wednesday, Oct 07, 2020, at 15:00 UTC

**poojaranjan** 12:36
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/34

**sky.cactus** 13:40
I finally got a chance to look at the readme <@!425279588009246720>, it just points at a GitHub repository that has no readme and a couple python files: <https://github.com/eip-automerger/automerger>

**sky.cactus** 13:40
Presumably that is running somewhere and someone needs to kick a box?

**axic3354** 13:41
It runs on appengine, on @arachnid's account I presume. You can ping it via HTTP, see the URL in the travis config of the EIPs repo. You need to pass the PR number to it.

**axic3354** 13:42
I'd really suggest to get the github actions version done as opposed to trying to fix the appengine version.

**sky.cactus** 13:42
I do not have the bandwidth for that, and am hoping that kicking a box is a 2 minute job for someone to get it back to operational.

**sky.cactus** 13:43
Maybe <@!187490121698770945> knows how to get in touch with Arachnid these days (I don't)?

**axic3354** 13:43
Only arachnid has access to the google appengine account this runs on.

**axic3354** 13:43
I tried registering to it myself to see if it can be easily moved but it is a paid service.

**axic3354** 13:45
https://ethlab-183014.appspot.com/merge/?repo=EIPs&pr=<pr number>

**sky.cactus** 13:46
Seems to be down.

**axic3354** 13:46
Perhaps the github API changed and it can no longer resolve it.

**sky.cactus** 14:07
Ooh, bot just ran.  I guess someone fixed it.

**sky.cactus** 14:07
Thanks automation gods!

**sky.cactus** 14:08
I'll go through and kick all of the PRs that look like they need the bot's touch tomorrow.


### 2020-10-07

**3esmit** 12:57
<@!301186049323958275> I see your concerns in regarding the EIP rules. Maybe we need to specify the scope of things that can be part of EIP scope, to don't allow EIP becoming a dapp-general EIP.

Supposedly EIPs are only related to the EVM, p2p networking, than things like ERC20 should be moved out of EIPs, as ethereum is agnostic to this standards. Then in this case, the "application layer" stuff should be moved into a separate documentation library. 

I like how EIPs are right now, because it allows this common layer for interoperability between dapps

**sky.cactus** 12:58
I have long wanted ERCs to move out of the EIPs repository, but it is a pretty minor concern for me and I don't feel particularly strongly about it.

**3esmit** 13:02
Understand my current use case of Informational EIPs:

Currently Ethereum ecossystem have a problem, this problem its caused by a documentation on the EIP site, ERC20 approve and call have a design which is not natural for users, or the wallets UX leads to user errors. This is all related to ERC20, however adding all this rules to an existent standard is not good, so an Informational EIP is a good choice because it allows to aggregate optional documentation for the ERC20.

**3esmit** 13:10
I could instead of making an EIP, kept this as documentation of Status Wallet, however this is not a problem just for Status Wallet, currently a bad UX for ERC20 user interface is standard practice in ethereum ecossystem. 

Status Wallet users essentially are Ethereum users. Not only they are Ethereum users, but also user of the DApp token they are using, and user of the other DApp they are trading that token. 
Ultimately this is ethereum, the interoperability layer of DApps. 

So therefore, I concluded that this documentation should be as an EIP, so everyone interested to this ERC can agree in a resolution.

**sky.cactus** 13:21
What you are describing sounds like a great blog post to me.

**sky.cactus** 13:22
I *think* what you are looking for is a way to make Good Ideas more discoverable.  I don't think the EIPs repository is good for that sort of thing because there is no filter in the EIPs repository that limits it to Good Ideas.  There are a *lot* of EIPs that I think are *terrible* ideas, yet they are EIPs.

**sky.cactus** 13:23
I don't believe anyone goes looking through the EIPs repository to learn, and in fact I would hope they don't because there is a lot of bad stuff in there!

**3esmit** 13:31
I see, then perhaps we can make a ETH carbon vote for any EIP, only for signaling support?

**3esmit** 13:32
e.g. snapshot.page did a very nice gasless voting.

**sky.cactus** 13:35
Democracy is not a great mechanism for selecting quality.  See current world politics.  🙂

**3esmit** 13:40
It's one way, whoever looks on it should be aware of the biases of self interest of rich.

**3esmit** 13:42
Other ideas like a one-head one-vote and using brightid could be used instead.

**3esmit** 13:43
Ideally we would like to have both, one head one vote and one ether one vote.

**poojaranjan** 14:01
EIPIP meeting in 1 hr

Join Zoom Meeting
https://us02web.zoom.us/j/81275794893?pwd=RmY4c29zbjVMd1Bmam82UDVBdXluQT09

Meeting ID: 812 7579 4893
Passcode: 246256
...


### 2020-10-08

**zkfloof** 02:54
<@!301186049323958275> typo? "There is a weak consensus that RLP is not a particularly encoding scheme" https://eips.ethereum.org/EIPS/eip-2972

**sky.cactus** 02:54
Oops, will fix.  Sec.

**zkfloof** 02:55
particularly sane? 😄

**sky.cactus** 02:55
"good" was the missing word.  😉

**sky.cactus** 02:56
I didn't want to use strong wording due to the fuzziness of consensus gathering on this topic.


### 2020-10-12

**poojaranjan** 15:06
https://youtu.be/riBALRAw1Mw


### 2020-10-14

**sky.cactus** 04:40
Hmm, apparently if you submit a PR that changes an EIP author, the bot will merge it if you are the *new* author?  <https://github.com/ethereum/EIPs/pull/3040>

**sky.cactus** 04:41
In this case, I think it is *probably* fine as I think that is the same person... but that is a pretty big security issue I think?

**sky.cactus** 04:41
Specifically, I tend to ignore PRs that are auto-merged, so such a change would likely slip past me.

**sky.cactus** 06:09
How do other editors feel about renaming the `Implementations` section to `Reference Implementation`?

**sky.cactus** 06:10
I frequently see people use the Implementations section as just a means of advertising their thing by dropping in an external link.  In most cases, I think just leaving out the section is most appropriate, but at the moment I don't really have much a position to stand on since the section is (for historic reasons) meant to be links out to external implementations.


### 2020-10-15

**brent.allsop** 16:35
https://github.com/ethereum-cat-herders/EIPIP/pull/37


### 2020-10-16

**gcolvin** 13:10
<@301186049323958275> "Reference Implementation" implies an implementation that meets the spec so well that it can serve as a spec in it's own right.  In the (I think common) case where the spec has been refined from one or more existing implementations none of them may meet the spec, but all may be useful as evidence that the facility being specified is useful, and to help reviewers to understand the spec.  But yes, I bit more explanation than a bare link is appropriate.

**sky.cactus** 13:24
I would be fine if reference implementation is required to meet the spec strictly.

**sky.cactus** 13:25
What I really want is a way to reduce external links in EIPs.  I think external links should live elsewhere, not in the specification.

**sky.cactus** 13:25
The spec for email addresses, doesn't contain a link out to where someone implemented an email parser, it either has an inline parser or none at all.

**gcolvin** 13:50
I hear you, but it's a very good thing for specs to codify existing practice.  For all but small proposals the implementations will  be too large to be placed in the spec.

**axic3354** 13:58
> Hmm, apparently if you submit a PR that changes an EIP author, the bot will merge it if you are the *new* author?  <https://github.com/ethereum/EIPs/pull/3040>

<@!301186049323958275> it seems it only considers the current branch when checking authors and not `master`. The bot should extract authors from the EIP in `master`. I think this is not a terrible large change, I can give it a try later, but who knows how long will it take to get merged 🙂

**axic3354** 14:00
Re: `Implementation` and other sections. No matter what is done, a lot of the sections/content remain as an opportunity for advertising and politics. If there is no implementation section, people can still refer to implementations in other sections, so not sure if this would solve the problem on its own.

**sky.cactus** 14:05
I generally don't think there is value in including links to external implementations, but that is the only pragmatic way to fill in that section.  This has resulted in me telling basically everyone to just remove the section or inline their code.  If they inline the code, then it is a reference implementation, which is why I thought renaming the section would help.

**axic3354** 14:06
I'd favour shrinking the number of sections.

**sky.cactus** 14:06
While I agree with the premise that people *can* always find places to include external links/advertisements, I think having a section named "External Links" *encourages* the behavior, and so we should avoid such sections.

**sky.cactus** 14:06
(as an extreme example)

**sky.cactus** 14:06
Implementations (note the plural) feels like it is begging for external links and advertisements.

**axic3354** 14:07
I wonder if we should have a `Use Cases` section though.

**sky.cactus** 14:07
How would this be different from `Motivation`?

**axic3354** 14:07
Make it explicit one needs to list actual use cases 🙂

**sky.cactus** 14:09
My instinctual reaction is to not add even more sections that aren't "specification" (sections that are fuzzy/personal/political/etc.).  However, I don't have a strong argument against that one at the moment.

**sky.cactus** 14:09
Maybe a sub-section of the Motivation?

**axic3354** 14:09
`Test Cases` and `Implementation` are the two ambiguous/not-well-used sections however.

**sky.cactus** 14:09
I do like Test Cases when someone actually includes them.  For example, a hashing algorithm may have a list of preimages and hashes which is super useful to have in the EIP.

**sky.cactus** 14:09
However, you are correct that the section is rarely used.

**axic3354** 14:11
Even for those rare ones which have test cases listed, the actual testing suite is located elsewhere.

**axic3354** 14:12
I think the only two EIPs which have "reasonable" test cases listed are: https://eips.ethereum.org/EIPS/eip-145 and https://eips.ethereum.org/EIPS/eip-1052

**axic3354** 14:13
Oh and https://eips.ethereum.org/EIPS/eip-2315

**gcolvin** 15:03
> I generally don't think there is value in including links to external implementations, but that is the only pragmatic way to fill in that section.  ...  If they inline the code, then it is a reference implementation, which is why I thought renaming the section would help.
<@!301186049323958275> This is where I think we disagree.  I see lots of value in implementations of a spec.  Many implementations will be too large to inline, 
 so references are the only way to include them.   And being inlined is not what makes something a reference implementation.

One tension seems to be that an EIP is both a proposed improvement and an argument for why it is an improvement, and such arguments may need to supporting external references.   A general solution might be to pick a standard format for references in an EIP, including links, and clarify their appropriate use.

**axic3354** 15:16
> A general solution might be to pick a standard format for references in an EIP, including links, and clarify their appropriate use.

<@!683653554631868440> this might be a useful step in any case, requiring properly formatted references instead of links makes it more likely that even in the case of a dead link the reference could be found.

**sky.cactus** 15:36
> an argument for why it is an improvement, and such arguments may need to supporting external references. 
<@!683653554631868440> Ah, I feel pretty strongly that EIPs **SHOULD NOT** be an argument, it should only be a technical spec.  The argument for why should happen elsewhere.  I *do* support a motivation section, but mainly just for historical purposes and it more or less just says, "here are some use cases and/or why this is a good thing" but not a formal argument.

**gcolvin** 15:59
It's a matter of balance and taste, <@!301186049323958275>.


### 2020-10-19

**sky.cactus** 11:02
~~Someone needs to kick the auto-merge bot again.  <https://github.com/ethereum/EIPs/pull/3060>~~

**sky.cactus** 11:02
Do we know what is causing it to break?  Is that something that can be fixed?

**sky.cactus** 11:08
I closed and re-opened the issue and the bot noticed.


### 2020-10-20

**poojaranjan** 14:29
EIPIP meeting tomorrow!
Date and Time: Wednesday, Oct 21, 2020, at 15:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/36

**poojaranjan** 16:29
<@!489256758989029405> is going to share a presentation on "EIP-2935: Save historical block hashes in state" in Peep an EIP with Cat Herders. Join us in next 2hrs if you've questions.

**poojaranjan** 16:32
Join Zoom Meeting
https://us02web.zoom.us/j/87474533742?pwd=M0FCSVM2SDRPTGVTcmNTVDZmTnd2Zz09
[attachment: Screen_Shot_2020-10-15_at_7.26.59_AM.png]


### 2020-10-21

**poojaranjan** 13:59
EIPIP meeting 19 in next 1 hr.

**poojaranjan** 13:59
Time: Oct 21, 2020 11:00 AM Eastern Time (US and Canada)

Join Zoom Meeting
https://us02web.zoom.us/j/87981916156?pwd=eTVDcFo2dWYyWWtGSmIzbHN5VEdHZz09

Meeting ID: 879 8191 6156
Passcode: 943493
One tap mobile
+19294362866,,87981916156#,,,,,,0#,,943493# US (New York)
+13017158592,,87981916156#,,,,,,0#,,943493# US (Germantown)

Dial by your location
        +1 929 436 2866 US (New York)
        +1 301 715 8592 US (Germantown)
        +1 312 626 6799 US (Chicago)
        +1 669 900 6833 US (San Jose)
        +1 253 215 8782 US (Tacoma)
        +1 346 248 7799 US (Houston)
Meeting ID: 879 8191 6156
Passcode: 943493
Find your local number: https://us02web.zoom.us/u/kkL4zBUvT


### 2020-10-22

**sky.cactus** 03:08
I wish there was a way to make it so when someone changes the status of an EIP every line in the file is touched so I can give inline PR feedback on the whole EIP, rather than having to just create a bunch of comments that point at various lines manually.

**sky.cactus** 04:20
<@!642887713246150666> Regarding your desire for a more clear decision making process for EIPs, I was thinking about it more and I think the root of the issue is that it is far easier to capture a clearly defined decision making process than it is to capture an ill-defined or dysfunctional decision making process.  The obvious downside to an ill-defined/dysfunctional decision making process is that legitimate participants in the process *also* struggle to get decisions made.

**sky.cactus** 04:21
I think a lot of the Ethereum community (especially on the dev side of things) has seen what happens when governance/decision making processes are captured and they are trying very hard to avoid that happening to Ethereum.  I think many would *rather* have a dysfunctional process than a captured process, which is why there is so much resistance to process formalization and having clear rules.

**sky.cactus** 04:23
This problem is much easier when there is a single benefactor in charge of things (like a CEO of a company), but that tends to not go well in the crypto-currency space because it paints a giant red target on the back of that person for state actors (regulatory agencies, etc.).  I *suspect* this is why those who may have the opportunity to seize power have historically refused to accept or delegate a leadership role beyond "influencer".

**sky.cactus** 04:25
I think the term Cat Herders is quite appropriate, because you are essentially trying to get a group of people who all naturally resist centralization to follow the same path (a centralizing process).  This is very much like trying to get cats, who instinctively do not cluster when moving, to cluster while moving.

**gcolvin** 15:00
<@!301186049323958275>
> I think many would *rather* have a dysfunctional process than a captured process, which is why there is so much resistance to process formalization and having clear rules.
I like clarity, but I also like a simple and flexible process.
> This problem is much easier when there is a single benefactor in charge of things (like a CEO of a company), but that tends to not go well in the crypto-currency space because it paints a giant red target on the back of that person for state actors (regulatory agencies, etc.).  I *suspect* this is why those who may have the opportunity to seize power have historically refused to accept or delegate a leadership role beyond "influencer".
Not only regulators - private litigation.  It's also part of why the Magicians, Core Devs, and Cat Herders aren't membership organizations - no organization to sue.

**gcolvin** 15:17
<@!642887713246150666> I had time to  put my issues on the meeting agenda.  But, as usual, not to attend.  I'm hoping we can discuss them here and pick them up at the meeting, which I will  have make a priority on my schedule.

**sky.cactus** 16:24
We discussed some of your thoughts, though attendance at this weeks meeting was generally quite low so we weren't able to come to any big conclusions.

**poojaranjan** 18:28
Thanks for sharing your thoughts <@!301186049323958275> 
IMO a clear understanding of a process is always helpful, and documentation is important, not only for educating someone new joining in but also to refer at the time of need. In absence of documentation, the chances of getting lost in the weeds are very high leading to discussions, most of which remain inconclusive.

**poojaranjan** 18:29
I totally agree that power shouldn't be centralized but that doesn't mean that decisions can not be made.  The process should govern power and power must be with the process which is not dependent on an individual but a group, an entity selected for decision making or governance for specific tasks.

**poojaranjan** 18:30
In Ethereum, one of the groups, "The core developers", take responsibility for running the network and make sure features helpful for the growth of the network should be added. I've no problem giving them my vote (power) to decide which EIP should go in the upgrade. Whether we accept or not, they are spending their time doing something in the best interest of the community at large. Moreover by giving power to the core developers does not mean giving power to an individual. It's a group and individuals may vary. So, ultimately power remains decentralized even if it is with a single group.

**poojaranjan** 18:31
Similarly, thinking of EIPs, the first few help are EIP-1, EIP editors. I think we should empower them. The EIP editors, with other responsibilities, perform the duty of screening the best proposals for core and other dapp developers and put their effort without any incentive. I've respect for their time and I'd support process that may relieve their load.

**poojaranjan** 18:32
Having Cat Herders engaged with the process improvement group, my hope is to keep herding cats by following the best practices (of course some of them are inspired by the conventional industry) 🙂

**poojaranjan** 18:34
> <@!642887713246150666> I had time to  put my issues on the meeting agenda.  But, as usual, not to attend.  I'm hoping we can discuss them here and pick them up at the meeting, which I will  have make a priority on my schedule.
<@!683653554631868440> Really appreciate your taking out time and adding agenda items and leaving your thoughts on some. We did discuss a few but would be happy to include more in the next meeting, if you'd like.

**gcolvin** 19:02
Thanks <@!642887713246150666> One of things I care about a lot is the proliferation of EIP statuses.

**gcolvin** 19:22
> In Ethereum, one of the groups, "The core developers", take responsibility for running the network and make sure features helpful for the growth of the network should be added. I've no problem giving them my vote (power) to decide which EIP should go in the upgrade. Whether we accept or not, they are spending their time doing something in the best interest of the community at large. Moreover by giving power to the core developers does not mean giving power to an individual. It's a group and individuals may vary. So, ultimately power remains decentralized even if it is with a single group.
<@!642887713246150666>  I don't think it's so much a matter of the community giving the  core devs power as them simply having the power.

For myself - as I say often - the community  doesn't pay me or indemnify me, so they have no right to tell me what to do.  It's not that I don't care about the  community, but that as a core dev I try to keep my decisions as technical as possible.

The EIP process and the Magician's forums are established means for providing technical input to the core developers.  I'd be happy to see people organize other means.

Other devs may of course disagree as to who the community is, how to know what they want, and how much weight to give that in their discussions.


### 2020-10-23

**poojaranjan** 15:45
> Thanks <@!642887713246150666> One of things I care about a lot is the proliferation of EIP statuses.
<@!683653554631868440> For EIP statuses, I think, based on discussions in EIPIP meeting, a set of agreed upon statuses were announced in one of the all core dev meeting. A week past the announcement, a PR to EIP-1 is submitted to add new/renamed statuses https://github.com/ethereum/EIPs/pull/2996

**poojaranjan** 15:49
Agenda for next EIPIP meeting is https://github.com/ethereum-cat-herders/EIPIP/issues/38

**poojaranjan** 15:51
I'd be happy to add this or any other item from the comments, if you're available to discuss.

**sky.cactus** 17:37
Can someone kick the greeter?  It seems to be broken and it is blocking PR merges.

**sky.cactus** 17:37
```
  npm notice 
  npm notice New patch version of npm available! 7.0.2 -> 7.0.3
  npm notice Changelog: <https://github.com/npm/cli/releases/tag/v7.0.3>
  npm notice Run `npm install -g npm@7.0.3` to update!
  npm notice 
  npm ERR! Maximum call stack size exceeded
  
  npm ERR! A complete log of this run can be found in:
  npm ERR!     /root/.npm/_logs/2020-10-23T17_35_40_425Z-debug.log
  The command '/bin/sh -c npm install --production' returned a non-zero code: 1
```

**sky.cactus** 17:40
Seems to be a global issue for everyone using this.

**sky.cactus** 17:40
*grumble* at auto-updates in widely used tools...

**sky.cactus** 17:40
https://github.com/actions/first-interaction/issues/23

**sky.cactus** 17:44
Will disable the action tomorrow if there isn't a patch out.

**gcolvin** 19:36
<@!642887713246150666>  Thanks.  I did see that PR, but didn't review it.  It's not a blocking  objection, I'm just not seeing any need for the Review and Living statuses.  Because it goes against the editors "original intent" of a simple, linear process.  And, as a practical matter,  drafts are always subject to review at their  discussions-to links. 
 (Unfortunately this EIP-1 draft has none. )


### 2020-10-24

**sky.cactus** 02:45
I find value in review as an editor because it gives a step prior to the end where I can step in and give the EIP a long hard look.  Right now I do this at last call, but that often means the EIP gets its first real substantive feedback after they think they are done.

**gcolvin** 15:20
<@!301186049323958275>  My take is that an EIP is always under review from the first PR on.  It's not a stage in the process.

**gcolvin** 15:24
I do think some of this could be resolved with an optional second header where any information about the EIP that is not part of the  editorial process can be maintained.

**sky.cactus** 15:24
I agree, its just that I use that step to *actually* look at it.  🙂

**gcolvin** 15:25
I encourage people to start looking as soon as there is a PR.

**gcolvin** 15:26
That could take a  load off of the editors

**sky.cactus** 15:26
As an editor, I look at an EIP when it first is opened as a draft, and then I look at it again when the author tries to change the status (which requires an editor to approve).  I ignore everything between those two steps.

**sky.cactus** 15:27
Currently, this means I review once at draft and then once at last call.  I have found that most EIPs entering last call still need a lot of work, so the user *thinks* they are done yet they really aren't that close.  They then do a bunch of revisions, at which point the last call date is incorrect and they have to keep adjusting that up.

**sky.cactus** 15:27
I would *rather* EIPs enter last call (with a date) once they have had an editor review them fully, in their final form.

**sky.cactus** 15:28
Review is one way to do this, I'm sure there are other options that would achieve the same goal.

**sky.cactus** 15:28
Though, I suppose if Draft => Review doesn't require editor approval then it won't help my process.

**gcolvin** 15:30
PR->Draft->PR->Draft ... Last Call -> PR -> Draft .> ...  Final Draft

**gcolvin** 15:36
Easier to think of PRs as edges and Draft, Last Call, and Final as vertices, not sure how notate that.

**gcolvin** 15:48
Anyway, Editors and others can review work and help the authors get their EIP finalized from before the first PR all the way through.  It's Draft to Last Call and Last Call to Final that require editor approval.

**sky.cactus** 15:58
People *can*, but no one *does*.

**gcolvin** 16:15
Most of substantial review happens on the discussions-to thread, with occasional PRs to bring the Draft up to date.  Some authors need more help with PRs, especially if they aren't good at English and/or Git.

**gcolvin** 16:15
Anyway, As I recall it, part of the intent was - as a practical matter - to minimize the number of places that the Editors needed to exercise their write  permissions on the repository.  And  partly to help avoid political and legal situations like the lost-funds PR that caused Yoichi to  resign.


### 2020-10-26

**sky.cactus** 07:14
I have disabled the greeting bot until it gets fixed (by GitHub).

**abdel.stark** 08:03
I don't know if it can help or not but i started a tool to help kickstart EIPs. It is an interactive command line tool that prompts questions to the user and create the markdown file for the EIP according to the official template. The user can select among a list of choices for some fields like the status (less error prone than an open field IMO). Some fields are stored in a global configuration file such as the author name and github handle so that they are the default answer and the user can skip writing them. I will try to extend it to add more features like maybe automating some git operations to help authors with limited knowledge of git. Any feedback welcome.
https://github.com/abdelhamidbakhta/generator-eip

**sky.cactus** 10:29
<@!187490121698770945> I think we need an EIP repository administrator to fix the greeting issue.  We need to make CI not rely on it, since it is broken (due to bug introduced in GitHub).

**poojaranjan** 13:43
https://youtu.be/QH5yuNd3B6o


### 2020-10-28

**sky.cactus** 09:29
How do other editors feel about using Discord for `discussion-to` links in EIPs?  <https://github.com/ethereum/EIPs/pull/3076/files>

**lightclient** 13:40
not an editor, but imo the `discussions-to` link should goto a location where the discussion can be saved for posterity - and discord is not strong in this aspect

**gcolvin** 17:33
Also needs to be to a place that is easy for the public to get to.


### 2020-10-29

**poojaranjan** 17:39
This is a list for communication channels that Cat Herders have been promoting in community interaction. https://github.com/ethereum-cat-herders/PM/blob/master/Constantinople%20Postmortem%20Report/EmergencyCommTemplate.md#preferred--appropriate-channels-of-communication
[attachment: Screen_Shot_2020-10-29_at_1.37.23_PM.png]


### 2020-10-31

**sky.cactus** 04:47
Review needed from editors:
<https://github.com/ethereum/EIPs/pull/3078>
<https://github.com/ethereum/EIPs/pull/3079>
<https://github.com/ethereum/EIPs/pull/3080>
<https://github.com/ethereum/EIPs/pull/3081>
<https://github.com/ethereum/EIPs/pull/3082>

**sky.cactus** 05:00
I'm not sure why I can't add <@!187490121698770945> as a reviewer to my template PRs.  `MadeOfTin` on GitHub right?

**madeof_tin7509** 05:56
yes that is me

**madeof_tin7509** 05:57
I am not an editor. So maybe that is why?

**sky.cactus** 06:26
Aren't you the owner/admin of that repository?


### 2020-11-01

**madeof_tin7509** 19:16
nope

**madeof_tin7509** 19:16
Can I be and also not be an editor?


### 2020-11-04

**poojaranjan** 03:45
EIPIP meeting #20 (~11 hrs)

**poojaranjan** 03:45
Date and Time: Wednesday, Nov 04, 2020, at 15:00 UTC

**poojaranjan** 03:45
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/38

**poojaranjan** 03:46
> Thanks <@!642887713246150666> One of things I care about a lot is the proliferation of EIP statuses.
<@!683653554631868440> This is added in the agenda.

**guthl_starkware** 06:17
Hi, I got my PR for an EIP closed due to being stale. There is no more update to make to it. Would it be possible to reopen and merge it?
https://github.com/ethereum/EIPs/pull/2645

**poojaranjan** 14:02
EIPIP meeting #20 in (1 hr.)

**poojaranjan** 14:02
Join Zoom Meeting
https://us02web.zoom.us/j/88506535400?pwd=U3RmaGxYbEMzTDZuekxwNE0xbGNKZz09

Meeting ID: 885 0653 5400
Passcode: 729174

**sky.cactus** 14:03
Is, "Micah is turning into a despot." on the agenda?

**sky.cactus** 14:03
(because Micah *is* turning into a despot due to having unchecked power)

**gcolvin** 14:05
Self-regulation is a thing.

**sky.cactus** 14:05
A thing I don't have.  😬

**gcolvin** 16:35
A quick idea - one way to get more eyes on proposals would be to implement a more formal peer-review process.  That is, the author and editors work to find appropriate reviewers for particular PRs.  That spreads the load to more volunteers and helps ensure that appropriate experts take a look.

**sky.cactus** 16:48
I like anything that gets more people looking at EIPs and (hopefully) getting them improved more before I see them.

**sky.cactus** 16:48
In a world of fairies and ponies, by the time I (an editor) look at an EIP it is already pretty high quality and I just have to give it a quick once-over.

**poojaranjan** 17:03
> A quick idea - one way to get more eyes on proposals would be to implement a more formal peer-review process.  That is, the author and editors work to find appropriate reviewers for particular PRs.  That spreads the load to more volunteers and helps ensure that appropriate experts take a look.
<@!683653554631868440> I briefly mentioned about this idea in the meeting today. I'd be happy to help with this process.

**brent.allsop** 20:28
<@!191378736254287874> mentioned getting some money for some paid/professional EIP editors.
What are the chances of getting that?

**brent.allsop** 20:29
and thanks Pooja, for volunteering, that is always better.

**hudsonjameson** 20:44
<@!396163506757435403> since it's very early in me exploring this it's entirely unclear.

**gcolvin** 22:07
I actually would prefer not to be paid.


### 2020-11-05

**sky.cactus** 08:33
Need editor feedback on the number cherry picking in <https://github.com/ethereum/EIPs/pull/3085>


### 2020-11-06

**sky.cactus** 06:54
<@!489256758989029405> <https://github.com/ethereum/EIPs/pull/3033> is waiting on action from you.

**sky.cactus** 07:22
EIPs that Micah is currently refusing to merge (cc <@!191378736254287874>)
<https://github.com/ethereum/EIPs/pull/3065>
<https://github.com/ethereum/EIPs/pull/3023>
<https://github.com/ethereum/EIPs/pull/2995>
<https://github.com/ethereum/EIPs/pull/2920>
Note: My reasons for refusing to merge those aren't all purely me dying on some hill alone, so I recommend reading through the PR discussion for each to understand my apprehension and then either merging despite my feedback or leaving them unmerged.

**sky.cactus** 07:23
There are probably more, but I only had time to go through the first page of open pull requests.  I think <@!642887713246150666> has a few that may be on second or third page (or possibly already auto-closed by the bot) that they may want you to check out as well.

**tkstanczak** 07:23
let me maybe create the PR again

**tkstanczak** 07:23
but you say that I can both create a PR and approve and merge it?

**sky.cactus** 07:24
<@!489256758989029405> I think you just need to rebase the PR.  If it is easier to close and create a new PR that also will work.

**sky.cactus** 07:24
If you are the author, and the EIP is in Draft, then any PR that only touches that file will be auto-merged by the bot.

**sky.cactus** 07:25
I believe the only reason this one isn't getting auto-merged by the bot is because you weren't the author when you created the PR, so in that particular changeset the bot doesn't see you as the author.

**sky.cactus** 07:25
If you rebase, then it will now notice you are an author, or if you open a new PR it will notice you are the author.

**tkstanczak** 07:25
I see, lwt me try

**poojaranjan** 14:36
Peep an EIP-2718 with <@!301186049323958275> and other network upgrade & process improvement conversation with <@!187490121698770945>  & <@!543900561460822016>
https://youtu.be/JReJRJ5G_UA

**shamatar** 15:04
<@!301186049323958275> Would you eventually review update of 2666 please?

**sky.cactus** 15:06
<@!381789485777682434> Probably won't get to it until tomorrow.

**shamatar** 15:08
Just “eventually” 🙂

**brent.allsop** 22:12
I haven’t done the pull request for the eip ip # 20 notes, yet, but there is a preview, here:
https://github.com/BrentAllsop/EIPIP/blob/master/All%20EIPIP%20Meetings/Meeting%20020.md
Jim skipped much of the duplicate stuff in first and second hour, after non time change people showed up an hour late.  We just included the decisions made, and a summary of the important stuff said.
Also, Micah had some great information about what is required to push an EIP forward.  This is in the notes, but where could we copy this to make it more permanent?
If I don’t hear of any issues, I’ll do the pull request.

**brent.allsop** 22:49
As far as how to deal with the following pages with lots of duplicate info:
https://github.com/ethereum/EIPs/
https://ethereum.org/en/eips/
https://eips.ethereum.org/

These have the old, now out of date status.  When we update these, I think all the spec stuff, and how to build the EIP spec stuff, should be in the README.md, with a link to the single source of truth description of the process at https://ethereum.org/en/eips/.  We should combine any additional info contained in https://eips.ethereum.org/ into that single source of truth.  Then make https://eips.ethereum.org/ redirect to the English version of https://ethereum.org/en/eips/

**brent.allsop** 22:52
Oh, and the single source of truth of EIP process should be in the EIP 1, and https://ethereum.org/en/eips/ should be general about EIPs.  All these linking to these single sources of truths.


### 2020-11-07

**sky.cactus** 04:56
Another one I'm currently blocking <@!191378736254287874>:
<https://github.com/ethereum/EIPs/pull/3085>

**sky.cactus** 04:57
<@!396163506757435403> I personally would love to simply *delete* any information that is duplicated and replace the deleted content with a link to some other primary source.  Anywhere we are maintaining the same info in multiple places (like the list of statuses) it is bound to become out of date (like the list of statuses).

**poojaranjan** 07:57
> I haven’t done the pull request for the eip ip # 20 notes, yet, but there is a preview, here:
> https://github.com/BrentAllsop/EIPIP/blob/master/All%20EIPIP%20Meetings/Meeting%20020.md
> Jim skipped much of the duplicate stuff in first and second hour, after non time change people showed up an hour late.  We just included the decisions made, and a summary of the important stuff said.
> Also, Micah had some great information about what is required to push an EIP forward.  This is in the notes, but where could we copy this to make it more permanent?
> If I don’t hear of any issues, I’ll do the pull request.
<@!396163506757435403> I think it will be valuable to add (item 2) questions  brought up from the EIP survey. The discussion turned out to be good FAQ for people who missed the meeting. Also,  we made a decision of merging PR to EIP-1 wrt  (item1) proliferation of EIP statuses. It'd make sense to capture that discussion in notes.

**poojaranjan** 08:01
Re: place holder for decisions to be more permanent.  I think the Cat Herders blog on EIP new statuses and process could be a place holder for them for a quick reference. (open to other suggestions)

**tkstanczak** 21:03
merged Micah: https://github.com/ethereum/EIPs/commit/6896c3ed835dabe46c9848d20b7872e711ced86c


### 2020-11-09

**sky.cactus** 07:15
Why does the template (and thus all EIPs) skip the first level of nesting and go straight to `##`?

**sky.cactus** 07:16
I wonder if it would be worthwhile to do a one-time mass change to correctly start with `#`.  While it is not technically illegal to skip a level of nesting in markdown, it feels like bad form.

**hudsonjameson** 08:34
<@!301186049323958275> I'll leave comments/affirmations that I've checked certain EIPs now.

https://github.com/ethereum/EIPs/pull/3085: It says it can be merged now. Was the only problem the inability to previously merge because of a CI issue?

https://github.com/ethereum/EIPs/pull/3065 - Merged. Left comment.

https://github.com/ethereum/EIPs/pull/3023#pullrequestreview-526007841: Left comment and correction to the EIP. Didn't merge.

https://github.com/ethereum/EIPs/pull/2995: Left comment, didn't merge.

https://github.com/ethereum/EIPs/pull/2920: Left comment.

Sorry for the delay.

**sky.cactus** 08:34
I recommend merging any that you think are worthy of being merged, I am unlikely to merge them unless your comments are incredibly compelling.  🙂

**sky.cactus** 08:35
3085 was an EIP number squatting issue but the author went with the number I suggested.  Only reason I haven't merged it now is because something with GitHub is broken.

**hudsonjameson** 08:36
Oh got it. I will merge that one, and wait a few days for the others to both give authors a chance to rebut and other editors to chime in.

**sky.cactus** 08:36
Actually, looks like GitHub is fixed, merging that one now.

**hudsonjameson** 08:36
Cool!

**sky.cactus** 08:37
Thanks for taking the time to go over them!

**hudsonjameson** 08:39
No prob!

**hudsonjameson** 08:39
Hit me up next time this happens. I need nudging to get on it 🙂


### 2020-11-11

**sky.cactus** 07:08
Who was it that was taking lead on normalizing all of the different EIP landing pages?  Was it <@396163506757435403>?

**sky.cactus** 07:09
I would like to direct Fulldecent from https://github.com/ethereum/EIPs/pull/3065#issuecomment-725095414 to that person to share their thoughts.

**brent.allsop** 16:35
Yup, that's me.  thanks for this info.  Working on it.

**brent.allsop** 22:48
Here's the pull request for eip ip meeting 20 notes.

**brent.allsop** 22:48
https://github.com/ethereum-cat-herders/EIPIP/pull/41


### 2020-11-12

**sky.cactus** 06:12
Is the auto-merge bot broken again?  It isn't pinging authors for <https://github.com/ethereum/EIPs/pull/3112>

**brent.allsop** 18:33
Can someone point me to some docs on the current state of EIP States being developed?  (i.e. draft, review, final call…)

**madeof_tin7509** 20:30
I believe it is in the PR stage for EIP-1

**brent.allsop** 20:35
I see it, thanks!


### 2020-11-13

**sky.cactus** 16:21
Merge bot definitely appears to be down/broken.  Second PR I have seen come through that didn't get auto-merged.

**sky.cactus** 19:15
Bot seems to be back.


### 2020-11-14

**sky.cactus** 09:35
Can anyone help me diagnose why the merge bot isn't triggering on this PR?  <https://github.com/ethereum/EIPs/pull/3112>

**sky.cactus** 09:35
It should be mentioning the authors for merge.

**sky.cactus** 09:35
Oh, maybe it is because all of the authors are email addresses?  I thought it would still create the message, it just would not actually contact anyone?


### 2020-11-16

**poojaranjan** 17:32
https://youtu.be/HvZd6z2YdZs


### 2020-11-17

**poojaranjan** 14:40
EIPIP Meeting #21

**poojaranjan** 14:40
Date & Time: Wednesday, Nov 18, 2020, at 15:00 UTC

**poojaranjan** 14:40
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/39

**poojaranjan** 14:41
(feel free to add more items to the agenda)


### 2020-11-18

**poojaranjan** 13:03
EIPIP meeting in 2 hrs

**poojaranjan** 13:03
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

Meeting ID: 823 5701 6731
Passcode: 885372

**lightclient** 14:24
<@!642887713246150666> fyi it looks like the ethereum calendar still has the old time?

**poojaranjan** 14:56
Unfortunately, I do not have access to edit the Ethereum/pm calender.

**poojaranjan** 14:56
<@!187490121698770945> 
not sure if you may be able to look into that?

**sky.cactus** 15:04
<@!396163506757435403> Think you'll be able to make the meeting?

**sky.cactus** 15:52
<@!642887713246150666> This title is confusing to me, but maybe I'm just tired?
> Little known ways to Ethereum network upgrade process

**sky.cactus** 15:52
It doesn't seem grammatically correct.

**poojaranjan** 15:54
Any recommendation?
> It doesn't seem grammatically correct.
<@!301186049323958275>

**sky.cactus** 15:54
I'm actually not sure what it is trying to say.

**sky.cactus** 15:54
The topic of the article seems to be:
> Transitioning to a new Ethereum network upgrade process

**sky.cactus** 15:54
But it feels like the title is trying to be a bit less formal, so that may not be appropriate.

**poojaranjan** 15:57
My initial thought-process  was to document the current process instead of transition announcement. But, I am happy to reword it.

**sky.cactus** 15:58
> Shedding light on the Ethereum Network Upgrade Process

**sky.cactus** 15:58
> Illuminating the Ethereum Network Upgrade Process

**sky.cactus** 15:58
> The Path to an Ethereum Network Upgrade

**poojaranjan** 15:59
Thanks for suggestions. I'll replace the current one with "
The Path to an Ethereum Network Upgrade" 🙏

**poojaranjan** 16:07
or may be will go with the "
Shedding light on the Ethereum Network Upgrade Process" which seems close to the purpose of the blog. Thanks!

**poojaranjan** 22:04
https://medium.com/ethereum-cat-herders/shedding-light-on-the-ethereum-network-upgrade-process-4c6186ed442c

**brent.allsop** 22:35
Just some additional thoughts of mine in the “should silence imply agreement or objection?” discussion we had in the EIP IP meeting this morning.

Falsifiability is a critical part of building consensus.  If there is a camp that is not yet on board with the consensus, if it is a good camp, the supporters of such should be able to describe what could falsify their camp for the supporters of that camp.  Once all camps describe this in their camp statement, then it is up to the experimentalists to force a consensus.  If the competing camp simply isn’t getting what they want in the consensus camp, what changes would be required to include them?

The bottom line is that having the ability to abandon falsified camps (remove your support from an objecting camp when you agree your camp has been falsified or your desires met) is critically important to any hope of building and tracking consensus.

If you have a way to remove your support from a static petition, you can then assume silence implies agreement.  When you propose a change to a camp, if no supporters of the camp object during the 24 hour review period, you can assume unanimous agreement with the change, and it can then go live.  This is the most efficient way to have a dynamic petition that can improve and move towards consensus, going forward.

Consensus shouldn’t be forced.  Bottom up win/win organizations don’t need politics or governance, they just need good communication about what everyone wants.  That, by definition, is consensus.


### 2020-11-20

**tkstanczak** 12:45
is there anyone who can update these:

**tkstanczak** 12:45
[attachment: unknown.png]

**tkstanczak** 12:45
who shall I reach out to?

**sky.cactus** 12:50
<@!489256758989029405> what is that screenshot from?

**sky.cactus** 12:51
Also I'm not a fan of calling them "non-official clients", implying that Geth is the official client.  No wonder why Geth's market share is so high.

**tkstanczak** 12:51
https://github.com/ethereum/wiki/wiki/Clients,-tools,-dapp-browsers,-wallets-and-other-projects

**sky.cactus** 12:51
<@!187490121698770945> would probably know who has edit rights to that page.

**tkstanczak** 12:51
Trinity and Geth are official because within Ethereum Foundation. I think this is about right.

**sky.cactus** 12:52
We should get rid of "Official" IMO and just list all clients that are believed to be consensus compatible.

**tkstanczak** 12:56
I just wanted our hyperlink to be included

**tkstanczak** 12:56
it is not possible to create PRs for the wiki

**tkstanczak** 12:56
oh maybe it is

**tkstanczak** 12:58
I think it is here officially now

**tkstanczak** 12:58
https://eth.wiki/clients/clients-tools-dapp-browsers-wallets-and-other-projects

**brent.allsop** 16:54
Permissioned wiki, people can’t edit, lol.  Good example of an oxymoron.
Wikipedia is already polarizing enough with edit wars, adding permissions and forks just makes polarization worse.
Instead of censoring, we should push a wiki towards consensus by adding camps.

**brent.allsop** 16:58
So everyone is at least in the same place.

**sky.cactus** 17:04
I have argued against eth.wiki not just linking over to GitHub where anyone can PR.

**sky.cactus** 17:04
There is a GitTub repository that backs eth.wiki, I just forget where it is and the site doesn't link to it when you try to edit.

**brent.allsop** 17:17
A GitHub repository that backs a wiki.  Things just get better and better.
I’m assuming you are talking about this:
https://github.com/ethereum/eth-wiki
<@!301186049323958275>, are you saying you have already edited this (done a pull request?), but it didn’t get pushed to the wiki?

**sky.cactus** 17:18
I have made edits.  Took a while to get approved, but it went through.

**sky.cactus** 17:18
That looks like the right repo.

**sky.cactus** 17:18
And the change is now live.

**brent.allsop** 17:19
Whew.  Lot of messy, slow, non  single source of truth steps.  But at least it finally works.

**brent.allsop** 17:27
<@!489256758989029405>, does that answer your question about how to get your link  added?  Just do a pull request here: https://github.com/ethereum/eth-wiki

**brent.allsop** 17:36
And by the way, I am with Micah on what should be considered “official”.  Just because Geth and Trinity are both under the same hierarchy, or they are deemed official by some permissioned page, does not make them ‘official’ in my view.  In a non-permissioned, bottom up win/win systems, what is ‘official’ is determined by popularity, as in the next rising start rapidly growing in popularity (if you have the ability to track and measure that.)


### 2020-11-21

**tkstanczak** 12:18
Thanks, yes, this solves the problem, I created a PR.


### 2020-11-23

**poojaranjan** 15:01
https://youtu.be/R0diOxQXnRo


### 2020-11-24

**sky.cactus** 14:31
EIP automerger merge bot source code (for future reference)
<https://github.com/eip-automerger/automerger>


### 2020-11-27

**gcolvin** 15:13
> And by the way, I am with Micah on what should be considered “official”.  Just because Geth and Trinity are both under the same hierarchy, or they are deemed official by some permissioned page, does not make them ‘official’ in my view.

Agreed.

> In a non-permissioned, bottom up win/win systems, what is ‘official’ is determined by popularity, as in the next rising start rapidly growing in popularity (if you have the ability to track and measure that.)

No.  Popularity has nothing to do with it.  The core developers come to consensus on what the  protocol is.  Clients need to implement the protocol to participate on the mainnet.

**gcolvin** 16:20
> Consensus shouldn’t be forced.  Bottom up win/win organizations don’t need politics or governance, they just need good communication about what everyone wants.  That, by definition, is consensus.

Indeed.  Still, consensus -- like most any concept -- is not amenable to simple definitions.  I'd suggest Resnik's classic on decision-making in the Internet Engineering Task Force -- 
-- https://tools.ietf.org/html/rfc7282 --  as required reading on the concept of "rough consensus."

> Almost every IETF participant knows the aphorism from Dave Clark's 1992 plenary presentation regarding how we make decisions in the IETF:
> 
>     We reject: kings, presidents and voting.
> 
>     We believe in: rough consensus and running code.
> 
> That is, our credo is that we don't let a single individual dictate decisions (a king or president), nor should decisions be made by a vote, nor do we want decisions to be made in a vacuum without practical experience.  Instead, we strive to make our decisions by the consent of all participants, though allowing for some dissent (rough consensus), and to have the actual products of engineering (running code) trump theoretical designs.
> 
> Having full consensus, or unanimity, would be ideal, but we don't require it: Requiring full consensus allows a single intransigent person who simply keeps saying "No!" to stop the process cold.  We only require rough consensus: If the chair of a working group determines that a technical issue brought forward by an objector has been truly considered by the working group, and the working group has made an informed decision that the objection has been answered or is not enough of a technical problem to prevent moving forward, the chair can declare that there is rough consensus to go forward, the objection notwithstanding.

**gcolvin** 16:31
The question then becomes consensus of within and among what groups?  When it comes to specifying the Ethereum protocol, the relevant working group are the core developers.  It is currently up to each of us as  individuals to decide how to incorporate input from the rest of the community.  My own take, to quote myself from elsewhere:

> If anyone who doesn’t indemnify me can to tell me what to do as a Core Developer I will have to quit that role. If I wind up in a courtroom I’m willing to argue that I acted on my best technical judgement to support the health of the network. I’m not willing to argue that I followed the sentiments – feelings – of an ill-defined community.
> 
> That doesn’t mean I don’t care about the community. Just that in the end the core developers alone are responsible for their decisions and their consequences. If the community wants to get organized enough to collectively make decisions about the protocol they will have to get organized to enough to take responsibility for those decisions and protect the core devs from their consequence.
> 
> Better, I think, that the community get organized enough to provide useful guidance to the core devs, and mature enough to respect our decisions.


### 2020-11-30

**poojaranjan** 21:08
EIP-778: Ethereum Node Records (ENR) is already implemented in few clients and is in the "Last call".  If you're curious about the proposal or have questions, join the Ethereum cat Herders on *Peep an EIP-778  with Felix*  (<@!194432762315407360> ) on Dec 01 at 9:30 am ET (14:30 UTC).


### 2020-12-01

**sky.cactus** 12:03
Who runs ethereum-magicians.org?

**sky.cactus** 12:03
Currently, the site is configured such that the same person cannot post more than 3 comments in a row.  This is particularly problematic when you setup a discussions-to for an EIP and you post regular updates to that thread as you iterate on the EIP.

**sky.cactus** 12:04
It means that after the first 3 updates, you cannot post any more until someone else comments, which means that anyone who subscribed to the thread to "follow discussion/progress" won't actually see that discussion/progress.

**sky.cactus** 12:05
This is doubly problematic when you have discussions on Twitter, Reddit, Discord, GitHub, video chat, audio chat, live chat, etc. and you want to post discussion updates to the discussions-to thread to keep the discussion centered there.

**sky.cactus** 12:05
I am in this exact situation right now and it is very frustrating.

**sky.cactus** 12:05
So... can we please remove that limit?

**timbeiko** 15:50
Pretty sure it's <@!250259755484839957> ?

**jemenger** 18:23
Yes, I am the maintainer of the Magicians' Forum, I'll look into this change <@!301186049323958275>

**jemenger** 18:30
I don't see this particular type of rate limit, do you have the error message you encountered?

**jemenger** 18:33
Ok I have found it in a different section (Discourse has dozens of these kinds of settings). I set "max consecutive replies" to 5

**gcolvin** 22:34
<@!250259755484839957> Why do we need a limit at all?


### 2020-12-02

**sky.cactus** 01:23
Can we just remove it entirely?

**poojaranjan** 01:59
EIPIP meeting #22

**poojaranjan** 01:59
Wednesday, Dec 02, 2020, at 15:00 UTC

**poojaranjan** 02:00
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/43

**poojaranjan** 14:01
(EIPIP meeting in 1 hr. )

**poojaranjan** 14:01
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

Meeting ID: 823 5701 6731
Passcode: 885372

**sky.cactus** 14:51
I have a city wide power outage so I won't be able to make it.  😢

**poojaranjan** 14:59
Oh okay!


### 2020-12-03

**sky.cactus** 07:27
Anyone have a gist of what happened in the meeting last night (this morning for some)?

**lightclient** 07:29
<@!301186049323958275> nothing was exactly decided upon as there weren't really enough people for consensus. The people on the call were happy to limit the discussion-to field to github issues and eth magicians. I mentioned that I was okay with removing the implementation section in general, but I feel like it can be useful in some circumstances - particularly ERCs.

**sky.cactus** 07:30
How does the optional Reference Implementation section I proposed sit with you (where the reference implementation must be inline or in `../assets/eip-####/`)?

**sky.cactus** 07:31
Does that satisfy your desire to keep the implementation available, or are there use cases for it that don't fit into that?

**lightclient** 07:39
I think making it optional is good. I'm a little up in the air about allowing a reference impl as an asset (vs. inline), but I don't think I have a strong enough feeling against it to not support it

**sky.cactus** 07:54
The thing I want to discourage/prohibit is people linking to external repositories for "implementations".

**sky.cactus** 07:55
I'm fine with a reference implementation that is included as part of the EIPs repository in some way (asset or inline and CCO licensed), I just dislike external links in EIPs.

**sky.cactus** 07:55
So any solution that solves for that problem likely will make me happy.

**sky.cactus** 07:58
<@!187490121698770945> The bot is going to close this PR from April of yours unless you resolve the merge issues so an editor can merge it: https://github.com/ethereum/EIPs/pull/2605

**sky.cactus** 11:39
Another informational EIP in need of someone to review (since I'm still boycotting Informational EIPs):
https://github.com/ethereum/EIPs/pull/3141


### 2020-12-04

**sky.cactus** 06:00
eips.ethereum.org feature request: put Final EIPs at the top, Last Call next, then Review, then Draft, then Abandoned, then Withdrawn.

**sky.cactus** 06:03
I don't speak whatever language this is, but I believe all that needs to happen is for `site.data.statuses` to be sorted here: <https://github.com/ethereum/EIPs/blob/master/_includes/eiptable.html#L10>

**sky.cactus** 06:03
Is this handlebars maybe?

**sky.cactus** 06:03
<@!425279588009246720> may know?


### 2020-12-07

**poojaranjan** 14:25
https://youtu.be/TVG4Xb-YDiY

**sky.cactus** 18:28
<@543900561460822016> why don't you recommend the abstract section for ERCs?

**lightclient** 18:35
Imo since ERCs usually define an interface from scratch, it’s difficult to convey in the abstract without just specifying it. Seems like simple summary suffices in most cases

**sky.cactus** 18:37
I suppose it depends on how complicated the ERC is, and whether it has an overarching concept that would be valuable to express.

**lightclient** 18:37
That’s true

**sky.cactus** 18:38
I agree that I have seen some where the abstract doesn't help.

**sky.cactus** 18:38
I have also seen some where the abstract was a useful overview.

**sky.cactus** 18:38
(I haven't actually read the one you recently commented on, so I don't know which camp it is in)


### 2020-12-14

**sky.cactus** 10:24
https://eips.ethereum.org doesn't display EIPs in review state.

**sky.cactus** 10:24
See Networking category and notice that https://eips.ethereum.org/EIPS/eip-2481 is missing from it.

**sky.cactus** 10:26
https://github.com/ethereum/EIPs/blob/master/_includes/eiptable.html#L10 appears to be where it builds the table from, but I don't know where `site.data.statuses` comes from.

**sky.cactus** 10:30
Found it I think, PR created to fix the issue: https://github.com/ethereum/EIPs/pull/3162

**sky.cactus** 15:22
<@!543900561460822016> Will you be around for a bit?  If so I'll merge that PR and we can verify in production.  If it doesn't work I need someone nearby to approve a revert.  😄

**lightclient** 15:23
<@!301186049323958275> yes i'll be around

**sky.cactus** 15:36
Looks like the fixed work.

**sky.cactus** 15:37
https://eips.ethereum.org/networking

**lightclient** 15:46
excellent!


### 2020-12-15

**brent.allsop** 16:30
I’m thinking we need to make an “EIP Single Source” google doc where we discuss at least all of the following sources of EIP truth with lots of duplicates:

https://eips.ethereum.org/
https://ethereum.org/en/eips/
https://github.com/ethereum/EIPs/blob/master/README.md
https://eips.ethereum.org/EIPS/eip-1

The purpose will be to list issues, propose solutions, and track consensus.

If there are any other sources of EIP truth, or if there is already a location where this kind of work has already been started, point me there so we can leverage that rather than start from scratch.

**gcolvin** 16:47
I fear that will be yet another source to wonder about.  The README already describes and links to the other to documents you mention, as the README for a repo should.

**brent.allsop** 16:49
Oh, yes, sorry.  I completely agree.
The only purpose for the google doc is just a temporary working doc to co-ordinate cleanup efforts, not a source of any kind of EIP truth.


### 2020-12-16

**poojaranjan** 02:50
EIPIP meeting #23
Date &Time : Dec 16, 2020 at 1500 UTC (~12 hrs.) 
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/44

**poojaranjan** 13:56
EIPIP meeting in 30 mins

**poojaranjan** 13:56
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

Meeting ID: 823 5701 6731
Passcode: 885372

**sky.cactus** 14:05
30 minutes?

**sky.cactus** 14:05
Not 60?

**sky.cactus** 14:34
<@!642887713246150666> Is it now or in 25 minutes?

**sky.cactus** 14:38
Seeing as how no one is in the meeting, I'm going to assume the originally scehduled start time.  🙂

**sky.cactus** 15:05
<@!543900561460822016> Will you be able to make meeting?

**sky.cactus** 15:05
You have a couple agenda items it appears.

**lightclient** 15:06
i'm sorry i won't be able to make it today!

**poojaranjan** 15:27
Oops! my bad. Thanks for correcting.

**timbeiko** 15:32
<@!301186049323958275> it came up yesterday on my Peep an EIP call that 1559 should be moved to "In Review". Is that right? If so, does it require an author to make the PR to it?

**sky.cactus** 15:34
Probably not until we update with 2718 I think.

**sky.cactus** 15:34
Review means "authors don't think there are any additional changes to be made", but we *do* have pending changes.

**timbeiko** 15:35
Ahh, got it 👍

**timbeiko** 15:36
That's a good point then, once we have the 2718 dependency baked in, I think it makes sense to move it. The only other thing that _may_ change is the update rule, but that may also just not happen.

**sky.cactus** 15:36
Just give me the green light and I can update with 2718.  🙂

**sky.cactus** 15:36
We have been waiting for reasons, so I haven't drafted the PR.

**sky.cactus** 15:36
Though, that discussion will *probably* involve SSZ.  😬

**timbeiko** 15:37
I think we still want to run the large state testnets first. It's a _bit_ more complicated than expected to get the smart contract storage up to mainnet size, but I think we're on the way there 😅

**sky.cactus** 15:37
We may want to start *talking* about the SSZ problem, to get a headstart.

**timbeiko** 15:37
Anyways, we're starting to drift away from this channel's topic 😅. We can maybe discuss SSZ on the implementers' call tomorrow?

**sky.cactus** 15:38
What time is that meeting?

**timbeiko** 15:38
The bad time for you 😅 16:00 UTC.


### 2020-12-18

**brent.allsop** 17:35
There were two decisions in the recent EIP IP meeting:
DECISION 23.1: If you move things to Final, there's not a requirement for the yellow paper to be updated see
DECISION 23.1: Plan to have someone update the yellow paper or to make another source of truth in bulk in the new year. see


I’ve included the Yellow paper as one of the sources of EIP information in the just started “EIP Single Source Cleanup” google doc.  I’ve also added this:

A comment needs to be added to the yellow paper indicating that this human readable Yellow Paper is only up to date with the canonical Eth 1.0 specs, to the degree that contributors keep it up to date.  It is rarely completely up to date.

**brent.allsop** 17:40
https://docs.google.com/document/d/1hUpMQh9gA5z3WSDvXKqU_CS6g3Y0hugJZHDYQdKxot8/edit?usp=sharing

**brent.allsop** 18:02
https://github.com/ethereum-cat-herders/EIPIP/pull/46


### 2020-12-23

**poojaranjan** 15:40
Join Ethereum Cat Herders in conversation with Nick Johnson on "Potential directions for new EIPs", Dec 23 at 2:30 pm ET (less than 4 hrs.), zoom details will be shared soon.

**poojaranjan** 18:27
Join the meeting in 1 hr

**poojaranjan** 18:27
Join Zoom Meeting
https://us02web.zoom.us/j/81589197239?pwd=aGFnS2FoYjNxdm8zcHRNTUwwS3padz09

Meeting ID: 815 8919 7239
Passcode: 747413


### 2020-12-28

**poojaranjan** 14:59
https://youtu.be/9rUu2HMXt0I


### 2021-01-05

**sky.cactus** 07:27
Would it be reasonable for me to merge this change as an editor, rather than an author, given that the authors are no longer responsive?  https://github.com/ethereum/EIPs/pull/3099

**sky.cactus** 07:27
It was born out of https://github.com/ethereum/EIPs/pull/3025.  Perhaps we should just not merge either and wait for this EIP to go stale so it can be moved to abandoned (or whatever we decided to call that state)?

**gcolvin** 14:57
Why do want to remove this section?

**sky.cactus** 15:02
Someone submitted a PR to update it, which triggered a discussion about using EIPs as a place to store maintained lists of things.

**sky.cactus** 15:03
I believe there was general agreement among the editors that we definitely do not have the manpower to maintain lists of things in EIPs, so it is better to keep the EIP content constrained to things that are unlikely to change with time (meaning no mutable lists of things).

**gcolvin** 15:09
I guess I missed the discussion.  I've been busy trying to earn a living. The old "rough consensus and running code" principle from the IETF and "codify existing practice" principle from ANSI would indicate that actual implementations of EIPs are very useful, even though understood to be mutable.  So I'd like to reopen that discussion.

**gcolvin** 15:23
And separately, I've got some ancient proposals for EVM improvements that I have not abandoned, but the simple fact is that it took five years to get core dev consensus on getting the EVM to 1970 level functionality, could take more years to get it to 1990, and still more years more to get it to 2020.  So they could be in a "Schrödinger's cat" status for a long time.  Where do they fit in our current scheme?

**sky.cactus** 15:26
You can progress the EIP to final without any core dev agreeing.

**sky.cactus** 15:26
I agree implementations are useful things.  I disagree that all useful things should live inside EIPs.

**gcolvin** 15:27
Except they (my EIPS) are really Drafts that will need to evolve as the world changes underneath them.

**sky.cactus** 15:27
Bitcoin solved this by having a separate SLIP process for "lists of things" (essentially).

**sky.cactus** 15:29
It was agreed that an author can move any abandoned EIP back into its previous state at will.  So worst case scenario if we had some bot auto-moving EIPs to abandoned the author could just move the EIP back without any negative pushback.

**sky.cactus** 15:29
I personally would consider that "working as intended", though others may disagree.

**gcolvin** 15:31
OK, then I'll just object to the name Abandoned on that one.

**gcolvin** 15:32
On implementations, I really want a way to refer to them, even if they are prototypes.

**gcolvin** 15:35
I propose "Schrödinger" rather than "Abandoned."

Or "Heisenberg" since it is his Uncertainty Principle.

**gcolvin** 15:42
[attachment: unknown.png]

**gcolvin** 15:57
Not all useful things, but implementations are directly relevant.  In evaluating an EIP I very much want to know whether and how easily it can be implemented.  I don't want to google the web trying to find an implementation.

**sky.cactus** 15:57
I think the actual name isn't abandoned, but I don't remember what it actually is at the moment...

**sky.cactus** 15:58
Stagnant is what we ended up with (just looked it up).

**gcolvin** 15:58
Like a pond stinking of rotten algae.

**0xraino** 15:58
Dank.

**gcolvin** 16:00
I really prefer the ANSI approach of having only three statuses - proposed, accepted for the next TR or Standard, and actually published in the next PR or Standard.

**sky.cactus** 16:03
I think functionally we are not actually that far from that.

**sky.cactus** 16:03
Draft => Review => Final are the primary 3 states that the *vast* majority of EIPs are always in.

**sky.cactus** 16:05
In theory Stagnant may become a very high volume state I suppose.


### 2021-01-06

**poojaranjan** 14:37
Curious to know about EIP-3102: Binary trie structure 
& EIP-2584: Trie format transition with overlay trees? Join us in Peep an EIP today at 1:30 pm ET (next 4 hrs) with <@!353136597522448385> . Zoom details to join will be shared soon!

**poojaranjan** 18:10
Join Zoom Meeting
https://us02web.zoom.us/j/82593200394?pwd=eEx0WDNsbW93eFR1bUc1NGwveGloQT09

Meeting ID: 825 9320 0394
Passcode: 943995

**lightclient** 19:55
is there a way to ban `@DGKSK8LIFE` from spamming PR approvals?

**lightclient** 19:56
also it appears the spell check is raising an issue with the author's name in https://github.com/ethereum/EIPs/pull/1633 😦

**dev.incorporated** 20:05
I'm not intending to spam. I'm genuinely looking at the code and approving it if I think it's valid. I can look more thoroughly if you want to tho

**dev.incorporated** 20:06
I just have lots of free time atm so I take a look at every PR and issue that's in geth, EIP, and ethereum-2.0 atm. I see the project's potential/am enthusiastic about it and would like to help out

**dev.incorporated** 20:06
DM me if you have any questions, comments, or concerns <@!543900561460822016>

**dev.incorporated** 20:11
just FYI I am not a bot lol

**lightclient** 20:11
Hi <@!353905869995638785>, sorry I saw several responses from you with very similar text and jumped to the conclusion that they were likely automated. We're really glad to have people who are enthusiastic and want to help out. Let's talk via DM.


### 2021-01-07

**sky.cactus** 01:52
Don't take it personally, we have an actual spam bot problem in the EIPs repository so anytime a new person shows up and starts approving or commenting the assumption is that it is yet another bot,

**sky.cactus** 01:52
Admins can ban a user from doing anything with the repo.  I don't know who the admins are.


### 2021-01-09

**ravikantcool20190840** 12:01
https://discord.gg/NypA2XhcUj

**sky.cactus** 14:42
<@543900561460822016> <https://github.com/getzola/zola/pull/990>


### 2021-01-11

**poojaranjan** 17:50
Following up on the breakout room for  EVM 384 & BLS discussion. my understanding from the ACD meeting is that we want to get answers to a few open questions:
 - Clients’ general thoughts on EVM 384 & BLS12-381 & BLS12-377 curves
- Readiness on individual proposals 
- Document concerns on
(a) the performance difference 
(b) Implementation/upgrade readiness
- Thoughts on monthly discussion on EVM 384, & BLS curve progress (frequency/week day/ time).

**poojaranjan** 17:51
The *process of inclusion* is a “process” topic that could be brainstormed in the EIPIP meetings first and then will bring to the core devs/breakout room meeting discussion.

**poojaranjan** 17:51
Thoughts on the call date/time for the first breakout room (EVM384 - BLS 12-381 & BLS12-377 curves) meeting?

**poojaranjan** 17:52
Friday, Jan 15 at 1600 UTC

**poojaranjan** 17:52
Monday, Jan 18 at 1600 UTC

**poojaranjan** 17:52
Other suggestions on date/time?

**poojaranjan** 17:55
cc: <@!381789485777682434> <@!425279588009246720> <@!619357961923330051> <@!682078300234973185> <@!211091239112671234> <@456226577798135808> <@!552133098075193354> <@!414247794375655424> <@!187490121698770945>  (Feel free to add more people interested in this meeting)

**poojaranjan** 19:00
(Wrong channel. Posted again in the <#751450632543535236> )


### 2021-01-12

**poojaranjan** 16:08
EIPIP meeting in less than 24 hrs.

**poojaranjan** 16:08
Wednesday, Jan 13, 2021, at 15:00 UTC

**poojaranjan** 16:08
Agenda - https://github.com/ethereum-cat-herders/EIPIP/issues/47

**poojaranjan** 16:09
(Agenda is pretty light, feel free to add more to be discussed)


### 2021-01-13

**sky.cactus** 00:54
It would be convenient if you could say how many hours/minutes until the meeting in these posts so people don't have to try to do time zone conversions.  Discord messages include local timestamps, so if you say "in 23 hours" I can just look at the timestamp in discord and add 23 hours to get my local time.

**gcolvin** 04:41
<@!301186049323958275> - UTC is our friend 😉  There are a lots of world clocks to do conversions.
https://discord.bots.gg/bots/447266583459528715

**sky.cactus** 04:42
Yeah, I can do the conversion for myself certainly.  Easier for me than Americans since I live in a sane country that doesn't do daylight savings stuff.

**sky.cactus** 04:43
However, it would be a minor convenience if it was included in the post.  My thinking here is that the effort required for Pooja to give a "number of hours/minutes from now" is quite low (likely on-par with the effort required for me to do the conversion myself), but when you consider that *every* reader of the message has to do the conversion that extra effort be the author is likely "worth it" in terms of net productivity.

**sky.cactus** 04:43
Certainly not a hard requirement, just a minor point of feedback.

**gcolvin** 04:44
https://top.gg/bot/323161971102973963

**gcolvin** 04:46
I find UTC much more helpful - an unambiguous standard.  The two bots above I found with a quick Google.  The second looks to do just what you want?

**gcolvin** 04:49
Anyway, 23:49 here - signing off.

**sky.cactus** 04:53
Good point that some people may find a UTC timestamp more useful than a relative time.

**poojaranjan** 12:00
EIPIP meeting in 3 hrs.

**poojaranjan** 12:00
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

Meeting ID: 823 5701 6731
Passcode: 885372

**sky.cactus** 15:03
~~Coming to meeting today <@543900561460822016>?~~


### 2021-01-15

**sky.cactus** 06:01
*Today* where can I find a list of EIPs that went into each hard fork?

**sky.cactus** 06:02
I'm trying to figure out which net gas metering EIP went into Constantinople/Petersberg.

**poojaranjan** 10:42
<@301186049323958275> https://eips.ethereum.org/EIPS/eip-1283

**poojaranjan** 10:47
I suppose it was then removed. Ref: https://blog.ethereum.org/2019/02/22/ethereum-constantinople-st-petersburg-upgrade-announcement/

**sky.cactus** 10:52
Yeah, the situation was complicated so I was hoping to find a place that included the EIPs in each HF to try to figure out the current state of things.

**poojaranjan** 10:58
As per my recollection, this list was missing in Meta EIP till Constantinople and people were looking for this. So, it was  proposed to be added in the Meta EIP for Istanbul and onward and is available in EIP-1679: Hardfork Meta: Istanbul.

**poojaranjan** 11:02
Ethereum.org has added this page about upgrade history https://ethereum.org/en/history/ but it also has this information missing. I proposed it to  <@!485238712415027221> (ethereum.org website) recently to  add the EIPs info. Hopefully, will be added to the history page soon.

**poojaranjan** 11:04
Peep an EIP with Vitalik Buterin & Martin Swende (EIP-2929 & EIP-2930)

Time: Jan 15, 2021  at 1330 UTC(About 2.5 hrs.)

**poojaranjan** 11:10
I've created a place holder in the *Network upgrade retrospective* for this list as well - https://github.com/ethereum/eth1.0-specs/blob/master/Network%20Upgrade%20Retrospective/Report%20Template.md but so far we have only one upgrade retrospective available for Muir Glacier only that contained only one EIP  🙂 https://github.com/ethereum/eth1.0-specs/blob/master/Network%20Upgrade%20Retrospective/Muir%20Glacier%20upgrade%20retrospective.md#eip-included

**poojaranjan** 12:31
Peep an EIP (EIP-2929 & EIP-2930) with <@!273808422753796097> <@!211091239112671234> in 1 hr.

**poojaranjan** 12:31
Join Zoom Meeting
https://us02web.zoom.us/j/83869011324?pwd=V3hYVkMyZy9KT1pXZDlibDlTMHhOdz09

Meeting ID: 838 6901 1324
Passcode: 032414

**sky.cactus** 12:53
Does anyone know if Alberto Cuesta Canada is in here?

**poojaranjan** 13:04
I am not sure of his Discord handle, but have his email contact, just in case.

**poojaranjan** 13:06
Oh! Just found it.

**poojaranjan** 13:06
He isn't here but on the Cat Herders Discord.

**poojaranjan** 13:07
DM you his handle.

**sky.cactus** 13:09
Ah, no need to drag him in here, I can just leave a message on the discussion-to link.

**sky.cactus** 13:10
Auto-merge bot isn't working again.  😢

**timbeiko** 15:23
Good feedback from Afri yesterday re: the Berlin EIPs: https://twitter.com/q9fmz/status/1349336399615569923

**timbeiko** 15:24
I feel like we should probably (1) update the Hardfork Meta to point towards the eth1-specs repo, and (2) create a "Berlin" spec. WDYT <@!187490121698770945>?

**poojaranjan** 17:43
https://www.youtube.com/watch?v=R9wQ1FoV6HU&feature=youtu.be


### 2021-01-19

**madeof_tin7509** 04:45
Definetly, I got really sick over the weekend and so lagging on this.

**sky.cactus** 08:45
I'm going to merge https://github.com/ethereum/EIPs/pull/3203 manually, but would love it if someone can help me understand why the bot seems to be blind to it.

**madeof_tin7509** 13:28
First step. Posted the Draft of the Spec in Eth-1.0 specs

**madeof_tin7509** 13:28
https://github.com/ethereum/eth1.0-specs/blob/master/network-upgrades/berlin.md

**sky.cactus** 13:56
Would be nice if the EIP title was included next to each EIP.

**sky.cactus** 13:56
Also, why does 2315 have a commit hash linked to it?

**madeof_tin7509** 13:58
I can add them.

**sky.cactus** 14:00
Also, we should put pressure on authors of all of those EIPs to get them moved into review.  First one I clicked on has a number of editorial issues that need to be addressed which would be caught by an editor reviewing it (which will happen when a PR is created to move it to review status).

**sky.cactus** 14:02
It also may be valuable to have a table of EIPs (rows) by clients (columns) that has a green check or red x in each field based on which EIPs the clients have implemented and merged.

**sky.cactus** 14:02
Just having Geth be "not code merged" doesn't fully capture the situation.

**madeof_tin7509** 14:04
Updated the titles

**madeof_tin7509** 14:09
Changed it to a chart

**madeof_tin7509** 14:09
also removed the commit hash. holdover from yolov3 I don't think needs to be repeated here.

**madeof_tin7509** 14:10
This is a good idea.

**sky.cactus** 14:14
https://github.com/ethereum/eth1.0-specs/pull/13/files

**madeof_tin7509** 14:16
merged 👏

**madeof_tin7509** 14:18
Checks look a lot better

**madeof_tin7509** 14:18
thanks!

**timbeiko** 14:25
I feel like we should update these to point towards the specs repo so people who go to the eips website know it has changed: 
* https://eips.ethereum.org/EIPS/eip-2070
* https://eips.ethereum.org/EIPS/eip-2378

**sky.cactus** 14:27
My weak preference would be to just remove them.

**sky.cactus** 14:28
The EFI one may not have all of its information available elsewhere at the moment (not sure).

**timbeiko** 14:52
I'm a bit concerned that anyone who hasn't followed the process would not know where to find these things. Afri asking on twitter is a good example imo. But not a super strong opinion 👍

**sky.cactus** 14:54
I feel like there are few enough people following the process that don't follow ACD calls that we can just redirect them when they ask.

**sky.cactus** 14:54
That is, I don't think we need a formal process for redirecting users because it is a relatively small problem that we can deal with on an ad-hoc basis.

**madeof_tin7509** 14:54
I'm for removing the content

**madeof_tin7509** 14:55
Might be nice to keep the links

**madeof_tin7509** 14:55
And include (this EIP has been deprecated in favor of ____ which is found ____)


### 2021-01-20

**sky.cactus** 10:00
Does anyone have time to fix the merge bot?  It is once again not running for some reason for several days.

**sky.cactus** 10:11
Hmm, it started running again on its own.


### 2021-01-22

**sky.cactus** 02:02
Gah, I cannot figure out why the bot refuses to auto-merge any of Albertocuestacanada's PRs.

**sky.cactus** 02:02
Happened again: <https://github.com/ethereum/EIPs/pull/3209>

**sky.cactus** 02:02
No message from the bot, which makes me think it is crashing or something.

**sky.cactus** 02:02
Is there somewhere we can see logs for it?

**sky.cactus** 02:10
<@194433073394352129> Where can one go to see any error logging from the merge bot?  Every PR by the afformentioned author against their EIP seems to be completely ignored by the merge bot, which makes me think it is somehow crashing while reviewing it or something.

**sky.cactus** 02:13
I tried hitting <https://ethlab-183014.appspot.com/merge/?repo=EIPs&pr=3209> but that errors with output that I'm not sure how to parse.

**sky.cactus** 02:19
Hmm, tried <https://ethlab-183014.appspot.com/merge/?repo=ethereum%2fEIPs&pr=3209> which doesn't fail but it also doesn't return anything.

**sky.cactus** 02:21
Maybe it doesn't like the ñ in Alberto's name (pure speculation)?

**nickjohnson** 03:36
The latter is the correct URL

**nickjohnson** 03:36
The error logs aren't available anywhere publicly I'm afraid

**nickjohnson** 03:36
Let me take a look

**nickjohnson** 03:38
> EIP 3156 is in state Review, not Draft or Last Call

**nickjohnson** 03:38
It's refusing to do anything because it doesn't recognise the state it's in

**sky.cactus** 03:40
Ah, so we need to update the bot to support the Review state?

**nickjohnson** 03:40
Yup, I'm doing that now

**nickjohnson** 03:41
The new flow is Draft -> Review -> Last Call, right?

**sky.cactus** 03:41
Yes.

**nickjohnson** 03:41
Can an EIP author make any of those transitions without editor approval?

**sky.cactus** 03:41
<@!187490121698770945> or <@191378736254287874> (I forget who, sorry!) indicated a while back that they were going to look into contracting out to someone to move the bot to GitHub actions, which would give it a higher bus factor and visibility.  I wonder if we should bring this up again at the next EIPIP meeting <@642887713246150666>?

**sky.cactus** 03:41
The transition no.

**sky.cactus** 03:42
But they can update the EIP freely while it is in any of those states.

**nickjohnson** 03:42
Not even Draft to Review?

**sky.cactus** 03:42
Yeah.

**sky.cactus** 03:42
Each state transition is when EIP editors actually look at EIPs, not during editing within a state.

**sky.cactus** 03:43
So the transition being blocked by editors gives us (editors) an opportunity to make sure the EIP is in good condition before moving on (they rarely are on initial PR).

**nickjohnson** 03:43
yup

**nickjohnson** 03:43
That was the theory when I was actively editing, but I didn't know if the reasoning was different for 'review'.

**nickjohnson** 03:44
(Personally I think that if it's not ready to review, you shouldn't merge the PR as draft - just keep it in your own fork. But never mind.)

**nickjohnson** 03:44
I've made the change and pushed it to the git repo, deploying it now.

**sky.cactus** 03:44
Thanks!

**nickjohnson** 03:44
No worries

**sky.cactus** 03:45
Are you ever going to come back to EIP editing to break up the current malevolent dictatorship that we have (due to having a single active editor)?  😬

**nickjohnson** 03:46
I would love to, but with a daughter plus ENS I don't really have the time.

**nickjohnson** 03:47
Who's the malevolent dictator?

**sky.cactus** 03:47
Me.

**nickjohnson** 03:47
😆

**sky.cactus** 03:47
I keep lobbying to take away that person's seized power, but everyone just kinda shrugs.

**nickjohnson** 03:47
That sounds familiar.

**sky.cactus** 03:48
🤔  Maybe the trick is I just need to leave a power vacuum for a year and some poor sap will show up and start doing the job.  Then once they are active I can return and there will be two of us.

**sky.cactus** 03:49
I just need to make sure to not make the mistake of my predecessor and create new life during the hiatus...  😛

**nickjohnson** 03:49
Okay, done!

**nickjohnson** 03:50
I am sorry about that.

**nickjohnson** 03:50
Technically there are *two* active EIP editors. I just upgraded one.

**sky.cactus** 03:51
<@543900561460822016> has been helping some recently, but since everyone works for free it is "as time permits".  I'm hoping they can compete with me for hours wasted arguing with people over what a technical document should consist of.  😬

**nickjohnson** 03:52
That is a bit of a turn off to participating. I'm glad there seems to be a more solid consensus on the separation between standardisation and implementation and deployment these days, at least.

**sky.cactus** 03:53
"Solid consensus" is easy when I only have to agree with myself.  😛

**nickjohnson** 03:53
ha!

**nickjohnson** 03:53
You must have had more feedback than that on the EIP 1 change?

**sky.cactus** 03:53
Yeah, that one did involve more parties.

**sky.cactus** 03:54
But for deciding what gets merged and what doesn't, I just won't merge things that I don't think are acceptable, and since no one else merges anything it gives me effectively 100% say in what is merged.

**nickjohnson** 03:54
*nods*

**sky.cactus** 03:54
(this is the piece that I think would be valuable to break by getting more active editors)

**nickjohnson** 03:55
The idea behind Last Call was to make the author justify their responses to all the objections raised, making it a little less arbitrary, but it's still ultimately a judgement call.

**sky.cactus** 03:55
Most things that make it to Last Call these days are in pretty good shape, especially with the introduction of Review.

**poojaranjan** 14:35
Added!


### 2021-01-23

**gcolvin** 04:07
I actually dragooned Micah because I got tired of being the only one editing 😉 
 I wasn't actually planning to stop volunteering, but then Alexey called me up with a hard job for actual compensation 🙂  <@!301186049323958275> , feel free to ask directly if you want my input on a particular EIP.  I have time to review some, but not to track the incoming  queue.

Especially - if you disagree with an author on whether something should be merged.


### 2021-01-26

**poojaranjan** 16:01
EIPIP Meeting 25 (~ 23 hrs)

**poojaranjan** 16:01
Date and Time - Wednesday, Jan 27, 2021, at 15:00 UTC

**poojaranjan** 16:01
Agenda - https://github.com/ethereum-cat-herders/EIPIP/issues/48


### 2021-01-27

**poojaranjan** 14:01
Meeting in 1 hr.

**poojaranjan** 14:03
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

Meeting ID: 823 5701 6731
Passcode: 885372


### 2021-01-28

**poojaranjan** 15:33
https://www.youtube.com/watch?v=aNBbj_R5M_g&feature=youtu.be


### 2021-01-29

**coldsnap2695** 00:33
EIPIP Meeting #25 notes https://github.com/ethereum-cat-herders/EIPIP/pull/51


### 2021-02-01

**sky.cactus** 01:46
<@194433073394352129> https://github.com/ethereum/EIPs/pull/3236 didn't get noticed by the auto-merge bot, even after closing and re-opening the PR.  However, when I navigated to <https://ethlab-183014.appspot.com/merge/?repo=ethereum%2fEIPs&pr=3236> in my browser manually, it said `Merging PR 3236!` and then it merged.

**sky.cactus** 01:46
I'm not sure what triggers the bot to look at a PR, but that one didn't get looked at for some reason.  It was another "edit of PR in Review status" if that matters.

**nickjohnson** 07:17
That's probably the race condition - if it gets pinged before the build reports success to GitHub, it can't merge

**sky.cactus** 07:20
Hmm, it is a race between CI triggering the bot and CI triggering GitHub update?

**nickjohnson** 07:20
Yup

**nickjohnson** 07:20
IIRC, there's no "build passed" GitHub webhook we can use

**sky.cactus** 07:21
Next time it happens I'll repeat the close/open process several times to see if I can get it to race correctly.


### 2021-02-02

**sky.cactus** 03:02
<@543900561460822016> Ah, I was trying to test <@194433073394352129>'s theory that there is a race condition with https://github.com/ethereum/EIPs/pull/3233  😬

**sky.cactus** 03:02
I suspect something is just broken, but his claim is that it is just a race and if you kick it enough times it'll go through.

**sky.cactus** 03:02
We really need to get this moved to GitHub Actions...

**lightclient** 21:58
Oh no, I’m sorry 😢


### 2021-02-09

**poojaranjan** 21:36
EIPIP meeting 26

**poojaranjan** 21:36
Agenda - https://github.com/ethereum-cat-herders/EIPIP/issues/50

**timbeiko** 21:47
Do EIPs get auto merged when approved? cc: <@!301186049323958275>  https://github.com/ethereum/EIPs/pull/3252#pullrequestreview-586719009


### 2021-02-10

**sky.cactus** 01:51
That one needs approval by <@425279588009246720>

**poojaranjan** 11:57
> EIPIP meeting 26
(meeting on 3 hrs. )

**poojaranjan** 13:07
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


Meeting ID: 823 5701 6731
Passcode: 885372

**sky.cactus** 13:08
Still 2 hours away right?

**poojaranjan** 13:08
yes

**poojaranjan** 14:59
EIPIP meeting starting now!

**poojaranjan** 15:01
<@!187490121698770945> <@!543900561460822016> are you planning to join?

**lightclient** 15:02
on a call atm, will join when finished

**poojaranjan** 15:13
okay!


### 2021-02-17

**sky.cactus** 09:33
What are other editor thoughts about HTML for formatting in EIPs?
https://raw.githubusercontent.com/ethereum/EIPs/master/EIPS/eip-2678.md


### 2021-02-19

**sky.cactus** 06:01
<@194433073394352129> Is the auto merge bot down?  3274 isn't getting automerged and when I go to https://ethlab-183014.appspot.com/merge/?repo=ethereum%2fEIPs&pr=3236 I just get a 200 empty response.

**sky.cactus** 06:02
(which should be a 204 technically)

**sky.cactus** 06:03
It changes an asset file, and I'm not sure if the bot handles EIP-assets or not, but at the least I would expect it to be posting a comment on the PR.

**sky.cactus** 06:27
<@425279588009246720> Need your eyes... https://github.com/ethereum/EIPs/pull/3252#issuecomment-781459985

**nickjohnson** 23:55
An empty 200 means it ran and didn't encounter any errors

**nickjohnson** 23:57
> PR 3236 is already merged; quitting


### 2021-02-23

**poojaranjan** 14:58
EIPIP Meeting 27

**poojaranjan** 14:58
Date and Time: 
Wednesday, Feb 24, 2021, at 15:00 UTC (~24 hrs.)

**poojaranjan** 14:58
Agenda - https://github.com/ethereum-cat-herders/EIPIP/issues/54


### 2021-02-24

**poojaranjan** 14:23
EIPIP meeting in ~30 mins

**poojaranjan** 14:23
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


Meeting ID: 823 5701 6731
Passcode: 885372

**sky.cactus** 15:04
<@104006934562107392> would be great if you could make it.  🙂

**lightclient** 15:09
I won’t be able to make this one, apologies

**purplehat.eth** 16:46
Hello! I read this article and was interested in learning more about becoming an EIP wrangler. https://medium.com/ethereum-cat-herders/become-an-eip-editor-337f4376bf29

**sky.cactus** 16:52
cc <@642887713246150666> ☝️

**sky.cactus** 16:52
Also, can you give me a link to ETH Cat Hearders.

**poojaranjan** 16:53
https://discord.gg/tzYmDmF

**poojaranjan** 16:56
Could you also join the Ethereum Cat Herders Discord and I can add you to the appropriate channel for the EIP editors discussion.

**alita85** 18:23
My bad <@301186049323958275>! I slept through it, unfortunately

**alita85** 18:24
Nevertheless I expect to have the bot at least ready for review by next meeting


### 2021-02-26

**sky.cactus** 13:47
<https://github.com/ethereum/EIPs/edit/master/EIPS/eip-2678.md>
<https://eips.ethereum.org/EIPS/eip-2678>
The author reasonably wanted to use tables for formatting their data, but their tables don't have header columns (not unreasonable for some of their data).  Unfortunately, GitHub markdown won't render tables at all if there is no header column, so we end up with what you see in the above two links, with an empty header.

**sky.cactus** 13:48
We *might* be able to add a CSS selector that will hide the headers in the Jekyll site (internet suggests you can kind of do this), but GitHub doesn't support CSS in markdown files.

**sky.cactus** 13:48
Thoughts on how to handle the situation?


### 2021-02-27

**sky.cactus** 11:15
<@425279588009246720> https://github.com/ethereum/EIPs/pull/3252
You are the author of the EIP being edited here and we would *really* like to get it updated ASAP because it is causing confusion.  Our rules are pretty clear that only the author can approve EIPs updates so I'm very hesitant to do anything about it without your approval, but it is quite a problem.

**gcolvin** 23:19
Allow for HTML as well as markdown?  MD won't even do subscripts and superscripts, and has no intention of improving.  We had better tools in the '70s.  But I've whined about this many times before.

The empty headers look good enough to me, given that MD looks ugly anyway.


### 2021-02-28

**edson.eth** 00:45
Probably, either add headers, or convert to unordered lists. Tables don't really make sense if there's no identifier for the columns, might as well be a list with colons.

**sky.cactus** 02:10
My concern with that is that it binds the EIPs site to being rendered in places/ways that can render both MD and HTML.

**sky.cactus** 02:11
Right now you can render EIPs anywhere that you can render MD, which includes text editors to some extent since MD is easily human readable as plain text while HTML is not.

**sky.cactus** 02:11
Not a horrible solution.  I do like the table formatting a bit better, but maybe it isn't worth it.

**gcolvin** 02:52
Whining aside, I don't think it's important enough to not let the author do what they want.

**gcolvin** 02:56
I understand.  It's just whining that such an inferior markup system has come to dominate the 21st century.  It's bad enough that we don't have our warp-drives and transporter rooms,  Not even a station on the moon. 😉

**pietjepuk** 20:24
You could maybe also allow other reasonably human-readable document formats. Not entirely sure AsciiDoc fits that requirement, but at least GitHub has decent support for it.


### 2021-03-01

**gcolvin** 22:12
AsciiDoc is far more more powerful than MD.

**pipermerriam** 22:19
Betamax was superior to VHS...

**gcolvin** 22:43
Not by all that much -a quantitative difference.  ASIIDoc is a more readable syntax for DocBook. If Github supports it well enough it's a reasonable second choice for EIPs that need better technical formatting than MD can provide.


### 2021-03-04

**brent.allsop** 19:33
The cat herders would like to help improve eips.ethereum.org.
Sorry to bother <@!425279588009246720>, again, but he is the only person I know of that could give us access to that.  I’ve sent him a Discord DM, and sent him e-mail but haven’t received a response.
Does anyone else have any ideas of who I might contact, to help improve eips.ethereum.org?

**lightclient** 19:34
<@!396163506757435403> what are you interested in doing?

**lightclient** 19:35
the website template is all available in the EIPS repo and you are free to make any changes and put up PRs for those changes

**lightclient** 19:35
<@!301186049323958275> will review them within a few hours, and if somehow they slip through the cracks, i usually get to them after a week or two

**brent.allsop** 19:48
Basically, there currently isn’t one canonical source of EIP information.  We’re trying to clean this up and make a single source of EIP info that is definitive, and easy to find.
Some of the changes we’d like to make are quite significant.  For example, @Mica wants to pull the EIP meta information out of EIP 1, and move it into a page on eips.ethererum.org.
So, I’m thinking it would be a good idea to get more review, than just a few people, if only for a heads up about changes, like moving EIP-1, about to happen.
Towards that end, I’m hoping there might be some kind of a staging version of eips.ethereum.org, on which we can put together a proposal, and make sure everyone is on board, with such significant changes, before doing a pull request for all that.
If there isn’t a staging system, I might be able to set one up, myself.
We’re putting together a proposal of what we want to do in this google doc:
https://docs.google.com/document/d/1hUpMQh9gA5z3WSDvXKqU_CS6g3Y0hugJZHDYQdKxot8/edit?usp=sharing

**sky.cactus** 19:55
You can fork the EIPs GitHub repository, which is the source for eips.ethereum.org.

**sky.cactus** 19:55
You could also run a mirror of the website, though I don't personally know how to do that bit.

**brent.allsop** 21:48
Yea, that's what I'm thinking, if that doesn't exist, yet.


### 2021-03-08

**lightclient** 15:42
<@!301186049323958275> what was the need for an abstract on 3198? https://github.com/ethereum/EIPs/pull/3330#pullrequestreview-605732153

**sky.cactus** 15:43
Template doesn't say it is optional, so I have been treating it as non-optional.

**sky.cactus** 15:43
In this particular case, their simple summary felt more like an abstract anyway, so it was an easy solution.

**sky.cactus** 15:44
<@543900561460822016>

**lightclient** 15:46
ah okay got it

**sky.cactus** 15:53
If someone pushes back hard against having an abstract I would probably cave.  I really do like consistency in structure of EIPs though, I feel like it makes it easier for tools to deal with them and for people who understand the structure to quickly skim them.

**lightclient** 15:55
for some reason, i was thinking it was required to have *at least* an abstract or a simple summary and both was acceptable if it made sense

**lightclient** 15:55
but clearly that is not reflected in eip-1

**lightclient** 15:55
(but neither is "simple summary" :D)

**sky.cactus** 16:12
I usually go off the https://raw.githubusercontent.com/ethereum/EIPs/master/eip-template.md rather than EIP-1 since I think EIP-1 is pretty poorly maintained.  😢


### 2021-03-09

**underbasic** 03:32
So I have been lurking and watching the EIP discussions here and I think they are good, but thinking about it

**underbasic** 03:33
why re-invent the wheel here.... there is a pretty well laid out system used in internet protocols of RFC's that you could model it closer to?

**sky.cactus** 03:35
I believe the process was originally modeled after the IETF?  It was before my time.

**sky.cactus** 03:35
Since then we have iterated on it over time to where it is now, so it may no longer resemble that.

**alita85** 04:35
@here I just submitted EIP Github Bot PR for review https://github.com/ethereum/EIPs/pull/3351

**sky.cactus** 06:04
<@104006934562107392> What is `ncc`?

**sky.cactus** 09:51
<@104006934562107392> Answered ☝️ already, no need to.  🙂  Also, I submitted a PR to take care of some minor cleanups: https://github.com/alita-moore/EIPs/pull/3

**sky.cactus** 11:40
It has finally happened, the spellchecker is incorrectly failing because it thinks someone's name is a typo: https://github.com/ethereum/EIPs/pull/1633

**sky.cactus** 11:41
How do we bypass the spellchecker?  Alternatively, is it realistic to make it not check anything in the author line of the frontmatter?  cc <@543900561460822016>

**lightclient** 18:21
Probably just need to add the name to the checker. I don’t think it is trivial to make the spell checker skip the author line


### 2021-03-10

**sky.cactus** 03:11
Is that something you know how to do?

**poojaranjan** 11:58
EIPIP meeting (in 3 hrs)

**poojaranjan** 11:58
Agenda  - https://github.com/ethereum-cat-herders/EIPIP/issues/56

**poojaranjan** 14:33
(meeting in 30 mins)

**poojaranjan** 14:33
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


Meeting ID: 823 5701 6731
Passcode: 885372

**brent.allsop** 14:43
do you have the agenda link handy?

**brent.allsop** 14:53
I found the agenda link, for anyone else looking for it:

**brent.allsop** 14:53
https://github.com/ethereum-cat-herders/EIPIP/issues/56

**lightclient** 15:08
fixed here https://github.com/ethereum/EIPs/pull/3359

**sky.cactus** 16:06
Approved.

**sky.cactus** 16:07
Your argument about us not having the resources to follow an idealistic process makes my brain uncomfortable <@543900561460822016>.  I have been harping on it so long that it is strongly entrained, but the argument is quite sound.


### 2021-03-11

**dj_adi** 06:10
This is related to 1559, but I don’t think it fits in the existing channels. Would there be an opportunity at some point in the future to, instead of burn the base fee, put it into a “treasury” for development grants (I think cardano has a treasury)?

I just feel like it’s wasteful to burn and the only reason I understand we’re doing it is so that miners don’t collide

**dj_adi** 06:11
I can move it to a better channel if this is the wrong one, interested to hear

**sky.cactus** 06:25
The right place to discuss such things would be the `discussions-to` link on the EIP which can be found at the top of <https://eips.ethereum.org/EIPS/eip-1559>.  If you want a real-time discussion, <#692078615269212180> would be most appropriate I think.

**gcolvin** 16:21
I merged https://github.com/ethereum/EIPs/pull/3360 so that the Draft would be visible on master for Magician's discussions.  Can I reopen the PR (I see that you did <@!301186049323958275>)?  The Github docs say there is a button for that, but there isn't.

**sky.cactus** 16:22
You can open a new PR from the same branch if you want, but that PR is "done" now that it is merged.

**gcolvin** 16:22
OK.

**gcolvin** 16:54
That works, <@!301186049323958275>.  And the new PR retains the comments from the old PR, (probably because its the same branch) so the continuity of the review is maintained.

**sky.cactus** 16:54
PR comments won't be retained.

**gcolvin** 16:55
I got lost in the clutter.  They aren't 😦

**gcolvin** 16:57
My confusion - old PR was #3360, new PR is #3366.


### 2021-03-12

**sky.cactus** 05:47
*grumble* EIPs not getting merged again... <https://github.com/ethereum/EIPs/pull/3366> and <https://github.com/ethereum/EIPs/pull/3360> both.

**sky.cactus** 05:47
<@194433073394352129> any chance you can check to see if there is an error in the merge bot logs?

**sky.cactus** 05:48
<@104006934562107392> ☝️ is a situation where I would love to have your GitHub Actions merge bot in the repository and "ready to be run manually", so when this happens I could "test in production" your bot (while I watch).

**sky.cactus** 05:49
Maybe the merge bot ignores PRs by editors (who can self merge)?


### 2021-03-14

**alita85** 08:12
so easy to use a separate repo 😍
[attachment: Screen_Shot_2021-03-14_at_3.12.05_AM.png]

**alita85** 08:44
also <@!301186049323958275> because this is a github action if the tests fail it's very easy to re-run / built into all github actions

**alita85** 08:51
it's not super well supported from my quick google search though to only allow for manual runs, so what you could do is setup environments to track the certain branches you're interested in, setup the secret, and then re-run the tests. It's hacky but I imagine this behavior is just at the start so not a huge deal. If you'd want it manually for a longer time though then I can figure out a better solution

**sky.cactus** 09:27
Hmm, so to manually run (such as when mergebot is not functioning correctly), we would have to create a special brunch or something?


### 2021-03-15

**sky.cactus** 05:40
Who runs ethereum-magicians?  User is saying they cannot create an account there in order to get a discussions-to link created: https://github.com/ethereum/EIPs/pull/3372#issuecomment-798899315

**gcolvin** 13:32
<@!301186049323958275> I believe Jamie Pitts @jpitts is still the admin, but I'm not finding him on Discord.  Account creation should be self-serve.

**sky.cactus** 13:47
<@250259755484839957>


### 2021-03-16

**lightclient** 04:54
what would it take to move ERCs to their own repository?

**lightclient** 04:55
the task itself should be pretty doable (i'm willing to do it), mainly who needs to be convinced to make this happen?

**sky.cactus** 08:41
How would legacy ERC20 links be handled?

**edson.eth** 15:11
We'd need to update how EIPs and ERCs are numbered

**sky.cactus** 15:34
Hmm, good point.  Otherwise we could have a second ERC-20.

**lightclient** 15:56
My thinking is that the ERCs are moved to a separate repo exactly as is, numbers and all. On the EIPs repo we could leave in their places stub files `eip-x.md` "this ERC was moved to a separate repo, click here to be redirected". We would definitely need to update how the numbering works, probably would need to start using a spreadsheet to track numbers.

**sky.cactus** 16:26
Or just add 10,000 to the PR number?

**sky.cactus** 16:27
I suppose if we can spare some development time, we could just have the bot become aware of all of the already used numbers and simply skip them when they happen (and manually assign a different one).


### 2021-03-17

**alita85** 03:09
hey @here please don't forget to comment any features you'd like to see for the bot here: https://github.com/ethereum-cat-herders/EIPIP/issues/59

**alita85** 03:10
I'm going to be collecting all requests into a product requirement document. This will be used to request funding for added features.

**sky.cactus** 03:20
I would love to get CI moved over to GitHub actions, and I think that piece is where most "bot feature requests" would apply.  If you can't find things to add to the merge bot, then I think it would be pretty easy to get feature requests for CI which we could iteratively add to a separate GitHub action step to complement the existing CI we have.  And with feature requests, hopefully sweet grant money.  😄


### 2021-03-19

**alita85** 07:32
Definitely! Would love to help out with that 😊


### 2021-03-20

**margulus** 01:26
where can I find the github for eip-1559? Looking for more information into the code

**margulus** 01:28
is this is? https://github.com/ethereum/EIPs/blob/master/EIPS/eip-1559.md

**brent.allsop** 01:29
That's the eip, yea.

**margulus** 01:29
ty <@!396163506757435403>

**brent.allsop** 01:33
It looks like some people think there is going to be an ether split over 1559 and mining issues:
https://dailyhodl.com/2021/03/17/crypto-trader-tyler-swope-predicts-ethereum-will-split-in-two-begins-buying-eth-over-bitcoin/
Would it make sense to discuss ways we might be able to help avoid such in an eip ip, or cat herders meeting?

**sky.cactus** 04:20
This has been a major topic of discussion for a couple months now.  😄

**sky.cactus** 04:21
You can read the #1559-* channels in here if you want to follow along with the live discussion.

**gcolvin** 14:54
<@!396163506757435403>  I think we have set strong precedents that we should not move forward with controversial EIPs without the "broad support" of "the community", especially in the face of a threatened chain split.  Witness EIP-1057.  And that it's never too late in the process to back out of an EIP, no matter how much work or prior consensus has gone into it.  Witness EIP-1057 again, and EIP-2315.  Even if only one affected party has expressed any objections.  Witness EIP-2315, again.  (And these are just the ones that have hit me personally.)

On that basis I should think EIP-1559 would be dead in the water, but it appears to be unstoppable.

I don't think there is anything the EIP editors or the Cat Herders by way of can do in the face of that much chaos, politics, and incompetence.

But it's the first day of spring, and clear and sunny here, and I've got a birthday party to go to.  So I'll leave Ethereum to its own self-destruction for now.

**definitelynotcharles7176** 19:01
I don't think Micah's suggestion is great, as these channels don't illuminate the issues:

<#692078615269212180> and <#749160974506000444> are basically "dev" channels, which in <@!683653554631868440> 's interpretation/narrative aboove, basically have devs pushing out the 1559, ignoring all contention.

<#798586271445680129>  is a poor representation of the miner's perspective, unfortunately. 

Basically it's a bunch of "miners" whose skill set is converting their emotions into keystrokes on discord. 

To get a sense of this, a young undergraduate student decided it wasn't worth their time to be in there.

This isn't due to design or bad faith of the mods, but basically the channel serves as a sort of live-action strawman. 

Every few days or people go in and get entertainment from mocking the hapless people in there. As someone who financially benefits from mining revenue,  me and others are annoyed these "miners" probably skunked progress toward fee burn mitigation.


### 2021-03-21

**brent.allsop** 00:23
Yes, you guys are pointing out all the problems everyone is so aware of.  I believe there are solutions to all these problems.  You just need to get down to the first principles, then design solutions around those.

I am working on a “Governance is the problem” paper, pointing out how we are all bread to work in hierarchical, authoritarian ways.  With hierarchies, it is all about focusing on what the “authority” at the top wants, and everything else is the enemy, to be consumed or destroyed.  “Governance” is where you say YES to one thing, and no to everything else, the same old win / loose game you find in all hierarchies.

But network-based bottom-up systems, like the internet, are different.  The internet just treats censoring or any “no” of any kind as failure, and routs around it.  Ether should work the same way.  If some governance is saying no, to what you want, you just find some other way to get it.  The goal of networks should be to find out what everyone wants and seek to get it all.  Win / Win.  If you are asking how do we get authority, or how do you do governance, you have already lost to the hierarchies.

It is not about governance, it is about consensus building.  You just need to build (and track) enough consensus, to get enough people/resources, to get what you want.  All problem become easy once you have enough people to work on it.  The only important moral issue is you want to make sure you don’t get in the way of what anyone else wants.

Discovering solutions to all these problems, along these bottom-up lines, is what we are working on at Canonizer.

**gcolvin** 03:15
<@!687535760965894191> I don't know that that 1559 is in fact being pushed through in the way you describe - I was (very snarkily) saying other proposals have been been scotched due their being controversial when there was less technical or economic reason for controversy than for 1559 -  which looked like politics to me.  And they were scotched _after_ we worked for years to reach consensus and published decisions to move ahead  - which looks like incompetence to me, <@!396163506757435403>. The result being chaos leading to more politics.  That 1559 keeps moving forward anyway does surprise me.

And yes, my interpretation is biased by having gotten burnt a few times by all this.  But I don't think that a better EIP process, canonizer, or other such will help.

And an aside that's too deeply philosophical to get into tonight - in this world win-lose is not always (probably not even often) necessary, but win-win is not always possible.

**gcolvin** 19:22
And looking again today, I was beyond snark and into very harsh criticism.  Partly self criticism,  but even so ... my apologies to those who likely have taken offense.


### 2021-03-22

**lightclient** 14:27
<@!642887713246150666> is there any chance of bumping the EIPIP meeting forward or backward 1 hr this week? I scheduled a call that is conflicting with it because the time work well for several attendees. Obviously, no big deal if not 🙂

**poojaranjan** 14:47
Sure, let me check and get back!

**brent.allsop** 14:56
Works for me.

**poojaranjan** 16:56
I've sent the updated invite for the EIPIP meeting at 1400 UTC this week.

**lightclient** 16:56
thank you, sorry for the double booking 😦

**poojaranjan** 16:57
no problem! Looking forward to the EIP-3074 community call 🙂


### 2021-03-24

**poojaranjan** 01:58
EIPIP meeting

**poojaranjan** 01:58
Date & Time: Wednesday, Mar 24, 2021, at 14:00 UTC (12 hrs.)

**poojaranjan** 01:59
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/57

**poojaranjan** 12:58
(meeting in 1 hr.)

**poojaranjan** 13:39
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


Meeting ID: 823 5701 6731
Passcode: 885372

**poojaranjan** 13:58
meeting starting soon 🙂


### 2021-03-30

**sky.cactus** 12:52
<@191378736254287874> not sure if you saw my comment in https://github.com/ethereum/EIPs/pull/3351#pullrequestreview-622631405 but I am waiting to coordinate merge with you or some other person with EIPs repository admin access.  cc <@104006934562107392>

**hudsonjameson** 14:16
<@301186049323958275> I did miss it, thanks for pinging me. Happy to coordinate. Best way to do this is to make a private group with parties that are necessary and who will be monitoring. I can make you admin temporarily as well, but will try to be available as much as possible to help.

**sky.cactus** 14:57
If I'm admin I can do it whenever.  I just want to make sure that if things go south we don't end up with the EIPs repository broken for days.  😄

**sky.cactus** 14:57
If I'm not an admin, that just means scheduling a time to click the button when an admin is "available".

**sky.cactus** 14:58
Oh, also there are a couple buttons that need to be clicked that only admins have access to.


### 2021-03-31

**tkstanczak** 05:18
hi <@!301186049323958275> https://github.com/ethereum/EIPs/pull/3410

**tkstanczak** 05:18
how this can be merged>

**sky.cactus** 05:21
My recommendation in the last EIPIP call (when this was brought up) was that it *shouldn't* be merged because it shouldn't live in the EIPs repository.  Specifically, I think this should be added to the ETH2.0-specs repository (if possible, need to coordinate with them) because that will *hopefully* be the long term living place for Ethereum specifications and the JSON-RPC endpoints are in a perfect position to move over there since they effectively don't exist as EIPs really at all right now.

**sky.cactus** 05:22
I think it was @remarks (not sure their handle here on Discord) was who brought it up because they wanted to get https://eips.ethereum.org/EIPS/eip-1474 merged and they seemed to be generally in favor of *not* using the EIP process for JSON-RPC stuff as well.

**sky.cactus** 05:23
Separately, I'm not sure how I missed that PR, so I apologize for that.  😢

**sky.cactus** 05:23
At the least I should have left comments on the PR and you shouldn't have had to ping me about it.

**tkstanczak** 05:26
ETH2.0 spec?

**tkstanczak** 05:26
why you didn't raise it at the Oasis JSON RPC Call when we all agreed on that there, with you on the call :)?

**tkstanczak** 05:27
Does it require to wait for some call for merging? I just fixed it today, previously it was not passing tests.

**tkstanczak** 05:29
Hmmm, I am not too happy about this being changed now. Will you be able to join the JSON RPC call today and show an example of how we can edit the spec?

**tkstanczak** 05:29
and why you say ETH 2.0 spec and not ETH 1.x?

**sky.cactus** 06:15
I thought we had agreed to not use the EIPs repository, but it sounds like that isn't the case which implies a miscommunication somewhere.

**sky.cactus** 07:13
Yeah, I'll be able to discuss more on the call.

**sky.cactus** 07:14
The expectation is that long term, the two repos will probably merge since there isn't really such a thing as ETH1 and ETH2 after The Merge, there is just Ethereum.

**sky.cactus** 07:15
ETH2 specs repo is full of specs, while eth1.0-specs repo just has some hardfork coordination stuff.  This means that when the two repositories merge, it will probably be eth1.0-specs merging into eth2.0-specs.  In order to avoid having to moving everything related to JSON-RPC (which will include breaking links, losing active PRs, issues, etc.) it seemed most prudent to just have the JSON-RPC specs *start* in the eth2.0-specs repository.

**sky.cactus** 07:16
I'm open to other alternatives, though I *do* think that the EIPs repository is not the right place for the JSON-RPC specs.  In fact, we have been starting to talk about a long term plan of just deprecating the EIPs process in general in favor of a process more akin to how the eth2.0-specs repository is run but that is much harder for Core EIPs which are very well established.  Interface EIPs (JSON-RPC specifically) is much easier since there are so few existing "specs" in the EIPs repository.

**sky.cactus** 07:17
Also, we have received comments that the EIP process is rather slow and this is burdensome for interface changes which don't need to be quite as strict/stringent/careful as consensus changes, and so having them follow a different (ideally newer/better) process makes sense.

**sky.cactus** 07:18
Again, I apologize that this wasn't communicated clearly in the previous meetings.  I thought we were in agreement on "not EIPs repository", which it sounds like was a misunderstanding on my part.

**sky.cactus** 07:19
The "in eips2.0-specs repository" is a new development, since the last meeting (was proposed in the EIPIP meeting when Erik Marks brought up a desire to get 1474 merged), and I *thought* someone was going to approach the Oasis JSON-RPC group about it but maybe that got dropped.  😢


### 2021-04-01

**trent_vanepps** 19:38
you're looking for <@!316669976130093056>


### 2021-04-05

**brent.allsop** 12:22
In https://github.com/ethereum/EIPs/issues/2967 @axic and <@!301186049323958275>Zoltu were asking: “what is the goal of the discussion url?”
This should be obvious, and is already partially stated in EIP 1: “The EIP author is responsible for building consensus within the community and documenting dissenting opinions.”
It is more concise to simply state: “It is to build and track consensus.” And the author is not the only one who should be working on this goal.
People need to be able to indicate when they are finally “on board” with any definitive (all current supporters agree with as it improves) and constantly improving to get more people on board proposal.
And asking anyone to “dig through git history” of any open discussion to do any of the above, does not work, and just leads to more polarization and belief that nobody agrees on anything, since nobody ever talks about what they agree on in an open discussion.
Needs to have some kind of structure where people can “focus on what they agree on” pushing lessor important issues out of the way of consensus, into lower-level discussions.
FYI all this and so much more can be rigorously done with the canonizer.com dynamic petition system.


### 2021-04-06

**poojaranjan** 15:08
EIPIP meeting #30

**poojaranjan** 15:08
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/62


### 2021-04-07

**alita85** 11:10
I won't be able to make the meeting this morning, I'm waiting right now for our group to implement the EIP Bot before I can continue its integration / bug fixes. I also discussed being a `part time Micah support engineer` which would just be to allow me to support micah in moving some of the existing workflows to github actions. I intend on doing an exploratory spike before next meeting to detail what needs to be done for the EIP checker bot and what the best approach would be to integrate it.

**poojaranjan** 14:00
Thanks for the heads up <@!104006934562107392> !

**poojaranjan** 14:00
(EIPIP meeting in 1 hr. )

**poojaranjan** 14:43
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


Meeting ID: 823 5701 6731
Passcode: 885372

**sky.cactus** 15:01
cc <@543900561460822016>

**sky.cactus** 15:01
Also, I'm curious who lightclient#0000 is...

**lightclient** 15:03
you actually can't make #0000 usernames 😦


### 2021-04-13

**sky.cactus** 09:51
Curious on people's thoughts on the proper way to handle https://github.com/ethereum/EIPs/pull/3455

**sky.cactus** 09:53
Things I'm weighing (seriously):
1. I very strongly believe editors should not be censoring "bad ideas" via the EIP process.  That isn't our job, and I don't think it should be our (or anyone's) job.
2. EIP Editorial work is a time consuming process, and we are already stretched incredibly thin.
3. This particular EIP is "obviously trolling" but that is a really fuzzy line.
4. Spending time doing editorial work on obvious trolls is an attack vector against an already strained process.

**lightclient** 12:43
i think we had good fun and now we can close it

**lightclient** 12:43
if he reopens and insists, we can merge

**sky.cactus** 12:55
I won't complain if someone else closes it.  I'm pretty hesitant to close it myself though.

**sky.cactus** 12:56
It is psychologically easier to watch someone else violate a person's freedoms than to violate those freedoms myself.  😛

**sky.cactus** 12:56
(weak analogy)

**lightclient** 12:56
haha

**sky.cactus** 12:59
I'm imagining the scene from Monty Python (for the aged among us) where the peasant is shouting, "Help, help!  I'm being repressed!"

**gcolvin** 16:29
https://youtu.be/CUCaIcWp8fE

**gcolvin** 16:45
I like that they make fun of the anarcho-syndicalists, forgetting that the real ones ruled Spain, holding off Franco and Hitler for three long bloody years of war.

**gcolvin** 16:45
[attachment: unknown.png]


### 2021-04-14

**gcolvin** 04:11
And yes Micah, this is wildly off-topic.  You should know better than to bring up Monty Python ... and who knew there was a connection to anarchy ...


### 2021-04-15

**lightclient** 03:55
<@!301186049323958275> are we requiring at least 1 github username in author field or is it just a strong encouragement?

**sky.cactus** 03:56
I have been requiring it.

**sky.cactus** 03:56
Though, no one has put up much resistance so that hasn't been a difficult battle.

**lightclient** 03:56
okay i will as well

**sky.cactus** 03:56
I usually suggest that they include one person twice if they explicitly want their email address on there.

**sky.cactus** 03:56
That satisfies most people, especially since they need a GitHub account to create the PR in the first place.

**lightclient** 04:17
thanks for the info

**pscott1337** 13:53
<@!301186049323958275> or anyone who could answer my question:
I'm trying to adapt my code to support EIP2718.

The first byte (`TransactionType`) must be between `[0, 0x7f]` to be a `TransactionType`. 
I think EIP1559-type transactions are `2`.
So I presume LegacyTransaction are `1` ? If that's the case, is there something for `0`? Or is it left blank on purpose? Thanks! 🙂

**lightclient** 13:54
<@!212146572736200704> no EIP-2930 txs are type 1. type 0 is unused

**pscott1337** 13:54
<@!543900561460822016> got it. It doesn't mean it won't get used in the future, right ?

**lightclient** 13:55
**yes but i would think it is unlikely

**pscott1337** 13:55
Since it's a possibility, I'll write my code to support this eventuality haha :p

**sky.cactus** 14:43
Definitely support `0`.

**sky.cactus** 14:43
0x19 is reserved, 0x1 is reserved, and the valid first bytes for legacy transactions are reserved (I forget what they are off the top of my head, I think the EIP notes mentions them).

**pscott1337** 15:17
(>= `0xc0` I believe :p)

**pscott1337** 15:17
Yeah supporting `[0, 0x7f]` ! Thanks for your help and your work and your PEEP an EIP  episodes :p

**pscott1337** 16:30
It's me again. I think I misunderstood something.
Does `LegacyTransaction` (i.e. regular transactions BEFORE Berlin) have an optional `TransactionType` ?
I think I misunderstood the descrition in the EIP that was

> `Transaction` is either `TransactionType || TransactionPayload` or `LegacyTransaction`

I thought the `or` meant: `TransactionType || TransactionPayload` OR `TransactionType || LegacyTransaction`... but now I *think* I got confused.

The thing that makes me doubt is that the `access_list` of EIP2930 is "optional"... so if I get a `0x01 || LegacyTransaction`, that has NO `access_list`, am I supposed to reject it? Or accept it? 🙂

**lightclient** 16:37
you should reject because legacy tx payload != 2930 tx payload

**lightclient** 16:37
legacy txs do not have an optional type, they must have no type

**pscott1337** 16:40
ok got it thanks 🙂

**_shemnon** 22:46
I vote we treat it like RFC-1149, RFC-2549, RFC-6214, and ignore it 364 days of the year.  They are clearly April fools jokes and can be tolerated on one day out of the year.  It would be good form for authors to move such EIPs to "withdrawn" on 2 April.  Spend zero editorial effort on it.


### 2021-04-16

**pscott1337** 07:31
Hi again!
Trying to find some examples of RLP-encoded EIP2930 transactions. Anyone knows where I could find that? Or even better, test vectors? 😄


### 2021-04-18

**sky.cactus** 13:45
<@543900561460822016> When you get a chance, can I get a second opinion on whether 3508 should be split into two EIPs or not?

**lightclient** 13:45
yes, will do soon


### 2021-04-21

**poojaranjan** 01:50
EIPIP Meeting (~13 hrs)

**poojaranjan** 01:50
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/65

**poojaranjan** 14:58
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


Meeting ID: 823 5701 6731
Passcode: 885372

**poojaranjan** 14:58
Starting now!

**wjmelements** 22:12
eip 2930 mixes snake_case with camelCase


### 2021-04-22

**sky.cactus** 07:08
So it does.  Recommend a PR to fix it.  I'm ambivalent as to which to choose.  You could submit two competing PRs and let the authors decide.  😄

**timbeiko** 15:47
Is this RSS feed still up to date? https://eips.ethereum.org/last-call.xml Someone asked me if it's the best thing to follow to keep track of last call EIPs

**sky.cactus** 16:19
I haven't heard of anyone turning it off, but d don't know how it is served.

**trent_vanepps** 21:33
<@!191378736254287874> do you know anything about this?

**lightclient** 21:36
as far as i can tell, it is up to date

**hudsonjameson** 21:38
I do not know about the RSS feed.


### 2021-04-25

**sky.cactus** 07:23
<@543900561460822016> Can you approve https://github.com/ethereum/EIPs/pull/3528, I would like to use it as a test of the new merge bot.

**sky.cactus** 07:24
If it fails, don't manually merge, we can use it to investigate.


### 2021-04-26

**timhc22** 14:53
hey <@!301186049323958275>, thanks for the recommendation to get in touch in here. 
<@!191378736254287874> or <@!552133098075193354> you may be best for answering this..

During the EEA conference last Friday, it was mentioned that "It would be good if there was a way for Enterprises to be able to submit EIP ideas"... (congrats on your talk by the way <@!552133098075193354>, looks like you had a lot of interest judging by how busy the breakout room was!)

Following this, I decided to build an MVP/POC web app: https://eip.design (https://github.com/unegma/eip.design) meant as a high level 'feedback' tool, the 'ideas' from which can then be refined and submitted as actual 'correct format' EIPs (if they are deemed worthy).

If this seems like an interesting idea, I will continue developing it, <@!191378736254287874> this may be one that Baseline protocol would be interested in. Any other ideas or suggestions or feedback much welcome.

**lightclient** 14:56
this is awesome

**timbeiko** 15:01
That's sweet, thanks for sharing!

**timhc22** 15:04
The backend currently just sends over a JSON response, however, I'm thinking of developing it to spit out the data in the correct .md format for an eip pull request

**timhc22** 15:06
I was thinking that the target audience might be CTOs (or 'blockchain lead') roles within larger organisations, who will have heard and understood business requirements from those building on Ethereum (at the business level), and will then have translated those ideas into something which could be used to develop the protocol layer.

**timhc22** 15:09
congrats on the new role as well by the way <@!552133098075193354>

**hudsonjameson** 15:19
Awesome work <@!597792256837156971>! I think enterprises getting involved in the EIP process and submitting is great, but in my experience there is a knowledge gap with enterprise CTOs and tech leads in businesses about what an EIP is and what belongs in an EIP, which it sounds like you are trying to fix. We haven't done a great job making EIP making easy to understand or making the EIP process understandable. The best way you can help is to have a section on your site that explains, in a tech business person's language, what does and doesn't belong in an EIP.

**timbeiko** 15:39
You should ping <@!574864862338088960>: he wrote 5-6 EIPs a while back and built a tool to automate part of the process. I wonder if you could integrate it? IIRC, he may have shared it in this channel too.

**timbeiko** 15:39
There you go: https://github.com/abdelhamidbakhta/generator-eip

**timhc22** 15:39
oh sweet! yes would love to have more of a chat <@!574864862338088960>

**timbeiko** 15:39
https://discord.com/channels/595666850260713488/746566142700814426/770195873011073035

**timbeiko** 15:40
+1 to all that. Also, an easy way for folks to get involved is just to open up ethereum-magicians.org regularly, read what's being proposed there and comment on how it would be good/bad for their use cases 👍

**timhc22** 15:42
this is all really good stuff Tim, I've asked the Baseline protocol team for a bit of help in putting together some case studies too (in order to gather some data on how we can make all this much clearer to Enterprise users)

**timhc22** 15:42
thanks for the suggestions

**ryanleeschneider** 20:59
So I'd like to get us started on an EIP to standardize the JSONRPC changes for 1559 type 0x2 transactions.  After looking at EIP-1 and the back-and-forth in <#749160974506000444> I think it sounds like we should start with an eth magicians thread until we have more consensus, am I understanding the process correctly?

**lightclient** 21:05
<@!388751025789468672> yeah FEM seems like a good place to gain consensus, but i forgot that people are planning to move jsonrpc spec into this folder https://github.com/ethereum/eth1.0-specs so that wouldn't be governed by EIPs anymore (IIUC)

**ryanleeschneider** 21:11
Good point, I'll start the thread in primoridal soup.


### 2021-04-30

**sky.cactus** 01:52
Is this correct?  https://eips.ethereum.org/EIPS/eip-1#eip-process

**sky.cactus** 01:52
I thought we droppede Stagnant and made it so things could be pulled out of Withdrawn?

**sky.cactus** 01:52
I very easily could be mi-remembering though, since we went through a lot of iterations.


### 2021-05-03

**samwilsn** 14:25
Is the EIP bot stuck? https://github.com/ethereum/EIPs/pull/3545

**sky.cactus** 14:26
Often is.

**sky.cactus** 14:26
Which is why we are trying to replace it.

**samwilsn** 14:28
Merci beaucoup 🙂

**brent.allsop** 16:08
In the last EIP IP meeting https://github.com/ethereum-cat-herders/EIPIP/blob/master/All%20EIPIP%20Meetings/Meeting%20031.md
Creating a separate ERC repository was discussed, which would effectively remove ERCs from the EIP repository.
Similarly, removing EIP 1 from the EIP repository has also been proposed.

We’ve been adding these proposals to the WIP “EIP Signal Source Cleanup” document:
https://docs.google.com/document/d/1hUpMQh9gA5z3WSDvXKqU_CS6g3Y0hugJZHDYQdKxot8/edit

Sam Richards has been making some comments in that document and asking great questions.

Specifically, he is asking if we are going to remove EIP 1, do we intend on removing all meta EIPs, providing this link:
https://eips.ethereum.org/meta

As I indicated, it has been proposed in the last EIP IP meeting that we would create a new ERC repository, as a new separate home for ERC EIPs.

It seems to me, if we remove meta EIPs, we would similarly need to create an additional home for Meta EIPs to manage things like EIP 1.  Again, more work to find a maintainer of yet another git repository.

Sam mentioned that he read somewhere that a goal was to take network upgrades out of the EIP process.  Is this true?  If so, is this a separate proposal from the separation proposals above?

I’m trying to get educated on and collect all the issues around all this.  But it seems to me if we want to have a single source of truth for EIPs, what we have now seems ideal to me  Everything can be maintained in the same single source of truth repository  (far less work).
Also, for the people that want things to be separated, the tabs on eips.ethereum.org make this possible.  If one only wants core EIPs, without ERCs, they can just select on the core tab, right?

Anyway, for those proposing removing ERCs, EIP 1 and such from the EIP repository, does keeping things the way they are make sense?  If not, can you guys help me understand where we want to end up with all this?

**sky.cactus** 16:51
My dream (maybe not realistic, maybe not everyone agrees) is to get Ethereum specced out in a human readable set of markdown files in an eth-specs repository.  The change process would be PRs against that, which would me merged to master when a hard fork goes live.  This would obviate the need for either Core or Network EIPs and people could just submit spec PRs.

**sky.cactus** 16:52
I would also like to see the JSON-RPC specs moved into a similar format.

**sky.cactus** 16:52
That leaves Meta, Informational, and ERCs, which I'm far more ambivalent about.

**sky.cactus** 16:52
That is a pretty distant future I suspect though, as the act of speccing out all of Ethereum in a human readable form is a non-trivial task.

**timbeiko** 17:33
I think this would be good as it would match the eth2 format too

**.vbuterin** 17:34
Rewrite the yellow paper in python? 😆

**timbeiko** 17:37
This might happen 🙂 !

**sky.cactus** 17:38
We can just start with pythereum or whatever it is called.

**sky.cactus** 17:39
Then we are basically done!

**brent.allsop** 17:39
If we are doing single source of truth, it must be that, right?

**brent.allsop** 17:43
Probably a dumb question, due to the fact that I spend most of my time with the Eth 1.0 people.
I take it, then, that we do have an Eth 2.0 spec?
Where is this and how does this work?
Are all problems resolved with that, or is it at least working?
Is it more than just the most popular set of source code and the hierarchy that controls that, and if you don't like it, just fork and go someplace else?

**sky.cactus** 17:46
<https://github.com/ethereum/eth2.0-specs>

**brent.allsop** 17:47
thx

**.vbuterin** 17:55
I do think we should take care to optimize the python spec implementation for readability and not execution efficiency *or* modularity

**.vbuterin** 17:56
It's a spec, not a client

**brent.allsop** 17:59
Is there also a separate repository for the python spec implementation?

**brent.allsop** 18:05
Is this what you guys are talking about?

**brent.allsop** 18:05
https://pypi.org/project/eth2spec/

**poojaranjan** 20:43
That sounds about right. "Stagnant" is not status to be added in the EIP by author or editor.

However, it is a state that is achieved by being inactive for a certain period of time and the PR is marked "Stale" by EIP bot. 

"Withdrawn" is the status that an author / EIP editor can add to the proposal.

**poojaranjan** 20:43
Probably we can omit the "Stagnant" status from this image.

**poojaranjan** 20:47
> an additional home for Meta EIPs

 Meta EIP with "Final" status provides information about Ethereum upgardes. So probably the new home could be  eth1.0 spec repo?


### 2021-05-04

**sky.cactus** 03:54
We are speculating about a bright future, that may not be immediate.

**sky.cactus** 03:55
Someone submitted a manual PR to mark an EIP as stagnant.  The EIP hadn't been touched for a year or two so I merged.  Should I not have?

**poojaranjan** 04:09
If it is for over a year, it seems like a very good candidate for "Withdrawn". I suppose, it can be moved to  "Withdrawn" by an EIP editor.

**gcolvin** 14:39
It hardly even make grammatical sense for anyone but an author to withdraw their own proposal..


### 2021-05-05

**poojaranjan** 02:39
EIPIP meeting 32

**poojaranjan** 02:39
Agenda - https://github.com/ethereum-cat-herders/EIPIP/issues/67

**sky.cactus** 11:38
Need other editors to chime in on https://eips.ethereum.org/EIPS/eip-2228, specifically whether we want the can of worms that is trademarking in EIPs or not.

**sky.cactus** 11:40
In previous reviews I asked the author to remove the Trademark section to avoid that can of worms but they are pretty set on getting it added.  I still advocate against including legal stuff beyond the CC0 copyright in the EIPs repository, but as usual I'll defer to the EIP Editors group as a whole on this.

**gcolvin** 13:41
<@!301186049323958275>  I should think it's up to the Foundation itself to enforce their trademarks as they see fit.

**poojaranjan** 14:30
(meeting in 30 mins)

**poojaranjan** 14:30
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


Meeting ID: 823 5701 6731
Passcode: 885372

**lightclient** 14:31
have a meeting conflict, probably will be 30 minutes late

**poojaranjan** 15:04
<@!396163506757435403> are you planning to join?

**timbeiko** 18:05
<@!301186049323958275> this is what you mentioned on the call this AM, right? https://eips.ethereum.org/EIPS/eip-2228#trademark-note Given that the EIP is already merged, do you still think it's worth asking for an EF opinion on it? If so, should the reply go to the `discussions-to` link?


### 2021-05-06

**sky.cactus** 00:02
That is the EIP, yes.  It is just in review though, and the author wants to move it to Last Call.

**sky.cactus** 00:02
The move to last call is what I'm currently blocking on.

**sky.cactus** 00:02
Discussions-to link is probably the right place to chime in.

**timbeiko** 15:00
Ok thanks!


### 2021-05-07

**sky.cactus** 10:04
The debate about whether the EIP process is a change control process or a standardization process seems to be growing.

**sky.cactus** 10:05
I'm getting more and more pushback from people who want it to be a change control process, rather than a standardization process.

**sky.cactus** 10:05
This usually surfaces as people want to include discussion, arguments, history, etc. in the EIP rather than keeping it focused on standardization.

**sky.cactus** 10:06
I think if we were to move to a reference specification with pull requests against it, the pull requests could be the change control process and the specification could be the standard.

**sky.cactus** 10:07
However, as we have discussed, that is a long way off right now and the pressure from EIP authors to use the EIP system as a change control process *today* is growing at a faster rate than we are approaching a unified reference specification.

**pietjepuk** 10:08
I think that is more in line with how the eth2.0-specs repo is organized? Although I'm afraid that the latter will also end up without a reference specification/implementation (as it's speccing incremental changes only for Altair)

**sky.cactus** 10:09
The long term goal is similar (but not exactly) like ETH2 specs.

**sky.cactus** 10:10
The idea is that we have a branch for mainnet that specifies mainnet by way of very readable/documented python code.  The different test networks would each have a branch specifying them as well, and people can open PRs against mainnet to propose and discuss specification changes.

**sky.cactus** 10:11
Short term options:
1. Give up on having EIPs be standards and pivot to having them be change control documents like some people want.
2. Be firm and tell people if they want a change control process they should go design and build one.
3. Greatly accelerate work toward a reference specification.
4. Some other middle ground I'm not thinking of?

**sky.cactus** 10:22
cc <@543900561460822016> <@552133098075193354> to get the conversation started.

**timbeiko** 13:39
Why do you feel the debate is "growing"?

**timbeiko** 13:39
I suspect (4) is "Slowly put together a change control process and harmonized Ethereum spec"

**.vbuterin** 13:40
> Although I'm afraid that the latter will also end up without a reference specification/implementation (as it's speccing incremental changes only for Altair)

**.vbuterin** 13:40
It's still possible to "run the spec" to execute post-Altair beacon blocks

**timbeiko** 13:40
but realistically this will happen over, say, the next 12-18 months, not 3-6, because we'll probably end up "doing the merge" before the EIP + eth2 + upgrade specs is all harmonized 😅

**pipermerriam** 13:43
I would be in very strong support of a spec for Eth1 that mirrored the format of the eth2-specs.  I think it is something that could be done collaboratively and incrementally, but we'd need someone or some team to really *own* that process.

**pietjepuk** 13:55
I'm not very familiar with that functionality the (executable) spec provides. I'm personally speaking more of  "how does this part work", and checking the spec to figure that out (and referring other people to it). It is very convenient to have all functions in one (possibly annotated) document like the Beacon Chain specs. With Altair (and later forks) changing some functions, updating, adding, or removing them, it becomes quite a bit harder to figure this out if there's no single coherent document anymore. I might have missed something though, or it may still be planned for a later date (like after the fork).

**sky.cactus** 14:02
I'm getting more and more pushback from core developers on my Core EIP reviews.

**.vbuterin** 14:03
what kind of pushback?

**sky.cactus** 14:03
My reviews strongly push EIPs toward standards and away from change control documents.

**sky.cactus** 14:03
People wanting to include more discusionn, debate, arguments, history, etc. in EIPs.

**sky.cactus** 14:04
I think people really want a single document collects *everything* about a change (which is a reasonable desire).

**sky.cactus** 14:04
EIPs have historically been a standardization process though, which isn't really a great fit for that IMO, and managing a change control process is a bit harder and we are understaffed.

**pipermerriam** 14:11
I'm pretty sure there  are "releases" which are easy to browse back to that version of the spec to find previous definitions of the protocol.

**pietjepuk** 14:14
That's the other way around, and sort of what I want I guess. From what I can tell, there is no single beacon chain spec document that includes all the Phase 0 functionality with the Altair changes applied.

**sky.cactus** 14:24
If you are curious about this contention, feel free to join the London Readiness call where it is coming up again.  🙂

**sky.cactus** 15:06
What concerns me with the current situation, and why I would like to find a short term solution, is that there are EIPs that are being blocked from moving forward (by me) because of this disagreement.

**sky.cactus** 15:07
So either I need to back down and stop curating the EIPs repository so diligently, allowing people to merge kinda whatever (from my point of view), or authors need to accept my unbridled authority and directional control over the EIPs repository.  😬

**sky.cactus** 15:09
If I back down, I think the long-term outcome is that quality of EIP will decline because the most likely strategy I'll switch to is to be less diligent about EIP quality overall.  The reason for this is because it is generally easy to "let everything through" or "follow a very strict set of rules".  It is *much* harder to do this sort of editing with a large amount of nuance and fuzzy rules, and I don't have the time for that (and I'm essentially the only EIP editor at the moment, with some help from lightclient from time to time).

**sky.cactus** 15:10
Right now I follow the "strict rules" strategy, but these rules seem to be bothering EIP authors quite a bit lately.

**sky.cactus** 15:11
At the same time, I *don't* want the EIP process to be a hindrance to progress, and I feel like at the moment it is starting to become that for some people.

**gcolvin** 16:53
<@!301186049323958275> <@!364458974906548225> <@!543900561460822016> I'm late to this party, but I can say that from way back EIPs were indeed intended as a pure standardization process, modeled on the IETF process.  Myself, <@!191378736254287874>and <@!194433073394352129> put a lot of effort into that, building on the work already done.

Core EIPs amount to diffs on the Yellow Paper, which get applied after the fact by <@!340233327258632194>savers and others.  So the Yellow Paper is the spec, and I'd as soon see it remain the spec - improved, not superseded.  But that's just my opinion, and I don't see the Yellow Paper editors participating here.

**pietjepuk** 17:07
Thanks for that link to the Yellow Paper! I had no idea that it was kept up-to-date. I don't think the eth2.0-specs have an ever-updating spec like that (for now?).
Also interesting to see the much more mathy/computer sciency approach compared to the eth2.0 specs, although the executability of the latter (and its target audience) probably played a role there. Eventually makes sense to merge/unify the two approaches I think.

**timbeiko** 17:09
Yeah, there have been a lot of discussions about having a re-write of the YP which follows the Eth2 specs format.

**timbeiko** 17:09
I doubt we'd do the opposite, write Eth2 in a math-y YP format

**timbeiko** 17:12
As for your main concern, <@!301186049323958275> I agree that's hard. It does feel like "strict set of rules" is not working perfectly for London, but I totally see how "apply your best judgement" makes a 20 min review become a 2h one.

**timbeiko** 17:23
Also, reading the handful of EIPs which have been active lately, I see how the "standard" vs. "canonical document" conflict keeps arising.

**timbeiko** 17:24
My hunch is _if_ we had a proper Eth1 spec which was actively maintained and approachable by core devs, we could have a model where the EIP is the standard only, and the PR to the spec adds the context, links, etc.

**lightclient** 17:25
My view is that core EIPs are frustrating to write and read because they constantly have to redefine the entire system they rely on it. I think if we can move the process to *any* system where we are actually producing a diff of specification is going to be better. I think the yellow paper is rather difficult to read, but producing diffs against it would be much clearer and avoid constantly redefining things.

**timbeiko** 17:25
Until then, I don't know. I agree just lowering the bar all around is not great, but that may be less worse than (1) burning you out, (2) having endless debates on pre-merged EIPs and (3) not having _something_ to link.

**lightclient** 18:05
I'm very much in camp 1). I think it has caused a lot confusion and I don't see how we are benefiting from it. Until we get to a point where we have a spec to diff against, I think we should allow EIPs to embody the idea just being a diff and a coordination tool.

**gcolvin** 18:51
The Yellow Paper is absolutely required reading for anyone doing core development - it *is* the canonical specification of the Ethereum protocol.   It's widely cited in the popular and academic literature, referred to frequently by developers, and I think there is no going back.

It's badly presented, but the math itself is not that hard - pretty much just the algebra and set theory most of us learned in school.  Whereas Python is a computer language that many people - including me - can read badly if at all.

So. I would see a Python reference implementation as a very good thing to have, but don't see it becoming the canonical specification.

But I'm not volunteering to do the work, so this is only my opinion.

**pietjepuk** 19:21
> It's badly presented, but the math itself is not that hard - pretty much just the algebra and set theory most of us learned in school.  Whereas Python is a computer language that many people - including me - can read badly if at all.
Put me in the opposite camp 😉

**gcolvin** 22:44
I just don't like to read Python 😉 

Seriously, the necessary math isn't difficult - all it does, in essence, is describe a state transition function on sets of objects.  And mathematics is a long-established, widely-understood language.  That means that mathematicians,  logicians, cryptographers, computer scientists, engineers and others will be able to understand and maintain the specification for years into the future.  And we intend for Ethereum to last indefinitely. 

But again, in the end someone has to do the work of creating an annotated  reference implementation before there is a choice to make.


### 2021-05-08

**sky.cactus** 06:27
<@543900561460822016> I'm going to be unavailable for a couple days, if you want to unblock some of the core EIPs I'm currently blocking while I'm unavailable that would be a quick solution to the immediate problem.


### 2021-05-09

**madeof_tin7509** 01:48
Stuff that needs Change control probably should live somewhere else.

**madeof_tin7509** 01:49
I just went through my difficulty bomb EIP and moved more of how I got to my reasoning into the Discussion thread.

**madeof_tin7509** 01:50
It seemed like a good fit. for most things it seems like that information can exist on the discussion thread.

**madeof_tin7509** 01:51
If it needs more and more that may be a good sign its grown outside what the EIP process should manage. And should probably have its own maintainers who aren't EIP-editors.

**madeof_tin7509** 01:52
Then again I still pretty much live on the Core-EIP side so how the ERC side works could be different.

**madeof_tin7509** 01:52
<@!543900561460822016> https://github.com/MadeofTin/EIPs/blob/patch-20/EIPS/eip-3554.md I resolved all of Micahs responses

**madeof_tin7509** 01:53
Would be great to get this merged for the comming discussion next week.

**madeof_tin7509** 01:53
Re: ^

**sky.cactus** 01:55
One more note <@!187490121698770945> (see PR).

**madeof_tin7509** 01:55
looking

**madeof_tin7509** 01:56
oops missed the link

**madeof_tin7509** 01:56
got it

**madeof_tin7509** 02:16
thanks 🥳


### 2021-05-10

**sky.cactus** 10:06
Anyone have strong opinions of the two following options:
1. Continue enforcing very strict editing rules that are frustrating some people and bogging down the EIP process.
2. Greatly relax the editing rules, and accept more low quality EIPs making it through the process.

**sky.cactus** 10:07
There is no middle ground option because the middle ground requires more time than the editors have available at the moment.  Fuzzy rules are very time consuming to enforce so given limited resources we have to choose between overly strict rules or removing some rules.

**sky.cactus** 10:08
I would like to get a short term resolution on this so we can get some core EIPs unstuck.

**madeof_tin7509** 11:10
Which ones are stuck? i'd be happy to take a look

**madeof_tin7509** 11:10
I'd rather go with 1, so if I can help there it may be a good start.

**madeof_tin7509** 11:11
I'm transitioning out of my coordinator role and am more comfortable participating on the editing side because of that.

**madeof_tin7509** 11:12
I am sure this is just an excuse, but it felt weird being on the editing side and the "deciding" side.

**madeof_tin7509** 11:17
I looked through the open PR list and nothing jumped out to me.

**sky.cactus** 11:18
The ones for the contract versioning stuff are likely stuck, though it is generally a theme that has been recurring more and more.

**sky.cactus** 11:18
EIP-1559 keeps coming up as well, like in the London Readiness it came up again.

**sky.cactus** 11:18
EIPs are currently defined as standards, but people want a change control document (a place to describe/consolidate all discussions around a particular change).

**madeof_tin7509** 11:23
Being a change control document sounds like a lot more overhead for EIP editors than is healthy.  This discussion would probably be better over a call.  I might actually be on the other side. If it keeps coming up then we should do probably do something. I can't tell if its worth updating the rules to give them space.

**madeof_tin7509** 11:24
If there was a small change that helps all of the cases it might be worth considering.

**madeof_tin7509** 11:26
Could it wait till the next EIPIP meeting? or wher ever we have these conversations these days?

**madeof_tin7509** 11:27
I think I need more context to fully grasp it.

**madeof_tin7509** 11:31
Maybe a Previously considered section that gives an author a place to put summaries on why they didn't include something. Close to the rationale section.

**madeof_tin7509** 11:32
Shouldn't have a scope as a full change log, but the current state of what they choose and why and what they considered and was rejected might be helpful?

**madeof_tin7509** 11:33
Gives authors a little more space, but not too much.

**madeof_tin7509** 11:34
We would need to add a new section or expand the scope of the rational section.

**sky.cactus** 11:34
It *can* wait, but the situation has been slowly escalating for a while and the longer we wait to resolve the more blocked EIPs will be.

**madeof_tin7509** 11:35
Which contract versioning stuff?

**sky.cactus** 11:37
EIP-3540 and EIP-3541

**madeof_tin7509** 11:38
ahh the PR names are nonsense

**madeof_tin7509** 11:38
now I see them

**madeof_tin7509** 11:44
> t sounds like what you want is a HackMD where you can have more free form iteration on this idea and a place to present future plans while pushing through EIP-3541. Account Abstraction did this, and I feel it worked out quite well as they were able to lay out their roadmap while only the first step in the series was an actual EIP.
This is good feedback and you should stick to it.

**madeof_tin7509** 11:44
In the Ethreum magicans thread they can link to the Hackmd as the top item.

**madeof_tin7509** 11:45
Its the longer version of what I did for the difficulty one.

**madeof_tin7509** 11:46
I'd be more lax on some of the comments, but overall I think you're correct.

**madeof_tin7509** 11:48
I'll read through it again when I am fresh

**madeof_tin7509** 11:52
Got through to here https://github.com/ethereum/EIPs/pull/3541#discussion_r628066749 and yeah something probably has to give somewhere. I'm not sure where yet though.

**sky.cactus** 12:34
Separately: It appears that EIP-1 and the template don't match (unsurprising).  EIP-1 makes no mention of the Simple Summary section while the template does.
<https://eips.ethereum.org/EIPS/eip-1#what-belongs-in-a-successful-eip>
<https://raw.githubusercontent.com/ethereum/EIPs/master/eip-template.md>

It was removed from EIP-1 in this PR:
<https://github.com/ethereum/EIPs/pull/2186>

**sky.cactus** 12:35
Only reason I am weakly arguing in favor of fixing EIP-1 to match the the template rather than the other way around is because I have been enforcing the inclusion of the Simple Summary for quite a while (close to a year) and since the PR to remove the Simple Summary we have gotten much better at Defining what should be in the Simple Summary vs what should be in the Abstract.

**sky.cactus** 12:35
That is to say, I think if we were to have the discussion in that PR again, it would go the other way.

**sky.cactus** 13:09
As a canonical example of the current disagreement, here is a quote from <@425279588009246720> (trying to drag them into this discussion here in Discord):
> The whole point of the draft status in EIPs is to have an easy to access URL for tracking discussion of a proposal.
https://github.com/ethereum/EIPs/pull/3540#issuecomment-836636453

**timbeiko** 16:39
I still tend to agree with this fwiw, but not a very strong opinion 👍

**sky.cactus** 17:07
<@543900561460822016> <@552133098075193354> IIUC, you both would fewer rules on what is/isn't allowed in an EIP over stricter rules?

**sky.cactus** 17:07
With the obvious negative side effect of some number of poorly structured EIPs making it through the process, and the positive effect of giving people the a pseudo-change control process.

**timbeiko** 17:18
Yep

**trent_vanepps** 18:24
> As mentioned above, examples for places to discuss your EIP include Ethereum topics on Gitter

should this Gitter link in EIP-1 be updated to this Discord?

**timbeiko** 18:25
Yep, I think so: an invite link which doesn't expire?

**trent_vanepps** 18:29
that's what I was thinking. IMO all gitter rooms not actively maintained should be deprecated

**trent_vanepps** 18:29
this should.. probably be updated? or is just everyone who has the edit / merge rights
[attachment: unknown.png]

**trent_vanepps** 18:30
or at least split into active / past categories

**sky.cactus** 18:46
Yes.

**sky.cactus** 18:46
I think it is everyone with edit rights?  Currently, I'm the only person on that list who actually does any editorial work.  Lightclient also helps out from time to time and isn't on the list at all (they also have merge rights).

**trent_vanepps** 18:47
right, in that case people should know who is active and who is not.. tho I suppose it becomes clear pretty quickly

**sky.cactus** 18:49
I have considered suggesting we prune that list down to active editors only, but I felt that the suggestion coming from me would be too self serving.

**sky.cactus** 18:49
Also, I'm not even sure what the purpose of the list is exactly.

**trent_vanepps** 18:49
I will say it for you 😃

**trent_vanepps** 18:50
should I make PRs directly to EIP-1 or filter them all through here?

**sky.cactus** 18:50
I'm a fan of submitting a PR to concentrate discussion.

**trent_vanepps** 18:51
Micah what's the etiquette for dealing with open and off-topic issues like this one?  reply and close it?

https://github.com/ethereum/EIPs/issues/3562

**trent_vanepps** 18:51
or do Open Issues stay open indefinitely

**trent_vanepps** 18:52
this is a low level task I'd be happy to take on

**trent_vanepps** 18:54
i am stuck in a loop trying to find where to make a PR to EIP-1 😅

**sky.cactus** 18:55
The current process says that opening a GitHub issue to discuss the topic is the right first step for fielding an idea.

**sky.cactus** 18:56
For stuff like that one, I usually reply to it explaining the challenges/difficulties with what they propose, but I rarely will close the issue on them.

**lightclient** 21:30
one thing that annoys me about the current process is the many PRs from draft to final makes it hard to track all the comments over time


### 2021-05-11

**sky.cactus** 04:14
If we ever manage to switch to a living spec then I think this problem may be aleviated a bit.


### 2021-05-12

**madeof_tin7509** 03:59
Not sure why this isn't auto merging. Is there something i'm missing?

**madeof_tin7509** 03:59
https://github.com/ethereum/EIPs/pull/3563

**sky.cactus** 05:08
Hmm, multiple problems.

**sky.cactus** 05:09
You are changing the status, which cannot be auto-merged.  The new bot didn't go red like it should have (cc <@104006934562107392>) and the old bot didn't run at all.

**alita85** 05:53
<@!301186049323958275> what are the allowed statuses to be changed to?

**alita85** 05:54
if any

**sky.cactus** 05:54
User can only freely merge to Withdrawn.

**sky.cactus** 05:54
(I think that is what it is called)

**sky.cactus** 05:54
Everything else requires an editor review.

**sky.cactus** 05:54
I guess Last Call => Review would be OK to auto-merge as well.

**alita85** 06:11
okay, i'll add that

**madeof_tin7509** 15:29
Should it be okay to go from DRAFT -> REVIEW without editor approval?

**madeof_tin7509** 15:29
If it makes it to Draft then it should be formated and such correctly already

**madeof_tin7509** 15:30
So that an EIP is ready and requested to be reviewed seems it could be Author discretion as well.

**madeof_tin7509** 15:42
Well shit. Can I get a Merge then? cc <@!543900561460822016>

**sky.cactus** 15:42
No.

**sky.cactus** 15:42
We are much more strict about each stage.

**sky.cactus** 15:42
Draft basically just requires you have the form filled out correctly.

**sky.cactus** 15:43
Draft -> Review requires you follow a bunch of other rules.

**madeof_tin7509** 15:43
Ahhh, okay. Thats fine then

**sky.cactus** 15:43
Review -> Last Call requires that your EIP is flawless quality.

**madeof_tin7509** 15:43
Got it

**madeof_tin7509** 15:43
Should I revert to DRAFT and let it automerge first then?

**sky.cactus** 15:43
Also, sometimes people will take a well formatted draft and ruin it while iterating on it before review.

**madeof_tin7509** 15:44
That I believe

**sky.cactus** 15:44
You don't have to.  Only reason I haven't merged was to give Alita a chance to look to see why the bot didn't block it like it should.

**sky.cactus** 15:44
Also, I'm *super* busy and have 60+ emails to go through.  😖

**madeof_tin7509** 15:44
okay, np.

**madeof_tin7509** 15:45
We can let Alita take a look and i'll ping Lightclient later 🙂

**madeof_tin7509** 15:46
When I get back later today i'm going to do some back testing on the simulation, and some charts to sanity check.


### 2021-05-13

**timbeiko** 13:25
Is there a way we can get the last PR (https://github.com/ethereum/EIPs/pull/3563) on <@!187490121698770945>'s EIP merged today? It would be nice to have it done for AllCoreDevs tomorrow

**sky.cactus** 13:59
Will look now.  Axic also has one that they want merged before ACD.

**sky.cactus** 13:59
I have been crazy busy all week, so I have like a 50 email backlog to work through.  😢

**timbeiko** 14:00
Yeah I think this one? https://github.com/ethereum/EIPs/pull/3567

**timbeiko** 14:00
No worries - appreciate the work you do here 🙏

**timbeiko** 14:02
<@!301186049323958275> the PR was still missing a comment to be addressed, which has a typo. What's the best way to fix it?

**timbeiko** 14:03
https://github.com/ethereum/EIPs/pull/3563#discussion_r631189916

**sky.cactus** 14:03
Oops, just merged.

**sky.cactus** 14:04
Sorry, rushed through the review because I am heading off and didn't want it still unreviewed tomorrow.

**timbeiko** 14:04
Ok no worries. If <@!187490121698770945> just makes a PR against the EIP, it should auto-merge, right?

**timbeiko** 14:04
If it's only a typo fix?

**sky.cactus** 14:04
Yeah.

**sky.cactus** 14:05
Should, but the bot has been acting up lately... so who knows.  😛


### 2021-05-14

**sky.cactus** 02:10
Feedback on whether I should switch reviewing strategies seemed to be mixed in the discussion above.  I'm starting to lean toward just letting people do whatever they want in EIPs as long as the metadata is well formatted and the right sections exist (but I won't bother much for what is *in* the sections).  I think this will overall reduce my workload, which has been struggling lately anyway.

**sky.cactus** 02:11
Which means I'll merge this despite the author violating most of the rules: https://github.com/ethereum/EIPs/pull/3540/files

**sky.cactus** 02:11
And I almost guarantee that half of those links are going to 404 within a year or two.

**sky.cactus** 02:34
I finally figured out the root of what was bothering me with the EIP that had trademark references in it: https://github.com/ethereum/EIPs/pull/3550#issuecomment-840965347

**sky.cactus** 02:34
Curious to hear other people's thoughts on the matter.

**sky.cactus** 02:35
Root question is: If someone submitted an EIP that made a false legal claim, should we merge it?

**lightclient** 02:45
yeah that one is really bugging me

**madeof_tin7509** 04:38
Got it.

**madeof_tin7509** 04:38
I also updated the rational with backtesting for the three previous difficulty bomb sightings

**madeof_tin7509** 04:44
The first time the bomb will show up is Dec 7th (the bomb only bumps every 10000 blocks due to the calculations) https://etherscan.io/block/countdown/13800000

**madeof_tin7509** 04:45
Which is in line with the target Dec 1st as we can get. Unless we go for the Nov-22 block

**madeof_tin7509** 04:45
which I wouldn't recommend

**madeof_tin7509** 04:50
welp, this whole thread was meant for ACD chat so...

**madeof_tin7509** 04:54
oh well. Automerger is working at least

**axic3354** 11:58
I was trying to hold myself back from commenting here, but I do not appreciate calling it out as "violating rules". I have explained my position there in several comments, for example in https://github.com/ethereum/EIPs/pull/3540#issuecomment-841198049

Can you please explain what rules you are referring to?

**axic3354** 12:00
And I would prefer to have the answer on github so it is searchable and can be referenced later on for clarity. Unfortunately discord is ephemeral and in my opinion not good for discussions relating to EIP decisions.

**sky.cactus** 12:07
Unwritten (I think) rules that we have discussed in editor meetings that external links shouldn't be allowed/used.

**axic3354** 12:08
I think it is really bad practice enforcing unwritten rules and not letting people know what those are. Ideally they would be written rules, so nobody is confused.

**sky.cactus** 12:08
As you know, EIP editors are quite understaffed, so it is not uncommon for things to be discussed and decisions made without them making it into written form.

**axic3354** 12:09
(When I was more active I do not believe we enforced many unwritten rules, to be fair.)

**sky.cactus** 12:09
Usually we just start telling people the new thing during review, which works well in most cases because the majority of authors don't actually read the written instructions anyway.

**sky.cactus** 12:10
I think there are only 4-5 authors who are actually familiar with the written rules (mostly past EIP editors), which is usually when contention arises.

**sky.cactus** 12:12
FWIW, I think your distaste for this process is reasonable, and I think everyone wishes we had the manpower to do better.

**axic3354** 12:12
I really think enforcing strict rules for drafts is entirely pointless, given once it is merged as a draft, authors can do whatever they want. Nobody will be policing that. The next time it is policed when a status change is requested.

Draft really was supposed to be enforcing that it fulfils the structure requirements, i.e. the header and existence of sections, but not the content. The content is reviewed during Review/Last Call/Final.

**sky.cactus** 12:13
The reason the no external link rule (and in fact most of the new rules) exist is because we don't have the manpower to do nuanced reviews, and strict rules are far easier to enforce than fuzzy rules.  "No external links" vs "some external links".

**axic3354** 12:13
Editors are not supposed to do content reviews to this extent. It is the role of reviewers. Editors supposed to fulfil a role of structural checks, not content checks.

**axic3354** 12:14
I think given you are active on ACD you are chiming as a Reviewer too, but that is a distinct role from Editor.

**axic3354** 12:14
And mixing the two together is one source of contention.

**axic3354** 12:15
At least the above was original set up from the get go and was the way things went up until end of last year 🙂

Potentially this was revised but nobody ever documented the changes in these roles.

**sky.cactus** 12:15
This is the heart of the schism at the moment.  Some believe that EIPs should be written as standards from start to finish and people should go elsewhere if they want a link repository.  Others think that EIPs should be a place to discuss and collect data and links.  Some think draft is one and final is the other, while others think all phases should be one or the other.

**axic3354** 12:16
I really disagreed with this approach when it was introduced around 2016 (i.e. merge draft as early as possible so it has a fixed URL), but it has been the process ever since then. And at this point maybe I am just used to it or it has grown on me.

I think changing this process through "editor reviews" is not a good idea. It should be changed via revising EIP-1.

**sky.cactus** 12:17
I think everyone agrees that we **should** update EIP-1 when decisions are made.

**sky.cactus** 12:17
The problem is that it ends up getting dropped/forgotten because everyone involved is too busy.

**timbeiko** 13:33
<@!301186049323958275> <@!543900561460822016> re: the trademark EIP: https://github.com/ethereum/EIPs/pull/3550#issuecomment-841247538

**madeof_tin7509** 14:59
Eip-1 and getting ERCs seperated somehow. There is plenty of work, even if micah starts accepting every EIP. XD

**madeof_tin7509** 22:44
Easy access to the link here for merging when someone has got time <@!543900561460822016> <@!301186049323958275> 
https://github.com/ethereum/EIPs/pull/3576

**madeof_tin7509** 22:45
We got all the checks we need from AXIC, Vitalik, and I. But, the bot bugs on approving multiple files.


### 2021-05-15

**timbeiko** 00:14
I don't understand why Axic or Vitalik could not merge it, though, given they are both editors?

**sky.cactus** 02:47
Neither are active editors.  They just happen to have merge rights.


### 2021-05-18

**gcolvin** 02:40
Some of us drift in and out of being active, others seem to have wandered off forever. <@!425279588009246720>  has been more active than not.  I'm taking a break after seeming to be the only active editor for a while.  It also may not be clear whether editors should merge their own drafts.  It's fine by me, not sure how Axic feels.

On editing versus reviewing - I've appreciated your uncompromising reviews, Micah, and have been uncompromising in some of mine.  But as I recall it you've also stood back and said that you would not block merging so long as formal requirements are met, but asked that someone else do it.  I think that might be the appropriate approach.

**sky.cactus** 03:03
That strategy is effectively a block at the moment.

**gcolvin** 03:12
We need more active editors.

**gcolvin** 03:12
But we've know that for a long time.

**gcolvin** 03:22
Also - if I'm needed just ping me.

**timbeiko** 03:43
If anyone is lurking here and would like to become one, please make yourself known and we can make it happen 😄

**3xmd1559sporebraytondingo** 03:44
I would love to be an editor (though I don't feel I've been in the R&D community for long enough to justify).

**timbeiko** 03:45
<@339771292884664320> my phone is about to die, but I will DM you tomorrow to chat! We should be able to find a way to onboard you 😄

**gcolvin** 03:46
One way people can help is just reviewing EIPs.  I don't think you need to have merge privileges for that.

**lightclient** 15:12
<@!104006934562107392> <@!301186049323958275> what's the latest on the merge bot? It seems like it has been quite a while now that it's been in the integration stage.

**lightclient** 15:29
also, btw unfortunately first time contributors' PRs to do not automatically trigger github actions

**lightclient** 15:29
i believe this was changed after the merge bot work started, but is pretty unfortunate

**alita85** 15:58
This doesn't allow actions from the user's forked repository to run on a PR without permission. But the actions that are run are actually on the target repository so this shouldn't be an issue

**alita85** 15:58
as I understand it we need to
1) get a token for a non-me account
2) turn on merge

**alita85** 16:51
In general, <@!301186049323958275> if you're comfortable with it I can enable auto-merging

**lightclient** 16:52
is there anything blocking 1)?

**timbeiko** 20:31
As per the last EIPIP call, I've opened a PR to copy the Hard Fork Meta EIPs from the eips repo to the eth1-specs repo: https://github.com/ethereum/eth1.0-specs/pull/52 

We can discuss on the call tomorrow, but I wanted to share here before merging.

**poojaranjan** 20:47
EIPIP Meeting 33

**poojaranjan** 20:47
Date & Time: Wednesday, May 19, 2021, at 15:00 UTC

**poojaranjan** 20:47
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/69

**joshuaisbuilding** 21:37
I'd be interested in this as part of the apprenticeship-program potentially (if those are compatible) or independently if not.

**timbeiko** 22:08
<@643099918998831144> it’s definitely something we can look at. You should mention it in your application. Also, if you just want to get more context, you can join the EIPIP meeting tomorrow which Pooja shared above

**joshuaisbuilding** 22:19
Sure, I'll mention it and will try to pop into the call tomorrow. Thanks!


### 2021-05-19

**alita85** 00:16
I'm not sure if we want to just do any github account or one owned / associated with ethereum. I could easily create an account for this, but there isn't conensus yet.

**lightclient** 00:16
I would go ahead and just create an account

**sky.cactus** 01:12
Waiting for those who control the merge bot to set the appropriate keys.

**sky.cactus** 01:14
I think we want an EF controlled account.  I don't know what the trick is to get the right people to make this happen is.  cc <@250259755484839957>

**sky.cactus** 09:18
Need a ruby expert to review this: https://github.com/ethereum/EIPs/pull/3581

**poojaranjan** 14:02
(EIPIP meeting in 1 hr. )

**poojaranjan** 14:50
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


Meeting ID: 823 5701 6731
Passcode: 885372

**sky.cactus** 16:07
<@104006934562107392> Yes, but we got the boot.  😛

**poojaranjan** 16:09
Hey sorry, by the time I heard Alita, the end button was already clicked 😬

**alita85** 17:12
haha it's okay

**alita85** 17:13
I forgot what I was going to ask 🤷‍♀️

**joshuaisbuilding** 19:52
Watching back EIPIP 33 and I had a thought about allowing links in EIPs that wasn’t brought up on the call.

The general thought process in Academia is that linking to dynamic content (websites) creates a fragile artefact - i.e. the writing doesn’t stand the test of time due to broken links or content that may change over time.

Might not be at all relevant but I thought I’d throw it out there.

**poojaranjan** 20:29
This is a good point and a possible reasons why editors would want to keep external links outside of the EIPs. Though, adding external link is not prohibited, in general, avoiding unless needed, could be a good practice.

**lightclient** 20:51
This is the general argument for only allowing links of high quality (e.g. things that will continue to be there 10, 20, plus years on). The issue is that there aren't enough people interested editing EIPs to ensure they are high quality and not enough people are used to writing in this way (more formal/academic style), so it's hard to achieve the ideal

**joshuaisbuilding** 21:16
The idea being that the requirement of high quality and ‘timeless’ links would by default remove any self-interested shilling? Is that the main issue not allowing links protected against?

On helping editing - I’m trying to digest the information surrounding it, I think it is something I would be interested in but not really sure how long it would take to make myself useful in any meaningful way.

**lightclient** 21:17
I think self-interested shilling is a separate issue and is less prevalent than honest authors naively using a new article / twitter link

**joshuaisbuilding** 21:20
Maybe I’m being naive but it doesn’t sound like a hard problem to solve. Surely anyone creating an EIP is motivated to see their creation progress through the pipeline.

**lightclient** 21:23
You'd be surprised then at how many EIPs die off after a few change requests or after it's merged as a draft 🙂

**joshuaisbuilding** 21:26
I see. Though I don’t see a free for all on links resolving that..

I’m a newbie to it so as I said probably being a bit naive, thanks for entertaining my questions 😃

**lightclient** 21:27
a free for all on links is just one thing, it would be great if EIPs were held to a higher standard in all aspects - but there isn't enough energy on either side for that

**lightclient** 21:28
we're talking about links because the policy is much clearer than enforcing guidelines on the quality of the writing

**joshuaisbuilding** 21:34
Not an easy problem to solve

**3xmd1559sporebraytondingo** 22:52
"49% of supreme court links are broken": https://youtu.be/LKbOPYnUlXs?t=1015

My preference would be for 100% of links to work on a smaller pool of linked content than even for 2/3rds of links to work on a much larger pool of linked content. There are so many broken links on posts / registries listing hackathon entrants that the value of these sites themselves are depreciate and the UX is horrendous even two years later. 

Is there a way for EF to request Wayback machine links? We could continue high yet subjective standards to reduce the amount of sites that'll be backed-up (e.g. the principle of preferring fewer links).

**sky.cactus** 22:57
I often tell people to include links to PDFs as assets, which is akin to using way back machine's but without the reliance of wayback machine.

**3xmd1559sporebraytondingo** 22:58
An immediate change could be to adopt reference lists at the end of articles before the citation and copyright sections. 
Properly formatting references in academia is a pain I don't think anyone wants to replicate, but to use *[n]* after a hyperlink is displayed and just having the plaintext of a url could be a bit safer. Sometimes you can search keywords or if you're familiar with the site even find the original content through other means. 

e.g. "...EIP-8 discusses this further [3]...
[3]: https://eips.ethereum.org/EIPS/eip-8 "

**sky.cactus** 22:59
I don't think that addresses the problem, it just moves the problem to a different place in the document.

**3xmd1559sporebraytondingo** 22:59
Sidenote: it would be lovely if we could have bibtex / biblatex source in the citation section (or a link to it 😛 )

**3xmd1559sporebraytondingo** 23:00
Agreed it doesn't solve the problem, just a slightly nicer UX. I forgot you still have the url even for a hyperlink 😦


### 2021-05-20

**timbeiko** 16:18
This actually is super smart. Can't we just add a folder to the eips repo `/attachments` and tell people to add their links as pdfs under `/attachments/eip-x/`?

**timbeiko** 16:19
It adds a _bit_ of friction to EIP authors, but not a ton, and keeps reviewing very easy. Also, the only type of attachment I would disallow is basically a list of links, but we don't really need editors to monitor whether the attachments themselves have links (which they likely will). If the second degree links are broken, we can easily live with that.

**lightclient** 16:22
<@!552133098075193354> there is already a folder `assets` for this 🙂

**timbeiko** 16:33
Wow, so yeah, why not just make that the policy and call it a day 😅 ?

**timbeiko** 22:06
FYI I merged this PR and added the legacy forks to eth1.0-specs: https://github.com/ethereum/eth1.0-specs/pull/52


### 2021-05-21

**sky.cactus** 01:21
This *was* the effective policy, and people didn't like it.  🤷

**sky.cactus** 01:23
<@759053369616236595> if you area  ruby expert, maybe you can give us a hint on whether ☝️ is necessary and/or safe.  😅

**madeof_tin7509** 03:26
Yes please

**madeof_tin7509** 03:27
The instances that AXIC mentioned it would be good to have a link fits even better for a PDF.

**madeof_tin7509** 03:27
Some w3c standard already presented like a paper iirc

**timbeiko** 14:30
Are there cases of it you can point me to? Would love to get more context

**sky.cactus** 14:35
https://github.com/ethereum/EIPs/pull/3540#discussion_r623544309

**sky.cactus** 14:35
Context is basically people pushing back and complaining every time I would ask them to remove external links.

**timbeiko** 14:39
Maybe we should add an explicit instruction in EIP-1 about using PDFs over external links? WDYT <@425279588009246720> ?

**sky.cactus** 15:43
That is just one aspect of the general disagreement.

**sky.cactus** 15:43
People want a place to coordinate changesets.  EIPS aren't the right place for that, but no one wants to go and build a right place for that, which leads people to want to use EIPs as that thing.

**timbeiko** 15:45
Yeah, that's fair. I'm open to suggestions about how the eth1.0-specs repo can better take on that role in the meantime. Agreed it is a hard problem given EIPs have informally been used for that + are the main place people are aware of.

**timbeiko** 15:46
But, re: the links, I feel like that's a low hanging fruit. I wasn't aware of `/assets` and I feel like I'm pretty familiar with the EIPs process. Happy to submit a small PR to change the EIP template and/or EIP-1 to make it explicit.

**axic3354** 15:52
To be honest I am not sure why the draft we have submitted is the point of contention when pretty much every single EIP even considered for London has external links or links to draft EIPs which are not going to be final at the time the London EIPs are final.

**axic3354** 15:52
I think this discussion here is very one sided and has not read all the discussion on the 3540/3541 PRs, which go into way more detail than what is mentioned here.

**axic3354** 15:53
I really would prefer these discussions to take place on a github issue or something which can be linked to externally, as unfortunately discord is not one of them and these conversions are ephemeral, i.e. not good way to make decision when it is not possible to refer back to them.

**axic3354** 15:54
I appreciate the goals, but not sure why 3540 is held up to these rules while other EIPs are not? 😕

**sky.cactus** 15:55
I fought on all of them, just finally gave up on all of them as well (which is what lead to the current situation).

**sky.cactus** 15:56
All EIPs are held to these rules.  The get ignored when:
A. Someone with merge rights creates an EIP and merges it themselves.
B. Someone adds the links after getting merged as draft.
C. I miss the links in my review.
D. (recently) I have changed strategy to just let anything through as long as it has proper header data.

**sky.cactus** 15:56
3540 wasn't special here, it just happens to be a good example to link to because it is fresh in my memory.

**axic3354** 15:57
The point is (which has been brought up so many times) is that drafts are inherently like this, and case B. will very likely happen. Enforcing strict rules supposed to happen at the asking for the Last Call / Final.

**sky.cactus** 15:58
> drafts are inherently like this
That is where we disagree.  I don't think drafts should be like this, you do.  🤷

**axic3354** 15:58
It comes from the "merge ASAP as drafts" design the repo follows currently. I appreciate if you want to change that, but the new rule set has not been documented anywhere.

**sky.cactus** 15:58
Out of curiosity, is your problem with the poor documentation of the current process, or is your problem with the process itself?

**sky.cactus** 15:59
If we just documented more clearly that EIPs should be written as high quality standards from the start, would you have no disagreement with that?

**axic3354** 15:59
My only concern is that I am being told it is low quality and breaking rules, but nobody can point me to the rules 🙂

**sky.cactus** 15:59
I agree that the current rules are very poorly documented.

**timbeiko** 16:00
And that was my suggestion, to try and document them better 🙂

**timbeiko** 16:00
Re: "add links in draft but remove in last call", this seems like the worst of both worlds

**timbeiko** 16:01
because we already struggle to _just_ change the status when we need

**axic3354** 16:01
It is not me, but the actual way the EIP repository has worked since 2016. I did not like this rule initially, but people accepted it as a good option.

**timbeiko** 16:01
so if it becomes "change the status + rewrite your EIP w/o links", I suspect _no_ EIP will make it to Last Call before being deployed on mainnet 🙂

**axic3354** 16:02
Search the issues/PRs where this was discussed, IIRC the "merge PRs ASAP as drafts" direction was mostly driven Arachnid.

**sky.cactus** 16:03
The impression I get though is that you want a place to track current status/thinking/arguments around an EIP that is not the discussions-to?

**sky.cactus** 16:03
And even with long-lived PRs, I don't think you would really have that.

**axic3354** 16:03
I am not sure why I responded here when I really want to avoid any kind of time spent on EIPs as I do not see my time being used wisely here.

**axic3354** 16:04
Here's one response about `discussions-to`: https://github.com/ethereum/EIPs/pull/3541#discussion_r628066749

**axic3354** 16:05
btw, if you look at this strictly, we should remove `discussions-to` or achive them as PDF once something is Final, as it is as much ephemeral as any other link

**sky.cactus** 16:06
Sadly, this is the feeling many have, which is why the conversation usually doesn't make progress and it is left to the EIP Editors (me) to try to make a call solo.  This usually results in half of authors unhappy with the call I make but unable to sacrifice the time necessary to deeply engage on it.  😢

**sky.cactus** 16:06
I would love to get rid of the discussions-to link.  😬  I think it would help make it more clear that the EIP is *only* the standard, and the place where you talk about the EIP is *elsewhere*.

**axic3354** 16:06
In the above thread one argument is that the discussions-to place can change (several EIPs moved the URL multiple times), those places are very noisy, and what many try to do is condense a reasonable subset of the decision into the rationale, just like how EIP-1 asks to do.

**sky.cactus** 16:07
At this point, I have accepted to just let EIP authors do what they want since I *also* don't have time to build a better system at the moment, and a better system I think is a pretty large undertaking (an executable and human readable spec that we can PR to).

**axic3354** 16:09
Well, basically you want to disable automerge and let editors vet every single change then. That is the only way to ensure high quality is maintained through the process.

**sky.cactus** 16:10
In my experience, editors *usually* don't make an EIP "worse" after receiving feedback on how to make it "better".

**sky.cactus** 16:11
If I tell them at pre-draft phase to not include external links, the vast majority of them respect that request for the life of the EIP.  It is usually just an education issue, and the draft is a great time to educate people because it is their first entrypoint into the process.

**axic3354** 16:11
btw, is there a question I should answer here?

**sky.cactus** 16:12
I think <@552133098075193354> wanted to get your temperature on "no external links" if it was better documented as an official part of the process.

**axic3354** 16:12
I have removed all the links you asked in 3541 (i.e. gutted it out entirely), and 3540 was merged before I had the opportunity.

**sky.cactus** 16:12
Were you happy with that outcome though?

**sky.cactus** 16:13
Part of the reason I have started to let whatever through is because you and other core developers seem quite unhappy every time I ask them to remove external links.

**axic3354** 16:13
Honestly I would rather hope to spend time more efficiently 😉

**timbeiko** 16:18
So my takeaway here is that there probably _is_ value in me documenting this rule, given that it's is what we are going with. If people want to make a case for changing it, then they can, but at least it will make Micah's life easier to be able to point at the template and/or EIP-1 and say "do this". <@!543900561460822016> any thoughts?

**axic3354** 16:20
Which rule out of the many apparently undocumented ones? 🙂

**axic3354** 16:22
Regarding the external links, there was also the discussion of test cases. The link to the ethereum state tests repository was removed, because it is external. I am not sure if the argument was laid out here or on one of those PRs, but it was never properly answered.

**axic3354** 16:23
I do not think the external link case is black-and-white, but is handled like that.

**timbeiko** 16:23
External links should just be added as PDFs under `/assets/`

**axic3354** 16:23
Are you suggesting to PDFize the test JSON files from https://github.com/ethereum/tests ?

**axic3354** 16:25
Specifically on PDF: it is not a good format for archiving, because it can be patent encumbered. There exists an archival version of PDF, but not many open tools support the creation of it. I do not think we should advocate for PDFs when most files in the assets are perfectly fine as a markdown file.

**timbeiko** 16:26
Sorry if I don't have the context here, but what is your preferred approach re: links, <@!425279588009246720> ? Just allow them and be OK with them breaking?

**axic3354** 16:26
I think this discussion is just purely black and white and not taking any context into consideration.

**timbeiko** 16:27
The challenge with the context, as Micah stated before, is it requires even more work from EIP editors

**axic3354** 16:28
Here is one more discussion on the topic: https://github.com/ethereum/EIPs/pull/3541#discussion_r629328681

The argument was that core EIPs require tests to be useful. Many EIPs (including 3541) contain a small subset of unit tests, but those are just useful as a starting point for implementers. The real coverage comes from the ethereum state tests (which is maintained in https://github.com/ethereum/tests). I argued that during the draft stage it is perfectly fine and useful to link to the pending test PR (because those are in many cases not merged up until a later point, in bulk with other fork specific PRs).

**sky.cactus** 16:29
Yeah, the issue is definitely lack of time.

**sky.cactus** 16:29
I think everyone (including me) agrees that there is a better middle ground, but that middle ground is more costly for editors than a black & white option.  Editors right now are stretched to the point where we are lucky to just get things merged *at all*, so we cannot afford to choose a more nuanced stance.

**axic3354** 16:30
Why are you asking me, when none of my arguments matter? 🙂

**sky.cactus** 16:30
We do have two options:
1. No external links (as a documented requirement)
2. Allow *all* external links that authors want to include.

**sky.cactus** 16:31
I have been enforcing (1), but due to a lot of negative feedback (not only from you), I have very recently switched to (2).

**sky.cactus** 16:31
(2) has the negative side effect of lowering the quality of the average EIP because many people do not do a good job of selectively choosing high quality links, but it at least allows for people to have more freedom in their EIPs.

**timbeiko** 16:32
They do matter: we don't have the resources for your preferred approach. Given you are someone with a ton of context into the process, it's useful to get your take on the "least worse" compromise

**axic3354** 16:32
I do not subscribe to the argument that it is a giant stretch to have option 3 (allowing certain links and disallowing others). If you make this black and white I can offer no guidance which is better, since none of the options you list are good at all.

**axic3354** 16:33
They may be perfectly fine options if circumstances were different, i.e. we had other ways to create consensus on specification, discussions, etc.

**sky.cactus** 16:33
If the rules are nuanced, people will disagree on their implementation.  When there is disagreement, there is discussion.  Discussions is time consuming (like this one).  Time is a resource we have very little of in the editor group at the moment.

**axic3354** 16:35
Are you sure that having an allowable subset of links (ethereum/tests, clients, ethresearch, ethmagicians) is something super nuanced?

**sky.cactus** 16:35
You mean you want to create a whitelist?

**axic3354** 16:35
There is ^^ your allowlist if you really want to restrict links.

**sky.cactus** 16:35
In the creation of that whitelist, I would argue that all of those are bad, and then we would need to discuss.  🙂

**axic3354** 16:36
It also occurred to me that making this decision *before* making the decision on what should go into the rationale section is a way to get a biased outcome to that discussion.

**sky.cactus** 16:37
A good rationale IMO is one that briefly describes specific decisions.  "We set the gas cost of X to Y because of reason Z".

**sky.cactus** 16:37
Forums are not long lived, so they will almost certainly 404 after a short period of time.  Clients are a bit longer lived, but not forever (see all of the Parity links in the EIPs repository).  ethereum GitHub organization is better, but tests and code mutates over time.

**axic3354** 16:37
For the context: the specification section hardly ever contains external links or links to other EIPs, however many EIPs chose to link to external sources in motivation and rationale.

**sky.cactus** 16:38
That being said, I'm not against a whitelist plus strict enforcement of "no links except whitelist".  At least we can have the debate over what goes into the whitelist once and it isn't a recurring discussion like holding a nuanced view is.

**sky.cactus** 16:42
To be clear, what I am doing *now* (as of this week essentially) is to just let people include mostly whatever they want in EIPs.  I try to help a bit with formatting, consistency, and cleanup but I am now taking a much more relaxed position.  This is different from what I was doing previously (last week), which was maintaining a much more strict set of requirements for what is included in EIPs, their structure, etc.

**sky.cactus** 16:42
If Alex would have submitted 3540 this week it probably would have gone through with minimal feedback.

**axic3354** 16:45
I am also very puzzled what external links are such a thorn in EIP-3540. You asked to remove links
- in the motivation:
  - to the dreaded hackmd,
  - other EIPs
- in the rationale:
  - LEB128 (this one could be changed to an RFC, but some widespread formats are not RFC-ized),
  - other EIPs,
  - ethereum/EIPs/issues,
- test cases,
- implementations.

I can remove all of these. I do think it will make the draft much less useful during this stage of discussion and we will need to spend more time directing people to the right resources, but we can do that if that is the process.

**axic3354** 16:45
I also suggest to resolve this question as all of these are interconnected: https://github.com/ethereum/EIPs/pull/3541#discussion_r628066749

**sky.cactus** 16:47
That is a statement, not a question?  Did you mean to link to something else?

**axic3354** 16:47
Well you oppose that statement apparently?

**sky.cactus** 16:48
Yeah, that is the root of the problem I have found which I have been bringing up in EIPIP meetings and here for a while now.

**sky.cactus** 16:49
EIPs repository is a catalog of standards.  People *want* a place to collaboratively iterate on, collate discussion around, and record arguments for/against proposed changes.  The catalog of standards is not (IMO) the right place to do that.  We don't have a better alternative.

**sky.cactus** 16:51
A canonical example of what people want (at the extreme) I believe is something like <https://hackmd.io/@timbeiko/1559-resources>.  During the iteration on EIP-1559 and its development, people wanted a single place to go to aggregate resources related to the EIP ranging from discussions, testing, technical details, etc.

**sky.cactus** 16:52
Many people wanted a lot of that information to live in the EIP itself, and in general I think people want that type of information to live *somewhere* for most EIPs.

**axic3354** 16:53
You should just change EIP-1 to reflect your view and get that accepted.

Doing it step-by-step is causing these discussions, because no big picture is painted just iterative changes which may or may not make sense and raise a lot of questions.

**sky.cactus** 16:53
That document is the "starting point" and "point of reference" for all things 1559 during the development/iteration/discussion phase.

**axic3354** 16:53
I think a large margin of people are on the opinion that the EIP should be that place to some extent. You disagree. Please overhaul the process in a single step 🙂

**sky.cactus** 16:55
This is why I have backed off, because it *does* seem like most people don't want a standards catalog, they want a change control process (open to other names for the thing people want).

**axic3354** 16:56
To me it seems doing it step by step is causing more debate as it is unclear what is the goal, it just seems to be "arbitrary little rules".

**sky.cactus** 16:56
As <@543900561460822016> has brought to light recently, the EIPs repository isn't a good fit for my *actual* goals.

**sky.cactus** 16:56
Which is part of the problem I suspect.  It isn't a good fit for anyone's goals essentially.

**sky.cactus** 16:57
It was copied from BIP, which was copied from PIP, and I don't think the process actually works well for what anyone wants.  However, it is what we have at the moment, and all parties are trying to use it for what they think it *should* be used for, even though it isn't a good fit for anyone.

**sky.cactus** 16:58
(I'm not sure how PIP or BIP finds the process to be a particularly good fit for anything)

**axic3354** 16:59
The RFC process would be a good fit for contract standards (ERCs) and potentially for the RPC/networking layer as those are released mostly as an overhauled version of the protocols. Since speed of change is much more rapid on Ethereum, I do not think the strict RFC process works very well for "core EIPs". *I think* this hybrid process we have works *okay*, but unquestionably could be improved/changed. Just, again, I do not think the current iterative approach is actually helping.

**sky.cactus** 17:01
The iterative approach was so that things didn't stall.

**sky.cactus** 17:02
As you are well aware, the entire EIP process has totally stalled out several times over the years.  It was on the verge of stalling out again if I didn't do something to reduce the time commitment.  I made a call, and it worked but it received a notable amount of negative feedback from core devs.  This resulted in me going with "the other option" that also reduces the time commitment.

**axic3354** 17:03
When was it stalled?

**axic3354** 17:04
One can argue it had a very large backlog, but with the exception of a few unfortunate cases, on EIPs/ERCs where the authors were active, those were not left behind. And Core EIPs never really sufferred.

**sky.cactus** 17:05
I had EIPs that sat for over a year.

**sky.cactus** 17:05
In fact, frustration with EIPs never getting reviewed/merged is what lead me to volunteer.

**axic3354** 17:06
Well aren't you a proponent of "do not merge drafts but keep PRs for discussions", hehe?

**sky.cactus** 17:06
There was no discussion, the EIPs were done and ready to move through.

**sky.cactus** 17:06
There were just no active editors.

**sky.cactus** 17:06
I learned that getting an EIP through the process was basically a matter of "knowing someone with merge rights", which IMO is not an acceptable process.

**axic3354** 17:07
I think I started to pester editors-with-merge-rights around summer 2019 and making reviews, just to get it moving. I spent then an insane amount of time on EIPs until late 2020.

**axic3354** 17:19
In any case, I do not think it was stalled because people proposed changes to the process and the rate changes, but rather the lack of interest. Hence I do not think it is the same situation and we should not be afraid of proposing a bigger overhaul vs. unclear step-by-step changes.

**sky.cactus** 17:31
Lack of interest is still very much a problem.

**sky.cactus** 17:32
I am nearly the only active editor, and the options on the table were:
1. Enforce strict and easy to implement rules.
2. Adopt a far more relaxed editorial style.
3. Stop doing EIP editing.
4. Fall behind on PRs (allow the process to stall again).

**gcolvin** 18:53
Pretty much it came down to whether we were both awake and online in our distant time zones.


### 2021-05-22

**g11tech** 13:22
hi guys, bringing your attention to a new draft: https://github.com/ethereum/EIPs/pull/3584. <@!364458974906548225>


### 2021-05-23

**g11tech** 17:14
thanks <@!301186049323958275> for your support in forming the draft! 🙂


### 2021-05-26

**ligi42** 07:58
wondering the following: 
  1559 states:
     We introduce a new EIP-2718 transaction type, with the format 0x02 || rlp([chainId, nonce, maxPriorityFeePerGas, maxFeePerGas, gasLimit, to, value, data, access_list, signatureYParity, signatureR, signatureS]).

2930 states:

**ligi42** 07:58
We introduce a new EIP-2718 transaction type, with the format 0x01 || rlp([chainId, nonce, gasPrice, gasLimit, to, value, data, access_list, yParity, senderR, senderS]).

**ligi42** 07:58
so the signature variables are different. IMHO it would be better to be consistent here

**ligi42** 08:00
I actually like the names in 1559 more. But as 2930 is final and 1559 is last call it would be better to change the 1559 one to the 2930 style naming?

**sky.cactus** 09:47
Renaming the variables would be a non-nocmative change, so allowed for a final EIP.  You would want to talk with the 2930 authors to propose changing them though.

**ligi42** 09:56
<@!301186049323958275> thanks for the input!

**ligi42** 10:05
<@!211091239112671234> <@!273808422753796097> would you as authors of 2930 be OK with that change? I would make a PR in that case

**holiman** 10:14
I don't care, all the same to me, so that's approval from me I guess


### 2021-06-02

**poojaranjan** 03:04
EIPIP Meeting 34

**poojaranjan** 03:04
Agenda - https://github.com/ethereum-cat-herders/EIPIP/issues/70

**lightclient** 12:50
seems like the bot is blocking several merges for me

**poojaranjan** 14:06
EIPIP meeting in ~ 1 hr.

**sky.cactus** 14:27
The bot doesn't currently support editor approval of a status change.

**sky.cactus** 14:27
Known issue, it is on Alita's radar.  An admin can override the bot and merge anyway for now.

**lightclient** 14:31
i c

**sky.cactus** 14:34
If you need me to merge override something just send it my way.  DM in Discord, drop it here, mention me in the issue, etc.

**sky.cactus** 14:34
(though, due to the ERC/EIP email spam problem, mention in issue *may* not work as well as other methods at the moment)

**lightclient** 14:37
sounds good

**poojaranjan** 14:50
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


Meeting ID: 823 5701 6731
Passcode: 885372

**sky.cactus** 14:56
Is that link stable (same link every week)?

**sky.cactus** 14:56
Or does it change by week?

**lightclient** 14:58
<@!301186049323958275> stable

**alita85** 15:28
<@301186049323958275> is this a good spot to discuss?

**suburbandad_** 15:34
quick question regarding json-rpc EIPs:
there are a few outstanding 1559 json-rpc changes that should be reflected in the eth1 spec (at least).  We have a few existing EIPs for some of these changes on a per-endpoint basis, such as:
https://eips.ethereum.org/EIPS/eip-3041
https://eips.ethereum.org/EIPS/eip-3044
https://eips.ethereum.org/EIPS/eip-3045
https://eips.ethereum.org/EIPS/eip-3046

and there are a handful of other endpoints that need changes but do not have EIPs.  However, as most of the changes are to `result`  I think they can be consolidated to a few individual schema changes to #components in the eth1 spec repo.  

Could/should we make EIPs against the json-rpc spec components or should we be submitting individual EIPs against each json-rpc endpoint that would have its result payload changed?

**timbeiko** 15:36
<@!524738020033691659> AIUI, we wanted to move away from EIPs for this and have everything in here https://github.com/ethereum/eth1.0-specs/blob/master/json-rpc/spec.json

I _think_ everything related to 1559 is covered, but <@!543900561460822016> or <@!104006934562107392> can confirm.

**timbeiko** 15:36
I'm not sure what we should do about the existing EIPs, though 🤔

**suburbandad_** 15:37
I believe we still need changes to :
#/components/schemas/Block
#/components/schemas/Transaction
#/components/schemas/Receipt

**timbeiko** 15:40
What is missing? I'm looking now and the `Block` seems to have the `baseFeePerGas`, and transactions have `maxFeePerGas` along with `maxPriorityFeePerGas`

**timbeiko** 15:41
I'm not up to date on what we agreed receipts should/should not have 😅

**suburbandad_** 15:41
edit: doh

**suburbandad_** 15:42
in besu at least we have baseFee rather than baseFeePerGas

**timbeiko** 15:44
A few weeks ago we agreed to use the terms from the spec in JSON RPC as well (`baseFeePerGas`, `priorityFeePerGas`, `maxFeePerGas`)

**timbeiko** 15:44
I'm not sure all clients have updated, though

**suburbandad_** 15:45
gasPrice is required though?

**suburbandad_** 15:45
```     "Transaction": {
        "title": "transaction",
        "type": "object",
        "required": [
          "gas",
          "gasPrice",
          "nonce"
        ],
```

**timbeiko** 15:47
Yeah, that seems wrong! Especially because below `gasPrice` is clearly `oneOf` https://github.com/ethereum/eth1.0-specs/blob/master/json-rpc/spec.json#L1622

**suburbandad_** 15:48
generally, if there are changes to the eth1 json-rpc spec, do we need an EIP or just a PR?

**timbeiko** 15:48
In the past an EIP, but we've moved (are moving 😅 !) to just PRs/issues

**suburbandad_** 15:48
that seems right sized, but wanted to be sure

**timbeiko** 15:49
Def worth opening an issue for what you just posted, as I believe it's wrong, but I could also be misreading the "format" of the spec

**suburbandad_** 15:49
and we can treat this spec as canonical?  like I can refer to it for reference tests correctness?

**timbeiko** 15:49
Yes, that's the goal

**timbeiko** 15:49
It's still new, so there may be bugs, but it should at least have all the latest "features" (e.g. 1559) which no previous json rpc spec had

**timbeiko** 15:51
BTW, does the Receipt object look roughly right?

**suburbandad_** 15:52
IDK - Abdel created a ticket to make changes to the json-rpc spec for it, and I recall there were conversations about having 1559 related fields like baseFee in the receipt, but IDK if that is still on the table or not

**suburbandad_** 15:52
#londonreadiness

**suburbandad_** 15:53
the spec agrees with our receipt implementation currently afaict

**timbeiko** 15:53
Now my time to "doh": <@!543900561460822016> has an open PR to fix your transasction issue: https://github.com/ethereum/eth1.0-specs/pull/205

**timbeiko** 15:53
Can I merge this?

**timbeiko** 15:54
Re: receipt, there is a draft PR here: https://github.com/ethereum/eth1.0-specs/pull/206

**lightclient** 15:54
i updated this yesterday here: https://github.com/ethereum/eth1.0-specs/pull/205

**timbeiko** 15:55
No issues with merging it?

**suburbandad_** 15:55
none from besu

**lightclient** 15:55
none from me (although "me" is less authoritative than "besu" 😄 )

**timbeiko** 15:56
Done! Can revert/submit and addtl PR if it broke/missed something 🙂

**suburbandad_** 15:58
ah nvm - I see PR 206 IS for the eth1-spec repo

**trent_vanepps** 16:09
can you add me to this calendar invite?

**alita85** 19:08
<@!301186049323958275> what're the requirements for that EIP draft banner?


### 2021-06-03

**sky.cactus** 00:45
Just some red text at the top (or maybe black text in a red box, I'm not a UI designer) that says something like "This is just a Draft, it is not ready for general use or implementation as it is likely to change."

**sky.cactus** 00:45
Similar for all other statuses besides final.

**sky.cactus** 00:46
Once the banner is up, changing the text is easy so I recommend getting something up and then soliciting feedback.

**sky.cactus** 00:46
Don't worry too much about the exact wording for now.  Whatever you think sounds good.

**sky.cactus** 12:45
Can someone familiar with Ruby, or with free time to go through the README process, validate this: https://github.com/ethereum/EIPs/pull/3598

**czhc** 13:27
are you open to upgrading the min ruby version 2.1.x to 2.6.x?  all versions <2.6 are already EOL. having some issues installing 2.1 to validate the master branch also

**czhc** 13:30
it also looks like the PR is trying to add dependencies for ruby 3.0 e.g. webrick for jekyll. if you're ok, i can validate the PR and upgrade the READme specify it

**sky.cactus** 13:35
Hmm, I have no opinion, but I also have no way of validating anything or asserting whether any of this is a good or bad idea.  😬

**czhc** 13:37
alright, let me validate on 3.0 and update the PR with notes. happy to get a second rubyist to echo this. but i've had no issues maintaining my blog on ruby 3 jekyll :)

**alexon1234** 14:27
Hey 👋 
Is there any EIP open for mitigating MEV? 
I would like to contribute to help reduce the impact of it

**lightclient** 14:28
<@!712770661432426666> i'm not aware of any open eips - i recommend hopping in the flashbots discord if you aren't already and asking them what the latest mitigation techniques are

**alexon1234** 14:31
I am already in the flashbot discord, but most of their recommendations are for mitigating MEV using flashbots.
While my idea would be if we could use the "envelope pattern" so transactions would be only visible once they have been executed

**czhc** 14:38
trying to help get eip_validator to 100% passing. these older eips are invalid (missing status) - any recommendations on what status to assign them?
[attachment: invalid_eips.txt]

**sky.cactus** 14:39
What is the short version of how you would make it so miners could produce valid blocks without being able to execute the transactions in them?

**lightclient** 14:39
<@!778533694863966228> which eip_validator are you running?

**izz.y** 14:39
This sounds like the encrypt/decrypt (or commit/reveal) pattern. Have you seen https://shutter.ghost.io/ ?

**czhc** 14:39
using master branch, just running the eip_validator 0.8.2 as per the installation instructions

**lightclient** 14:40
install instructions probably out of date, `eipv` used now to statically check the frontmatter  https://github.com/lightclient/eipv

**izz.y** 14:42
I think the flashbots guys also have partially explored/discussed this (e.g. see Timelock encryption and threshold encryption sections) https://ethresear.ch/t/mev-sgx-a-sealed-bid-mev-auction-design/9677

**czhc** 14:45
oh i see. are all validations moved to eipv? any additional setup steps to take note?

**lightclient** 14:46
this is a good place to see what is run in CI: https://github.com/ethereum/EIPs/blob/master/.travis.yml

**lightclient** 14:47
currently there is two merge bots, one is an older python impl and one is a newer github ci impl

**lightclient** 14:47
they do some validation too but mainly try to facilitate notifying ppl when their actions are required and auto merging things when the correct ppl have approved

**czhc** 14:53
ah ok. so in this PR https://github.com/ethereum/EIPs/pull/3599, the first `Auto-Merge Bot` is the older python bot. are we keeping it? because it looks like the travis-ci bot is also doing htmlproofer and eip-validator (on eipv)

**lightclient** 15:03
that's the new bot, i'm not sure what the issue is

**czhc** 15:06
started from here: https://discord.com/channels/595666850260713488/746566142700814426/849992298854744134

i thought the Ask was to see if the PR#3598 is necessary. it seems to add a few new dependencies. i'm validating that the current installation on ruby 2 is still working fine, but want to recommend a bump to min version ruby 2.7 in the README.

**lightclient** 15:08
gotcha - bumping to 2.7 seems fine, i'm just noting that i don't understand what is causing the new bot to fail

**alexon1234** 17:20
IMOH something like
- Miners choose tx's to include in the block
- Then, the order is stablish
- The tx gets reveal and gets executed
- If we can add more tx to reach the gas block, repeat from 1st step
- If gas reach the limit, the tx remaining will return to mempool

**sky.cactus** 17:26
What happens if the transaction is not revealed?  What happens if it is not revealed in time?

**trent_vanepps** 17:45
https://twitter.com/josephdelong/status/1400506331145121795?s=20

**trent_vanepps** 17:46
> improving Ethereum
> Documenting a standard


### 2021-06-04

**alexon1234** 09:17
The moment you start running a tx, the content gets revealed 
I am not saying is easy piece, but I am wondering if there is any EIP looking to mitigate the MEV specially sandwich attacks. At the beginning it was only affecting big whales, but currently anyone can suffer from a sandwitch attack

**sky.cactus** 09:19
There is currently no viable EIP, because there is no known viable solution.  If you think you have a full solution to the problem, I recommend starting at https://ethresear.ch/.

**sky.cactus** 09:20
Keep in mind, that while lots of people agree that it would be great to solve the MEV problem, this doesn't mean that a solution is possible without sacrificing more important ideals like censorship resistance, sybil resistance, trustless interactions, etc.

**alexon1234** 09:25
I agree, I just want to help

**jc6763** 16:13
Someone reminded of https://media.consensys.net/ethon-introducing-semantic-ethereum-15f1f0696986

https://ethon.consensys.net/


### 2021-06-05

**sky.cactus** 10:53
I think we need a maintainer for the Jekyll code in the EIPs repository.  There are now a couple PRs open that I have zero ability to actually review.

**alita85** 10:54
@Micah I may be able to help with this and it would be included with my eng work in general with ech. Notably though I don't write jekyll but I'm sure I can figure it out

**sky.cactus** 10:56
I think at a minimum, we just need someone to understand the Jekyll build process and be able to reasonably evaluate whether a given PR is reasonable or not.

**sky.cactus** 10:56
I just have no clue if the open PRs are reasonable (I'm sure they are, but I cannot assert that with any confidence beyond "people are generally good").

**tqpcharlie** 17:19
which prs?

**sky.cactus** 17:27
<https://github.com/ethereum/EIPs/pull/3598>
<https://github.com/ethereum/EIPs/pull/3599>

**tqpcharlie** 17:36
from what I can see, #3599 doesn't actually bump the dependencies, it just fixes the README and a typo in EIP 3014
[attachment: unknown.png]

**tqpcharlie** 17:36
[attachment: unknown.png]

**sky.cactus** 17:37
Yeah, but I don't know if the changes are correct.  If we had a maintainer they would be able to say either "yes, we are using a newer version of Ruby now" or "no, things should build correctly with an older version of Ruby".

**tqpcharlie** 17:37
hmm

**alita85** 20:14
how do you all feel about this layout for the banner?
[attachment: Screen_Shot_2021-06-05_at_3.13.58_PM.png]

**alita85** 20:22
please ignore what the text says


### 2021-06-06

**timbeiko** 00:17
<@!104006934562107392> two small nits: is it possible to have the width be the same as the box below (perhaps w/ the same CSS property?) and to have the font match the rest of the page?

**timbeiko** 00:18
I don't know if this would be better, but it may also make sense to have the banner between the EIP title and the table

**alita85** 01:24
Yes I can do that

**sky.cactus** 03:41
Same feedback as Tim, though I'm less sure moving it below the title will help (but I'm curious to see what that looks like to see if it is better).


### 2021-06-09

**melo3940** 00:49
https://ethresear.ch/t/proposer-block-builder-separation-friendly-fee-market-designs/9725

**sky.cactus** 03:17
<@543900561460822016> While I can guess the reason, I want to check my assumption.  What is the reason you are not a fan?
> not a fan, but we can see how it goes I guess
<https://github.com/ethereum/EIPs/pull/3605#pullrequestreview-678731285>

**lightclient** 03:20
I prefer max widths on websites and I prefer shorter lines of code 🙂

**sky.cactus** 03:32
If you want a max width on a website, why not just shrink your browser width?

**lightclient** 03:36
i like the aesthetic of the margin

**trent_vanepps** 14:26
I think I brought this up a while ago too haha


### 2021-06-13

**sky.cactus** 04:20
Need an EIPs repository admin (<@!187490121698770945> maybe?) to ban someone who is spamming the repository.

**sky.cactus** 04:21
Normally I report them and GitHub deletes their account, but this person decided to cough up the $5 for an account and so GitHub isn't banning them despite them continuing to spam.

**sky.cactus** 04:21
<https://github.com/ethereum/EIPs/pull/3609> is latest bit of spam, but they have been spamming the repo for about a week.

**sky.cactus** 04:21
(I don't have rights to ban people from the repo)


### 2021-06-15

**anetteth** 09:51
I'm proposing to rework the ERCs approval process, I wrote down more on FEM forum. Comments are welcomed https://ethereum-magicians.org/t/rework-erc-process-from-eips/6488

**sky.cactus** 11:08
cc <@250259755484839957> maybe?  I don't know who has write access to the EIPs repository, but my inbox is filling with spam from this one user account.

**voith** 16:10
<@!689161464829050960> <@!543900561460822016> 
What is the reason behind using an auto generator for rendering files in `eth1.0-specs`? 
A few problem/concerns that I have:
- IIUC, our ultimate goal is to merge this into the `eth2.0-specs` repo . In `eth2.0-specs` repo markdown is manually written by the dev. This will cause compatibility  problems for formatting.
- There's no way I can organise the content in a meaningful way. I can't write table of contents in a nested way . 
- Whenever I desire to add custom formatting it's not possible. eg. I don't know how to add description for Constants declared in a file. eg. https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/weak-subjectivity.md#custom-types

**lightclient** 16:18
I think we prefer to generate the documentation from the code rather than the reverse (the way the eth2 specs does it). Formatting will be a bit more challenging than with the eth2 specs repo, but i expect everything else will be more pleasant (e.g. don't need to also maintain a markdown->python transpiler).

**lightclient** 16:18
With sphinx we should have complete control over how the generated documentation looks, it's just a matter of getting it setup

**voith** 16:29
And what do we do when we merge the two projects?
Have part generated by sphinx and part generated manually?

**lightclient** 16:31
i'm not sure how or when we'll merge the two repositories, but yes if we do merge them then we'll generate the execution level with sphinx and the eth2 markdown will be as-is

**voith** 16:32
Just curious: Has this discussion already taken place? And does everyone agree with this approach?

**lightclient** 16:33
<@!291925846556540928> what are your thoughts on us taking the code -> docs approach?

**lightclient** 16:34
imo, regardless of whether we eventually convert it to the markdown format or not - we have to start with the code so we can build and test the spec

**pipermerriam** 16:35
<@!543900561460822016> I think it's an easier question to ask if you had an example of the code inlining that you and I explored last week.

**voith** 16:38
> imo, regardless of whether we eventually convert it to the markdown format or not - we have to start with the code so we can build and test the spec
Fair enough. I can do with that. I won't care too much about generating a meaningful doc in that case.

**lightclient** 16:41
We basically have complete control and can pluck whatever we want from the code and use it however we like in the docs. For example, the rendered `Env` info (https://quilt.github.io/eth1.0-specs/autoapi/eth1spec/evm/index.html#environment) comes from the `Env` docstring https://github.com/quilt/eth1.0-specs/blob/pyspec/src/eth1spec/evm/__init__.py#L20

**lightclient** 16:41
that's a simple example, but we can also write plugins that interpret the docstrings however we want

**lightclient** 16:43
the overall file layout comes from: https://raw.githubusercontent.com/quilt/eth1.0-specs/pyspec/doc/_templates/autoapi/python/module.rst

**lightclient** 16:43
but we can tailor the layout files be more narrative rather than more documentation focused (sort of like the eth2 repo)

**voith** 16:59
<@!543900561460822016> Any idea how I could add description to constants/global attributes?

**djrtwo** 16:59
Im happy with our approach due to spec rendering as first class as well as any magic being hidden in setup.py (e.g. overriding functions and cache implementations)

For your current project, getting functionality is 10x more important than debating format. I think it'd be best to conform on a format in the long term if possible but if necessary we can delay that conversation for now.  Heh

The thing we'd first do on eth2 side is important the eth1 execution engine as a lib for end to end tests and experiments which means the projects can be rendered independently

But long term itd be cool to agree and have the projects maintained similarly

I also  acknowledge my bias. I like the way we do it because its the way we've done it. I havent spent much time debating the merits of different spec formats for years now and am happy give it more thought and discussion

**lightclient** 17:00
Sounds good, i also agree we shouldn't get too caught up in the format until things are more functional. Thanks for weighing in!

**samwilsn** 17:05
Place the docstring after the assignment:

```
SOME_CONSTANT = "foo"
"""
This is the docstring for SOME_CONSTANT
"""
```

**samwilsn** 17:10
From my somewhat limited understanding of sphinx, we get complete control over the generated documentation. If we want to go 100% manual, we can hand write every line of the docs in reStructuredText if we want to.

I've chosen to go with autoapi for this first pass,because, like <@!543900561460822016> has said, we want to prioritize getting a complete specification without bikeshedding too much on the documentation itself. The downside to autoapi is that we lose some control over the autogenerated pages.

**samwilsn** 17:11
That said, there are quite a few upsides to using sphinx+autoapi, like:

 - Auto-linking to types and functions.
 - Uniform look and feel.
 - Less chance of documentation getting out-of-sync with the code.
 - Uses traditional python tooling instead of custom markdown linkers.

**samwilsn** 17:14
I have a fairly strong preference for autogenerating the documentation from the code, but I'm open to being convinced otherwise 😄

**samwilsn** 17:14
My biggest complaint so far is that reStructuredText is _really_ foreign.

**voith** 17:27
My concern is that I don't want to over engineer when  we come across a case where some desired formatting is not handled by sphinx out of the box.
eg. I'm not sure how to auto inline/nest table of contents other than writing a decorator like `depends_on`
I don't want to ever inspect the AST just to generate a doc. 

Anyway, I will leave this conversation here as other suggested that getting a working is far more important than generating the doc

**samwilsn** 17:28
Where are you looking to put a table of contents, and what would the sections be?

**voith** 17:29
here's an eg og table of contents in the eth2.0 repo: https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/fork-choice.md#table-of-contents

**samwilsn** 17:30
That already is autogenerated, no?
[attachment: unknown.png]

**voith** 17:31
Eg for validating headers I have a couple of related methods: 
- verify header:
     - validate_gas_limit
     - calculate_block_difficulty

**voith** 17:32
I don't see any nesting

**voith** 17:36
I can't see a way to group methods this way using a table. Also, how do you decide dependency? The only way I can think of doing this is by using a decorator: lets call it `related_to`

**samwilsn** 17:42
Dependency? Not sure I follow.

**samwilsn** 17:43
Ah, like you'd want to group several methods together by topic, but have them appear on the same HTML page?

**samwilsn** 17:45
<@!497280885645639691> was using a class with the `@classmethod` attribute to do that, but we went with just bare functions instead.

**samwilsn** 17:52
Unfortunately the templates for `@classmethod` would need some work, but I think we could use them to implement the kind of nesting you want.

Honestly, I'm not sure how much value dividing things into subsections like that really brings.

Could try playing with the `.. contents::` directive, and see what it outputs too: https://docutils.sourceforge.io/docs/ref/rst/directives.html#table-of-contents

**voith** 17:52
> Dependency? Not sure I follow.
Since all methods are separate, there needs to be a way to tell sphinx that  some methods need to be grouped together.

**samwilsn** 17:59
Give me a few minutes to render an example. (Was trying to do it quickly, but I may as well do the whole thing and take a screenshot)

**voith** 18:01
<@!689161464829050960> Appreciate it! But Let's put our efforts on getting a working version first. We can change the formatting later.

**voith** 18:03
The only reason I was asking was because I was trying to replicate the  `eth2.0-spec`  formatting.

**samwilsn** 18:07
Trust me, I'm way more useful on the tooling side than the specification side 😉

**voith** 18:10
As you wish. I was just making sure that I don't waste your time.

**samwilsn** 21:55
I put up a PR that makes the sphinx documentation look more like the eth2.0-specs format.
[attachment: WithMinorTemplateFixes.png]

**samwilsn** 21:58
And here's what we can do if we sacrifice a little bit of automation: https://samwilsn.github.io/eth1.0-specs/autoapi/eth1spec/fork_choice/index.html

**samwilsn** 22:08
(I did that latter version pretty quickly and it has some glitches ^^;;)


### 2021-06-16

**poojaranjan** 10:30
EIPIP Meeting 35 Agenda

**poojaranjan** 10:31
https://github.com/ethereum-cat-herders/EIPIP/issues/72

**poojaranjan** 14:31
EIPIP meeting in 30 mins

**poojaranjan** 14:31
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues

Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**jemenger** 23:23
<@!301186049323958275> I will take a look! Thanks for bringing it to my attention


### 2021-06-17

**sky.cactus** 07:11
I forgot to bring it up in the meeting, but we really should make a decision on https://github.com/ethereum/EIPs/pull/3550

**sky.cactus** 07:12
I'm on the fence these days.  On the one hand, I dislike any EIP talking about legal stuff at all.  On the other hand, I don't think EIP editors should be in charge of deciding what legal related statements are correct/incorrect or even what is considered a "legal claim" or reference.

**sky.cactus** 07:13
I think the question we should ask is, "would we merge a PR that had an incorrect legal/trademark claim?"  If the answer is yes, because editors don't review EIPs for accuracy, then we should merge this.

**sky.cactus** 07:14
If the answer is no, then we need to figure out what criteria we are using to decide whether a claim in an EIP is true or whether a claim is one that shouldn't be included in any EIP.

**timbeiko** 12:57
I just pinged the EF legal team again, but I think it may be worth assuming they will not want to publicly comment now? I don't have any better view into it, sorry

**timbeiko** 12:59
So, I'm mildly against moving to Last Call with unsubstantiated legal claims. IMO it's fine to have as a draft, but if it is "Final" then you want to be sure the content is accurate. I feel like it should probably fall on the champion, and not EIP editors, though, to figure out a way to get resolution there.

**sky.cactus** 12:59
The champion says it is accurate.  😄

**timbeiko** 12:59
I think in this case that's kind of impossible?

**timbeiko** 13:00
Like, they need to devise the intention of EF legal (who own the trademark)

**timbeiko** 13:00
It's different from, say, math, where anyone can replicate the work.

**sky.cactus** 13:01
To be fair to the author, they just say "you may need to read details about the trademark".

**timbeiko** 13:02
Ok maybe I need to read the EIP again

**timbeiko** 13:02
the thing that bugged me last time was insisting people use "Ethreum TM"

**timbeiko** 13:02
which is clearly not true in practice

**timbeiko** 13:02
Merge call now, but I can look after 🙂

**sky.cactus** 13:04
Though, I think the specific claims I care less about and I'm more interested in setting a proper precedence.  Should editors be blocking EIPs that have "wrong" content of any kind?  Should we allow people to push EIPs through the process that are clear, but incorrect?

**sky.cactus** 13:04
The alternative I worry could lead to a lot of work for editors.

**timbeiko** 13:38
Ok so I just re-read and I think he's wrong 🙂

**timbeiko** 13:38
Will leave a comment on the discussion-to link

**timbeiko** 13:38
No answer on your meta question, though, <@!301186049323958275>

**timbeiko** 13:43
https://github.com/ethereum/EIPs/issues/2228#issuecomment-863251322


### 2021-06-18

**gcolvin** 11:37
> Should editors be blocking EIPs that have "wrong" content of any kind?
We are not lawyers.  Let alone lawyers versed in international IP law.

**lightclient** 18:24
greeter bot is broken for some reason: https://github.com/ethereum/EIPs/pull/3618


### 2021-06-19

**sky.cactus** 05:09
Did you figure it out?

**lightclient** 05:11
i didn’t

**lightclient** 05:12
maybe i miss understand but i don’t think the greeter bot should fail on a user’s first PR, just comment on it

**sky.cactus** 05:40
It shouldn't.  Usually closing and opening the issue fixes it when it does.

**sky.cactus** 05:40
Just some bug that we need to figure out probably.

**lightclient** 14:33
yep opening and closing did fix


### 2021-06-21

**timbeiko** 16:30
<@!301186049323958275> re: the trademark note in EIP 2228, the author has changed the phrasing to be less prescriptive. IMO at this point it's good to merge as it just points to the relevant trademark number and webpage. https://github.com/ethereum/EIPs/issues/2228#issuecomment-865177159


### 2021-06-24

**brent.allsop** 21:19
https://github.com/ethereum-cat-herders/EIPIP/pull/76


### 2021-06-29

**poojaranjan** 20:44
EIPIP Meeting 36 (Wednesday, June 30, 2021, at 15:00 UTC)

**poojaranjan** 20:44
Agenda - https://github.com/ethereum-cat-herders/EIPIP/issues/75


### 2021-06-30

**poojaranjan** 14:30
EIPIP meeting in 30 mins

**poojaranjan** 14:53
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


Meeting ID: 823 5701 6731
Passcode: 885372


### 2021-07-06

**brent.allsop** 21:38
I’m finally carving out some time to work on the EIP Single Source of Truth stuff:
https://docs.google.com/document/d/1hUpMQh9gA5z3WSDvXKqU_CS6g3Y0hugJZHDYQdKxot8/edit

One of the proposed items was:
“Remove the meta EIP information from the eips repository
Move the data in EIP 1 to a page on eips.ethereum.org”
This idea originated with <@!301186049323958275>, but it is my understanding that we agreed we were not going to do this?
So I’m going to remove this from the Proposal list, unless anyone disagrees.


### 2021-07-07

**andrewschreiber** 23:11
EIP-2981 is trying to transition from 'Review' to 'Last Call' but needs an editor to review. This is the royalty standard for NFTs, essential for making sure artists are fairly paid for their work. https://github.com/ethereum/EIPs/pull/3635


### 2021-07-13

**poojaranjan** 15:26
EIPIP Meeting 37 Agenda 
Wednesday, July 14, 2021, at 15:00 UTC (~23.5 hrs)
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/78


### 2021-07-14

**poojaranjan** 14:00
(Meeting in ~1 hr. )

**poojaranjan** 14:45
EIPIP meeting in 15 mins
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2021-07-15

**tqpcharlie** 18:08
I might just be dumb, but shouldn't https://eips.ethereum.org/EIPS/eip-2228 move to Final because the Last Call review period ended?

**sky.cactus** 18:20
The author needs to submit a PR to do it.

**tqpcharlie** 18:22
ah

**tqpcharlie** 18:22
ok


### 2021-07-24

**_kingjames_** 17:39
Can we get approval and merge for https://github.com/ethereum/EIPs/pull/3671 thanks

**lightclient** 17:47
done


### 2021-07-27

**sky.cactus** 08:04
Why do these two pages not match?
<https://github.com/ethereum/EIPs/blob/master/EIPS/eip-1.md#linking-to-other-eips>
> you would link to this EIP with [EIP-1](./eip-1.md).
<https://eips.ethereum.org/EIPS/eip-1#linking-to-other-eips>
> you would link to this EIP with [EIP-1](/EIPS/eip-1).

**sky.cactus** 08:05
Maybe something about the renderer is doing a find and replace, which is catching that link and rewriting it?


### 2021-07-28

**poojaranjan** 10:53
EIPIP meeting 38
Date & Time: July 28, 2021 at 1500 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/79

**poojaranjan** 10:53
(~4 hrs.)

**poojaranjan** 14:31
(meeting in 30 mins)

**poojaranjan** 14:31
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


Meeting ID: 823 5701 6731
Passcode: 885372


### 2021-07-30

**sky.cactus** 12:14
<@425279588009246720> Can you ping me when you are ready for review on #3690 (EOF with jumpdest table)?  I don't get notification I think when a PR moves out of draft.

**axic3354** 12:15
Sure, hopefully it will be later today, but it may be next week.  Also looking forward to next week, so we can finally trim down 3540 significantly once the prefix is known after the hard fork.


### 2021-08-04

**axic3354** 13:44
ping ^^

**sky.cactus** 13:45
Super busy today/tomorrow, it is on my list now though.  Thanks!


### 2021-08-06

**sky.cactus** 12:45
This is still in Draft, is that intentional?

**sky.cactus** 12:45
Oh, it is probably to prevent it from auto-merging eh?

**axic3354** 12:46
I wasnt sure it was fixed.

**sky.cactus** 12:46
It may not be.

**axic3354** 12:47
And you know didn't wanted to slip under the radar again 😅

**axic3354** 13:00
btw I see the final state was merged for 3541, I wanted to slightly adjust the title given so many were confused, if you'll argue against that change due to final, I'll not push a PR, so asking you <@!301186049323958275> here first? 🙂

**sky.cactus** 13:16
I'm fine with non-normative changes to final EIPs, especially ones that help clarify things.

**sky.cactus** 13:16
I have made similar changes to stuff like EIP-155 back in the day (after it was final).


### 2021-08-11

**poojaranjan** 03:05
EIPIP meeting 39
Date & Time: Aug 11, 2021 at 15:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/82

**poojaranjan** 13:59
(Meeting starting in 1 hr. )

**poojaranjan** 14:54
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


Meeting ID: 823 5701 6731
Passcode: 885372

**lightclient** 14:59
i’ll be ~3 min late

**sky.cactus** 15:30
<@425279588009246720> Everyone in EIP call is fine with your PR to change simple summary to description.  Let me know when you get the simple summary removed from template and EIP-1 and we can get that merged.

**axic3354** 15:56
I did it ~2hrs ago and pinged you for review. It still has the change to 2718.

**axic3354** 16:11
And also 🍰 🍰 🍰 , we are about to forget the debate about simple summary 🙂


### 2021-08-13

**axic3354** 18:06
<@!301186049323958275> can we get some merge button magic on the EIP repo?

**sky.cactus** 20:06
It is on my todo list.  I often "catch up" with my backlog on the weekends because everyone else stops working.

**sky.cactus** 20:06
This weekend is a bit busier for me than usual, but I *hope* to work through my 80 email backlog.

**axic3354** 20:25
It is just two PRs which are *obviously* more important than the others 😅

**axic3354** 20:25
Sounds good, will probably respond on the `description:` PR on the weekend if there's anything.

**gcolvin** 21:01
I worked through about 600 yesterday.  (And unsubscribed to a lot of them.)  No sympathy 😉


### 2021-08-16

**axic3354** 12:05
<@!301186049323958275> can we by any chance sort out #3706 now?

**sky.cactus** 13:32
Your latest suggestion works for me.

**sky.cactus** 13:33
Tentatively approved it.  If you update with your latest suggestion and then unmark as draft we can get it merged.

**axic3354** 13:40
Pushed, have a look.

**axic3354** 13:41
Also synced up the explainer of the abstract between EIP-1 and the template.

**axic3354** 13:42
But it seems other sections are not in sync, so one should review those later.


### 2021-08-17

**sky.cactus** 02:45
Ugh.

**sky.cactus** 02:45
Travis complains about "unknown preamble field".

**sky.cactus** 02:45
I don't know where the Travis code lives.

**sky.cactus** 02:48
Something called `eipv`, appears to be Rust?

**sky.cactus** 02:48
<@104006934562107392> or <@543900561460822016> do you know where that tool lives?

**sky.cactus** 02:50
I don't know how to track down provenance of a Rust cargo package.  Name is `eipv` in what appears to be the global Rust dependency management namespace.

**sky.cactus** 02:51
There is this, but it is Ruby and doesn't appear to have the error we are looking for: <https://github.com/ethereum/eip_validator>  I think it is perhaps some old code?

**sky.cactus** 02:55
Hmm, did we never move it out of <@543900561460822016>'s personal repo?  If not, then I think we just need to add a line here: <https://github.com/lightclient/eipv/blob/master/src/eip.rs#L24-L39>

**sky.cactus** 02:57
<https://github.com/lightclient/eipv/pull/28> in case that is in fact the right place.

**lightclient** 03:02
ah yes, that’s true i need to add it to the validator

**sky.cactus** 03:31
Once the validator is updated, do we have to do anything or will it auto-build and the next CI run will use latest?

**sky.cactus** 04:01
<@543900561460822016> Do you know if EIP-2535 (Diamonds, Multi-Facet Proxy) went into Last Call about like it is, or did it change significantly since entering last call?

**sky.cactus** 04:02
I'm surprised that it made it to Last Call in its current state, but maybe you are handling ERCs very different from how I previously handled them or how Core EIPs are handled?

**axic3354** 08:51
Need to update the eipv version in `.travis.yml`, I can do that in the PR once eipv is released.

**axic3354** 08:52
btw do we still need the old automerge bot?

**sky.cactus** 08:54
No.  It was disabled/removed wasn't it?

**axic3354** 08:54
It wasn't, it is in limbo.

**axic3354** 08:58
Hence it can be seen sometimes commenting. Here's a PR to remove it https://github.com/ethereum/EIPs/pull/3735

**axic3354** 10:00
Another one to consider: https://github.com/ethereum/EIPs/pull/2920#issuecomment-900160463

**sky.cactus** 10:03
I would like to give <@191378736254287874> a chance to comment now that the PR has changed significantly from original, but if we don't hear from them in a day or two I'll merge (or if they approve before then).

**brent.allsop** 14:33
https://github.com/ethereum-cat-herders/EIPIP/pull/84

**lightclient** 16:52
merged, cut a new release, and created a PR to update `eipv` in the `eips` repo: https://github.com/ethereum/EIPs/pull/3736


### 2021-08-18

**hudsonjameson** 01:08
Thanks for pinging, left a comment. I'm cool with them being removed.

**clearlight1596** 20:35
Hello

**clearlight1596** 20:36
I am going to create new ERC protocol.

**clearlight1596** 20:36
It would be called ERC25.

**clearlight1596** 20:37
What should i do to implement new ERC protocol on Ethereum network?

**jacknelson** 20:38
<:facepalm:479128981053112320>

**clearlight1596** 20:39
I want to know how ERC20 or ERC721 is implemented in go-ethereum core code.

**jacknelson** 20:40
erc20 is a standard

**clearlight1596** 20:41
Could you pls explain more?

**jacknelson** 20:41
this isnt the channel for that

**jacknelson** 20:42
do you have a reason that you want to do this

**jacknelson** 20:42
or is there really a need

**jacknelson** 20:42
https://eips.ethereum.org/EIPS/eip-1

**jacknelson** 20:43
no i dont want to explain this to you

**jacknelson** 20:43
i am just stating that this is the wrong channel

**clearlight1596** 20:44
So what question can i do in this channel?

**jacknelson** 20:45
well its kinda related but your questions are too general

**trent_vanepps** 21:32
please don't ask the same question in multiple channels

**jacknelson** 21:32
thank you


### 2021-08-19

**sky.cactus** 01:49
You don't get to pick the number.

**clearlight1596** 02:14
could you explain what you mean

**sky.cactus** 02:15
EIP numbers are assigned at the time the EIP is created.  Essentially, the number is random (or should be treated as such).

**sky.cactus** 02:16
If you create an EIP for a new standard, it may be EIP-4573 or something.  If it is an ERC (a subset of EIPs) then it will also be ERC-4573.

**clearlight1596** 02:18
May i ask some question?

**sky.cactus** 02:19
If it is related to EIP authoring, then https://discord.gg/Rdcg5zGh is a better place to ask.


### 2021-08-20

**sky.cactus** 14:55
Can I get an approval <@543900561460822016> https://github.com/ethereum/EIPs/pull/3751

**axic3354** 14:55
Oh come on... https://github.com/ethereum/EIPs/pull/3750 🙂

**sky.cactus** 14:56
One change per PR.  😄

**sky.cactus** 15:11
<@425279588009246720> Unfortunately the bot auto-merged mine.  I was going to cancel it but I got distracted and the bot beat me.

**axic3354** 15:12
Convenient, right? 🙂

**axic3354** 15:12
Unfortunately the bot didn't notice you made an omission 🤓

**sky.cactus** 15:14
Ah, you are right.

**sky.cactus** 15:38
Huh, why did this auto-merge?  https://github.com/ethereum/EIPs/pull/3750

**lightclient** 15:38
it was approved

**sky.cactus** 15:38
I don't remember seeing a fix to editor approvals would merge status changes.

**axic3354** 15:39
Why was 3751 auto-merged then?

**lightclient** 15:39
i thought that always worked, it was blocked because it was modifying two files

**sky.cactus** 15:39
Also a good question (though more acceptable given it was to Withdrawn which doesn't require any approvals).

**sky.cactus** 15:39
I have a feature request open to add that feature.


### 2021-08-21

**sky.cactus** 06:39
Can we give <@543900561460822016> the power to override the merge rules and do a force merge in the EIPs repository?


### 2021-08-23

**gcolvin** 05:48
Please, yes.

**madeof_tin7509** 12:44
I used to tag hudson for this stuff. Anyone know who the new person would be for it?

**trent_vanepps** 14:33
i think <@!552133098075193354> has access here

**timbeiko** 14:35
Nope, but I can ask for it. I'm not sure who would need to set it up? A repo admin? cc: <@!250259755484839957>

**evgeniy05545** 19:52
Hi <@!848872867596730369> . I am interested in your project Please give me more details

**clearlight1596** 19:53
Thanks for your reply

**evgeniy05545** 19:54
First, what does exactly mean 10kb data?

**clearlight1596** 19:56
When i create smart contract, I want to allocate 10kb data to each users.

**clearlight1596** 19:56
But when i use ERC20, it is not allowed to store 10kb size

**evgeniy05545** 19:58
so your mean is that if you have at least 30k users in your smart contract, your allocation size would be 30k * 10kb = 300Mb

**evgeniy05545** 19:58
<@!848872867596730369> right?

**clearlight1596** 19:59
yes

**evgeniy05545** 20:00
<@!848872867596730369>  haha, you are going to use Ethereum as you business database? This is not allowed in Ethereum. Btw do you know how much the size of one block is ?

**clearlight1596** 20:01
I don't know

**evgeniy05545** 20:01
Currently, the average Ethereum block size is anywhere between 20 to 30 kb in size.

**evgeniy05545** 20:02
To do your project, you must create new Blockchain network of yours not on Ethereum.

**jacknelson** 20:02
lol

**clearlight1596** 20:02
You are right, I have to create own private eth network.

**clearlight1596** 20:03
So, do i have to change go-ethereum core code?

**jacknelson** 20:03
this is not something we will help with

**jacknelson** 20:03
as you would need to make a whole new coin

**evgeniy05545** 20:03
yes

**jacknelson** 20:03
also other coins do the same lol

**jacknelson** 20:04
if you want to continue this do it in dm's lol

**clearlight1596** 20:04
could you explain about this sentence?

**jacknelson** 20:05
don't continue the discussion in this server as it is not relevant to eth.

**evgeniy05545** 20:09
<@!848872867596730369> this channel is not for you. I think you don't have any idea of this. If you want to create your new blockchain from Ethereum code that uses smart contract you have to understand the architecture of Ehtereum with the smart contract including RPC call. I think RPC call itself has a limit of size. I mean this will be difficult. According to my experience, it will take almost around 8 months to overcome it with 5 super devs.   lol

**clearlight1596** 20:16
I thought this is one kind of EIP so that I am trying to discuss in this channel.

**sky.cactus** 20:19
Ethereum (and blockchains in general) is not good at storing large amounts of data.

**sky.cactus** 20:20
In fact, they are arguably one of the least efficient data storage systems and storing data on Ethereum should be avoided whenever possible.

**clearlight1596** 20:23
<@!301186049323958275>  <@!102543970525011968> <@!846871120765255691> <@!543900561460822016>  I understood what you are saying.
One last question.
If i want to make new blockchain to implement this idea, how long will it take to develop it by a top developer as you?

**lightclient** 20:26
i think micah's fee is pretty high, so i would worry first on acquiring the capital to pay him

**clearlight1596** 20:26
<@!543900561460822016> hh, don't worry about it.

**jacknelson** 20:28
75$ an hour minimum idk how long lol

**sky.cactus** 20:30
All censorship resistant blockchains are bad at storing state.  If you are okay with censorable, then you can just build a public centralized journaling DB with signed transactions.  I would estimate a strong team of 4 could build a prototype in a couple months, and a production thing in a year or two.

**jacknelson** 20:30
the big question is why?

**sky.cactus** 20:30
If you don't care about it actually working for more than 6 months you can do what everyone else does and YOLO with an Ethereum fork and a bunch of constants bumped super high.

**jacknelson** 20:31
that would work perfectly fine 100% no lie

**jacknelson** 20:32
😉

**clearlight1596** 20:34
OK. I will discuss it with my CEO and CTO and back to <@!102543970525011968> <@!301186049323958275> . thank you for everything. I hope if you can decrease development time asap. no matter the hourly rate is.

**jacknelson** 20:35
fast not good lol

**sky.cactus** 20:35
As lightclient indicated, you probably can't afford be because I work for free. 😆

**jacknelson** 20:36
lol

**sky.cactus** 20:36
Which means either you pay me enough to betray my principals, or you build something interesting enough to get me to work on it for free.  The former is insanely expensive, the latter requires doing something world changing.

**jacknelson** 20:38
i doubt either will happen lol

**evgeniy05545** 20:40
https://tenor.com/view/bunnies-what-confused-meh-gif-13712192


### 2021-08-24

**narkain** 08:58
pfft, point me to a credible dev around that number and I would jump for joy. lol

**kopachke** 14:02
Anyone with both business and EIP understanding here? I am reading Lyn Aldens report and don't quite get why is EIP1559 similar to share buybacks? Here is the excerpt:

**kopachke** 14:02
"I treat Ethereum like an equity rather than money, since it had an initial coin offering, and has long-term roadmaps and marketing budgets, as well as two key organizations involved with its development. In that sense, the introduction of EIP 1559 is as though the Ethereum network is doing a significant share buyback program now, which should boost the per-token price".

**kopachke** 14:04
How I interpret this is that 1559 reduces supply of ETH as a company would do the same with buybacks of shares.

**sky.cactus** 14:17
Redirect to fee-market

**jacknelson** 20:15
minimum for something easy lol


### 2021-08-25

**poojaranjan** 02:59
EIPIP Meeting 40 
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/83

**narkain** 06:37
agreed, but still. finding anyone of actual knowledge and skill is hard.

**poojaranjan** 14:36
starting in 25 mins Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**jacknelson** 19:13
i agree


### 2021-08-26

**void.xyz** 05:46
https://tenor.com/view/robert-downey-jr-face-palm-iron-man-rdj-why-gif-10994785

**void.xyz** 05:46
Me reading the current discourse in the EIP channel

**lightclient** 13:40
me reading all the erc proposals


### 2021-08-27

**gcolvin** 14:09
I don't I know where that channel is.


### 2021-08-28

**enriavil1** 10:48
Hello I have learned Solidity recently, and I am looking to contribute to ethereum. I would appreciate some guidance.


### 2021-08-29

**yperbasis** 15:03
Since EIP-3607 is already merged into geth (which is the de facto standard), can we promote its status to at least "Review"?


### 2021-08-30

**sky.cactus** 06:12
Is anyone opposed to removing the `created` field from EIP metadata?

**sky.cactus** 06:12
It is redundant with git history.

**abcoathup** 10:46
Is there a good way to work out when EIPs get merged for the first time as draft EIPs?  
Currently most EIPs get manually included in Week in Ethereum News when the PR is created (unless it is a draft PR)

**sky.cactus** 10:48
Do you mean merged as drafts?

**gcolvin** 13:54
It is helpful in seeing at a glance just how very old some EIPs are 😉

**sky.cactus** 13:55
The number gives you a relative sense of age.

**sky.cactus** 13:56
How old a standard is shouldn't matter much though.  The TCP standard is still super useful today, even though it is much older than some newer standards (for example).

**gcolvin** 13:59
Note the winking smiley.

**wschwab** 15:19
Would an EIP around JSON metadata for NFTs be an ERC or Informational in your opinions?
On the one hand, it sounds ERC-like, and both EIP-721 and EIP-1155 have sections for JSON metadata, but on the other the JSON metadata itself is not (generally) stored on-chain, so that made me think maybe it's informational just by virtue of not really pertaining to a contract standard or anything else strictly on-chain.

**sky.cactus** 15:28
I hate informational.  So my vote is ERC.


### 2021-08-31

**zemse** 10:44
Hi! Recently I have created a PR (https://github.com/ethereum/EIPs/pull/3773).
Can any available editors review it please?

**abcoathup** 11:10
Any suggestions on how to get notified/see when EIP PRs are merged for new draft EIPs?

**sky.cactus** 11:18
<@642887713246150666> ☝️

**sky.cactus** 11:18
Related to your newsletter I think.

**poojaranjan** 11:23
This should provide a monthly update of EIPs moving to different statuses - https://hackmd.io/@poojaranjan/EthereumImprovementProposalsInsight/https%3A%2F%2Fhackmd.io%2F%40poojaranjan%2FEIPsInsightAugust2021

**poojaranjan** 11:25
The fastest way to get notified is to subscribe to https://github.com/ethereum/EIPs/pulls but then you'll get notification of all PRs.

**abcoathup** 22:40
Thanks, that isn't going to meet my needs as I need it weekly, I will keep checking PRs manually


### 2021-09-01

**joshuaisbuilding** 12:20
Hey! ethereum.org has a PR up for a new Ethereum Governance page - would appreciate some feedback if anyone has the time 🙏 https://github.com/ethereum/ethereum-org-website/pull/3769

**trent_vanepps** 15:19
wasn't there an RSS feed at one point?

**lightclient** 15:51
<@!420951281910284289> still is

**abcoathup** 22:01
I thought it was only for last call
https://eips.ethereum.org/last-call.xml

**lightclient** 22:17
ah sorry, missed the earlier msgs


### 2021-09-02

**sky.cactus** 07:33
We could really use an "official" maintainer of the EIP Ruby code: <https://github.com/ethereum/EIPs/pull/3787>

**sky.cactus** 07:33
By "official" here I just mean someone that we generally trust to review code and ensure that things generally work and someone isn't injecting security vulnerabilities into the page.

**gcolvin** 15:57
>     - This PR requires review from one of [<@!301186049323958275>zoltu, <@!543900561460822016>, @arachnid, <@!256103085099712512>, @souptacular, <@!273808422753796097>, @nicksavers, @wanderer, @axic]

Did I get kicked off the list of editors?  Or did the bot get smart enough to not let me merge my own PRs?

**lightclient** 16:00
<@!683653554631868440> would need to ask <@!104006934562107392>, but i see that you are regularly tagged by the bot otherwise

**lightclient** 16:00
so my guess is that the bot is smart enough to no allow you to merge your own PRs 🙂

**gcolvin** 16:00
OK, thanks.

**gcolvin** 16:03
And while I have your attention -- https://github.com/ethereum/EIPs/pull/3789

**sky.cactus** 16:35
There was *also* some discussion about cleaning up the editor list, though from the rest of the names on that list I don't think that is the cause.

**alita85** 16:54
yea that's in progress!

**alita85** 16:55
can add you <@!683653554631868440> but also you shouldn't be able to merge your own PRs that require editor approval

**alita85** 16:55
that's a feature so that editors need review from other editors

**gregthegreek** 17:24
I used to be a ruby junkie if you need help still

**gregthegreek** 17:25
i thought it was the greatest until i discovered nodejs 😏

**sky.cactus** 17:25
You mean until TypeScript... right?  Right?

**gregthegreek** 17:40
<@!301186049323958275> Gemfile changes look fine, and the added dependencies are due to Nokogiri changing the way it manages its dependencies.

**sky.cactus** 17:55
Do you have a desire to help with the Ruby side of things long term?  We don't need to touch it often, but it would be nice to have someone to deal with PRs like this and the GitHub security alert stuff.

**gregthegreek** 17:59
Don’t mind, if someone can walk me through the current setup quickly I’m good with that

**sky.cactus** 19:10
This is exactly the problem, I don't think anyone who is around knows the setup.   😬

**gregthegreek** 19:15
Hahahaha ok. I’ll investigate it

**gregthegreek** 19:15
I’ll document the flow


### 2021-09-03

**sky.cactus** 12:02
Since this is final, would like to get another set of eyes on it: https://github.com/ethereum/EIPs/pull/3790

**sky.cactus** 12:06
Can I get another editor eyes on this?  Non-normative change to a final EIP.  I think it is fine, but I would like a bit more due diligence for final changes.  <https://github.com/ethereum/EIPs/pull/3790>

**axic3354** 14:01
Approved 🙂

**poojaranjan** 15:40
I'd be curious to know the next status for  EIP-2464 & EIP-2364. Can this be moved to "Last Call" or "Final"?

**poojaranjan** 15:53
I am fine moving along the process to start with "Review".  Just want to be sure that <@!194432762315407360> comment/suggestion is responded before making any pull request. Thoughts?

**.fjl** 16:01
Anything is OK for me, really

**sky.cactus** 16:21
My recommendation is to move it to Review, wait like 24 hours, then move it to Last Call.  Then you would still be "following the process" and I won't have to fight with anyone later who says "but Felix didn't have to go to Review!", but we can still blaze through this process quickly.

**sky.cactus** 16:22
I doubt anyone will say anything during Review or Last Call other than editorial feedback, since this is already in production.

**poojaranjan** 16:24
sounds good!

**sky.cactus** 16:25
Will require Peter approving both PRs, or adding Pooja as an editor.  🙂

**poojaranjan** 16:28
I have created a Pull Request to change the status. Will wait for <@!206016661470314496> approval. https://github.com/ethereum/EIPs/pull/3791

**gregthegreek** 17:31
<@!301186049323958275> spent the last bit reading over the ruby related stuff. Got a good grip on it, one suggestion I have would be to relocate all the jekyll related files (basically .html, _config.yml, gemfile, etc...) into their own dedicated folder for readability and just separation of concerns. That would also make it super easy for a bot to tag the relevant people if they need to review changes to the ruby related code.

**gregthegreek** 17:33
I can open a pr to clean that up if theres some rough consensus around that, its relatively trivial

**sky.cactus** 17:35
Fine with me.  Maybe <@642887713246150666> has opinions.

**poojaranjan** 17:47
Fine with me too. I'll follow the lead 🙂

**gregthegreek** 17:55
wicked!

**gregthegreek** 17:56
ill look into it this weekend

**axic3354** 17:59
What is broken with jekyll/ruby?

**sky.cactus** 18:02
I forget what triggered all of this, I think GitHub dependabot posted a security issue PR and no one knows how to evaluate it.

**axic3354** 18:13
It is easy: as long as rendering is intact, it is fine. In most cases Ruby just crashes if there's an issue.

**axic3354** 18:14
What I used to do is compare the generated `_site` folder.

**sky.cactus** 18:14
I don't know how to even render the site.

**axic3354** 18:16
It is in the readme 😅

**sky.cactus** 18:16
I aint got no time to read the EIPs readme.  😛

**axic3354** 18:19
Ok it seems it got removed and iy only lists the serve option (which builds and runs an http server), but building works the same way: `bundle exec jekyll build`


### 2021-09-05

**sky.cactus** 03:17
<@104006934562107392> The stagnant bot doesn't appear to correctly list the authors in the first comment.

**sky.cactus** 03:17
Interestingly, it does appear to mention the author in the follow-up comment.

**sky.cactus** 03:17
Also, I don't think it is necessary to mention the editors on those, only the author.

**sky.cactus** 03:17
If the author doesn't respond, then it should be merged without them after some amount of time (we can do this manually or automatically).


### 2021-09-06

**gregthegreek** 09:24
<@!301186049323958275> based on our conversations on 3788, would it make sense to update the current one to reflect the new design (pre-compile) or withdraw and submit a new one?

**sky.cactus** 09:28
What stage of the process is the current EIP in?

**sky.cactus** 09:29
If it is in Draft, then I have no problem with you completely gutting and rewriting it.

**sky.cactus** 09:29
If it is in Last Call I would be pretty strongly against that.

**sky.cactus** 09:29
Review is kind of in-between.

**gcolvin** 10:25
What does this mean and how long can I expect to wait?  I've got two PRs in this state.
> Travis CI - Pull Request 
> Expected — Waiting for status to be reported

**gregthegreek** 12:20
> If it is in Draft, then I have no problem with you completely gutting and rewriting it.
Cool ya its still draft

**sky.cactus** 13:10
If you think it is stuck, try closing and re-opening.  Sometimes CI gets stuck and that is the first thing to try (turn it off and on again).

**gcolvin** 13:52
I decided to close the request, delete the branch, and start afresh.  Worked for one of them.  Will try for the other, thanks.

**alita85** 19:57
<@301186049323958275> sounds good but can you create an issue in the bot repo? I'm not available to do it right now so that I don't forget.


### 2021-09-08

**sky.cactus** 01:45
Well played <@543900561460822016>: <https://github.com/ethereum/ethereum-org-website/pull/3836#discussion_r703689835>


### 2021-09-12

**sky.cactus** 05:07
<@104006934562107392> Can we make it so moving to withdrawn or stagnant doesn't require editor approval *unless* the EIP is in Final already?

**sky.cactus** 05:08
It should just require author approval (stagnant) or author approval/submission (withdrawn).

**sky.cactus** 05:22
<@!425279588009246720> To save you from having to go through the flood of stagnant EIPs that you just got tagged on, the following have you as an author:
https://github.com/ethereum/EIPs/pull/3922/files
https://github.com/ethereum/EIPs/pull/3901/files
https://github.com/ethereum/EIPs/pull/3947/files
https://github.com/ethereum/EIPs/pull/3959/files
https://github.com/ethereum/EIPs/pull/3938/files
https://github.com/ethereum/EIPs/pull/3936/files
https://github.com/ethereum/EIPs/pull/3935/files
https://github.com/ethereum/EIPs/pull/3924/files

And this one has <@273808422753796097> as the author:
https://github.com/ethereum/EIPs/pull/3939/files


### 2021-09-14

**axic3354** 23:04
Thanks <@!301186049323958275>, I'll address these in the coming days. I meant to retire some of them, but many of them I'd like to keep alive, so will do some kind of a ping 😬


### 2021-09-15

**sky.cactus** 04:57
Just close the PRs for the ones you don't want to be stagnant, and approve the ones you do.  Would be good to take action on the non-stagnant ones as well.

**alita85** 13:56
I can also add functionality for not making PRs for closed ones as well

**alita85** 13:57
Or maybe it can recreate the PR in 6 months?

**alita85** 13:57
Because right now if you close it it'll create a new one in a week


### 2021-09-16

**sky.cactus** 04:28
Ideally it would wait some amount of time for progress and then recreate.  6 months maybe is a bit too long, if someone says "don't mark as withdrawn" and then proceeds to do nothing, we should prompt to withdraw again.

**sky.cactus** 04:28
1 week is a bit short, but if that is the "no work required" option I am fine with it.

**sky.cactus** 04:29
Assuming that we fix the bug where it opens a stagnant PR when there is already an open PR on the EIP.

**alita85** 05:38
Sure, it's very easy to change the frequency. Once a month for example


### 2021-09-19

**sky.cactus** 05:54
Another one from the latest batch of Stagnants for your <@!425279588009246720>:
<https://github.com/ethereum/EIPs/pull/4022>

**alita85** 11:20
<@301186049323958275> do you mind making issues in the eth-bot repo for future bugs? It can be tough to keep track of everything. So to assure it gets done it would be greatly appreciated.

**alita85** 11:24
Also, I implemented some cleanup logic so that's the reason for all the closed PRs. From now on the bot will close PRs with more than one file. Repeats (against the same file path). And it will not open new PRs for paths with PRs already open

**sky.cactus** 11:24
PRs with more than one file touched shouldn't be auto-closed.

**sky.cactus** 11:25
There are a number of legitimate reasons for such PRs, such as edits that add assets.

**alita85** 11:25
This is only for PRs created by the bit t

**sky.cactus** 11:25
Or PRs to the metadata.

**sky.cactus** 11:25
Ah, okay.

**alita85** 11:25
That's the reason for the labels after all

**sky.cactus** 11:42
<@104006934562107392> It appears the bot is double-posting.

**sky.cactus** 11:44
Oh, it appears it just closed a bunch and then opened new PRs for the same thing?

**sky.cactus** 11:53
<https://github.com/ethereum/EIPs/pull/4120> <@!425279588009246720> 
<https://github.com/ethereum/EIPs/pull/4123> <@543900561460822016> 
<https://github.com/ethereum/EIPs/pull/4132> <@!425279588009246720> 
<https://github.com/ethereum/EIPs/pull/4168> <@!425279588009246720> 
Some may be duplicates from earlier mentions, the bot went on a bit of a rampage and closed and then re-created a bunch of PRs.  😖  Figured since I was already doing the leg work of sifting through it all, I would let other editors know which EIPs they are tagged as an author on, rather than as an editor.

**sky.cactus** 11:59
<@194432762315407360> What are your feelings about continuing to use the EIP process for gossip protocol changes?  It seems that historically we haven't used the EIP process effectively/correctly, and we now have several EIPs that are wasting away in a non-final state long after they have been implemented across many clients.  Unlike many other parts of Ethereum, the gossip protocol actually has regularly updated/maintained documents that I think you are the champion of.

Do you think we should just stop trying to use the EIP process for gossip changes and instead use the docs for change control?

**sky.cactus** 12:00
I'm bringing this up because https://eips.ethereum.org/EIPS/eip-2976 is still not final and I need to make a call on whether to move it to Last Call or Withdrawn, though there are a few EIPs in a similar state.

**sky.cactus** 12:35
<https://github.com/ethereum/EIPs/pull/4187>
<https://github.com/ethereum/EIPs/pull/4188>
Can I get another editor to review the above two PRs?  They are for fairly old EIPs of mine, so I'm sure are full of things I would normally block EIPs on, so now is your opportunity to get payback!

**.fjl** 15:49
Re. networking EIPs: I think there is value in at least announcing networking changes through EIPs. I think the process for core changes is too complicated for networking because the number of people involved in these topics is very small.

**sky.cactus** 22:35
The EIP process isn't designed to be used for announcements.  If the process doesn't fit, I think we just shouldn't use it.

**alita85** 22:59
yeah I was developing last night so that's why

**alita85** 23:00
it only closed / opened new ones though

**alita85** 23:00
but there were a couple repeats so I had the bot close until 1 at random


### 2021-09-20

**.fjl** 10:06
What I mean by 'announcing' is: in the past, we have used EIPs to communicate our ideas for changes to the wire protocols.

**.fjl** 10:06
We (geth team) were are always interested to receive comments about these protocols. But very few people actually discussed them.

**.fjl** 10:07
I still think we should just keeping doing this

**.fjl** 10:07
When we have some new idea, we will implement it and write an EIP about it. We will also keep reaching out to other client developers and ask them to implement the idea.

**.fjl** 10:08
But the formal process for EIPs is too complicated for this, in my opinion.

**sky.cactus** 11:22
This is at odds with your first statement I think and we need to figure out a path forward.  Either you use the EIP process, which means actually following it, or you setup a different process that you own and can mold to fit your needs better.  The current situation I think is the worst of both worlds people half use the EIP process but don't actually follow it, and that results in the EIP process not actually being followed or used at all so we have half finished EIPs floating around forever.

**sky.cactus** 11:23
My *personal* recommendation is for you to create and manage a process specific for networking changes.  The JSON-RPC stuff has recently been moved out of the EIP process so you won't be the first to break from it, and I think in general this can be a successful strategy.

**sky.cactus** 11:24
However, if you do prefer to use the EIP process then I think the way forward is to actually use/follow it fully rather than trying to force your own process through the EIP process (which doesn't seem to fit well).

**.fjl** 14:28
What bothers me about this is: EIP process is _the_ way to formally propose and track Ethereum changes. Networking is a big part of Ethereum, why should changes to networking be tracked off the EIP process?

**.fjl** 14:30
If the EIP process is not a good fit for this, then IMHO it's a failure of the process and the process needs to be changed. It's counterintuitive to say: the process is fixed, and anything it cannot capture well needs to be done another way.

**sky.cactus** 14:45
The answer to this is because the process isn't a good fit.  Processes should exist where they are useful, and if the EIP process is not *useful* for networking changes then we should find a process that *is* useful for networking changes.

**sky.cactus** 14:45
The EIP process works (for some definition of works) for consensus changes, and I don't think we should change a functional process in a way that may make it *less effective* for its primary target (consensus layer changes) just so something else can use the same process.

**sky.cactus** 14:47
Process solves problem A.
Process does not solve problem B.
Options:
1. Change process so it solves problem B, potentially causing it to do worse at solving A.
2. Develop new process to solve problem B.

**sky.cactus** 14:47
I favor (2) pretty strongly here.

**sky.cactus** 14:47
And this is part of the reason why JSON-RPC changes are no longer part of the process.


### 2021-09-22

**poojaranjan** 03:02
EIPIP Meeting 41 Agenda
Date and Time: Wednesday, Sep 22, 2021, at 15:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/85

**poojaranjan** 14:47
(Starting in 13 mins)

Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

Meeting ID: 823 5701 6731
Passcode: 885372


### 2021-09-23

**axic3354** 11:18
I don't want to rip up old wounds, but why can't withdrawn EIPs be revived?

And what point does it serve to wait for author's confirmation for stagnancy? It was supposed to be an automated process (without confirmation) as things can stay stagnant indefinitely, but only withdrawn by the author's request -- this was the whole argument <@!187490121698770945> made for the stagnant state. (I still think it the bot should just open a PR for withdrawn and let the author confirm or reject, or withdraw it after 1 months of no-response from the author **and** at the same time allow revival from withdrawn state.)

**sky.cactus** 11:35
> I don't want to rip up old wounds, but why can't withdrawn EIPs be revived?
They can be I believe.

**axic3354** 11:35
> Stagnant - Any EIP in DRAFT or REVIEW if inactive for a period of 6 months or greater is moved to STAGNANT. An EIP may be resurrected from this state by Authors or EIP Editors through moving it back to DRAFT.
> 
> EIP Authors are notified of any algorithmic change to the status of their EIP
> 
> Withdrawn - The EIP Author(s) have withdrawn the proposed EIP. **This state has finality and can no longer be resurrected using this EIP number. If the idea is pursued at later date it is considered a new proposal.**

**sky.cactus** 11:35
> And what point does it serve to wait for author's confirmation for stagnancy?
We give the author 2 weeks and then we automatically merge the PR if the author doesn't say anything.

**sky.cactus** 11:36
Huh, I don't know then.  😕

**axic3354** 11:36
I would set a bunch of things to withdrawn from my side, **if** it can be resurrected later.

**sky.cactus** 11:37
I *have* set a bunch of things to withdrawn because I thought it could be resurrected later.  😬

**sky.cactus** 11:37
Though, I also don't mind just creating a new EIP.  I never get attached to my numbers.

**axic3354** 11:37
It is not about the actual numbers, but the whole point this supposed to solve is reducing the number of useless EIPs. If you need to keep duplicating that is counter intuitive.

**sky.cactus** 11:38
Why not withdraw and then if you decide to resurrect just give a new number?

**sky.cactus** 11:39
You don't have to rewrite anything, just rename the EIP file in GitHub and change the status.

**axic3354** 11:39
Can't rename a file 🙂

**sky.cactus** 11:39
Why not?

**axic3354** 11:39
Because even in the archival proposal I think we should keep the headers intact, so it can be found. I know you strongly oppose having any kind of searchability, but even RFCs have that.

**sky.cactus** 11:40
Oh, you dislike losing the file changelog?

**axic3354** 11:41
No, I think once an EIP is merged, their number should be available on the site. If we go with the archival proposal, then the archived ones would have an archived status and only keep the headers and wouldn't be visible on the main listing, but would still be available via the direct URL.

**sky.cactus** 11:42
It is unclear to me why un-archiving with a new number would break that?

**axic3354** 11:43
Because the direct URL would break. You don't have anything at the old number anymore.

**sky.cactus** 11:43
Oh, the theory here is that people will have saved a link to the withdrawn/archived EIP somewhere off-site and that link will 404 once we rename/renumber the EIP?

**axic3354** 11:44
https://eips.ethereum.org/EIPS/eip-5555 will be 404 if you rename 5555 to 6666.

**axic3354** 11:44
Anyway I'll just merge the stagnant ones for a few of mine and that's it. Can't spend too much time on this 🙂

**sky.cactus** 11:45
So I'm generally against people putting any significant value (including linking with expectations of permanence) to non-final EIPs.  I consider mild disincentives to that behavior to be a net positive.

However, I also don't have a problem with authors being able to withdraw an EIP and then un-withdraw them later.

**sky.cactus** 11:46
I *think* the reason we might have done the withdraw is permanent thing is because we didn't want people re-using old numbers for new EIPs in order to get a low number (which has value to people, as it makes the EIP *appear* older than it is).

**axic3354** 11:46
You just really dislike any traceability and having stable URLs 🙂

**sky.cactus** 11:47
I just really dislike all goodness in the world and prefer chaos and suffering.

**axic3354** 11:47
Did this ever happen or are we making things worse for defending against something yet to happen? (Which is quite the opposite of most of the ethos of the EIP process.)

**sky.cactus** 11:48
We have had people on numerous occasions try to number squat.  I don't think we have seen this *specific* behavior because withdrawn EIPs weren't a thing previously.

**axic3354** 11:48
Number squatting is not solved by this 😦

**axic3354** 11:48
People keep doing that, opening/closing empty issues until it gets to the desired number.

**sky.cactus** 11:51
Correct, but it lets us know that there is demand for certain numbers and people will do bad things to get desirable numbers.  We have a suspicion that "lower is better" when it comes to EIP numbers (with weak anecdotal evidence for that).  Those combine to give us not unreasonable belief that if resurrection is allowed people will try to game it.

**sky.cactus** 11:51
I think if you are passionate about resurrection you could probably convince the editors.  I won't fight hard against you.

**sky.cactus** 11:51
And I doubt anyone else would either.

**axic3354** 11:51
They can easily "game" it by keeping it stagnant and just changing it whenever 🙂

**sky.cactus** 11:52
Maybe someone else (<@642887713246150666>?) remembers other reasons Withdrawn is considered terminal.

**poojaranjan** 13:24
> And what point does it serve to wait for author's confirmation for stagnancy? 
> It was supposed to be an automated process (without confirmation) as things can stay stagnant indefinitely, but only withdrawn by the author's request
Yes, as I remember, this was the general agreement. Ref EIPIP meeting 17 [notes](https://github.com/ethereum-cat-herders/EIPIP/blob/master/All%20EIPIP%20Meetings/Meeting%20017.md)

**poojaranjan** 13:25
[attachment: unknown.png]

**poojaranjan** 13:27
I think, I was advocating for "Withdrawn" to be a reason for deprecating an EIP and not a status, but at the time, I lost my battle and the decision was to make it a status.

**poojaranjan** 13:30
However, "Stagnant" replaced the earlier status"Abandoned", which allows to let the EIP rest for a while if the proposal is inactive. 
I think asking permission from the EIP author for moving it to stagnant, is actually a process of notifying that your proposal is inactive for over 6 months.

**poojaranjan** 13:34
I am not sure, if leaving a proposal in "Stagnant" forever is a good idea, so I think it should be deprecated at some point. As per the current process, withdrawn is the terminal stage of an EIP.

**poojaranjan** 13:40
If leaving a proposal in "Stagnant" indefinitely, is helpful to authors to hang on the EIP number and bring the EIP back to life at some point in the future, then the bot can be updated accordingly.

**sky.cactus** 13:54
<@642887713246150666> Do you remember why we decided to make it so you cannot "resurrect" a Withdrawn EIP though?  Even if we had deprecated EIPs, what is the reason for not allowing such EIPs to be resurrected at some point in the future?

**poojaranjan** 14:39
"Withdrawn" was proposed by <@!187490121698770945> . Not sure if he may had some thoughts.

**axic3354** 14:44
This was the competing proposal: https://github.com/ethereum/EIPs/issues/2941

But then we ended up with stagnant 🙂

**gcolvin** 19:50
Withdrawn would seem to indicated that the authors do not want the EIP to be implemented as specified.  If the authors want to bring a changed proposal forward again it's a fuzzy call whether the changes are so large as to demand a new EIP number.


### 2021-09-24

**sky.cactus** 01:11
I think most of the withdrawn EIPs are just because the author is not interested in pursuing at this time.  I know that is why I have a number of withdrawn EIPs.


### 2021-09-25

**axic3354** 10:49
While we were talking about the withdrawn status and rewritten EIPs, I see <@!683653554631868440> that you worked quite significantly on EIP-2315.

I wonder if it would actually be nicer to roll back 2315 to its version in Berlin, and start a new EIP with your new version?

My main reasoning is that 2315 was part of a hard fork and implementations of it exists, therefore this rewrite can cause significant confusion. You need to make it clear to the client devs that they need to start implementation from scratch and shouldn't rely on any of the existing code, otherwise you'll face a lot of potential consensus issues.


### 2021-09-26

**gcolvin** 00:15
I have no desire to spend my time restoring a pre-Berlin draft.  The changes to the present draft are all in answer to criticisms of the Berlin proposal.  (Not static and not offering enough safety, which I've fixed.  Mistaken claims about performance, which I've corrected.)  And a lot of the text remains the same.  So I see it as ongoing work on the same ideas, and suspect withdrawing it in favor of a new number now would only cause confusion.  But I see your point.

My inclination is to wait and see what comes of our discussions.  I can see pulling portions of EIP-2315 and EIP-3779 together, or splitting them apart.  @Arachnid's EIP-3336 andEIP- 3337 are out there, you have ideas about mapping procedures to EOF code sections, and so on.  So zero or more new EIPs might be the result, and the old ones withdrawn anyway.

**alita85** 05:29
heads up that the bot is mass merging stagnant PRs right now (they were open for more than 2 weeks)

**alita85** 05:29
it's kind of crazy, but keep in mind that this is growing pain

**sky.cactus** 05:58
<@104006934562107392> Unfortunately it appears that the bot didn't delete the branches for stagnant PRs that were closed, so now we have 250 branches that are just sitting there.  😖

**sky.cactus** 06:04
<@104006934562107392> Why did the bot close a large number of the stagnant PRs rather than merge them?

**alita85** 07:43
It merged them, no?

**alita85** 07:43
well it might have also closed a bunch as well

**alita85** 07:43
but I can also build in cleaning up branches etc 😖

**alita85** 07:46
also it's closing a few because they are no longer eligible for stagnation for whatever reason

**sky.cactus** 08:42
It closed a lot.  250 or so it seems?

**sky.cactus** 08:51
In fact, I think it might have closed more than it merged.

**sky.cactus** 08:52
Not quite, ~225 closed and ~350 merged.

**sky.cactus** 08:52
(based on the emails I received, which may be a completely wrong way of counting)

**alita85** 09:43
oh maybe that's in total?

**alita85** 09:43
yeah it's just because of growing pain stuff

**alita85** 09:43
it seems crazy, but it's just because we're opening a PR for every EIP

**alita85** 09:43
so a small mistake = 50 bad PRs that need to be closed

**alita85** 09:47
also just finishing coding the branch cleanup so the orphaned branches are going to be gone soon

**alita85** 09:48
this is pretty complex 😖

**alita85** 11:10
okay, so I have fixed up several bugs + cleaned up the branches. The reason for the spam was because I was developing the main ethereum/EIPs repo. I shouldn't have done this. I will be using a private fork moving forward. Thank you all for your patience.

**sky.cactus** 13:15
<@104006934562107392> Are we all done with the bot spam, or should we expect more?

**sky.cactus** 13:16
Once everything is settled, it would be nice to get a retrospective on what exactly happened and why we ended up opening => closing => opening => closing => opening PRs.

**alita85** 14:56
It's all done now. Yeah for sure.

Root Cause:
I was using the bot's key on my local machine. I did that because it's easier to develop on production. Also, it was a habit for me because I had done it previously a few times without issue. This time was different because I made a lot of changes, and so the bot wasn't working correctly for a while. 

I think it also stems from me thinking opening / closing is not a big deal. But I can understand why this would be annoying.

Action items:
- develop on a private fork


### 2021-09-27

**soldejen1** 10:27
Hi all, I have been reading several EIPs and noticed the references to other EIPs aren't anchor tags. Is that by design? If not, is it worth discussing adding those for a better user experience going forward and having a story to revisit prior releases and edit them?

**lightclient** 16:02
<@!204403053233700869>  per EIP-1 it's required to hyperlink to the eip the first time it's mentioned. I think we do an okay job of enforcing this, but sometimes things slip through and older EIPs may not respect this.

**axic3354** 17:57
<@!642887713246150666> regarding https://github.com/ethereum/EIPs/pull/4329 there's a very long standing debate https://github.com/ethereum/EIPs/issues/1121.

**sky.cactus** 18:04
If you want to go through and add links to all that are missing I would support such work.

**soldejen1** 18:12
I’m thinking of a commit lifecycle filter that would automatically convert the EIP mentions to anchor tags. What do folks think?

**soldejen1** 18:12
I see. Makes sense.

**sky.cactus** 18:13
What is a commit lifecycle filter?

**soldejen1** 18:14
Like a piece of code that runs to check if there are any mentions of EIP and replace them with the hyperlink at commit time

**sky.cactus** 18:16
Most editors use the GitHub interface, which means precommit hooks won't run.

**soldejen1** 18:17
Hmmm. I think there is some opportunity to have server side validators run but that may be too much work for something so small hahah

**sky.cactus** 18:18
Yeah, almost certainly not worth the maintenance effort.

**axic3354** 18:38
To be fair it is fairly simple, due to git history: `git checkout 491e7f5fe` gives you back the version from Berlin (the one you withdrew).

Did it here for convenience: https://github.com/ethereum/EIPs/pull/4331

**poojaranjan** 18:39
Ah! I see. Comments there makes it unclear to me, if people actually don't like this proposal getting into final or some changes needs to be done to make it even better.  I see Ricmoo talking about "backwards compatibility note", but as I understand it's up to the author to accept or reject suggestions. (I may be wrong though.)

**axic3354** 18:40
The main dispute was that people like the proposal, and would like it to be adopted, but the specification makes that not possible, because it stipulates which chain id has it turned on. Once it turns final, the EIP can't be changed to have it adopted by other chains -- at least that is the debate.

**axic3354** 18:43
At this point also there's a meta question: the format of it doesn't match the current requirements. On that note it cannot be finalised, however given the review period ran out way earlier, does that mean the rules at that time apply to it?

**poojaranjan** 18:43
The author has put into significant work and the proposal is in the Last Call for over a year and would be better to see it as a standard for Ethereum. Anything that we can do help move in the right direction will be helpful.

**poojaranjan** 18:44
> the format of it doesn't match the current requirements.

This is a bigger concern.

**axic3354** 18:44
Technically it won't be a standard for mainnet, because mainnet can only adopt it if the text is changed post-finalization 🙂

**axic3354** 18:45
As it stands currently, if moved to final, it will only ever be a standard for rootstock.

**poojaranjan** 18:45
Interesting!

**poojaranjan** 18:46
Would love to hear more thoughts on it. Any suggestions for adding a status to address such proposal(s)?

**axic3354** 18:46
It says `if a registered chain id is provided,`, but doesn't specify where this register lives and how to register it.

**axic3354** 18:47
And the implementation section (which is not a valid section anymore) hardcodes this decision of "registered".

**axic3354** 18:48
To summarise: the long standing debate for over 2 years has been about these meta questions. As far as I've seen ecosystem tooling people complained about this (ethers.js, hardhat), and their concerns were not addressed, so not sure if it will be adopted given that.

**axic3354** 18:49
Here's the thread from hardhat: https://github.com/ethereum/EIPs/pull/2143

**axic3354** 18:52
What status do you mean?

**poojaranjan** 18:53
Thanks for sharing this link. I will reach the author to check if she is aware of any adoption for this proposal at all.  Because there is a mention of adoption but not clear which project.

**axic3354** 18:53
If you read all the comments, the conversation is not that amicable.

**axic3354** 18:55
I think this is a subjective decision about usefulness.

If we care about usefulness of final EIPs, then it would be important to guide authors to make sure their EIP is as useful as possible, in this case that means it is easily adoptable without the need to change the EIP text at every single occasion.

If we want to avoid this hurdle of subjective judging, then once an EIP fulfils the technical requirements, it should be allowed to progress to final, despite to various concerns/disagreements. It just means people can fork the EIP and create a new one which they deem is better.

**poojaranjan** 18:57
As I understood that if an author wants to move it's proposal without accepting suggestions during the review period, he/she is free to do so and there can always be another proposal which can improve the existing "Final" standard. I was wondering if we run into case where an EIP can go to Final because it is technically correct but may not be considered as a standard because the format is obsolete or doesn't match the current mainnet, should there be a unique status for such proposals? (Given "Supersede" is not a status any more)

**poojaranjan** 19:11
I would agree. 
There are fine lines and I am trying to document them for future reference as this is not formally added in the EIP-1.  https://hackmd.io/@poojaranjan/EIP-ERC-Editor-handbook#Exceptional-cases
Happy to make changes depending on decisions made by EIP editors. '

**gcolvin** 22:50
I take that as a strong suggestion that I should replace my current edit 2315 with a new Draft. I'll consider it, thanks for making it easier.


### 2021-09-29

**cantonio7.eth** 12:14
<#746566142700814426> <#745077610685661265> hello Guys! is ti possible to mint multiple NFT's in ERC1155 and fractionalize every single one of them? If yes, please can anyone tell me how?

**caseygardiner** 15:00
This channel is not support unfortunately.


### 2021-09-30

**alita85** 14:34
was it intentional that I be removed from the EIPs and EIP-Bot admin groups? I won't be able to effectively contribute without permissions.

**gcolvin** 14:49
And I got this in my email.

> You’ve been removed from the "EIP Editors" team on the "ethereum" organization.
> 
> Cheers & Octocats,
> GitHub Support

**poojaranjan** 15:36
The **EIPs Insight (September 2021)** is published to share the work done in the EIP GitHub repository during the month of Sep.   
https://hackmd.io/@poojaranjan/EthereumImprovementProposalsInsight/https%3A%2F%2Fhackmd.io%2F%40poojaranjan%2FEIPsInsightSeptember2021
As per stats, September 2021 received the most engagement form EIP contributors in the past one year 🥳


### 2021-10-01

**alita85** 02:48
why doesn't the EIP process follow a DAO like structure?

**sky.cactus** 04:35
How would we benefit from a democratic system of governance?

**alita85** 11:29
I don't think we would. But it's odd to me that we're not. It's the natural conclusion of a decentralized currency

**sky.cactus** 11:29
Why do you think it is a natural conclusion?

**alita85** 11:31
Because the ability to control the flow of change is a great deal of power and decentralization's purpose is to reduce the concentration of power

**sky.cactus** 12:05
DAOs don't necessarily reduce ability to capture control, they formalize it.

**timbeiko** 18:57
Weird, looking into it. cc <@!683653554631868440>

**alita85** 19:39
<@552133098075193354> it was fixed. Due to cleaning up.

**timbeiko** 19:41
Ahh, got it. Thanks!


### 2021-10-02

**gcolvin** 07:39
> You’re making changes in a project you don’t have write access to.
I really have lost write access to ethereum/EIPs. 🥲

**sky.cactus** 09:22
The short term solution would be to just fork the EIPs repository and work on your EIP from there.  I don't know if you can change the source repo/branch of a PR though... may require a new PR if you have an open one you were iterating on.

**alita85** 11:15
cc <@250259755484839957> wrt Greg also being affected

**gcolvin** 13:45
When I tried to open a new PR it told me to do that. I'll assume it will get fixed.

**catwith1hat** 14:06
Write a linter that barks when an EIP is mentioned without anchor? https://medium.com/@cclauss/lint-your-repos-with-github-actions-72cf5109b84e

**catwith1hat** 14:13
https://github.com/markdownlint/markdownlint has a markdown linter in Rust.


### 2021-10-04

**gcolvin** 18:12
<@!250259755484839957>  I remain locked out of EIP repository.


### 2021-10-06

**poojaranjan** 12:34
Considering the Merge interop and less availability of meeting participants, the EIPIP meeting has been cancelled.

**poojaranjan** 12:35
The next meeting is scheduled for Oct 20, 2021 at 15:00 UTC.

**gregthegreek** 14:41
Post-merge will core cover execution and consensus, or do we plan to categorize EIPs based on what they touch?

**sky.cactus** 14:59
Is this correct?  It isn't the normal day or week (alternating) for EIPIP meeting?

**poojaranjan** 15:01
Thanks for pointing. It's 20th October, the next scheduled meeting.

**timbeiko** 16:37
I'd be OK renaming "Core" to "Execution" and adding a "Consensus" category (or even having both as sub-categories of "Core" post-merge). My dream is that we use EIPs to describe changes at a high level, but keep the technical specs in https://github.com/ethereum/execution-specs/ and https://github.com/ethereum/consensus-specs/. I think it's a bit harder to talk about upgrades without EIPs (e.g. I wish Altair had 3 EIPs describing the 3 changes at a high level), and also think that EIPs tend to be a poor format to describe complex technical changes (as we saw with 1559). 

Then, we can just use branches on the specs: `main` == what's on mainnet right now, when we plan a new upgrade, we create a new branch (ex: `shanghai`). When an EIP is proposed for an upgrade, the author opens a PR against that branch, and when the EIP is included in the upgrade, the PR is merged. If the EIP is pushed back to the next upgrade, champions need to rebase on the "new" master.

**gregthegreek** 16:56
Thats actually quite elegant, my only concern is fragmentation of the information. If someone re-did the specs folders then it breaks every link

**timbeiko** 18:26
Ahh, good point. Perhaps the EIP could instead link to the original PR (which should stay hosted on Github... although that's not 100% satisfying), so at the very least you can dig for the changes in the repo.

**timbeiko** 18:26
Curious what <@!689161464829050960> thinks about this, as he's been leading the execution spec 🙂

**3xmd1559sporebraytondingo** 18:42
For complex technical changes, what do you think could be a viable alternative?

**timbeiko** 18:46
Having the change as a PR to the spec, because we can clearly identify every impacted area vs. trying to infer it from a semi-spec, as in 1559

**samwilsn** 20:30
I like parts of the EIP process as it stands now, but I dislike that it doesn't maintain a "current" version of the specification. You can only assemble mainnet as a series of diffs from frontier.

---

I think, going forward, we should treat EIPs as "annotated diffs" with two parts: the descriptive portion, and the technical portion.

The descriptive portion describes the motivation, security considerations, and such, as those sections are defined currently, and would be encoded into a markdown file inside the spec repo (maybe in an `eips/frontier` -style directory.)

The technical portion would literally be a diff against the relevant spec repo, and would be encoded as the actual changes in the commit.

---

As for the actual repository/branching structure, I think it's pretty obvious that the default branch on GitHub (whether it's `main` or `master`, or whatever) should track mainnet.

It's tempting to track each hardfork as a branch, and proposed EIPs as PRs into the corresponding hardfork branch. The downside to this approach is that there's an information availability trade-off: either we merge EIP-PRs early, but lose the link between the technical portion and the descriptive portion as EIPs are edited; or we hold off on merging EIP-PRs until the EIP is final, but don't get overall picture of the hardfork's diff until _all_ the EIPs are final. I don't really have a better solution for this though.


### 2021-10-07

**timbeiko** 06:48
Generally agree with all of this 😄

**timbeiko** 06:49
> we hold off on merging EIP-PRs until the EIP is final, but don't get overall picture of the hardfork's diff until all the EIPs are final. 

To be fair, I don't think we always have that now 😅

**samwilsn** 16:34
Very true 😛

**samwilsn** 16:35
One option I haven't really thought about is a super custom workflow, managed by a bot.

For shanghai, for example, you'd have a bunch of EIPs in branches with PRs into the `shanghai` branch, and the bot would maintain an up-to-date merged version for preview purposes.

**gcolvin** 19:54
> The technical portion would literally be a diff against the relevant spec repo, and would be encoded as the actual changes in the commit.
Currently the relevant spec is the Yellow Paper, and editing that is non-trivial.  Do we actually plan to replace the YP?

**sky.cactus** 20:14
That is my hope, that the execution specs repository replaces the YP.  Someone may keep it up to date altruistically, but my hope is that we move maintenance commitments to the execution specs repository.

**gcolvin** 20:16
There has been much past discussion of replacing the YP, but nothing has come of it.

**sky.cactus** 20:16
I'm optimistic this time around since we have great people actively working on writing an executable spec and making meaningful progress.

**gcolvin** 20:16
Python?

**sky.cactus** 20:17
Also, I am a bigger fan of the strategy being taken this time vs previous times.  I like a human readable executable spec over a provable spec (which I think is what was tried in the past).

**sky.cactus** 20:17
Heavily documented python, yes.

**sky.cactus** 20:17
More specifically though, written in a way so as to prefer readability over utility.

**gcolvin** 20:17
Damn.  I'm much better at English and math.

**sky.cactus** 20:17
I would be fine with some other language, but the critical piece is leaving out optimizations and strongly preferring readability over performance.

**sky.cactus** 20:19
Most code is (and all current Ethereum clients are) written with at least some amount of preference for performance, and often with a secondary goal of maintainability, with readability coming in third.  Unfortunately, maintainability often decreases readability.  When authoring code *specifically* for readability (as a specification), sometimes the trade-offs you make in terms of maintainability are different.  This requires much more testing and test coverage to get right, and changes are harder, but it can yield great benefits when it comes to readability, especially for casual observers.

**gcolvin** 20:20
Sometimes the whole point of a change is performance.  Setting that aside, I know how to write technical English.  I have little skill at reading or writing Python.

**sky.cactus** 20:21
For most changes, I suspect the English part will still dominate.

**sky.cactus** 20:21
For many changes to Ethereum, the actual code change is quite small.

**sky.cactus** 20:22
> Sometimes the whole point of a change is performance.
For consensus changes, we can still represent the behavior change regardless of *why* the change was made.  The key is that the executable spec is written to be readable, but it still **MUST** fully represent an Ethereum client and be able to pass the full consensus test suite.

**gcolvin** 20:27
So my most recent EIPs are expressed mainly declaratively -- here are the rules valid code must follow.  I don't know whether Python is good for that.  Then there is an algorithm for checking the rules.  It doesn't matter what it is, just that there is one that can run in linear time.  I have it in Go now. First, because I need to test it in a real client for  correctness.  And second because I need to test it in a real client for performance.  To do that in Python I'd need to learn yet another computer language and how to work in yet another client.  And I fear any performance gains would not be apparent in such a slow language.  Pain for a demonstrable lack of gain.

**gcolvin** 20:32
I guess I'd pretty much want to write them the way I do now -- English plus code for whatever client I tested the code in -- and let someone else translate to Python if the devs think it is worth doing.

**sky.cactus** 20:39
I think that this is just a matter of finding a co-author.  I'm a big fan of collaborative EIPs and I think this could be a great opportunity for the apprenticeship program or people who are interested in contributing but aren't sure how to start.

**sky.cactus** 20:40
> Know python, want to get into Ethereum?  Join #looking-for-group channel in the specs Discord server.

**sky.cactus** 20:40
Then you can define the EIP (in English) and maybe write an initial implementation in Go, and someone with some Python background who wants to dip their toes into Ethereum can port that over to the spec.


### 2021-10-08

**samwilsn** 00:47
I'd say that the spec [0], as it exists today, is reasonably readable Python, and avoids a lot of Python specific features. It looks like fairly unsurprising pseudocode. There's certainly a lot of room for improvement though.

We've mostly been focused on passing the test suite though, so the English narrative-style documentation is extremely lacking. As we progress, we're going to need to spend a lot more time on the non-code documentation, which might be a great opportunity to practice reading Python code 😉

[0]: https://github.com/ethereum/execution-specs/

**gcolvin** 16:40
Unless things are described in English they are unreadable to most people.  But I'm not sure some semantics can be specified well in Python anyway -- it's not that declarative.  That is, an algorithm to enforce a set of constraints may not a clear way to state what the constraints are.  It's done -- e.g. using a compiler as the spec for a language -- but it's far from ideal.

**gcolvin** 17:04
And, e.g., I'm working on an EIP now that states some constraints on bytecode in 6 English sentences.  About 19 lines.  The validation algorithm is 140 lines of Go.  If it included the code for specifying the stack usage of all of the opcodes it would be substantially longer.  And I defy you to extract those six sentences out of the code, or to express much of them in Python in the first place.


### 2021-10-09

**samwilsn** 00:37
> Unless things are described in English they are unreadable to most people. 

I very strongly agree! Natural language is a very powerful tool and is great at conveying high level meaning.

> But I'm not sure some semantics can be specified well in Python anyway -- it's not that declarative.  That is, an algorithm to enforce a set of constraints may not a clear way to state what the constraints are.

I don't think anyone wants to replace the yellow paper with pure unannotated Python. That would be a huge regression from where we stand today. In your scenario, ideally we'd want to have an English description of the constraints, then a dead simple Python implementation of the algorithm. I wouldn't base your opinion of the project on the current state of the repository; like I said earlier, we're very focused on the implementation and will need to go in and add the natural language before we're "finished".


### 2021-10-10

**alita85** 18:31
<@301186049323958275> I'm building the erc vs core feature right now but I'm finding some eips don't have the definition header defined. But they do have a type defined. Do we have some sort of mapping between the two?

**alita85** 18:31
On the case an eip doesn't have either classifications should I throw and error or just mention both core and erc editors?

**sky.cactus** 18:34
Do you have an example of what you are talking about?

**alita85** 18:39
Eip 2228

**sky.cactus** 18:49
What is the problem there?

**sky.cactus** 18:49
Type: Informational

**alita85** 19:03
It's neither erc nor core which is what the feature was initially based on. I can also add more options for the different types though
Networking, interface, meta, informational

But I don't know if we want to group some of these into erc or core as to make it more streamlined. The implementation complexity is roughly the same regardless, though.


### 2021-10-11

**sky.cactus** 03:56
The idea is to make it so we can have a different editor set per type.  Initially, All editors will be on all types, and then I'll remove myself from everything except Core.

**alita85** 15:43
Alright. I'll do that.


### 2021-10-12

**gcolvin** 20:03
Thanks for clearing that up, <@!689161464829050960>.  And sorry for the peeved tone -- after 50 years I'm tired of learning new programming languages.  Plus I don't think reference implementations are a good approach -- it's difficult to prevent implementation details from leaking into the spec, and difficult to engage with domain experts who aren't programmers.  It's worth looking at how Wasm did it -- the spec is given in both English and a formal notation, with a commitment that both of them are complete and mean the same thing.

**gcolvin** 22:50
I don't know who can fix it, but I've yet to recover my write access to the EIPs repo.


### 2021-10-14

**timbeiko** 15:00
Perhaps a dumb question, but why is there a "Standard Track" category on eips.ethereum.org? It seems that all EIPs fall in that bucket. Should it just be removed?
[attachment: Screen_Shot_2021-10-14_at_8.00.21_AM.png]

**lightclient** 15:01
<@!552133098075193354> hard to tell on the site, but meta and info eips are not in the standards track

**timbeiko** 15:02
Ahh, got it. TY!

**timbeiko** 15:05
This might help: https://github.com/ethereum/EIPs/pull/4365


### 2021-10-18

**sunil8059** 08:03
I was trying to implement the EIP-197 in golang to use it in the verifier which i have written in golang. if anyone can help understand this EIP-197 or anyone who have implemented this before or have any idea please do respond.

**sunil8059** 08:04
https://eips.ethereum.org/EIPS/eip-197


### 2021-10-20

**poojaranjan** 01:54
EIPIP meeting 
Oct 20th at 15:00 UTC

**poojaranjan** 01:54
Agenda- https://github.com/ethereum-cat-herders/EIPIP/issues/87

**poojaranjan** 14:32
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

Meeting ID: 823 5701 6731
Passcode: 885372


### 2021-10-21

**sky.cactus** 07:08
~~<@543900561460822016> Did you gete eipv updated to support the preamble changes in https://github.com/ethereum/EIPs/pull/4198 ?~~

**sky.cactus** 07:08
~~And do we need to do something to make Travis CI use the updated version?~~
Found the answer later in my inbox: <https://github.com/ethereum/EIPs/pull/4386>


### 2021-10-24

**alita85** 02:27
heads up that I just merged in the bot changes that allow different editors to be considered / mentioned per eip type / category. To change the people mentioned you just edit the yml file / string. https://github.com/ethereum/EIPs/blob/master/.github/workflows/auto-merge-bot.yml

**alita85** 02:54
also <@!642887713246150666> the bot for marking issues stale has been completed


### 2021-10-25

**mikerah** 15:35
I'm not sure if this is the right channel to ask but I'm looking to steward this EIP (https://github.com/ethereum/EIPs/issues/603) or this one (https://github.com/ethereum/EIPs/pull/1829/files?short_path=07ea30f#diff-07ea30fae423fa7a378e71cd76a29ffa2f67f3ffeaae194a38ae8097e9fc1edd) but I'm not sure what the next steps are

**sky.cactus** 15:58
For ECADD/ECMUL, next step would be to create an EIP.  Right now that is just an idea written down, not an actual EIP.

**sky.cactus** 15:59
For <https://eips.ethereum.org/EIPS/eip-1829>, ideally you would get the current author to make you a co-author of the EIP, and then you can help shepherd it through the process.  If they are unreachable or unwilling, you can create a new EIP which can just be a clone of that one but with a new number and you as the author.

**mikerah** 17:51
<@!301186049323958275> thanks.


### 2021-10-26

**gcolvin** 14:28
I _still_l don't have write access to the EIP repo.  I can't be really work as an editor without it.  Who can fix this?  <@!191378736254287874> , <@!642887713246150666>

**sky.cactus** 14:38
Ooh, are you planning on getting back into EIP editorial work?  I would love the help!

**sky.cactus** 14:39
While you sort that out though, you should be able to do most of the work, just not override the merge bot (which should be fairly rare).


### 2021-10-27

**gcolvin** 00:11
Not much immediately, sorry, but it's been off and on for years now, and I'd like to keep it that way.  And if we can't give me back write permissions, how can we give them to anybody new?

**sky.cactus** 06:02
Write permissions are not required for editing, so it really isn't a big deal for new editors.  As long as someone has them to override the bot when necessary, they are almost never needed.

**gcolvin** 18:41
I disagree - editors should have write permissions.  Regardless, I wasn't happy about losing mine, and I really do want them back.  As it is, nobody even seems to know why I lost them, or who can turn them back on.

**sky.cactus** 18:51
I'm pretty sure the GitHub owners were doing a general cleanup of permissions which is why the permissions went away.  For security reasons, only people who need permissions should have them and I am *guessing* that they noticed that you haven't done any EIP editing in quite a while so assumed you no longer needed the permissions.

**sky.cactus** 18:53
There is even an argument to be made that not all editors should have write permission to the repository since write permission is necessary only once in a while, and one or two people with that permission is enough (it doesn't have to be everyone).  I'm not sure I agree with this argument, since editing is a time consuming enough job as it is, it is not clear that the security benefits of only giving write permissions to 1-2 people outweighs the annoyance of only those people having override powers.

**gcolvin** 19:08
You may recall that for a while I was the only person actively editing, and was staying up very late to help you get your EIPs in.  We are most all of us volunteers, and no one of us can be counted on to be available when needed.  But again, regardless, _I want my permissions back_.

**sky.cactus** 19:10
Yep, I very much remember and the work you did was a boon to the Ethereum community.  🙂  I don't think that makes for a compelling argument that you should have write access indefinitely though.  I fully expect that when I stop doing EIP editing my access will be removed, and potentially even before that.  I believe *many* people lost write access when you did as part of a general permissions cleanup.

**sky.cactus** 19:10
It may help to better understand why you want write access.  I think the only thing that you can do with such access is override the bot, which these days works pretty well for most tasks (so overrides are rarely necessary).

**gcolvin** 19:14
I haven't stopped. I've taken a break. For a long time having those permissions almost defined being an editor.  I don't want to argue about this any more.

**_shemnon** 22:10
<@!301186049323958275> this kind of gatekeeping is not a good look.


### 2021-10-28

**sky.cactus** 02:51
Which kind of gatekeeping?

**sky.cactus** 02:54
If you are referring to deciding who gets write access to the EIPs repository, the extremes are:
1. No one has access.
2. Everyone has access.
It seems obvious that there exists some process for deciding who gets write access to the repository and who doesn't.  IMO, for this specific repository a reasonable deciding factor is "people who are actively editing EIPs have write access".  One could make the argument (and perhaps you are) that anyone who *ever* edited EIPs should have access and I think this wouldn't be a completely unreasonable stance, but I think most security experts would agree that it is an unnecessary security risk to give people write access who don't actually need it.

**sky.cactus** 02:55
To be clear, I have advocated heavily for more people to actively take part in the EIP editing process.  I would love to see Greg or other ex-editors return and help out and if they did I would advocate for them to gain write access like I have for other active editors in the past.

**sky.cactus** 02:56
Also, to be clear, I am not the one who updated permissions nor was I involved in that process in any way.

**poojaranjan** 15:40
First of all, I’ve a lot of respect for all the present and emeritus EIP editors for the work they have done in getting us to where we are today.
I made a pull request recently to update the EIP editors list https://github.com/ethereum/EIPs/pull/4394

**poojaranjan** 15:41
In Jan 2020, EIPIP working group was started with a goal to streamline the EIP process and that we educate people of the process so the EIP process can be decentralized and anyone who is interested, can contribute by following some guidelines. 

Since then, many community contributors (Ethereum client devs, EIP editors, and ECH) meet twice a month and discuss issues and potential solutions to the problems being faced in the process, especially around EIPs. These meetings are open and always announced on this channel.

**poojaranjan** 15:42
I am one of those contributors who showed up in almost every meeting and been a part of every discussion and hope it’s okay to share my thoughts on the topic of “Admin” access to EIP GitHub.

**poojaranjan** 15:42
I can’t imagine seeing the organizing in the process without people who took out time to be there and participated in discussion of their interest. We couldn’t thank enough to people who volunteered and showed up just to help out with the process, whether or not of their interest. And I’ve sincere respect for them.

**sky.cactus** 15:43
"write access" is a more correct term.  I think I used "admin access" above incorrectly a few times, I tried to edit them but I probably missed a few.  😖

**poojaranjan** 15:45
In the last meeting we discussed updating the EIP editors list and get permissions to the repo because it has been reset recently. And the general agreement came down to  “Micah Zoltu” and “Matt Garnett” having the “Admin” access for now. 
Though “Axic” has been back to eip editing work and started contributing more than it was a while ago, so he could be the next ideal candidate for getting the permission, if needed. 
As we discussed in the meeting Greg could also be nominated for having the permissions if significant increase in contribution is observed.

**poojaranjan** 15:47
I'd request to take it with a grain of salt and we can always update the permission as needed.

**poojaranjan** 15:48
Please join us in the EIPIP meetings with any issue/concerns and we hope to come to a workable solution.

**gregthegreek** 16:13
when are meetingS?

**lightclient** 16:35
every other tuesday 4:30 utc

**gregthegreek** 16:41
is this a piblic thing or only for edditors?

**poojaranjan** 16:59
The next one is planned on Nov 03. Feel free to add items to agenda https://github.com/ethereum-cat-herders/EIPIP/issues/90

**poojaranjan** 16:59
Open to everyone.

**poojaranjan** 17:00
Recording of earlier meetings are available here https://www.youtube.com/playlist?list=PL4cwHXAawZxpLrRIkDlBjDUUrGgF91pQw


### 2021-10-29

**lightclient** 18:40
I'm very confused... why is EIP-1 different on `eips.ethereum.org`?

https://eips.ethereum.org/EIPS/eip-1#linking-to-other-eips
https://github.com/ethereum/EIPs/blob/master/EIPS/eip-1.md#linking-to-other-eips

**sky.cactus** 18:57
What is different?

**lightclient** 18:57
<@!301186049323958275> `[EIP-1](/EIPS/eip-1)` vs `[EIP-1](./eip-1.md)`

**sky.cactus** 18:58
Oh, huh.  Maybe the jekyll publisher is broken?

**sky.cactus** 18:58
And none of the changes to EIP-1 we have been making have actually been going live?  😬


### 2021-11-01

**poojaranjan** 19:51
EIPs Insight (October 2021)
https://hackmd.io/@poojaranjan/EthereumImprovementProposalsInsight/https%3A%2F%2Fhackmd.io%2F%40poojaranjan%2FEIPsInsightOctober2021

**timbeiko** 20:32
Woah, I can't believe this is the first time I see these, <@!642887713246150666> ! Very cool 👏


### 2021-11-02

**samwilsn** 00:54
Hm, how does one bump an EIP out of stagnant?

**samwilsn** 00:54
Some of those are stagnant just because of the merge feature freeze

**lightclient** 03:57
<@!689161464829050960> just make a PR to change back to draft or review!

**samwilsn** 04:29
Ah, makes sense.

**samwilsn** 04:30
What's the plan with set_indestructible?


### 2021-11-03

**joshuaisbuilding** 10:38
Hey <@!543900561460822016> starting a discussion around your comment here about adopting consistency of writing style for EIPs:

https://github.com/ethereum/ethereum-org-website/issues/4374#issuecomment-958204725

**joshuaisbuilding** 10:40
Just wanted to say I think this is a very good idea and would be happy to help on this in anyway I can.

**joshuaisbuilding** 10:41
Inconsistency in the terminology/acronyms used in the EIPs is something I noticed when I was putting together the style guide for ethereum.org.

**joshuaisbuilding** 10:47
For context, we landed on always hyphenating proof-of-* to create a hard-and-fast rule for contributors. 

Proper grammar is that proof-of-work in the middle or start of a sentence should be hyphenated: 

`Proof-of-work is a consensus mechanism`

However, if it comes at the end of a sentence or is a stand-alone title you don’t **need** to hyphenate but we agreed that this could confuse both readers and contributors, many of whom don't speak English as their native language.

**joshuaisbuilding** 10:51
https://developers.google.com/tech-writing/one/words?hl=en#use_terms_consistently

This section of Google's Technical Writing course gives a well-reasoned argument for adopting this consistency (the example argues for consistency in a single article, but I think the point could extend across the entire ecosystem)

**poojaranjan** 11:52
EIPIP Meeting 43 
Nov 03 at 15:00 UTC (~3 hrs)
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/90

**poojaranjan** 14:31
Meeting in ~30 mins

**poojaranjan** 14:31
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


Meeting ID: 823 5701 6731
Passcode: 885372

**lightclient** 14:55
for some reason i don’t have a calendar invite?

**sky.cactus** 14:59
Oh... you didn't get the memo.... this is awkward...


### 2021-11-04

**timbeiko** 17:31
Draft for a "request for editors": https://notes.ethereum.org/@timbeiko/eip-editors

Feedback welcome. Also, where should we send potential candidates?

**timbeiko** 17:32
I'm kind of wondering if instead of telling people to "apply" we could point them towards 1-2 easy tasks to prove they are interested, this way we don't create a ton of additional work for Micah + lightclient to answer questions for interested folks.

**timbeiko** 17:37
Also, on another note, what is the next step for the eth63+64 EIPs?

**gcolvin** 19:43
I left some comments on a discussion of EIP quality and link inclusion at https://github.com/ethereum/EIPs/pull/3717 even though it is already merged.  I only noticed it today, and without that context my comments might not make much sense.


### 2021-11-05

**timbeiko** 16:22
<@!642887713246150666> Micah told me that ECH used to have a channel for people wanting to be EIP editors. Is that still around? Should we point people there?

**poojaranjan** 16:32
I think we can make use of #eip-editors channel at ECH Discord that is currently being used for interns meeting.

**poojaranjan** 16:35
Alternatively,  ECH #general is also a good channel to have initial introduction and we can add people to other channels based on their interest and involvement.

**timbeiko** 16:54
Yeah, I think maybe sending people to #eip-editors is more direct?

**poojaranjan** 17:15
Alright, I've changed the visibility to public. Feel free to point people to join the conversation.

**poojaranjan** 18:24
Because these are done EIPs and we are just moving to get them to the correct status, I suppose, the next step would be to create another pull request to move them to the `Last Call`.

**timbeiko** 21:20
PR up 🙂 https://github.com/ethereum/EIPs/pull/4424


### 2021-11-07

**gregthegreek** 15:24
Do you have a link to the discord server <@!642887713246150666>

**poojaranjan** 15:46
https://discord.io/ethereumcatherders

**nazarhussain** 15:51
Seems the invite is expired or invalid. Can you please share the new one.

**nazarhussain** 15:51
I would like to contribute towards Interface EIPs

**poojaranjan** 15:56
that's strange, because at my end it shows as an active invite.

**poojaranjan** 15:56
Can you try this https://discord.com/invite/62MHqKCUGj

**nazarhussain** 15:57
Thanks it worked.


### 2021-11-08

**samwilsn** 00:57
I believe that the "Motivation" section describes the reasoning behind the entire EIP, and the "Rationale" section describes the reasoning behind any choices made inside the EIP itself.

**sky.cactus** 02:00
<@689161464829050960> is correct.  Motivation is meant to describe why the described thing should be a standard (e.g., what problem does it solve).  Rationale is meant to explain why specific technical decisions were made in the specification.

**axic3354** 20:35
I think the bot shouldn't close issues which serve as discussion URLs. Since supporting that may be quite a bit of work, and given most issues are actually discussion URLs, I suggest to stop the bot from doing it for the time being,.

**timbeiko** 21:59
Thanks for the feedback, <@!301186049323958275> ! Going to share now. Let's see if we get any folks interested 🙂


### 2021-11-09

**sky.cactus** 04:15
I'm conflicted on this because I do think there is value in closing out the non-discussion issues, discussion issues for EIPs that are stagnant, and discussion issues for EIPs that are final.

**sky.cactus** 04:15
But I do agree that it is annoying when the bot offers to close an active discussion issue.

**sky.cactus** 04:15
Maybe labels would help here?  Or a well defined naming convention?

**axic3354** 11:21
As a quick solution perhaps we could have a github label `discussion url` and let the bot ignore those from closing.

**axic3354** 12:16
Here you go: https://github.com/ethereum/EIPs/pull/4436


### 2021-11-10

**gregthegreek** 12:06
Would it make sense to add labels to PRs so people can sort through them better, for example:
- `Status Change`: PR that only changes the status
- `New EIP`: PR for adding a new file under `./eips`
- `Update EIP`: PR for updating the contents of an EIP, not meant for status changes

**sky.cactus** 12:28
I use my email inbox feed to process EIPs.  If other editors use the GitHub UI then labels may help them more than me (and thus they should answer).

**lightclient** 13:55
PR labels would be cool - maybe sometime the eip bot can do

**gcolvin** 19:43
I'll note that update EIPs are often pretty uninteresting, especially for Drafts -- typos, grammar and such.


### 2021-11-11

**gcolvin** 16:59
I think I agree, but is it not possible to comment on a closed issue?  I know it's possible for the author to reopen it, and to edit it even while closed.


### 2021-11-12

**sky.cactus** 10:43
<@!425279588009246720> <https://github.com/ethereum/EIPs/issues/3132> is a disscussion issue for <https://eips.ethereum.org/EIPS/eip-3135> which is stagnant.  You re-opened it as a discussions-to EIP.  I am of the opinion that we should close discussions-to issues when they are for stagnant and withdrawn EIPs.  Do you hold a different view on this?

**sky.cactus** 10:45
Also, why did you re-open this?  <https://github.com/ethereum/EIPs/pull/3696>

**sky.cactus** 10:47
Looks like you did this in a few places, which implies it is either intentional or you just re-opened a bunch of issues in some kind of automated way and they are all on accident.

**axic3354** 20:32
I took this as an indication from the author to keep it alive: https://github.com/ethereum/EIPs/pull/3696#issuecomment-941089258

It is something which should be merged anyway.

**axic3354** 20:32
I think all issues which are discussion URLs should be kept open. We can have another bot step which closes them if the EIP in question is withdrawn/archived, but not sure about stagnant.

**axic3354** 20:33
I guess all this goes back to the fact that I am not unsure about stagnant stage in general, I still think it should be just "withdrawn" with the "withdrawal-reason: inactivity" and allow withdrawn EIPs to be resurrected.

**ansgar.eth** 20:41
<@!301186049323958275> looks like someone vandalized EIP-4444 and snuck in this clearly unprofessional section: https://eips.ethereum.org/EIPS/eip-4444#confusion-with-other-proposals

**ansgar.eth** 20:41
please fix

**axic3354** 20:43
https://github.com/ethereum/EIPs/pull/4450

**lightclient** 20:44
this is really unprofessional

**axic3354** 20:45
this is what 3+ hour long party chats result in

**ansgar.eth** 20:52
haha, you are not wrong

**gcolvin** 22:16
Withdrawn should mean that the author withdrew it, not a bot.  Otherwise it's misleading.  E.g. EIP615 recently went Stagnant.  I don't intend to withdraw it until other EIPs have done the job it set out to do, and I don't want people to think that I have done so.


### 2021-11-13

**sky.cactus** 06:43
In the case of this one, it feels like if the author wants to keep the PR alive then they should apply or respond to the feedback.  It isn't complex feedback, should take like 5 minutes to respond to.

**sky.cactus** 06:44
I thought we discussed this already and decided that withdrawn EIPs can be resurrected?

**sky.cactus** 06:44
Won't make it past review.  😛


### 2021-11-17

**poojaranjan** 02:26
EIPIP Meeting 44 
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/91

**poojaranjan** 02:26
Date & Time: Nov 17, 2021, at 15:00 UTC

**poojaranjan** 14:34
meeting starting in 25 mins

**poojaranjan** 14:34
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


Meeting ID: 823 5701 6731
Passcode: 885372

**poojaranjan** 15:01
EIPIP meeting starting now.

**poojaranjan** 15:03
<@!301186049323958275> <@!543900561460822016> <@!552133098075193354>

**sky.cactus** 15:03
Ack, thanks for the reminder.

**sky.cactus** 15:03
Totally forgot.

**poojaranjan** 15:04
no prob!

**lightclient** 15:07
oop


### 2021-11-22

**alita85** 07:04
heads up that the bot now supports asset file editing (if a eip file is valid to be auto-merged then so too is it valid for making any changes to its respective files) and other file over-writing via editor approval (any editor); I also made changes that allows authors to move their eips to withdrawn without editor approval; finally, final eips now mention authors first and once the author approves it'll mention editors. I also included a bunch of changes for things like better error handling (which will hopefully make feedback easier to understand) and some other dev-level stuff.


### 2021-11-23

**axic3354** 11:36
It seems to be not entirely correct, it let someone add random files: https://github.com/ethereum/EIPs/pull/4478

**alita85** 15:12
I fixed the issue. For reference the source was that during my implementation of better error handling the bot would not mark things as failed which were not recognized as error types I defined. So that left a lot of wiggle room for there to be an error but not failure.

To fix this I added error handling and fixed the triggering bug. In addition I wrote tests to make sure this exact behavior doesn't happen again.


### 2021-11-24

**sky.cactus** 15:51
Now if an unexpected failure happens (one that isn't understood/known by the script), it should result in no-merge, right?

**alita85** 17:26
Correct, this behavior is also enforced by tests now


### 2021-11-28

**robocopsgonemad** 05:00
I just finished implementing EIP-4399, and I noticed that it refers to `TRANSITION_POS_BLOCK` as being defined in EIP-3675 (proof of stake) which defines it as `TRANSITION_BLOCK`. Should I submit a PR to EIP-4399 to rename that?

**timbeiko** 23:21
cc: <@!425572898787426305> <@!291925846556540928>


### 2021-11-29

**djrtwo** 00:46
Yes, please 🙏 4399 was not updated after a 3675 renaming

**robocopsgonemad** 01:08
https://github.com/ethereum/EIPs/pull/4507

**m.kalinin** 12:03
I am not getting why auto-merge doesn't work for this change. maybe someone has rights to merge it manually?


### 2021-11-30

**poojaranjan** 16:23
EIPIP meeting 45
Date and Time: Wednesday, Dec 01, 2021, at 15:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/95


### 2021-12-01

**lightclient** 03:22
I'm afk tomorrow so will miss unfortunately :/

**alita85** 03:49
I'm traveling so I will miss this meeting. I posted a comment with updates and things I'd like clarified. I hope that's enough!

**alita85** 03:52
Also I'm aware that the bot is currently experiencing critical failures. I will address this when I'm back home (roughly 24 hours)

**poojaranjan** 14:20
No worries <@!543900561460822016> , thanks for the heads up!

**poojaranjan** 14:21
Thanks for adding updates, <@!104006934562107392>. Will try to covers some of the questions added there. Have a safe trip!

**poojaranjan** 14:35
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

Meeting ID: 823 5701 6731
Passcode: 885372

**poojaranjan** 17:24
EIPs Insight (November 2021)
https://hackmd.io/@poojaranjan/EthereumImprovementProposalsInsight/https%3A%2F%2Fhackmd.io%2F%40poojaranjan%2FEIPsInsightNovember2021

**poojaranjan** 17:27
A question I missed to add in today's meeting. 
*EIP-4345: Difficulty Bomb Delay to June 2022* is still in `Review` and Arrow Glacier is expected in 8 days. Should we consider moving the proposal to `Last Call`?


### 2021-12-02

**sky.cactus** 03:11
That is a question for <@552133098075193354> and ACD.

**sky.cactus** 03:11
Hmm, we have a hard fork in 8 days?  Do users know that (I didn't, but I'm out of touch)?

**timbeiko** 19:20
Good call - done! Period ends when Arrow Glacier goes live. https://github.com/ethereum/EIPs/pull/4518

<@!301186049323958275> FYI: https://blog.ethereum.org/2021/11/10/arrow-glacier-announcement/


### 2021-12-04

**sky.cactus** 02:27
<@!543900561460822016> I'm guessing this was a mistake?  <https://github.com/ethereum/EIPs/pull/4488/commits/ce47c7266354f8ac9e0a04a59677398d860e22b2>

**sky.cactus** 02:29
~~<@!104006934562107392> Do you want to take a look at https://github.com/ethereum/EIPs/pull/4518 before I manually merge it?~~ Looks like you already created a ticket, so I manually merged.

**lightclient** 02:50
ah shoot didn’t realize that

**muddlebee** 06:11
I am not able to access. `Ethereum Cats & Herders Discord` Did something happened to the server or someone just kicked me off ?

I was not active since a week or so. and don't remember posting anything offensive or anything remotely close to breaking any rules. Moreover I was helping build/grow the community itself. 

<@!642887713246150666> <@!104006934562107392>  is the community still active? Why am I not able to access the discord server?

**alita85** 07:10
Weird, I don't see it either

**sky.cactus** 07:12
<@812903897072402473> <@104006934562107392> Known issue.


### 2021-12-06

**gcolvin** 16:14
The bot seems to be so picky that it will not let me merge to _my own repo_ without approval!  
https://github.com/gcolvin/EIPs/pull/1
https://github.com/gcolvin/EIPs/runs/4432480701
Not sure if I am doing something wrong, or whether someone needs to fix this.  <@104006934562107392> ?

**samwilsn** 16:36
I think that's an artifact of how github actions are configured. You likely need to change your `.github/workflows/...` files.

If this is a problem generally, it might be worthwhile to limit the workflow to only run on the canonical github repository.

**gcolvin** 16:37
> change your .github/workflows/... files.
I don't even know what those files are 😦

**samwilsn** 16:38
https://github.com/gcolvin/EIPs/tree/master/.github/workflows

They're pretty much only useful if you're building software with github's tooling

**gcolvin** 16:39
Not building exactly, just editing and EIP.

**samwilsn** 16:40
Er, yes.

`s/building software with/executing code inside of`

**gcolvin** 16:40
I also notice that I am no longer listed as an Editor.  I don't know why.
> CORE_EDITORS: "<@!301186049323958275>Zoltu,<@!543900561460822016>,<@!425279588009246720>"
>           ERC_EDITORS: "<@!543900561460822016>,<@!425279588009246720>"
>           NETWORKING_EDITORS: "<@!301186049323958275>Zoltu,<@!543900561460822016>,<@!425279588009246720>"
>           INTERFACE_EDITORS: "<@!543900561460822016>,<@!425279588009246720>"
>           META_EDITORS: "<@!543900561460822016>,<@!425279588009246720>"
>           INFORMATIONAL_EDITORS: "<@!543900561460822016>,<@!425279588009246720>"

**samwilsn** 16:43
That's outside my wheelhouse, but I did raise an issue for the annoying bots: https://github.com/ethereum/EIPs/issues/4526

**alita85** 16:57
<@!683653554631868440> you should have admin rights in your repo so you can overwrite the bot, no?

**alita85** 16:58
this was the result of changes from <@!425279588009246720> <@!543900561460822016> <@!301186049323958275>

**gcolvin** 16:59
I told <@!642887713246150666> that I intended to remain an editor.  I've been contributing for 5 or 6 years now.

**lightclient** 17:04
<@!683653554631868440> when discussed in Oct, you hadn't been actively editing for around a year and so you were removed from the active editor list in the bot

**lightclient** 17:05
there was a PR open for about 3 weeks and it was discussed in one of the EIPIP meetings
https://github.com/ethereum/EIPs/pull/4390
https://github.com/ethereum-cat-herders/EIPIP/issues/90

**gcolvin** 17:06
Well, I missed it, and thought my discussion with Pooja was dispositive.  I don't appreciate being kicked out of an organization I helped to found.

**poojaranjan** 17:21
I remember sharing your thoughts of being on the Editors list and continue as an editor in one of the EIPIP meetings and we have you on the EIP-1 as current EIP editors.
Might have I missed on the pings going on to the EIP editors, I suppose that can be updated, clearly you're up for it. With the present numbers of EIP editors, my understanding is we are not in a condition to lose any support we can get on the EIP editing.

**gcolvin** 17:23
As it stands I cannot merge PRs to the repo and there are not notification that I am available as a reviewer.

**poojaranjan** 17:23
While discussing the responsibilities of editors, the group seems to have a general agreement that among other editing tasks, it would be nice to have editors showing up in EIPIP meetings even once in a quarter or keep communicating their thoughts via comments on GitHub Issues  & Pull Requests.


### 2021-12-07

**sky.cactus** 06:24
I recommend checking out the discussion in EIPIP meeting #90 to give you some insight into the conversation around requirements for being an editor.  The general consensus from those in the meeting was that the set of EIP Editors should include people who are "active editors", not "anyone who has every been an active editor".  There was then a brief discussion on what some vague requirements are for being considered an "active editor" like showing up to EIPIP meetings from time to time, reviewing EIPs on a semi-regular basis, engaging with editorial process tasks, etc.

**gcolvin** 13:33
I had already discussed my intentions with Pooja, <@301186049323958275>  It would have been appropriate for someone  to discuss this with me personally _before_ reducing my status.

I've put years of my life into this, and am the longest serving active editor.   I _have not consented_ to any change to my active status.

What I want is for the tools to inform myself and authors that I am available to review EIPs, and to able to merge them into the repo when I do.  That is all, thank you.


### 2021-12-09

**sendmoodz** 15:44
<@456226577798135808> do you mind if i take over editing stagnant eip-1153? i would like to shepherd it into the next hf https://github.com/ethereum/EIPs/pull/4529

**Deleted User** 15:49
No, I don't mind at all, thank you

**sendmoodz** 15:52
are you able to add yourself as a reviewer to the PR/approve it?

**Deleted User** 16:03
maybe not right now, but I will 🙂

**Deleted User** 16:59
I reviewed and approved

**sendmoodz** 18:57
thank you!


### 2021-12-14

**gcolvin** 18:15
Where did the Cat Herders serve go?

**lightclient** 18:18
it was compromised and a new one was created: https://discord.gg/xgvDgymw

**gcolvin** 18:20
Thanks!


### 2021-12-15

**poojaranjan** 01:39
EIPIP Meeting 46 
Agenda - https://github.com/ethereum-cat-herders/EIPIP/issues/98

**poojaranjan** 14:37
(starting in ~20 mins )
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


Meeting ID: 823 5701 6731
Passcode: 885372

**poojaranjan** 15:00
EIPIP meeting starting now!

**sky.cactus** 16:03
<@543900561460822016> 😆 (at last comment in chat)

**sky.cactus** 16:03
So true... so true.

**sky.cactus** 16:04
Heroes don't get days off, and *someone* needs to correct people on the internet on holidays.  Otherwise we just have chaos.

**sky.cactus** 16:04
Separately, I'm dubious to your claim that there is no way to gift a repository to another organization.

**sky.cactus** 16:05
Is someone looking into disabling the FEM edit timer?  I lost audio during that discussion.  cc <@642887713246150666>

**poojaranjan** 16:06
I will check with the FEM team if that's possible.

**poojaranjan** 16:18
Just a reminder, it would be good to have a PR to move the *EIP-4345: Difficulty Bomb Delay to June 2022*  to Final. <@!552133098075193354>

**lightclient** 16:26
I can tell you with certainty that it’s not possible to gift repos to orgs

**sky.cactus** 16:26
Even when the recipient colludes with you (accepts the gift or requests it)?

**lightclient** 16:27
The transfering user must be able to create repos in the org

**lightclient** 16:28
I could transfer it to one of those people if that’s easier

**sky.cactus** 16:33
Ah, so you could transfer to another user and then that user can transfer to the organization (assuming the receiving user is an org member)?

**timbeiko** 16:43
Will do now!

**timbeiko** 16:45
https://github.com/ethereum/EIPs/pull/4569


### 2021-12-20

**poojaranjan** 15:29
EIP editing with Matt Garnett
https://youtu.be/Z5M-PMaJ2aI


### 2021-12-21

**jetjadeja** 22:40
Hey everybody (apologies if this isn't the right place to ask). What do you guys think about adding a `nonce` opcode. iirc, it was suggested in EIP 2938, which has remained stagnant for a while now.


### 2021-12-22

**sky.cactus** 03:12
What is the need for it?  I'm generally against adding introspection into EVM behavior because it makes it harder to change EVM behavior in the future.  For example, maybe some future transaction type doesn't have a nonce.

**sky.cactus** 03:13
I have a spicy pull request that is likely to require some debate <@!425279588009246720> <@683653554631868440> <@543900561460822016>: https://github.com/ethereum/EIPs/pull/4601

**jetjadeja** 03:25
Oh, super valid point. The reason that I was thinking about was to use it as a deterministic pointer as laid out here: https://zefram.xyz/posts/how-i-almost-cheesed-the-evm/#second-idea-deterministically-shifting-pointer


### 2021-12-28

**poojaranjan** 16:04
**EIPIP Meeting 47**
 I didn't see much conversation in the EIP editors channels on ECH or Eth R&D. So, we have very light agenda - https://github.com/ethereum-cat-herders/EIPIP/issues/101 . Feel free to drop in items to be discussed, if you have any.

**poojaranjan** 16:04
Let me know if people think it make sense to cancel this week's EIPIP meeting and we can have it scheduled for the next planned date (Jan 12th).


### 2021-12-29

**sky.cactus** 15:06
What was the verdict?

**sky.cactus** 15:06
Meet or postpone?

**poojaranjan** 15:15
not much of a response here. No one joined either, so I suppose, let's meet on Jan 12th.

**sky.cactus** 15:15
OK.

**poojaranjan** 15:16
I will update the agenda.

**alita85** 23:12
I just launched the eip labelling feature. Basically, it will label a PR with as many labels that are relevant. Each file can only have one label type per, so if you have multiple files your PR can have multiple labels. But the associated label is mentioned in the bot's comment. Keep a look out for any times where something is assigned one thing when it shouldn't etc. There are lot of edges here, but the code is robust.


### 2021-12-31

**jc6763** 00:25
Not specifically looking for them but found many dead links at https://github.com/ethereum/EIPs/blob/master/EIPS/eip-649.md#rationale (I’m not on github atm to file or PR something)

**sky.cactus** 04:35
I actively advocate for no external links in EIPs because they tend to die over time.  I believe I'm mostly alone in this crusade though.

**poojaranjan** 22:07
EIPs Insight (December 2021)
https://hackmd.io/@poojaranjan/EthereumImprovementProposalsInsight/https%3A%2F%2Fhackmd.io%2F%40poojaranjan%2FEIPsInsightDecember2021#EIPs-Insight-December-2021


### 2022-01-06

**80raghavendra** 04:49
When is the EIP for BLS threshold signatures planned?

**sky.cactus** 07:20
Soon™ or never.  Unclear which.  😖

**gcolvin** 20:32
I'm closer to you than you may think, just not an absolutist.  

Anyway, all of the dead links here are due to a change in where the minutes for AllCoreDevs meetings are kept.  I'm not sure whether to fix the links, replace them with just the meeting numbers without direct links, or ask for a rewrite that doesn't require a recitation of all of the meetings this EIP was discussed in..

**gcolvin** 22:29
The problem is just that 
> All%20Core%20Devs%20Meetings
got changed to
> AllCoreDevs-Meetings
I was going to just fix it for now, but I still don't have write access.  So here is a PR instead. 
https://github.com/ethereum/EIPs/pull/4639


### 2022-01-07

**sky.cactus** 07:32
<@104006934562107392> Why isn't the bot commenting on this PR?  <https://github.com/ethereum/EIPs/pull/4635>

**sky.cactus** 07:33
It was originally a draft, they marked it as ready for review and then I clicked the Approve and Run in the CI section.  At none of the steps did the bot commont.

**sky.cactus** 07:34
After closing and re-opening, the bot finally commented.

**alita85** 18:36
not sure but will investigate


### 2022-01-10

**samwilsn** 21:00
Has anyone else noticed "Lucid36" taking seemingly random actions on `ethereum` repositories?

**samwilsn** 21:00
ex. https://github.com/ethereum/EIPs/pull/4651


### 2022-01-11

**sky.cactus** 06:30
The EIPs repository has a pretty severe spam problem.  The most effective thing you can do is report them.  GitHub does actually delete spam accounts.

**sky.cactus** 06:31
I believe the reason they do it is so they can have a GitHub profile that shows up as connected to Ethereum core development, and then they use that profile as part of a scam.

**sky.cactus** 06:31
Essentially they are trying to fake reputation farm.

**sky.cactus** 06:31
I deal with and report many such accounts every day.


### 2022-01-12

**poojaranjan** 02:50
EIPIP Meeting 47
Date & Time: Wednesday, Jan 12, 2022, at 15:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/101

**poojaranjan** 14:30
starting in 30 mins 

Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09
Meeting ID: 823 5701 6731
Passcode: 885372


### 2022-01-15

**gcolvin** 17:28
Does the LaTex that works in HackMd work on eips.ethereum.org?
I can't get this to format right, not sure if it's me, or if it's hopeless.

$μ′_{m}[μ_{s}[0] . . . (μ_{s}[0] + 31)] ≡ μ_{s}[1]$, 
 $μ′_{i} ≡ max(μ_{i},⌊(μ_{s}[0]+32)÷32⌋)$

**gcolvin** 17:29
Doesn't work here either.  Markdown is a toy compared to the original Unix tools we used in the '1970s.  Five decades, negative progress.

**gcolvin** 17:32
Guess I can't use Yellow Paper notation.  This instead 😦
```
   memory[stack[0]...(stack[0]+31) = stack[1]
   memory_size' = max(memory_size,floor(stack[0]+32)÷32))
```


### 2022-01-18

**0xdozer** 01:10
Hello!  Not sure where to ask this question, but hoping someone can point me in the right direction 🙂  As an on-chain NFT dev, I tend to pack as much logic as possible in the ERC721 tokenURI method.  I’ve noticed in hardhat at least, there’s a default gas limit of 30M on view functions (I think it used to be 12.5M but looks like it was updated recently, maybe after EIP-1559? https://hardhat.org/hardhat-network/reference/#blockgaslimit).  I’ve also seen it mentioned that this limit might be 50M in geth (https://github.com/ethereum/go-ethereum/blob/b1f09596e63e85748c4344f0bad08d668f96c468/accounts/abi/bind/backends/simulated.go#L619-L621).  Is there an EIP or anything that specifies the gas limit of view functions, or are these different for every client? Looking to learn as much as possible about this constraint, as it comes into play quite a bit with on-chain NFTs.  Thanks!

**lightclient** 04:23
<@!870102610101829642> there is no eip to my knowledge- you should ask in hardhat or the solidity forums

**0xdozer** 04:56
thanks!  will do

**alita85** 08:47
so in my never ending effort to find elegant solutions to the problems that github creates, I have taken some strong action and added "automerge" to every pull request, this label will be added to any and all future pull requests in the future. Do not remove it. This label tells the automerger to try and merge. It fail off required checks are failing

(Edited for clarity)

**sky.cactus** 09:13
If the label is removed it will merge immediately?

**alita85** 09:24
No it just won't auto merge

**alita85** 09:25
But there's no other event that will readd it so the purpose is for it to always be trying to merge


### 2022-01-19

**alita85** 00:32
okay so I was looking more into it and it turns out that we don't need the `automerge` label for kodiak to auto merge. Looks like kodiak alone is the perfect solution.

**alita85** 00:32
in reponse to this I removed `automerge` from all PRs

**gcolvin** 01:00
<@!104006934562107392> I'm not sure what's happening, but this PR seems not to have automatically merged, despite everything passing.  And I notice you made asked an enigmatic question there a few minutes ago.  I'll refrain from trying to commit more work tonight until things are OK.
https://github.com/ethereum/EIPs/pull/4700

**alita85** 01:03
yeah sorry about this <@!683653554631868440> the failure to merge is due to a tool not working as expected. The enigmatic question you're referencing (I think) is a request to the maintainers of that tool to see why it is not working.

**gcolvin** 01:04
Yeah, I just noticed your conversation with them.  A good excuse for me to log off and go play my guitar 😉

**alita85** 01:04
have fun 😃

**alita85** 04:12
if this happens again then you'll need to edit the body, title, add a label etc. anything to "refresh" the PR

**alita85** 04:12
I'm in the process of discussing a feature to prevent the freezing with the team of kodiak, but that wont' be ready immediately.


### 2022-01-20

**alita85** 10:47
So it looks like the new auto merger is not working. For some reason it fails to refresh its status once the checks pass. There is an active issue open and the devs appear to be very responsive. So I'm hoping they figure out a solution. 

In the meantime, it's important to note that users can edit anything about their post to refresh the merger. I will also re-implement the previous approach (both would be running) until the problems be fixed.

**alita85** 10:48
As far as I can tell there is no better solution than Kodiak. All the others involve too much personal maintenance or are simply not functional. I will provide my time to Kodiak if necessary to build the solution (because we're sooo close 😭)

**alita85** 10:49
Happy to hear and discuss possible alternative solutions, though...


### 2022-01-23

**sky.cactus** 04:13
<@!104006934562107392> Does the greeter bot just auto-reply to all new issues and PRs now?

**sky.cactus** 04:14
I *think* the decision was to have the greeter pipe up on every issue, but not every PR.

**sky.cactus** 04:14
At the moment, it feels excessive to have it pipe up on every PR but I don't feel particularly strongly about that and I can see myself being convinced otherwise.


### 2022-01-24

**alita85** 17:59
<@!301186049323958275> that was my understanding but to change or revert is very easy so I'm happy to do that


### 2022-01-26

**poojaranjan** 02:26
EIPIP Meeting 48 
Date & Time: Wednesday, Jan 26, 2022, at 15:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/105

**poojaranjan** 14:00
Starting in 1 hr

**poojaranjan** 14:00
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 14:58
EIPIP meeting starting soon!

**poojaranjan** 15:03
<@!543900561460822016> <@!689161464829050960> <@!552133098075193354> if you're around to join

**timbeiko** 15:27
Apologies, I have a conflict and can't make it

**poojaranjan** 15:44
no problem, will share the recording soon.

**gcolvin** 16:57
I was at the auto shop, sorry.

**gcolvin** 17:51
To kick off a debate:
https://github.com/ethereum/EIPs/pull/4724

**poojaranjan** 21:54
no problem Greg, the recording is now available!

**poojaranjan** 21:56
Hope to see you in the next meeting. If you'd like to add anything in specific to be discussed, please add to the agenda https://github.com/ethereum-cat-herders/EIPIP/issues/107


### 2022-01-28

**poojaranjan** 17:53
A small announcement, eipv is now moved to Ethereum Github: https://github.com/ethereum/eipv 
thanks <@!543900561460822016> <@!250259755484839957> for support!


### 2022-01-31

**poojaranjan** 22:34
EIPs Insight (January 2022)
https://hackmd.io/@poojaranjan/EthereumImprovementProposalsInsight/https%3A%2F%2Fhackmd.io%2F%40poojaranjan%2FEIPsInsightJanuary2022


### 2022-02-01

**foobar0x** 17:04
Just posted a new EIP, would love feedback! https://ethereum-magicians.org/t/eip-4672-account-nonce-opcode/8171

**killari.** 19:07
not sure how that would help against sybil attacks, you can generate addreses with any nonce by spamming the network

**foobar0x** 19:30
No, because to have nonce 100 you must have 100 transactions land on-chain

**foobar0x** 19:30
That's expensive

**killari.** 19:44
yeah, so its expensive for users.


### 2022-02-02

**foobar0x** 01:32
It's expensive for sybil attackers and opens an interesting smart contract design space for data that's readily available in every transaction validation.

**foobar0x** 01:33
Developers are of course welcome to use or not to use it in a given application

**Deleted User** 07:57
<@&595685821026271242>


### 2022-02-04

**axic3354** 16:31
<@!301186049323958275> it seems automerge still doesn't support changing multiple files, could you just merge https://github.com/ethereum/EIPs/pull/4768 before I keep inflating the numbers further? 🙂

**axic3354** 16:33
Never mind, it started to kick in, awesome!

**sky.cactus** 16:33
Looks like it is *trying* to go through.

**axic3354** 16:33
<@!104006934562107392> 🙏

**gcolvin** 20:53
I've approved this, but it's not auto-merging.  It's saying some lucky person with write permission must do the merge.  If one of those people can do that soon it would let me get to work on this.
https://github.com/ethereum/EIPs/pull/4769

**gcolvin** 21:22
Thanks <@!425279588009246720>


### 2022-02-05

**sky.cactus** 07:23
<@!104006934562107392> Hmm, I guess Kodiak didn't solve all of the auto-merge problems.  😖  ☝️

**sky.cactus** 07:24
Draft EIP, Greg is the author, Greg approved, bot didn't auto-merge.

**sky.cactus** 07:25
Alex had to close and re-open for it to trigger.


### 2022-02-06

**alita85** 21:03
Yea... I think at this point the time to actually fix it isn't worth it. Always open to if someone sees something I haven't though!

**alita85** 21:07
From what I can tell Kodiak fails every time 🙅‍♀️

**alita85** 21:08
I've told them about this, btw. I think I'll just remove it soon and think of some other hacky approach 😭

**alita85** 21:09
I'm guessing I'm missing some elegant solution tbh..


### 2022-02-07

**gcolvin** 02:30
Would it have worked for me to close and reopen?

**sky.cactus** 02:38
Yeah.

**sky.cactus** 02:39
Though, I think it was someone else's PR so only that user or admins can do that.

**sky.cactus** 12:57
<@!273808422753796097> <@!211091239112671234> Can one of you review for correctness and then approve (if correct) this change?  It is to a final EIP, but I believe what is currently out there is incorrect (not in line with reality): https://github.com/ethereum/EIPs/pull/4702

**alita85** 21:49
kodiak will work as well if you leave a comment or anyting else

**alita85** 21:49
the github bot requires that you close / reopen but for kodiak I think you just leave a comment "bump for bot" or something and it should work


### 2022-02-08

**m.kalinin** 09:42
I have a question on Test Cases section of 3675 (The Merge EIP). What do ppl think we should put in there? I've seen some EIPs with a kind of test plan in this section -- this might work for the Merge (or a link to test plan). Asking because there are test cases gonna be implemented in retesteth, also test cases convering this EIP are in progress in Hive.


### 2022-02-09

**poojaranjan** 03:35
EIPIP Meeting 49
Date & Time: Wednesday, Feb 09, 2022, at 15:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/107

**poojaranjan** 14:30
starting in 30 mins.

**poojaranjan** 14:30
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


Meeting ID: 823 5701 6731
Passcode: 885372

**poojaranjan** 14:59
EIPIP meeting starting now!

**poojaranjan** 14:59
<@!301186049323958275> <@!543900561460822016> <@!683653554631868440> <@!552133098075193354>

**timbeiko** 15:14
Sorry, I can’t make it today unfortunately

**poojaranjan** 16:05
no worries, will share the recording soon

**timbeiko** 16:54
thanks! LMK if there's anything I can help with 👍

**gcolvin** 21:03
Sorry, I was asleep when your announcement went out last night, and am only getting back online now.

**gcolvin** 21:05
Are we on a regular every-other-week at this time?  I so I can set my calendar for a recurring event.


### 2022-02-10

**poojaranjan** 13:58
Yes, we are on the usual schedule on alternate Wednesday at 1500 UTC.

**poojaranjan** 15:08
In the last meeting, the group discussed to flesh out the current proposal of future EIP process and possible onboarding of EIP editors who have been contributing actively. 
It would be nice to have your input for these discussions in the upcoming meetings.

**gcolvin** 16:58
Thanks <@!642887713246150666>.  I'll check out the recording when you share it.

**poojaranjan** 17:03
The recording is available https://youtu.be/ATlQApSKDeM. Notes will be up soon.


### 2022-02-14

**sky.cactus** 02:40
<@!642887713246150666> Any luck getting in contact with the owners of Fellowship of Ethereum Magicians forum about getting the edit time limit on posts removed?

**poojaranjan** 03:36
I've left msgs for one of the team member who helped in the past to update comment on FEM. Will follow up and update as soon as I receive a response.


### 2022-02-16

**yperbasis** 17:34
<@!425572898787426305> Can we please move EIP-4399 to Review, given that it's in the Merge.


### 2022-02-17

**m.kalinin** 07:46
I would like to raise the following question this Friday before moving to Review, https://github.com/ethereum/EIPs/issues/4818. Other than that, it's ready to be moved

**sky.cactus** 08:19
Updated link for that comment and discussion: https://ethereum-magicians.org/t/eip-4399-supplant-difficulty-opcode-with-random/7368/16


### 2022-02-22

**3xmd1559sporebraytondingo** 01:09
EIP-2200 is Final, EIP-1283 is Final, and EIP-1706 is Withdrawn. Did EIP-1283 get "included on it's own merits", or did it "inherit it's inclusion" from EIP-2200?

**axic3354** 01:10
The `Final` status doesn't mean inclusion anywhere, just that the text of the EIP cannot change.

**axic3354** 01:11
Though admittedly throughout the years these rules were interpreted differently, however there was either a "hardfork meta eip" for listing included EIPs, and now there is the execution-specs repo doing so.

**axic3354** 01:12
Regarding 2200, the abstract states `This is a combination of EIP-1283 and EIP-1706.`  and the EIP doesn't list a dependency in the preamble, so I assume it should be read in isolation without the need for either 1283 nor 1706.

**3xmd1559sporebraytondingo** 01:17
This question was motivated by the (slightly) curious case of EIP-1706 getting a mention in the YP:
[attachment: Screen_Shot_2022-02-22_at_11.16.08_am.png]

**axic3354** 01:17
Under today's rules that EIP couldn't be final with all these references 🙂

**axic3354** 01:18
Good catch, it is a curious case. If my assumption above is correct, then the YP should be fixed to only talk about EIP-2200 (cc <@!583892532644151312>).

**gcolvin** 03:30
> The Final status doesn't mean inclusion anywhere, just that the text of the EIP cannot change.

> Though admittedly throughout the years these rules were interpreted differently

Once upon a time <@!492808720615604251> argued strongly and <@!191378736254287874> and I agreed that Final was the last Draft before the EIP went on the mainnet -- because whatever was on the mainnet was the reality.  Any changes to the text after that were Errata.  Draft and Final were the only two statuses for a Core EIP.  Then things got complicated ... 😉

**sky.cactus** 04:28
For Core EIPs this still holds for the most part.  For Core EIPs Last Call is entered prior to hitting public testnets, and Final is reached after going live on mainnet.

**sky.cactus** 04:28
For non Core EIPs things are different.

**axic3354** 12:08
It actually was called `Accepted`. EIPs had to be in that state for a protocol update, and moved to `Final` afterwards, given final ones can't be changed.

**gcolvin** 16:25
I'm speaking of a time before that, when we were choosing to adhere to the IETF process with only two statuses: Draft and Internet Standard.  Our attitude was that the Core Devs could do whatever they wanted with (or without) a Draft at any time, and it was none of the EIP Editors business.  I think things got complicated when the core devs started using the editorial status of the EIP to track its status in the ever-changing and ill-defined development process.  I think that was a mistake, and would have preferred a separate field the header for that purpose.

**axic3354** 16:47
I think the `Accepted` status was there from the very beginning?

**gcolvin** 16:48
For the Core Devs, maybe so.  I'm only recalling our original intent.

**axic3354** 16:48
Going back to commit 1012b44f490e1950d0294ffe4a5df500837f68ae (from Oct 2015), `eip-1.mediawiki` has the accepted status listed 🙂

**gcolvin** 18:17
Then I guess it goes way back.  The Core Devs started using that field, and we three Editors went along with it.  So be it.


### 2022-02-23

**poojaranjan** 04:11
EIPIP Meeting 50 Agenda
Date and Time: Wednesday, Feb 23, 2022, at 15:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/110

**sky.cactus** 05:09
An easy review <@!425279588009246720> <@!543900561460822016> or <@!683653554631868440>: https://github.com/ethereum/EIPs/pull/4838

**sky.cactus** 05:09
(I think changes to EIP-1 require 2 reviewers)

**poojaranjan** 14:15
EIPIP meeting starting in 45 mins

**poojaranjan** 14:50
Join Zoom Meeting https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 14:51
(EIPIP meeting starting in 10 mins)

**gcolvin** 15:39
Running late this morning.  Can't seem to get into  Zoom meeting.  Or perhaps it has ended already?

**lightclient** 15:46
ended early!

**gcolvin** 16:00
Ah well.

**gcolvin** 16:00
Brief recap?


### 2022-02-24

**sky.cactus** 04:53
I think the calls are recorded.  <@642887713246150666> where do they end up?

**sky.cactus** 04:54
Ah. Found it: https://youtu.be/htwlb08kueg

**poojaranjan** 11:51
Thanks for sharing <@301186049323958275> !

**poojaranjan** 11:52
These calls are available on ECH YouTube and links are generally shared on (meeting update) channel on ECH discord.

**poojaranjan** 17:37
Notes are available here https://github.com/ethereum-cat-herders/EIPIP/blob/master/All%20EIPIP%20Meetings/Meeting%20050.md

**alita85** 19:56
I know that many of you are from Europe. If you you have loved ones affected by the crisis in Ukraine, I wish them health.

**joeysantoro** 22:11
<@!425279588009246720> <@!301186049323958275> <@!543900561460822016> checking in on sending 4626 to last call! https://github.com/ethereum/EIPs/pull/4751

Want to announce to get more eyes on it

**t11s_** 22:18
<a:CatJam:749637020946661487>


### 2022-02-25

**jetjadeja** 02:34
<a:partyCat:849291913559277618>

**sky.cactus** 04:01
I don't handle ERCs, you'll have to wait on one of the other editors.


### 2022-02-27

**sky.cactus** 06:25
<@!543900561460822016> How did you do it?
<https://github.com/ethereum/EIPs/pull/4843>
<https://github.com/ethereum/EIPs/issues/4843>

**sky.cactus** 06:25
<https://github.com/ethereum/EIPs/pull/4844>

**sky.cactus** 06:25
Did you hack GitHub?


### 2022-02-28

**lightclient** 04:19
<:sad_cloud:921449671963054090>  i had no involvement with the acquisition of this number

**sky.cactus** 04:20
I'm incredibly suspicious...

**sky.cactus** 04:21
4844 is right up your alley (along with 4444 and 4488) and 4843 is mysteriously missing.

**poojaranjan** 23:08
✨EIPs Insight (February 2022)✨

https://hackmd.io/@poojaranjan/EthereumImprovementProposalsInsight/https%3A%2F%2Fhackmd.io%2F%40poojaranjan%2FEIPsInsightFebruary2022%23New-proposals-Draft#EIPs-Insight-February-2022


### 2022-03-04

**sky.cactus** 10:32
EIPs GitHub page renderer has a critical vulnerability (can lead to RCE).  We *really* need someone we trust with Ruby experience who can evaluate and apply fixes to these sorts of things...

**sky.cactus** 10:42
https://github.com/ethereum/EIPs/pull/4865 auto-merged rather than waiting for other editors to review/approve.  Can <@!683653554631868440> <@!543900561460822016> <@!425279588009246720> <@!689161464829050960> take a look so I can revert it if necessary?

**sky.cactus** 10:42
(it is very short/simple, I just don't like bypassing the process)

**samwilsn** 15:31
Should we also add common editors and OS files?

**samwilsn** 15:32
I usually use something like: https://www.toptal.com/developers/gitignore/api/vim,windows,osx,sublimetext,linux

**sky.cactus** 16:09
I'm generally not a fan of kitchen sink gitignore files.

**sky.cactus** 16:10
If there are things people *actually* use related to the project I support adding them, but I dislike just throwing *everything* into a list because auditing becomes harder.


### 2022-03-07

**samwilsn** 20:30
How would other editors feel about having one of the bots replace the PR description with a standardized template?

A lot of authors seem to keep the template text, which is kinda annoying. I wouldn't mind seeing the `discussions-to` link and maybe a few other summary items.

**samwilsn** 21:09
<@!543900561460822016> https://github.com/ethereum/EIPs/pull/4417 <- safe to approve? Do we have to wait for the author?

**lightclient** 21:13
generally we don't merge these types of requests w/o approval from the author

**samwilsn** 22:38
And if the author doesn't reply?

**lightclient** 22:39
then the change doesn't usually get merged


### 2022-03-08

**samwilsn** 00:37
That isn't the best policy IMO

**samwilsn** 00:38
If we wanted to move forward with this EIP, someone would have to fork the original?

**gcolvin** 00:40
That would be the way -- for whoever is taking the responsibility.

**samwilsn** 00:40
Should we formalize a process to claim abandoned EIPs?

**samwilsn** 00:41
(if there isn't one already)

**gcolvin** 00:45
I think that if nobody wants to pick up championship there is nothing much to do.  it just sits there.

**samwilsn** 00:46
There's definitely a difference between championing and fixing a table in the EIP, but yeah

**gcolvin** 00:49
If "fixing the table" amounts to "merely editorial" work then, yeah, I don't see that a new champion or fork is needed.  But I don't see much point in fixing abandoned EIPs either 😉

**gcolvin** 00:52
So. A paradox.  An EIP is a file named eip-*N*.md, where *N* is the EIP number.  That number will be the PR number.  The PR will ask to add that file to the repo.  But how can that file have been named in first place?

The old resolution was to open an issue to claim a number, given they are assigned from the same sequence.

**sky.cactus** 04:49
Fine with me.

**sky.cactus** 04:50
Create the PR with a placeholder name and then just click the edit button in GitHub to set the filename and header data.

**gcolvin** 04:51
It's nice to find a way out of an infinite loop.  Thanks.

**sky.cactus** 04:52
If the authors aren't responsive, the EIP is going to fall into stagnant state soon enough.  Better to encourage the person who actually cares to create a copy that they are author of and will push through to final.

**sky.cactus** 06:29
The idea someone mentioned of auctioning off skipped/unused EIP numbers via NFTs is rapidly growing on me.  It would solve the problem of people who really want a number causing problems.

**sky.cactus** 06:29
I would be fine with the money just being burnt, or it can go to a charity, or gitcoin grants, or paid EIP editors

**3xmd1559sporebraytondingo** 12:28
as in situations like this? or does it address number-sniping?
[attachment: Screen_Shot_2022-03-08_at_10.26.18_pm.png]

**sky.cactus** 13:24
Under this half baked idea, any number that hasn't been used and is in the past would be auctioned off.  If there is no EIP-42 then one could bid on that, yes.

**samwilsn** 16:16
"prestige" EIP numbers 😛


### 2022-03-09

**poojaranjan** 03:11
EIPIP Meeting 51 
Date and Time - Wednesday, Mar 09, 2022, at 15:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/112

**poojaranjan** 14:00
Reminder: EIPIP meeting starting in 1 hr.

**poojaranjan** 14:50
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 14:57
EIPIP meeting starting shortly!

**poojaranjan** 15:02
<@!543900561460822016> <@!689161464829050960> <@!683653554631868440>

**gcolvin** 16:02
Conflict, sorry.

**gcolvin** 16:37
Auction?  We editors can just start assigning those unused numbers whenever we want.

**yperbasis** 16:40
Can we please move EIP-3651 to Review since it's considered for inclusion in Shanghai?

**sky.cactus** 16:42
I don't want to introduce a vector for favoritism by having us choose who gets the best numbers and who gets the crappy numbers.

**sky.cactus** 16:43
Either the author needs to submit a PR to move it out of Stagnant, or someone needs to create a fork of it that is not stagnant.

**sky.cactus** 16:43
<@!418000431814279181> ☝️

**gcolvin** 16:46
Start with the smallest ones and work up.  No favorites.  They're just numbers after all.  Or, most likely, they just sit there, causing no real problems.

**sky.cactus** 16:47
The issue being solved by an auction is:
1. For people who desire a specific number, give them a way to have it.
2. Fundraising for useful things.
We can solve just (1) and not (2) by burning the bids, or we can solve (1) and a bit of (2) by allocating the assets somewhere useful.

**sky.cactus** 16:47
It isn't that we have a bunch of unused numbers that we want to use, it is that people want to use nice looking numbers for their project.

**gcolvin** 16:50
If someone volunteers to run the auction I'm OK with it.  But I'm not sure why people care so much.  An objection might be that using old, small numbers gives the impression that proposals are older than they are.

**sky.cactus** 16:50
I also don't know why people care so much, but they do.  🤷

**gcolvin** 17:38
I notice that EIP-666 is available.  I should snag that for some nefarious purpose 😉

**poojaranjan** 19:04
No worries, recording is available now.

**poojaranjan** 19:10
One thing that was on agenda today was the **new time for EIPIP meeting**.
With DST starting in the USA from March 13, I would like to take the opportunity to revisit the time to schedule meeting. Here is a google form https://docs.google.com/forms/d/e/1FAIpQLSchmERP_dueiskdi-SlJCa57s7p7Ku5u_wTOJtlqTefpENglg/viewform to collect input from EIP editors and interested participants to join the meeting. Based on the responses received we can schedule the next meeting.

**poojaranjan** 19:11
I'd encourage all EIP editors to respond to the survey and help us schedule the meeting so we can have most of the EIP editors join the meeting. Thank you to those who already filled up the form.

**samwilsn** 20:12
Stuff like this is why I think we need a better process for managing ownership.

**samwilsn** 20:13
If it gets into shanghai and merged, it'll become "final", regardless of the EIP's status.

**sky.cactus** 20:13
The owner could add someone else as an additional author in this case.

**sky.cactus** 20:13
It *shouldn't* go into Shanghai, at least not as that number and without an active author.

**sky.cactus** 20:14
What I fear with assigning new authors is taking on the responsibility and inevitably dealing with disputes around such decision making.

**sky.cactus** 20:15
What if the author is just on vacation and when they get back their thing has been reassigned?

**samwilsn** 20:16
That just pushes the decision making onto the core devs, who likely don't care if it's EIP-6541 or EIP-7866 as long as the text is the same.

**sky.cactus** 20:16
I wonder if a lot of our problems step from EIP numbers being too human readable and too prominent...

**sky.cactus** 20:17
I bet if we gave out GUIDS instead, people would stop caring so much about stuff like what number they got, or whether forking results in a new number...

**samwilsn** 20:17
That is certainly a concern. Only EIPs in a certain state (say stagnant) would be claimable.

**sky.cactus** 20:18
This EIP was stagnant when the author brought it to the ACD call last week.

**samwilsn** 20:18
Having short, human readable (and importantly speakable) identifiers is probably the biggest benefit of the EIPs repository over random blog posts?

**sky.cactus** 20:18
I got the impression the author cares about pushing this through, but they just haven't updated.

**sky.cactus** 20:19
Even if we had a policy of reassigning, I wouldn't apply it here.

**sky.cactus** 20:19
The author actively championed it (I believe) less than a week ago in a voice call.  This suggests to be it is very much not abandoned.

**samwilsn** 20:20
That makes sense

**sky.cactus** 20:20
That being said, we should be more strict about EIPs not being brought up for CFI until they are in review cc <@552133098075193354>

**sky.cactus** 20:21
That would avoid this specific class of problems I think, and I believe it is already a "rule" somewhere, just one that isn't followed well.

**samwilsn** 20:21
What is the difference between Draft and Review anyway?

**samwilsn** 20:21
Like practically.

**sky.cactus** 20:22
Draft means you are still actively iterating on it.  Review means you think you are done, but it still may receive iteration due to external feedback,

**gcolvin** 20:22
https://github.com/ethereum/EIPs/pull/4887

**sky.cactus** 20:22
Essentially, don't bother looking at draft EIPs, the author hasn't even finished writing them.

**samwilsn** 20:22
Should've waited for April! 😮

**sky.cactus** 20:22
(except for editors, we look at them)

**samwilsn** 20:23
So stagnant and review are more similar than draft and review 😉

**samwilsn** 20:23
But yeah, that makes sense.

**gcolvin** 20:25
Bikeshedding.  We used to be like IETF.  They have only two statuses: Draft and Standard.

**timbeiko** 20:27
This is hard but I have to disagree; we can nudge people to move things to review, yes, but getting to consensus takes time and I’ll push back against things that make it longer. Also, there is a trade off between waiting to officially include something because it’s not in Review and then having an incomplete spec for Shanghai…

**timbeiko** 20:28
Maybe I should just get force push rights on the EIP repo 👹

**sky.cactus** 20:29
If an EIP isn't in review *in principal* (meaning, the author isn't done writing it) then I don't think we should consider it for inclusion in mainnet (regardless of the EIP status).  We can talk about it, bet CFI IMO should require a complete solution, not just a rough Idea you are iterating on.

**timbeiko** 20:30
Ah yes that I agree

**timbeiko** 20:30
And I think it’s generally the case?

**timbeiko** 20:30
The biggest exceptions right now is we seem to be in a limbo state for beacon chain withdrawals but it’s moving along nicely

**sky.cactus** 20:31
If an EIP is in review in principal, just not in the document, then it is literally a 30 second task to submit the PR to move it to review and if no one wants to do that then no one actually cares about the EIP and it will cause problems down the road and we shouldn't include it.

**timbeiko** 20:31
Right, but you need the author to approve it, correct?

**sky.cactus** 20:31
Usually the author is the one championing it, and they would be the one to submit the PR.

**timbeiko** 20:31
If you only need EIP editors, I’m willing to personally commit to updating EIPs that don’t get updated and pinging you and lightclient for merge

**sky.cactus** 20:32
You need the author.

**sky.cactus** 20:32
Authors who don't want to deal with "process" can just do a single PR to add you as an author then you can do exactly this.

**timbeiko** 20:32
Actually was about to suggest that

**timbeiko** 20:32
Peter did it for some networking EIPs

**sky.cactus** 20:33
Maybe we should make that more clear to authors who abhor "bureaucracy".  Just add Tim and you can stop dealing with it.

**sky.cactus** 20:33
In this specific case, I think the author just took a weekend is all.

**timbeiko** 20:33
You can use that too, <@!301186049323958275> 😄: tell (Core) EIP champions they can ping me if the bureaucracy is too much of an overhead

**sky.cactus** 20:34
Note to self: throw Tim under the bus more often.

**timbeiko** 20:34
Yes, and I now have job security for life 😎

**sky.cactus** 20:34
Ugh, I wish I could have less of that...

**gcolvin** 20:36
"Lasciate ogne speranza, voi ch'intrate."


### 2022-03-12

**sky.cactus** 08:10
<@!642887713246150666> It would be great if you could figure out how to get in contact with <@!418000431814279181> and convince them to either add another author (perhaps Tim or someone else who wants to take over ownership) or shepherd the EIP to final (first step is to move it to Review).  Given that they showed up on an ACD call and lobbied for it, I suspect they care enough to do the work but they seem to have disappeared after that call.


### 2022-03-15

**abcoathup** 01:29
Can the spam issues be deleted?
e.g. https://github.com/ethereum/EIPs/issues/4915

Currently 8 out of the latest 10 issues appear to be spam
https://github.com/ethereum/EIPs/issues?q=is%3Aissue

**sky.cactus** 04:09
Sadly, you can't delete issues in GitHub, only close them.  Our repository has a bad spam problem (I think scammers trying to create a GitHub account that looks reputable at a glance), and I spend non zero amount of time dealing with it.  😖 Best we can do I believe is just keep reporting them to GitHub (who does delete the accounts).

**gcolvin** 04:47
I suspect the best thing to do with Issues is ignore them if we can't turn them off.  They use up some numbers and server space regardless, so don't seem worth the effort of sorting through and closing.  Unfed trolls will go elsewhere, if we are lucky.

**sky.cactus** 06:27
The problem is that having your GitHub profile show you "contributed" to one or more Ethereum repositories is valuable when scamming users.  So the spammers will continue to bother us as long as people continue to fall for the "created an issue, must mean they are a developer in that repository" thing.

**abcoathup** 06:59
Sorry you have to waste time dealing with spammers.  

I thought it might be possible to delete for someone with admin permissions for the repo based on GitHub docs, but I haven't tried it with a repo I own.

https://docs.github.com/en/issues/tracking-your-work-with-issues/deleting-an-issue

**sky.cactus** 06:59
Only owner can delete, admins cannot.  😢

**sky.cactus** 07:00
Hmm, though maybe for an organization account it can be enabled?

**sky.cactus** 07:00
<@!642887713246150666> Can you follow-up with whoever manages that GitHub repository and give the link that abcoathup mentioned above?  It looks like there is a setting that would allow admins to delete issues.

**poojaranjan** 10:26
Sure, I will take it up with the team.

**gcolvin** 13:22
Right.  But I seem to be hearing that we cannot stop them.  So it seems best to not waste aggravation on them.


### 2022-03-16

**wjmelements** 18:37
thx <@!301186049323958275> <@!642887713246150666>

**poojaranjan** 18:43
Thanks <@!418000431814279181> !

**poojaranjan** 18:43
PR - https://github.com/ethereum/EIPs/pull/4925

**timbeiko** 20:45
My first pass at a proposal to harmonize Core EIPs across the EL+CL & their executable specs: https://notes.ethereum.org/@timbeiko/executable-eips

**timbeiko** 20:47
Still lots to figure out, but it paints the broader picture. Not sure we'll have the time to discuss it on ACD this week given everything else, but we can do so 🔜

**timbeiko** 20:48
If this didn't have so many links in it, I might make an EIP out of it 😂

**wjmelements** 21:40
Based on my understanding of ERC vs EIP, 712 should be ERC 712 (not to be confused with ERC 721), but most everywhere I see it referred to as EIP 712.

**wjmelements** 21:41
Maybe because it is still in "review"?


### 2022-03-17

**poojaranjan** 01:16
According to EIP-1, ERC is one of the four Standard Track EIPs. 
IMHO like other Standard Track EIPs, the best way to document is EIP-123 instead of ERC-123. 

EIP-1559 is Core but not documented as Core-1559. Also, EIP-2124 is Networking Type but never referred to as Networking-2124. I fail to understand why only ERC be documented as ERC-20?

The community has been calling it an ERC, which is okay, but I think, for documentation purposes, documenting as EIP-123 is a good practice. 
 
My 2c 🙂


### 2022-03-21

**timbeiko** 16:30
re: the last few messages in <#745077610685661265>, I would re-emphasize Martin's comment on ACD that, right now, EIPs tend to dump a lot of work on client implementers to figure out implementations. I'd say we are much more constrained by client implementers' bandwidth vs. EIPs coming in, so I would still push towards something that makes life easier for them (as well as EIP eidtors).

**timbeiko** 16:30
So, yes, a python implementation might be extra work, but I do think that if it's work that then makes client teams' lives easier, it's worth it

**timbeiko** 16:31
also, just like the current system, EIP Champions could partner with the spec team to get a PR done if they feel they can't do it but that their proposal is important enough

**jacknelson** 16:31
if needed i could lend a hand with the python implementation.


### 2022-03-22

**gcolvin** 05:00
What has worked best for me and some others is implementing and testing new proposals in _working_ clients, in whatever language works for the author.  I don't think Core EIPs should get very far past CFI without an implementation. I think that shakes out problems with the spec and turns the job into "just a port" for the other teams.  I'd expect this new spec team to do a fair amount of the work getting the EIP into their chosen language, just like any other team.  And I'd expect the champion to help.

And again, this doesn't really affect the editors.  It's about how EIP authors can best work with the Core Devs.  It could be _more_ work for the editors if we are supposed to edit Python.

**_shemnon** 12:50
<@!905058765022310460> said in <#745077610685661265> 
> While creating a PR for a change is maybe too much work, what about insisting on test cases as a compromise. Defining specific inputs and their respective desired output helps already a lot in implementing a change and avoiding misunderstandings.
re-posting it just so I can emoji react 👍 🎉 to it.

**gcolvin** 13:20
When we get to a place of having a complete spec for a client in this new form we can talk about whether and how to get EIPs into it and who is going to do that work.

**sky.cactus** 14:54
I think there is value in figuring out our trajectory in advance because we need to figure out how to deal with execution and consensus specifications *today*.

**sky.cactus** 14:54
And it would be nice to not have to pivot solutions shortly after solving that problem.

**timbeiko** 14:57
So maybe it’s a combination of making the inline spec optional (and if missing, a link to the executable spec), and requiring tests?

**timbeiko** 14:57
The one thing is that EIP editors can’t really gauge if the sting coverage is sufficient without a deep dive in the EIP

**gcolvin** 15:12
The reference implementation - inline or not - is already optional.  As is the language - and hopefully client - in which it is implemented.  The trajectory I'd envision is that it's the job of those  maintaining the execution spec to work with the author to get it right - in that respect they are no different than any other client team.  Ideally the execution spec, the clients, and the EIP all hit the mainnet and go Final at the same time.

**gcolvin** 15:15
That said, <@!425279588009246720> and team are already using Python to express data structures and validation algorithms in recent EIPs.  So the transition may happen over time of its own accord.

**timbeiko** 15:16
I think we disagree about the purpose of the execution spec, though

**timbeiko** 15:16
You seem to see it as just another client, but I think it has most of the value when it is, early in the process, the canonical implementation from which we can then generate tests and discuss edge cases

**gcolvin** 16:05
It's not the best analogy.  If it exists that early the execution spec is very useful, but it's likely that what the author has is in the language of the client they're working in ... Go, C++, Rust ...  (Re-)writing in language of the execution spec (or the Yellow Paper) is more like a port in that case.

My pushback is that writing an EIP is already a hard job.  And this doesn't make the Editors' job any easier.  So it's really up to core devs what quality of spec they demand.

**gcolvin** 16:08
What?
[attachment: unknown.png]

**m.kalinin** 16:12
Something weird is happening on GH. I couldn't apply a suggestion from the code review, then it got applied but without any effect. Probably it's a GH issue you're facing with

**gcolvin** 16:13
Well, <@!291925846556540928>, this is the link you need:
https://github.com/runtimeverification/deposit-contract-verification

**sky.cactus** 19:21
Odd... GitHub outage maybe?

**sky.cactus** 19:24
If we have a hard requirement that when the status is changed to Review the EIP must include a link to a diff of the executable spec (or whatever form we expect it to take) then I think it actually makes editor job slightly easier because there is a consistent and simple to validate requirement.  Author job I suspect will be easier for many because expressing their change through a PR is likely easier than expressing a change via English.

**samwilsn** 19:31
Ideally it'll be way easier to implement an EIP in the `execution-spec` repo than it will be to implement in a production client.

**samwilsn** 19:32
If it isn't, I'd say the specs project has failed.

**gcolvin** 19:33
The effect of an EVM opcode can generally be expressed in a few mathematical expressions or an English paragraph whose meaning is clear in the context of the Yellow Paper, or even just a general understanding of how the EVM works.  A PR on a particular client would be much more verbose and likely not readable outside the context of that client.  I suspect PRs for other changes would have similar issues.

There really is a point to this canonical spec.  It comes down to at what point in the process, if at all, does it become a requirement, and who enforces it?

**gcolvin** 19:35
I think the execution spec needs to track the Yellow Paper very closely.

**samwilsn** 19:37
Using an excerpt from EIP-3074:

> The context variable authorized shall indicate the active account for AUTHCALL instructions in the current frame of execution. [...]
> 
> The variable has the same scope as the program counter – authorized persists throughout a single frame of execution of the contract, but is not passed through any calls (including DELEGATECALL). If the same contract is being executed in separate execution frames (ex. a CALL to self), both frames shall have independent values for authorized. Initially in each frame of execution, authorized is always unset, even if a previous execution frame for the same contract has a value.

Compared to the diff:

```patch
diff --git a/src/ethereum/byzantium/vm/__init__.py b/src/ethereum/byzantium/vm/__init__.py
index ee57b6e60..71f29e2d4 100644
--- a/src/ethereum/byzantium/vm/__init__.py
+++ b/src/ethereum/byzantium/vm/__init__.py
@@ -67,6 +67,7 @@ class Evm:
     """The internal state of the virtual machine."""
 
     pc: Uint
+    authorized: Optional[Address]
     stack: List[U256]
     memory: bytearray
     code: Bytes
```

**samwilsn** 19:38
(removed some context, to make it a fair comparison)

**gcolvin** 19:44
> RETURNSUB (0x??)
> Returns control to the caller of a subroutine.
> *   Pop the return stack to PC.
> The cost is verylow.

**gcolvin** 19:44
How to say this?

**gcolvin** 19:45
You'd be surprised how much code that is in Geth.

**samwilsn** 19:46
Roughly something like:

```python
def returnsub(evm: Evm) -> None:
    evm.gas_left = subtract_gas(evm.gas_left, GAS_VERY_LOW)
    jump_dest = pop(evm.return_stack)

    if jump_dest not in evm.valid_jump_destinations:
        raise InvalidJumpDestError

    evm.pc = Uint(jump_dest)
```

**gcolvin** 19:47
ouch

**samwilsn** 19:47
(not sure if we need the valid jump check)

**gcolvin** 19:48
The checks come in the validation phase.  As with Wasm they can be specified entirely declaratively.

**samwilsn** 19:51
I do very much appreciate declarative specifications! What does Wasm use for their computer-tractable declarative specs?

**samwilsn** 19:51
We wanted the specs to be approachable, so we went with a procedural style.

**samwilsn** 19:51
But I'd be open to something else!

**samwilsn** 19:52
What are your complaints?

**gcolvin** 19:52
English and some standard notation (not sure which.). THey promise that the two mean exactly the same thing.

**samwilsn** 19:53
We should hire whoever keeps that promise 🤣

**gcolvin** 19:54
Wasm has a formal organization with a remit to keep it.

**gcolvin** 19:54
My worry is that you can state declaratively - formally or in English - things that you can't say in a procedural language.  Or at least that you can't say concisely.

**samwilsn** 19:55
I'm also concerned about that...

**gcolvin** 19:55
The Yellow Paper uses mathematics that way.

**gcolvin** 19:56
Easy math, actually.

**samwilsn** 19:57
The Yellow Paper is certainly more succinct and accessible to its intended audience.

**samwilsn** 19:57
But I wouldn't say it's more accessible to devs than the python spec.

**gcolvin** 19:58
It depends.  It's more accessible to formalists.

**samwilsn** 19:58
Are core devs formalists?

**gcolvin** 19:59
Their work product could stand to be formally verified - the execution spec might help.

**gcolvin** 19:59
Have you seen the formal verification of the Deposit Contract I linked to above?

**samwilsn** 19:59
Having a spec for formal verification would be sweet

**gcolvin** 20:00
It's based on K spec of the EVM.

**gcolvin** 20:01
Note:  I can read the Yellow Papers spec of the EVM pretty easily.  I can't read the K.

**samwilsn** 20:01
We lose general accessibility there 😦

**gcolvin** 20:02
The math that the Yellow Paper uses really is pretty easy.  Tuples.  Simple logic.  It's just badly written.

**samwilsn** 20:03
No argument here

**samwilsn** 20:04
The notation is a bit obtuse, but yeah, it could be fixed.

**gcolvin** 20:05
No differential equations ...

**gcolvin** 20:05
No Hilbert spaces ...

**gcolvin** 20:05
😉

**samwilsn** 20:10
What I think we want from our next-generation EIP process is:

 - Accessible: EIP authors/editors and core devs need to be able to read and contribute to the spec.
 - Specific: There should be little guesswork for core devs to figure out what needs to be implemented.
 - Succinct: No one wants to review thousands of lines to figure out what's happening.
 - Testable: Should be able to check the specification against concrete test inputs/outputs (and it should be able to fill tests.)

Those are my goals, and I'd be very open to feedback on those points and suggestions for more.

**samwilsn** 20:10
The current EIP process is Accessible and Specific, but often times not Succinct and definitely not Testable.

**samwilsn** 20:11
Writing something in K would be Specific, Succinct, and Testable, but extremely not Accessible.

**gcolvin** 20:12
Exactly.  Runtime Verification is making a business of it.  Academics are making theses and careers of it.

**samwilsn** 20:14
Yep. The first group that makes a normal looking language (see https://steveklabnik.com/writing/the-language-strangeness-budget) that adds good formal verification tooling is gonna make bank.

**samwilsn** 20:14
dafny looks... tempting.

**gcolvin** 20:14
C

**gcolvin** 20:14
I kid you not.

**samwilsn** 20:14
Yeeeaaah, but you lose too many features that way.

**samwilsn** 20:15
This doesn't need to descend into a discussion about language design though lmao

**gcolvin** 20:15
First you write an interpreter for the language you really want...

**gcolvin** 20:15
Those descents are so fun ... 😉

**samwilsn** 20:15
10,000% agree.

**samwilsn** 20:16
_needs to save this somewhere so I don't create a completely different set of goals in the future 🤣_

**gcolvin** 20:19
hehe  I think my main pushback remains - make it too hard to propose improvements and they won't get proposed.  And if you really want things to be done in a language besides English be prepared to do them - to a large extent - yourselves. (That will motivate Succint too.)

**samwilsn** 20:23
So I guess your argument, in terms of the goals above, is that python falls short of the Accessibility goal?

**gcolvin** 21:08
Yes.

**gcolvin** 21:11
Might not too Succint either.  Which is OK - nothing is accessible to everyone for every purpose - so long as the maintainers of the Python spec can take the lead on getting it right.


### 2022-03-23

**poojaranjan** 02:39
EIPIP Meeting 52
Date and Time: Wednesday, Mar 23, 2022, at 15:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/116

**poojaranjan** 14:01
Reminder: EIPIP meeting starting in ~1 hr

**poojaranjan** 14:50
(Starting in 10 mins)

**poojaranjan** 14:50
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**sky.cactus** 15:11
<@!543900561460822016> <@!683653554631868440> <@!425279588009246720> ☝️ if you can make it.

**sky.cactus** 16:10
<@!642887713246150666> Next meeting is what date/time (UTC)?

**poojaranjan** 16:28
Based on the survey, there was a tie for 14:00 UTC and 14:30 UTC. Considering 14:00 UTC is being practiced as a standard time for other meetings. There is a general consensus for  14:00 UTC. So, the next meeting is scheduled for Apr 06, 2022 at 14:00 UTC

**gcolvin** 17:47
I have reset what I think is the last wrong clock, in the kitchen, where I enjoy my coffee not knowing I'm an hour late 😦   I hate DST.


### 2022-03-25

**tushardesale3287** 17:31
I have a question regarding EIP 4844

**jacknelson** 17:31
why did you @ everyone

**tushardesale3287** 17:32
Actually I want to ask my question to everyone

**jacknelson** 17:32
yeah you still dont @ everyone you just post and wait

**tushardesale3287** 17:33
Ok

**tushardesale3287** 17:34
My question is how can I generate NFTs on EIP 4844

**tushardesale3287** 17:34
?

**jacknelson** 17:34
its not done yet

**jacknelson** 17:35
[attachment: unknown.png]

**tushardesale3287** 17:36
So it is not possible

**tushardesale3287** 17:38
Can we generate NFT on EIP 4844 in future

**samwilsn** 18:05
EIP-4844 is... a bit removed from the concept of NFTs. In the future, roll-ups like Optimism/Arbitrum/zksync/etc will be able to use EIP-4844 to offer cheaper fees to their users, so NFTs on those platforms will be cheaper to use.

**tushardesale3287** 18:09
Ohh

**tushardesale3287** 18:10
Thanks for this important information


### 2022-03-28

**sky.cactus** 12:00
We agreed at some point that Ethereum Magicians is required for discussions-to, but it appears EIP-1 still says it is just "suggested".  I thought I saw a PR at some point to strengthen that, am I misremembering or did it never get merged?  cc <@!642887713246150666> who may know.

**poojaranjan** 15:08
Looking into the history of PRs, it looks like we made some changes to "discussion-to" links back in June last year. The PR basically removed all other suggestions from the EIP-1 (Gitter, Reddit) and kept Magicians there to direct people to the FEM page. 
After the last EIPIP meeting, now that people seems to have agreed to strongly recommend FEM, probably we can have new PR to update EIP-1.

**samwilsn** 19:37
Would we use `SHOULD` or `MUST`?


### 2022-03-29

**sky.cactus** 04:03
I would like to change it to **MUST**, because when you say **SHOULD** people say, "it isn't required, and I want to host my discussion over at X."

**sky.cactus** 04:03
I don't think I have ever made an exception for discussions-to.


### 2022-03-30

**tushardesale8424** 13:48
Is that EIP 4844 is approved ?

**sky.cactus** 14:09
See EIP-1 for details on the process.  Approved isn't part of it.

**tushardesale8424** 14:18
So it's still not approved right

**sky.cactus** 14:54
What do you mean by "approved"?

**tushardesale8424** 14:56
[attachment: IMG_0631.jpg]

**tushardesale8424** 14:59
in which stage is the EIP 4844?

**pietjepuk** 15:45
https://eips.ethereum.org/EIPS/eip-4844

**tushardesale8424** 15:48
Ok I get it, thank you 😊


### 2022-03-31

**poojaranjan** 15:35
✨ **EIPs Insight (March 2022)** ✨

https://hackmd.io/@poojaranjan/EthereumImprovementProposalsInsight/https%3A%2F%2Fhackmd.io%2F%40poojaranjan%2FEIPsInsightMarch2022


### 2022-04-01

**sky.cactus** 13:42
Would any of the editors be opposed to me closing every EIP proposed today and telling people to re-open tomorrow if they actually mean it?  Editors already are *woefully* understaffed, and reviewing a bunch of "jokes" from people only makes that problem worse, especially when they aren't all *obviously* jokes (I just spent a bunch of time reviewing an EIP only to realize at the end that it was a "joke").

**sky.cactus** 13:43
I don't mind waiting to close them all until tomorrow so people can have their "fun" if that is more palatable (and I'll just not review anything for 48 hours).

**sky.cactus** 13:50
Alternatively, I could just leave all reviews today for other editors.


### 2022-04-02

**gcolvin** 04:03
But ... I'm still reviewing them, and it's midnight, and I thought I'd pick it up again tomorrow.  I'd give people a little while to have fun with them.

Also I don't know that April Fools Day landing on AllCoreDevs day will ever happen again, so these might be of some historic value.


### 2022-04-05

**gcolvin** 15:51
@Michah won't like it 😉  But apropos <@!689161464829050960>'s comment here
https://github.com/ethereum/EIPs/pull/4959#issuecomment-1088844284
I'd suggest a brief Informational EIP noting the rarity of this event and pointing at the now-closed EIPs.

**samwilsn** 15:52
I'd love an Informational EIP that has all the joke EIPs as assets.

**gcolvin** 15:53
Are you up for writing one?  I'll merge it.

**samwilsn** 15:53
Sure!

**samwilsn** 15:53
Where did your link go? I can't get it to open discord properly :\

**gcolvin** 15:53
🙂

**samwilsn** 15:53
The one in the PR itself

**gcolvin** 15:53
The discord link went here.

**gcolvin** 15:54
The other was to your comment on PR 4959.

**samwilsn** 15:58
kk, thanks!

**gcolvin** 15:59
Is there a place we keep an agenda for tomorrow's meeting? Or should I just put stuff here.

**samwilsn** 18:40
https://hackmd.io/@SamWilsn/BJbM9-c7c

**samwilsn** 18:41
I'll go through and do all the grunt work if this is acceptable.

**gcolvin** 21:54
Nice.  But if you can't trick a few fools it takes all the fun out 😉 which means they need to start as ordinary PRs.  And if they have the same number you can't tell them apart.

I'd actually be happy with cataloging this year's fakes and discouraging them going forward.  But we can't prevent them.

If we want to just allow them in the future, how about insisting that they be _draft_ PRs on the EIP repo,  and be closed  _by the author_ after a few days of fun, with a status of "April Fools".  Or if that is too much work, maybe a bot can close all April 1 PRs, to be reopened by the author in a few rare cases.  Or something like that.

**poojaranjan** 22:18
**EIPIP Meeting 53**
Date & Time: Wednesday, Apr 06, 2022, at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/118


### 2022-04-06

**samwilsn** 04:14
I may or may not have internet for the call tomorrow. I'll make it if I can :\

**poojaranjan** 12:38
thanks for the heads up, <@!689161464829050960> !

**poojaranjan** 13:24
Starting in ~ 35 mins

**poojaranjan** 13:24
Join Zoom Meetinghttps://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09 

 Meeting ID: 823 5701 6731 

Passcode: 885372

**brent.allsop** 13:58
Just tried this link.  It says: "Host has another meeting in progress."?

**poojaranjan** 15:06
guess, it worked fine later. thanks for joining.

**samwilsn** 15:13
<@!683653554631868440> the gist of what I was saying is that regardless of what the specification is written in, there will be a step for the reader to translate from the document to "the concepts the spec describes" then from that into the client code.

Math notation is much cleaner in the first step, because it doesn't influence the algorithms or require any python knowledge. On the other hand, I think--for the target audience of developers--Python will be easier, even though the first translation step also involves removing the Python-specific crud.

**samwilsn** 15:14
Shall we use this discord?

**samwilsn** 16:24
You think people will notice the file name being different? I thought it was subtle enough to be acceptable.

**samwilsn** 16:25
Hm, I guess we could catalog all of the joke PRs that have existed so far, then stop the tradition going forwards, but I _like_ April Fools'

**samwilsn** 20:14
We've been talking a lot about adding more features to the EIP bot. I've opened an issue to track and discuss fields we'd like the EIP bot to handle:

https://github.com/ethereum/EIP-Bot/issues/61

**gcolvin** 21:23
It's all of them having the same EIP number that is suspicious, and (if I understood) having them not be ordinary PRs.  Some of the April 1 EIPs were obvious jokes, like the Drink Menu and the Number of the Beast.  But I actually got a little ways into <@403707149043105803> 's  DEST Operation before I was sure it was a joke.

And I like April 1 PRs too, but I'd bet good ETH that  Micah would not agree. And this wasn't just any April Fools Day -- it was also All Core Devs day.

**_shemnon** 21:24
That was the ideal outcome.  Which is why I made it clear in security considerations.

**gcolvin** 21:26
I think you fooled <@689161464829050960> too.

**_shemnon** 21:27
I noticed a sudden drop off of comments 😉


### 2022-04-07

**samwilsn** 06:18
I assumed every EIP on April 1st was a joke. Reviewing them seriously is part of the fun!


### 2022-04-08

**gcolvin** 02:55
So, easiest thing to do about April 1 PRs?  Unless we want to encourage them, nothing.  This year's batch has been closed, but are still in the repo.   If there is problem next year we deal with it then.  If we want to discourage them, just say so.

**samwilsn** 03:16
https://github.com/ethereum/EIPs/issues/4975 <- spam

**abcoathup** 04:43
https://github.com/ethereum/EIPs/issues/4980 <- more spam;  I reported to GitHub.  Are you able to delete spam issues yet?


### 2022-04-14

**edson.eth** 04:15
Hi, looking through the EIPIP video. Wrt master vs main. Now, if you create a new repo on Github, the default branch will be called main, not master. That said, I don't think it's an important enough issue to change it to main, or gather consensus for this change before changing it

**edson.eth** 04:16
So to Greg's point, that it's been master for so long, that it may cause confusion. Over time, confusion won't be an issue, as all new repos are being called main for the default branch

**sky.cactus** 10:10
<@425279588009246720>
[attachment: Screenshot_20220414-180954__01.jpg]

**samwilsn** 16:20
If you create a repository on GitHub without any content, the default branch is set to whatever you first push to. If you create it with content, then yes, GitHub defaults to `main`.

Git itself, as far as I remember, still defaults to `master`, and prints a warning asking you to set your own default.

**samwilsn** 17:27
https://github.com/ethereum/EIPs/issues/4998 <- spam

**samwilsn** 17:28
https://github.com/ethereum/EIPs/issues/4999 <- also spam

**samwilsn** 17:29
https://github.com/ethereum/EIPs/issues/5001 <- also also spam

**samwilsn** 17:30
https://github.com/ethereum/EIPs/issues/5002 <- also also also spam

**samwilsn** 17:56
https://github.com/ethereum/EIPs/pull/4936#issuecomment-1097304416 <- likely spam


### 2022-04-15

**sky.cactus** 02:20
Please report to GitHub.  I'll delete when I get a chance.


### 2022-04-17

**samwilsn** 00:20
Can we block https://github.com/Bezzat? GitHub didn't take any action on their account based on my reports.


### 2022-04-20

**poojaranjan** 02:14
EIPIP meeting 54
Date and Time: Wednesday, Apr 20, 2022, at 14:00 UTC

**poojaranjan** 02:15
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/125

**sky.cactus** 03:53
Meeting isn't cancelled because of dev connect?

**sky.cactus** 03:53
I can still make it, but I assumed no one else would.

**poojaranjan** 10:03
Greg and Lightclient may not be able to join. However, Sam Wilson confirmed his availability for the first 30 mins. Obviously, I counted you in 🙂 
There are a couple of items that need attention. Hopefully, will get to that in today’s meeting.

**poojaranjan** 13:57
(Starting soon)
Join Zoom Meetinghttps://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09 

 Meeting ID: 823 5701 6731 

Passcode: 885372


### 2022-05-02

**poojaranjan** 13:46
📊 EIPs Insight (April 2022) 📊
1 Final EIP and 7 new Draft EIPs. EIP in Last Call and Review. With some non-normative changes to Final EIP. Check out updates & stats. of EIPs in  EIPs Insight (April 2022) 👇
https://hackmd.io/@poojaranjan/EthereumImprovementProposalsInsight/https%3A%2F%2Fhackmd.io%2F%40poojaranjan%2FEIPsInsightApril2022


### 2022-05-03

**samajammin** 08:13
Hey folks! Curious, is this list of EIP editors up to date? https://ethereum.org/en/eips/#history-of-eips

**samajammin** 08:13
If not, would appreciate PR w/ the latest 🙂

**samajammin** 08:14
Or perhaps we should just reference the list here? https://eips.ethereum.org/EIPS/eip-1#eip-editors

**sky.cactus** 11:09
This list is correct/authoritative.

**sky.cactus** 11:09
The list you have here appears to be out of date.

**poojaranjan** 15:45
A PR to update the EIP editors list - https://github.com/ethereum/ethereum-org-website/pull/6198


### 2022-05-04

**poojaranjan** 02:11
**EIPIP Meeting 55 **
Date and Time: Wednesday, May 04, 2022, at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/130

**poojaranjan** 13:31
<@!683653554631868440> We are hoping to discuss "Core EIPs in an Executable Spec World" in today's EIPIP meeting. If you have any suggestions or concerns to the proposed proposal, please feel free to join or share with us.

**poojaranjan** 13:32
Starting in less than 30 mins

**poojaranjan** 13:32
Join Zoom Meetinghttps://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 13:57
EIPIP Meeting 55 starting soon!

**poojaranjan** 14:14
<@!689161464829050960> is there a chance, you can maybe join the EIPIP meeting

**sky.cactus** 14:51
<@689161464829050960> Is it possible to make it so the "Changes" don't include files who only changed by way of their filename changing due to moving to a new path?

**samwilsn** 14:52
Yeah

**samwilsn** 14:52
Just takes some work.

**sky.cactus** 14:52
I think that would help a *lot*.

**samwilsn** 17:46
https://github.com/ethereum/execution-specs/issues/508

**timbeiko** 22:11
<@572164844313247764> going to move the EIP translation discussion here to not crowd <#745077610685661265>

**timbeiko** 22:11
Would you want to translate _all_ EIPs, or only the ones which are currently live on mainnet?

**galaxybloom.** 22:14
What would be most useful? Maybe start from current and work backward? Part of the benefit for me would be familiarizing myself with the EIPs, so working from front to back or back to front (so to speak) would be fine. I wouldn’t want to translate dead proposals and probably only proposals that have reached a certain interest threshold, going forward?

**timbeiko** 23:14
Right, so I think there are two parts to something like this

**timbeiko** 23:15
1. Actually translate content
2. Set up proper internationalization infra

**timbeiko** 23:15
What I'd recommend for (1) is basically forking the EIP repo, and starting to translate EIPs which are Final.

**timbeiko** 23:16
Then, finding a mechanism for how we merge that back into the EIP repo in a coherent way is a whole other task. We'd probably want to have a good amount of translated content before we start thinking about that. Also, there are a lot of discussions about how to update/change the EIP process (see today in <#745077610685661265>, along with talks of splitting ERCs out of EIPs), so you'd probably want to wait until that has stabilized before finding how to best support translations

**galaxybloom.** 23:41
Ok, I’m on it. 👍🏻 <@552133098075193354>


### 2022-05-05

**sky.cactus** 04:23
Even if the specifications are translated, the English ones will always be the official source of truth.

**sky.cactus** 04:24
I'm curious how many developers/potential developers we have who don't speak English but are working or want to work on Ethereum?

**sky.cactus** 04:24
While there are *definitely* many end-users who don't speak English that we should be targeting, I'm less confident there is a large collection of developers who don't speak English.

**sky.cactus** 04:24
This belief stems from the fact that it is relatively hard to learn to program in the first place without speaking English, since documentation for every language and most libraries is in English.

**sky.cactus** 04:26
I'm sure there exists non-native speakers who would benefit from translation, and there may be very small number of individuals who don't speak English at all who would benefit.  But we should make sure we are weighing that against the production and maintenance costs of translating.

**sky.cactus** 04:26
The maintenance in particular worries me a bit.  Maintaining translations can become pretty difficult, especially if you want them integrated into the primary process in some way.

**samwilsn** 14:55
As far as I know Sphinx supports internationalization, so EELS should be able to support this should we pursue it.


### 2022-05-06

**sky.cactus** 08:10
Gah.  Stupid bot.  Just create a PR against the EIP and the bot should auto-merge them.

**sky.cactus** 08:28
After slogging through 150 EIP emails and having 95% of them be ERCs... I'm starting to weaken my position on "we should just wait for the executable spec".  😖

**samwilsn** 23:47
<@425279588009246720> are you opposed to https://github.com/ethereum/EIPs/pull/5026 being merged?

**samwilsn** 23:47
(it was, accidentally)


### 2022-05-08

**sky.cactus** 18:15
Not me.  😆  We have a few people I think who have expressed interest in ERC work.


### 2022-05-09

**poojaranjan** 16:31
I suppose it will still be an EIP - Standard Track (ERC) and will be reviewed by EIP editors who are open to review ERC category proposals. However, we are looking to increase the number of qualified reviewers who maybe able to help us with reviewing ERC proposals.


### 2022-05-17

**poojaranjan** 22:38
EIPIP Meeting 56 
Date and Time - Wednesday, May 18, 2022, at 14:00 UTC
Agenda - https://github.com/ethereum-cat-herders/EIPIP/issues/136


### 2022-05-18

**poojaranjan** 13:53
Starting in less than 10 mins

**poojaranjan** 13:53
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 13:54
cc: EIP Editors ( <@425279588009246720> <@683653554631868440> <@301186049323958275> <@543900561460822016> <@689161464829050960> )

**samwilsn** 14:10
Sorry, I'm going to drop off, not feeling well.

**lightclient** 14:46
hope u feel better <@689161464829050960>


### 2022-06-01

**poojaranjan** 02:10
EIPIP Meeting 57 
Date and Time: Wednesday, June 01, 2022, at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/141

**poojaranjan** 13:31
starting in 30 mins

**poojaranjan** 13:31
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 14:01
<@543900561460822016> would you be able to join

**poojaranjan** 15:53
✨ EIPs Insight (May 2022) ✨ 

2 `Final` EIPs, 17 new `Draft` EIPs and 4 EIPs moved to `Stagnant` status. Read full EIPs Insight report 👇 https://hackmd.io/@poojaranjan/EthereumImprovementProposalsInsight/https%3A%2F%2Fhackmd.io%2F%40poojaranjan%2FEIPsInsightMay2022


### 2022-06-04

**sky.cactus** 04:20
<@552133098075193354> Is `EIP-2364: eth/64: forkid-extended protocol handshake` live in Geth?

**sky.cactus** 04:21
I would like to wait to merge it as final until it is live in at least one production client, just to avoid it needing to be mutated after it is final.

**sky.cactus** 04:23
cc <@206016661470314496>

**sky.cactus** 04:24
Same question for `EIP-2464: eth/65: transaction announcements and retrievals`.  Is that live in a production client?

**potuz** 05:57
<https://github.com/ethereum/go-ethereum/pull/20234>

**sky.cactus** 05:57
I'm assuming that has made it to a production release at this point.  😄

**sky.cactus** 05:58
Any idea on 2364 <@755590043632140352>?

**potuz** 06:02
Yeah it was in the release notes for 1.10.0 of geth, let me find the PRs

**potuz** 06:07
I think this is the easiest, not sure if this is all of that EIP, but scroll to the les/4 section here <https://github.com/ethereum/go-ethereum/releases/tag/v1.10.0>


### 2022-06-05

**chris2_2_2** 17:05
Has anyone submitted an EIP for the diff bomb delay to August-Sept yet? If not should/can I do so to help things along? I assume I can just copy most of EIP-4345 https://eips.ethereum.org/EIPS/eip-4345 and just change the block #.


### 2022-06-06

**sky.cactus** 08:19
https://eips.ethereum.org/EIPS/eip-5133

**chris2_2_2** 13:33
Ah thanks sorry didn’t see it on eth magicians

**poojaranjan** 17:17
<@&595685821026271242> 👆


### 2022-06-07

**sky.cactus** 07:30
Need an `ethereum` GitHub organization admin to block this user from the organization repositories.  They are aggressively spamming the EIPs GitHub repository, and only organization admins can block.  cc <@642887713246150666> in case you happen to know who owns the `ethereum` organization on GitHub.

**sky.cactus** 07:31
Note: I have deleted most of their comments and reported many, but they keep making more.

**sky.cactus** 07:33
Instructions for how to block: <https://docs.github.com/en/communities/maintaining-your-safety-on-github/blocking-a-user-from-your-organization>

**poojaranjan** 12:42
I will try sharing the message and above instructions.


### 2022-06-13

**chris2_2_2** 17:14
How do proposals on eth magicians and eth research differ? I thought they all appear on eth magicians but seems like they don’t now?

**jgm** 17:17
They can go anywhere, there just has to be somewhere they can be discussed.

**timbeiko** 18:37
yeah, we usually default to eth magicians for EIPs. I actually didn't even notice EIP-5133 used ethresear.ch until after I posted a comment on the thread 😅

**joshuaisbuilding** 18:39
Did you get this sorted? If not send me an example (even just a PR with you deleting their comments) and I’ll make a request.

**sky.cactus** 18:39
I haven't seen them spam in the last couple days, so maybe?  No one responded directly.  🤷

**sky.cactus** 18:40
Or maybe GitHub finally banned them.

**joshuaisbuilding** 18:40
Sorry, I don’t monitor these channels. If it happens in the future feel free to ping me.

**chris2_2_2** 21:35
Ty for the answers


### 2022-06-14

**gcolvin** 14:44
The https://ethresear.ch  site long predates the Magicians.  And way back when we were not too concerned with where the discussions-to link went.  We've tightened that up since, but I think the Ethereum Research site remains a perfectly good place.

**chris2_2_2** 14:48
Ty was wondering about the difference.


### 2022-06-15

**poojaranjan** 01:31
**EIPIP Meeting 58 **
Date and Time - Wednesday, June 15, 2022, at 14:00 UTC
Agenda - https://github.com/ethereum-cat-herders/EIPIP/issues/146

**poojaranjan** 01:35
<@683653554631868440> as stated in your comment, there wasn't any decision made on the "Core EIPs in an Executable Spec World" and this item is back  on the agenda. It would be nice if you can join. 
<@552133098075193354> left a comment that he may join after 30 mins.
 <@689161464829050960> would be good to have you too for this item.

**poojaranjan** 01:36
Anyone having any strong preference on the item, please join or leave a comment.

**gcolvin** 03:44
Thanks for the reminder, Pooja.  It's on my Calendar, and I just set my alarm.

**poojaranjan** 13:29
Starting in 30 mins 
Join Zoom Meetinghttps://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2022-06-17

**sky.cactus** 14:57
<@&595685821026271242> ☝️

**sky.cactus** 14:57
Bleh, whoever banned the person didn't ban-and-delete-message-history.  😖

**paulj** 14:59
I did, but it didn't seem to work 🙃

**sky.cactus** 15:00
Will need someone to manually cleanup all of the channels then.  😢

**paulj** 15:04
Ok, did a search for "Bro" and deleted everything that came up, but of course if I miss anything please flag it. Thanks.

**mrfwashere** 16:07
It’s worth knowing that when banning on desktop client, the default setting is to delete the last 24h, but on mobile the no delete option is selected by default and must be changed <:PES_SadShrug:646092743378206760>

**mrfwashere** 16:07
Caught me a few times before I realized


### 2022-06-20

**timhc22** 18:19
hey is this the best place to talk about this one: https://github.com/ethereum/EIPs/issues/2983

and your response here <@301186049323958275>: https://github.com/ethereum/EIPs/pull/2980#pullrequestreview-489649992


### 2022-06-21

**sky.cactus** 02:33
The best place for a more permanent discussion would be the discussions-to link for the EIP.

**sky.cactus** 02:34
If you want an informal discussion, https://discord.gg/FNS6JztT is probably a better choice.

**timhc22** 02:48
<@301186049323958275> more specifically, I'm asking in regard to this comment:


https://github.com/ethereum/EIPs/issues/2983#issuecomment-1133602595

**timhc22** 02:49
More specifically around deploying a 2983

**timhc22** 02:50
(happy to jump into cat Herders and ask there if better)

**sky.cactus** 02:52
That link is the approximate place to ask questions.  It is worth noting that it is unfortunately not uncommon for an EIP author to disappear.  If that is the case here and you are passionate about moving a a standard like this forward, then your best option is to create a new EIP with yourself as the author.

**sky.cactus** 02:53
You may want to try mentioning the authors in that comment first though, just in case they have not subscribed to the issue discussion.

**timhc22** 02:53
That's really helpful thanks Micah!


### 2022-06-22

**edson.eth** 10:55
I was looking at the latest EIPIP meeting. Wrt the reference implementation in Python, I read portions of the Yellow Paper and some of the beacon spec previously. Looking at both, the Yellow paper definitely is the higher barrier of entry for me as a developer. I agree with moving to creating a reference implementation in Python.


### 2022-06-24

**gcolvin** 23:44
I repeat myself, but I have no objection to there being a Python reference implementation.  So far as EIPs go, my concern is that they should not require a Python implementation.  At this point it's a blocking objection for me.


### 2022-06-25

**phabc** 01:10
For an EIP's motivation section, should it include rationale for why certain things were omitted from alternative EIP proposals? Or does that below in a discussion?

**sky.cactus** 03:47
That is good content for the Rationale section.

**sky.cactus** 03:47
The motivation is "why is this generally a useful thing", the rationale is "why were specific decisions/trade-offs made".

**killari.** 08:32
Python does not sound like to be the best reference implementation language because it doesn't have typing. Will the implementation have some checks for types?

**samwilsn** 14:13
Yep! We use mypy to do static type checking. You can see more at https://github.com/ethereum/execution-specs/tree/master/src/ethereum


### 2022-06-29

**poojaranjan** 02:54
EIPIP Meeting 59 
Date and Time:  Wednesday, June 29, 2022, at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/152

**poojaranjan** 13:33
Starting in ~30 mins
Join Zoom Meetinghttps://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**timbeiko** 17:56
At the end of the EIPIP call, Micah and I had a good conversation about what exactly is valuable about keeping EIPs as part of the executable spec process. The first bit is obviously the recognition of the name. The second one is having a single ID to refer to changes (and this is the easiest thing to align across specs outside of EIPs). The third, is to have a single place to specify higher-level aspects of a change that can potentially though many parts of Ethereum. 

Micah has moved me towards thinking that "EIP" may not be the right way to think about it, but perhaps it's more something of a "design document" for changes. The EIP template is rigid, links can't be included, etc. whereas a great design document probably has multiple links (incl. to the specs themselves), perhaps some diagrams, etc. 

IMO this might be an interesting idea to explore. One thing I think is a must-have is a central place for these to live that's easy for people to find. Right now, our status quo is "a bunch of random hackmd docs" and that's far from ideal.

**timbeiko** 18:00
One thing that still irks me about this is that the name "Ethereum Improvement Proposal" is really appropriate for these types of changes, and I'd almost prefer renaming everything that's not a core EIP to something else, regardless of where things end up, repo-wise 😅

**timbeiko** 18:01
ERCs can be renamed to ERCs, networking EIPs could move to a "design document" format too, "Interface" could probably also become ERCs, and Meta/Informational probably also fit with a "design document EIPs" world

**timbeiko** 18:02
And the follow up if we do that, is what does it actually buy us? It's roughly back to splitting the ERC/EIP repo. We still need people to be "design document editors" 😅


### 2022-06-30

**poojaranjan** 20:51
✨ EIPs Insight (June 2022) ✨ 

4 EIPs promoted to Final. 9 EIPs are added to EIPs repository in Draft status and 1 EIP in Living status. Read report 👇 

https://hackmd.io/@poojaranjan/EthereumImprovementProposalsInsight/https%3A%2F%2Fhackmd.io%2F%40poojaranjan%2FEIPsInsightJune2022


### 2022-07-01

**gcolvin** 02:03
I'm sorry I had to miss the call.  Doctors...

 I think the EIP template has become too rigid over time, drifting too far from IETF approach that <@191378736254287874>, <@492808720615604251> and I partly took as a model, and as I recall we intended our stricter BIP-style template to be subject to some editorial discretion and deference to the author.  And I don't recall links being forbidden, and certainly included too many of them in my proposals. What we do need is EIP-1 guidance on the sparing use of the highest-quality available links, with proper citations to the published literature where available.  Without them Motivation and Rationale sections can be littered with bald assertions.

**gcolvin** 02:21
So I think there is room to bend the EIP style guide to suit our growing needs.  Unlike <@301186049323958275>, I have no problems with Meta and Informational EIPS.  I'd suggest they could be used judiciously along with high-quality references to pull together a reasonably complete set of design documents.

**gcolvin** 02:21
But (I repeat myself) I can't think of the reference implementation as a design document.  It's a client, and it will need its own repo and a dedicated team, just like any other client.  I take it that when clients go Final they tag the code that goes on the mainnet, and at that time the relevant EIPs can be updated to reference it.  From there the EIP remains subject to errata if it does not describe the behavior of the mainnet.

**gcolvin** 02:34
And I'd suggest that we could keep the reference implementation in sync with the EIPs by linking the client team's PRs back to the relevant EIPs.  If we want to close the loop the EIPs can then be updated to refer back to the client teams's PRs.  But not until the EIP goes Final.  And again, the client team needs to take the lead on this.

**chris2_2_2** 04:03
It would be nice if there was a set eip template so if you want to submit one you click a button fill in the form and automatically get assigned an eip number. It then gets posted once it passes initial review. I remember the last eip I submitted I just choose the next sequential number  and that was wrong.

**sky.cactus** 06:12
The design document that Tim is referring to would be something new.  A place to describe the architecture of large changes, like proof of stake, stake withdraws, or "sharding" (which isn't really sharding anymore).

**sky.cactus** 06:12
These documents would be quite unconstrained, IIUC I think Tim's main desire is to have a single place to host/store/render theme and a mechanism for giving them unique identifiers (e.g., numbers).

**sky.cactus** 06:14
Presumably they would be littered with mutable links, references, images, flow charts, sequence diagrams, etc.  We may want to enforce some standardized header for indexing and table presentation reasons but generally they would be "anything goes".

**sky.cactus** 06:14
For large projects, the design document would likely come first, and then individual specifications would come later in the process (EIPs).

**sky.cactus** 06:16
For something that crosses many pieces of Ethereum (e.g., touches JSON-RPC + Execution + EVM + Wallet + Consensus), you would draft a separate specification for each isolated piece (right now that is EL + CL + Wallet, but in the future we may break things apart more) and the design document would be the thing that binds them all together in a cohesive way.

**sky.cactus** 06:17
Someone who is just building an execution client though and doesn't care much about the overall architecture would be able to just focus on the highly technical and very constrained specification document (e.g., EIP), while someone wanting to understand the system as a whole would use the design document.

**sky.cactus** 06:17
Something that only touches EL (for example) could also have a design document, but I would like to think it wouldn't be a requirement if the author didn't want it.  For example, I don't feel a design document is necessary to push back the difficulty bomb.

**sky.cactus** 06:19
I think for the work you are doing on the EVM <@683653554631868440>, a design document would be valuable and possible right in line with what you are looking for.  It would be a place where you can rapidly iterate pretty much unconstrained and draft a very clear document.  Then later in the process when things are further along a formal specification would need to be created (EIP or execution spec, depending on which route we end up taking on that front), but that wouldn't be the *starting* place for a large change.

**sky.cactus** 06:20
This would also let you have one monolithic document that describes the overarching set of changes you are proposing long term, even if they get spread out across multiple hard forks (with each hard fork getting one or more specification changes along the way).

**sky.cactus** 06:21
https://raw.githubusercontent.com/ethereum/EIPs/master/eip-template.md  While it isn't a GUI wizard, you basically just create a pull request with this copied and filled in.

**gcolvin** 19:10
Currently we have various approaches to subroutines and procedures from myself and the Ipsilon team. Those are currently specified in 4 or 5 EIPs and a couple of PRs on those.  Not ideal.  A Magicians thread might be the  best place for discussing them, and we might have the EVM Summit coming up.  An Informational EIP might be best for laying out the resulting consensus  at a conceptual level.  This might amount to the design document you have in mind.  A Meta EIP might be appropriate for specifying the mutual dependencies among the agreed on set of EIPs that specify the new opcodes and associated validation rules.  Taken together we would have a complete set of specifications.

Going forward I think that kind of structure might serve your requirements.  If we don't want to use the Informational EIP for the high-level design then we need a new category of document. 
Am I at least in the ballpark?  <@301186049323958275>, <@552133098075193354>

**gcolvin** 19:43
PS.  My current work has spanned too many changes of the rules to be following the current ones, so I'll just keep on iterating work on the Drafts.  But in general I don't have problems with Drafts changing a lot as they get reviewed and implemented.  And I don't have a problem with work evolving from smaller EIPs towards an overarching design, or the reverse, or some mixture.  You can't herd cats.


### 2022-07-02

**sky.cactus** 04:34
I would prefer a new system, as I see the EIP process as a standardization process, and a design document is not a standard but more like documentation.  I'm generally not a fan of "using EIP process because it already exists", and would rather build a process that is specific to our needs.

**gcolvin** 14:00
I understand. You have a much more constrained view of things than I do.  My take is that 
* establishing a new process is much harder than evolving an existing one
* maintaining design documents has a big editorial component
* design documents are going refer to a set of EIPs anyway
* the EIP number sequence is well engrained by now

**sky.cactus** 14:02
If we had an abundance of EIP editors I think I would be inclined to agree more.  My issue is that it is easy to just shove new work on a group who is already overtaxed, but that isn't a healthy long term solution.  By spinning up a new process, it forces people to think about and solve the editorial problem.

**sky.cactus** 14:02
If we just bend an existing process, it is easy to just pretend that the manpower will magically expand to handle the new load.

**gcolvin** 14:03
We need to leverage peer review and to take the load off.

**sky.cactus** 14:03
(hint: manpower won't magically expand, and too much expansion will likely lead to a contraction in manpower as people quit from burnout as we have seen in the past)

**gcolvin** 14:12
This has been explored in a few places, but -- the bot could be changed to not reject drafts with misspelling, just provide report.  But reject Drafts that don't fit basic formatting issues.  Most of the time no human needed to get things in as Drafts.

AND a Draft somehow should (must?) have a Magician(s) to volunteer as a peer reviewer to work with the authors.  Then the main task of the Editors is coming to consensus that a draft is ready for status changes -- to Review, Last Call, and Final.

**sky.cactus** 14:13
Teaching the bot to do things requires work, which is precisely what we are short on.

**gcolvin** 14:18
I understand.  Of course once taught it saves work.  We can also allow Drafts to have more problems at first -- with only warnings for most things .  I think that means a simpler bot-- and deal with them later.

Most important point is that editors are taking on too much work.  Like academic journals we need to push that work onto peer reviewers.  The Magicians exist for that explicit purpose.

**gcolvin** 14:19
By the time a proposal gets to an IETF editor I think much of what we are trying to do is already done.

**gcolvin** 14:56
As for the top level design documents, an alternative:  It is common to maintain a single living document that explains and specifies an entire system.  A good example is the Wasm repo, which holds both the formal specification and the reference interpreter.
https://github.com/WebAssembly/spec

**gcolvin** 16:22
I'd love to see the reference client presented as a document in the form of Knuth's Literate Programming.  <@689161464829050960> 
https://en.wikipedia.org/wiki/Literate_programming
This document, or collection of documents, could serve as the design document and top-level spec, and could subsume the relevant EIPs by reference.

**gcolvin** 17:07
https://nbdev.fast.ai


### 2022-07-03

**_shemnon** 00:28
Seeking an opinion from the editors.  The GraphQL EIP (https://eips.ethereum.org/EIPS/eip-1767) has not been updated for the london/EIP-1559 changes.  Would the correct course be to open a new EIP amending 1767 or to update EIP-1767.  For reference the status went from draft to stagnant in Sept of 2021.

**_shemnon** 00:28
Meta questions are what would it take to get an RPC ERC from draft to accepted, and how to handle interface evolution in RPC EIPs (London won't be the last fork updating what data should be in RPCs).

**samwilsn** 03:29
Literate programming

**samwilsn** 03:31
Updating the current one or creating a new one are both valid options. Really depends on how active the authors of the original are.

If they're around to approve PRs (perhaps adding new authors), I'd recommend updating the original. If they aren't, then you'll have to make a new EIP.


### 2022-07-04

**_shemnon** 17:10
meta question, will the exeicution-apis repo integrate with the EIP process?  Will those changes be merged in or has it become a new path for RPC specs.  Are RPC specs kind of like the ERC specs for smart contract level interactions like Token and NFT interfaces?

**sky.cactus** 17:55
Tentative plan is to keep execution-apis separate from the EIP process.  That being said, I don't know if anyone is maintaining that repository (not that the APIs were maintained when they were EIP managed either though).

**_shemnon** 18:29
We should formalize the split then and make it explicit.  This may help the ERC split question.

**sky.cactus** 20:06
I believe it is "official", though there may be some docs that need updated.

**_shemnon** 20:41
Adding notations and URLs in the relevant RPC EIPs is what I think is missing.


### 2022-07-05

**timbeiko** 17:46
Thinking about it more , I do feel like the "design documents" make the most sense as EIPs. I'd be happier in a world where we use EIP-X as the design document, and then link to whatever numbering version in the specs (e.g. an incrementing branch number in the EL/CL specs which are separate) rather than creating a new process for these design documents. Ideally, I'd even prefer to have the numbering version in the spec match the EIP number, but feel less strongly about that bit 🙂


### 2022-07-06

**ra_bit** 05:01
<@552133098075193354> Hi, Tim. I found that there's no ACD meeting notes update on https://github.com/ethereum/pm. Where can I find the latest ACD meeting notes?( #140/#141)

**abcoathup** 07:24
Twitter summaries by Tim:
#141: https://twitter.com/timbeiko/status/1540328722892480513
#140: https://twitter.com/TimBeiko/status/1535310908997570560

**ra_bit** 09:47
oh, got it, thanks a lot! Will the summaries of future ACD be updated on github?

**timbeiko** 13:06
Yes, but sometimes the notes lag a bit. There may be an open PR on the repo to add them…!

**poojaranjan** 14:43
yes, there are open PRs https://github.com/ethereum/pm/pulls


### 2022-07-07

**anetteth** 13:12
I'd suggest these to be shared on Magicians forum. We can even create a thread for it and share there EIP Insights. I think it will be super helpful to share it with wider community 🙂


### 2022-07-12

**sky.cactus** 13:05
It would seem someone forgot to pay the Travis-CI bill.  😬 
<https://app.travis-ci.com/github/ethereum/EIPs/requests>
>  Owner ethereum does not have an active subscription. 
<@642887713246150666> do you know who to talk to about this?  EIPs aren't being checked at the moment.

**poojaranjan** 13:22
I can share with a few folks, who maybe or may know the right person to look into it. Thanks for pointing this.

**sky.cactus** 13:22
ASAP, as EIP merging is halted until we resolve it.

**poojaranjan** 13:23
on it!

**poojaranjan** 13:31
Looks like the issue was brought in some other chat a few hours ago.  Team is looking into it 👍

**poojaranjan** 14:20
As communicated by the team, the issue is resolved now.

**poojaranjan** 21:27
EIPIP Meeting 60 
Date and Time: Wednesday, July 13, 2022, at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/153


### 2022-07-13

**sky.cactus** 05:06
<@642887713246150666> The issue mentioned yesterday doesn't appear to be fixed.

**sky.cactus** 05:07
Still getting this error on CI run attempts as of 12 minutes ago:
> Owner ethereum does not have an active subscription.

**sky.cactus** 05:07
You can see all of the attempted runs here: <https://app.travis-ci.com/github/ethereum/EIPs/requests>

**samwilsn** 06:12
https://github.com/ethereum/EIPs/pull/5236 might be related.

**sky.cactus** 06:16
Related in the sense that we can sidestep having to pay our bill with that?  😬

**sky.cactus** 06:22
<@689161464829050960> Since you are around, if you want to review that PR it would be good to get it merged ASAP if we reach quorum on it as Travis is currently down.

**samwilsn** 06:25
Wasn't sure if we were in the middle of migrating between CI providers or something.

**sky.cactus** 06:25
I didn't realize it was such a simple migration prior to that PR.

**sky.cactus** 06:25
So while previously I had commented that it would be nice to switch to GH Actions, I assumed it would be a lot of work.

**sky.cactus** 06:26
However, it appears it is just a matter of converting file formats more or less.

**samwilsn** 06:27
done

**poojaranjan** 13:18
Yes, I have communicated it to the team as Pandapip1 also reported this on ECH discord, yesterday.

**poojaranjan** 13:34
Starting in ~25 mins

**poojaranjan** 13:34
Join Zoom Meetinghttps://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2022-07-14

**sky.cactus** 05:53
Normally I don't override other EIP editor decisions, but I feel pretty strongly that it was inappropriate for <@543900561460822016> to allow EIP-5000 to have that number.

**sky.cactus** 05:54
The evidence is incredibly strong in pointing to the author at least running a number sniping bot, and at worst also running a spam bot to drive the numbers up.

**sky.cactus** 05:55
Issue #4999 was a spam bot (since deleted) and within the same exact minute #5000 was created.

**sky.cactus** 05:55
cc <@689161464829050960> since you also commented on the PR.

**sky.cactus** 05:56
Spammers are a serious problem, and if this person was also the spam issue creator I would advocate for banning their primary account from the repository entirely.  We can't prove that though, but at least we shouldn't allow them to benefit from Sybil attacks against the repository.

**sky.cactus** 05:58
Looking at the PR history, it appears the author just blatantly ignored Sam's number assignment and lightclient didn't notice it since GitHub showed it as resolved.

**sky.cactus** 05:59
This makes me want to just delete the whole EIP in retaliation for what appears to be a blatant attack.

**sky.cactus** 06:01
cc <@425279588009246720> as well since your name shows up in the discussion.

**sky.cactus** 06:04
I think given the evidence, I would want to hear a pretty strong defense from the author to not have the EIP deleted and them banned from the repository.  I can't see any reasonable explanation how this wasn't intentional.

**samwilsn** 06:18
Self-admittedly a sniping bot

**samwilsn** 06:19
Matt and I spoke about it. I didn't have a big enough problem with them getting a particular number to care that much.

**sky.cactus** 06:21
I have a *huge* problem with it.  https://github.com/ethereum/EIPs/pull/5255

**sky.cactus** 06:22
1. They number sniped.
2. They ignored number assignment by editor.
3. An editor is a co-author.
4. They *may* also have run a spam bot.

**sky.cactus** 06:25
To me this is an active attacker and should be dealt with most harshly.  This feeling is magnified many fold because an editor is a co-author and editors should be held to a far higher standard than regular users.

**sky.cactus** 06:26
If an editor actually executed the attack I would lobby to have them removed as an editor as we don't want people in positions of power who are inclined to abuse that power.  Since they are just a co-author I'm assuming for the moment that they were unaware of the shenanigans because I am a fan of giving benefit of the doubt, but I think because of the association this case should be handled with extreme prejudice.

**sky.cactus** 11:12
<@689161464829050960> We should move the EIPW bot over `ethereum/eipw` and the action to `ethereum/eipw-action` or `ethereum/eip-bot` I think?

**lightclient** 13:05
I asked them to go ahead and update they're EIP and resolved the number conversation. The authors are extremely valuable contributors to the space and I don't want to fight them about the number. In the past we gave EIP-3000 away despite the author opening the PR with no content, I felt this was a similar enough of a situation to accept the EIP.

So yes, 1) they sniped it - is that explicitly against the rules though? And if it were, is it even enforceable? 2) I asked them to update offline - I should have communicated over the issue, but I had also asked Sam in the past about the number and he said didn't feel strongly enough to fight about it and I already had a channel open with the authors discussing the numbering and a few other issues so I just mentioned a few things to fix over that channel. 3) Alex is an editor, but even more so, he is a valuable contributor to ethereum. I'd rather not nickel and dime long term, trusted contributors to the protocol over eip numbering. 4) it's possible they created some spam issues before 5000, but the others have assured me this isn't the case and I don't have any other option to take their word for it

**sky.cactus** 13:07
We have been seeing more and more number sniping lately, and I am starting to suspect there is even more that we miss because it isn't *painfully* obvious (e.g., 5000 in the same minute as a spammer is pretty obvious, but a nice palindrome that is 30 minutes after a legitimate issue is less obvious).

**sky.cactus** 13:08
Currently, when authors do this there are no repercussions whatsoever, which means there is no risk in just trying it.

**sky.cactus** 13:08
I think we need to have there be *some* risk to this behavior.

**sky.cactus** 13:09
What bothers me more about this one than the sniping though is the blatant disregard of the editor assigned number and the fact that Alex is a co-author.

**sky.cactus** 13:09
I have an incredibly strong stance against abuse of power as that is how we maintain legitimacy.  With your past exploitation of the process to snipe an EIP number, and now Alex being on a snipe that was even contested by other editors, it feels like we are on a very bad path and we need a strong course correct.

**lightclient** 13:11
I take responsibility for their disregard of the editor assignment - they had messaged me privately about the number and after discussion with Sam I gave them the go ahead to use 5000

**sky.cactus** 13:11
This makes things even worse...

**sky.cactus** 13:12
It means EIP number assignment is turning into an old boys club where you just gotta know the right person and you can get what you want.

**sky.cactus** 13:12
This is exactly the class of thing that leads to rampant corruption in governments, favor trading and knowing the right people to skirt the rules and get away with bad behavior.

**sky.cactus** 13:13
To an outside observer, we now have Alex, Matt, and Sam all colluding in some backroom deal to get number 5000 (prime real estate).

**sky.cactus** 13:13
And they would largely be right (which makes it so much worse!)

**lightclient** 13:35
To be clear, Sam wasn't involved in anyway beyond me asking him several weeks ago if he felt strongly about the renumbering

**sky.cactus** 13:36
Yeah, that is why I said "largely" right.  😄  Unfortunately, the nuance is likely lost on the casual observer.

**sky.cactus** 13:36
And Sam *was* involved in the backroom discussion aspect (rather than public discourse).

**lightclient** 13:36
It was involuntary though fwiw

**lightclient** 13:37
I don't like this situation but I didn't feel like they had broken an explicit rule and was inclined to give them the number on the basis of their contributions to the space over the last 7 years

**lightclient** 13:38
I would've preferred we just not go after shiny numbers anymore, but unfortunately people still desire them

**sky.cactus** 13:38
To remain credibly neutral, I am of the opinion that repeat contributors (and especially EIP editors) should get even *less* leeway.

**sky.cactus** 13:39
I would fight tooth and nail to stop Vitalik from getting a nice number if he tried for it, for example.  To the point of forking Ethereum or building a competitor.

**sky.cactus** 13:39
Ethereum: Micah's Original Vision

**lightclient** 13:39
Ethereum: Micah's Fair Numbering Vision

**samwilsn** 13:47
Agreed.

**timbeiko** 14:02
The thing is Vitalik being an author _makes_ the number good 😛

**sky.cactus** 14:03
Like Chuck Norris?

**sky.cactus** 14:03
I think if we are going to let this issue off with just a number change, we should *at least* pick the worst number possible.  I'm thinking 5159, because it is so easily confused with 1559 and your searches for it will probably auto-correct to 1559.

**samwilsn** 14:46
Heh. Why not 4998, like I originally suggested?

**sky.cactus** 14:46
It still has a double number, and is not terrible.

**samwilsn** 14:49
Sure, whatever floats your boat.

**samwilsn** 15:40
Who has permissions to do that on `ethereum`? I can add them as admins on my repos to make the move.

**sky.cactus** 15:42
I think <@642887713246150666> knows who to contact.

**poojaranjan** 15:44
Let me try reach out the team. <@689161464829050960> I will DM you.

**samwilsn** 15:44
Thanks!


### 2022-07-15

**killari.** 07:02
I don't like that being a big name in the field gets you preferential treatment on the process. I think this should not be allowed. I feel strongly that this is wrong and should not be tolerated

**sky.cactus** 07:32
<@689161464829050960> Can we special case this line:
```
eip: <to be assigned>
```

**sky.cactus** 07:32
Right now it complains about being a non-negative integer.  Would be better if it said nothing or mentioned editors asking for number assignment, or said "please wait for an editor to assign you a number".

**sky.cactus** 07:33
Actually, at the moment you get two errors on that line, one for "not a non-negative integer" and one for "this file's name should be `eip-<to be assigned>.md`".

**sky.cactus** 07:33
Note: I am *super* happy with the bot commenting on the PR, so consider this a low priority nit pick.

**sky.cactus** 07:35
Similar it would be nice if there was a special case for `[CC0](https://creativecommons.org/publicdomain/zero/1.0/).` that just suggests changing it to a relative link, rather than complaining about no external links.

**sky.cactus** 07:36
Is there a way to make it so the bot will comment on the PR when it makes the suggestions?  They don't show up in the discussion page at all nor is there email notification, so I'm worried users won't actually see the suggestions.

**samwilsn** 14:08
So an actual PR comment, in addition to the annotations it adds now?

**sky.cactus** 14:08
In a perfect world, the bot would do a PR review with suggestions/comments on each line just like a human.

**sky.cactus** 14:08
I'm guessing that is hard though, so next best would be to at least have the bot let the user know via a comment "hey, check out the files tab to see initial feedback/suggestions".

**sky.cactus** 14:09
At the moment there is zero notifications.

**samwilsn** 14:09
That's a good idea.

**samwilsn** 14:14
Would you rather:

```
= help: an EIP editor will assign a number
```

Or would you prefer matching the text `<to be assigned>` and squelching the error?

**sky.cactus** 14:19
Hmm...

**sky.cactus** 14:20
I would have to think of it, my gut is on the fence.

**killari.** 18:11
https://twitter.com/ashekhirin/status/1547241124296794112 eip5000 is being advertised :/

**sky.cactus** 19:32
Further strengthens my resolve to punish severely.

**samwilsn** 20:13
In any case, we should come to a resolution quickly.

**samwilsn** 23:16
So this is done, but the action needs additional permissions. It Just Worked ™ on my test repository.

**samwilsn** 23:16
See: https://github.com/ethereum/EIPs/runs/7366356552?check_suite_focus=true

**samwilsn** 23:18
cc. <@543900561460822016> <@301186049323958275>

since I think you both have permissions on the repo.


### 2022-07-16

**sky.cactus** 04:59
What additional permissions?

**sky.cactus** 05:02
Hmm, is there no way to do it from the action itself?

**sky.cactus** 05:02
Feels like hitting the API isn't the right solution here.

**sky.cactus** 05:06
This is how you would do it from within an action.
```ts
import { getOctokit } from '@actions/github'
getOctokit(process.env.GITHUB_TOKEN).rest.issues.createComment({ owner, repo, issueNumber, body })
```

**sky.cactus** 05:06
And I don't *think* it requires any additional permissions?

**sky.cactus** 05:08
I'm kind of liking dragging this out, because it makes it so the number gets stickier before we change it, to further break things for the authors.

**sky.cactus** 05:12
I have never before considered a coup to take over the EIP editing process, but stopping favoritism/favor trading/backroom deals is apparently the thing that may turn me into an illegitimate dictator.

**samwilsn** 05:29
That looks exactly like what I'm doing: https://github.com/SamWilsn/eipw-action/blob/05f5d561028480a566b756424fa2c657268897b5/src/main.ts#L116-L124

**sky.cactus** 05:29
Hmm...

**samwilsn** 05:29
I think the action has read only permission

**samwilsn** 05:31
https://github.com/ethereum/EIPs/settings/actions at the bottom, I think.

**samwilsn** 05:45
I think you overestimate my participation in this, and am a little offended you're saying I participated in collusion. Not to throw Matt under the bus too much, and perhaps what I said could have been interpreted as consenting, but that was certainly not my intent:

> /me just applies the rules as I understand them.

> Do whatever

[...]

> I don't really care if people snipe, but I firmly believe in consistency

> And I _seem_ to remember that Micah had renumbered an EIP that had sniped a number

> You have the same authority as I do, so if you want to give them 5000, go for it 😛

> I just don't think it's fair.

The conversation this excerpt is from took place on the 29th, and I had no idea the EIP would be merged as 5000 two weeks later.

I did also attempt to raise the issue earlier here: https://discord.com/channels/916516304972824576/916713912970412103/966513513671565353

**samwilsn** 05:49
_was also the newest editor at the time, so I hope you can forgive me defering to a vetran ^^;;_

**sky.cactus** 05:49
This does help add some context, thanks.  I personally think that the appropriate action for you in this case would have been to tell Matt to bring it up with the other editors if he wanted to ignore the status quo behavior on this, though it does seem (from that snippet) that you pushed back on it a bit and merely were acknowledging that you aren't a dictator.

**sky.cactus** 05:50
Something something evil triumphs when good men do nothing.  Though, I recognize that pragmatically this is a *really* blurry thing to implement in reality.

**samwilsn** 05:50
I'll make sure to raise any contentious issues in a public channel going forward

**samwilsn** 05:51
Like using `ERC-N`... 😠

**sky.cactus** 05:52
I thought you favored switching to ERC-N in internal links?

**samwilsn** 06:01
Nope

**samwilsn** 06:01
EIP for everything

**samwilsn** 06:01
There's even a lint in `eipw` for it!

**samwilsn** 06:02
I appreciate you editing your comment btw ❤️

**samwilsn** 06:45
I'm about to go to bed, so I'll just leave some words that I've barely thought about so I'll have some interesting reading tomorrow morning. First, I don't think anyone involved needs an explicit punishment. In the grand scheme of things, considered solely on its own, this is a very insignificant dispute between editors over what digits to assign to a blob of text. Yes, it has implications, but at its core, it's basically nothing.

I think the two things we need to do to improve the process here are:

1. From now on, discuss any potentially contentious actions in public, either here or in the ECH discord. Get participation from those you know feel strongly, and don't consider silence consent. Maybe put this in EIP-5069?
2. Add a rule explicitly prohibiting vanity EIP numbers to EIP-1, if it isn't already mentioned.

**killari.** 06:52
hmm a rule that eip editors should not collude?

**sky.cactus** 06:52
I feel like if we need that rule then governance is already lost.

**killari.** 06:52
that was my non-written point of the message :p

**sky.cactus** 06:57
I agree that the specific issue at hand is insignificant.  If the issue at hand was somehow contained to that I would care far less.  What concerns me far more is the *willingness* of editors to take an action that they almost certainly know is contentious among the editors at best and is against the de facto rules at worst.  Worse, they did so in a way that appears to attempt to avoid/prevent engagement with the other editors (private conversations rather than public) implying intentional subversion.

As Killari alluded to, if we have editors that are actively trying to subvert the system I don't think there exists any set of rules we could implement that would address the root problem.  What we need are editors who don't try to subvert/game the system.  This is certainly a hard problem, and one that every system of governance suffers from with with no known foolproof solution.

**sky.cactus** 06:58
We can create a bunch of rules that try to constrain the actions of the editors so they are limited in what they can do and there are well define grounds on which we can then exert punishment, but a clever editor who wants to subvert the rules will eventually find a way and we'll be right back in this situation again and again, constantly adding rules and complexity.

**sky.cactus** 06:59
For context, the two things I hate more than just about anything else in the world are bullies and people who abuse power, so this particular issue is certainly hitting me in a soft spot and possibly clouding my judgement (or giving clarity, if you agree that abuse of power is one of the worst sins imaginable).

**sky.cactus** 07:17
It has Read and Write.

**sky.cactus** 07:17
Hmm, I wonder why EIP-Bot can do it but your bot cannot then?

**samwilsn** 14:08
Is the bot a GitHub App perhaps? They have different rights than actions.

**samwilsn** 14:08
So far, https://github.com/ethereum/EIPs/pull/5275 is my only hope 😛

**samwilsn** 14:08
It seems to be an often requested feature, but no one has any idea how to make it work.

**samwilsn** 14:23
Hm, no luck.

**samwilsn** 14:28
This might be a workaround: https://stackoverflow.com/a/71683208

**sky.cactus** 14:32
I don't think so?  I think it is just a regular ol' GitHub action bot.

**samwilsn** 15:26
Hm, it is using a different access token though.

**samwilsn** 15:27
I could try that one?

**sky.cactus** 15:27
It isn't using the built-in GITHUB token?

**samwilsn** 15:28
`eipw` is using: `${{ secrets.GITHUB_TOKEN }}`

EIP-Bot is using: `${{ secrets.TOKEN }}`

**samwilsn** 15:29
This is why I wanted to delegate the GitHub side of things to someone else 😉

**samwilsn** 16:34
<@555483069038198827> when you get the chance, can you take a peek at https://github.com/ethereum/EIPs/pull/5240 ?

Also, apologies for the open/close spam, but I'm also using the PR to test some build changes 😅

**samwilsn** 16:35
https://github.com/ethereum/EIPs/pull/5240#issuecomment-1186234078 🎉

**sky.cactus** 16:55
What was the trick?

**samwilsn** 16:56
Switching to a `pull_request_target` trigger instead of `pull_request`. The workflow definition comes from the base branch instead of the pull request so it gets a write token, or at least that's my understanding.

**samwilsn** 23:32
Alright, someone needs to explain how this happened: https://github.com/ethereum/EIPs/runs/7373731082?check_suite_focus=true


### 2022-07-17

**sky.cactus** 04:40
The file name was originally missing the .md extension, not sure if that is related.

**samwilsn** 05:59
The commit it checked out was `d768349edc60fa38c0c4d3b66fcee3602fb1a083`, but the latest commit from the PR was `15da963a87310a6bee2ff5291f1d607d4897e336`.

`d768349` is from a completely different PR.

**samwilsn** 07:53
Instead of pulling from the pr, it's pulling from the base branch... so either we can comment but don't get the correct pr, or we get the correct pr and can't comment.

**samwilsn** 07:54
I put up a revert to get back to useful lints for now.

**sky.cactus** 08:57
What you are saying doesn't make sense to me.

**hrkrshnn** 09:58
Re EIP-5000: I do admit to using a script that used the Github API to submit the PR once 4999 was available. This is something entirely my doing, and axic and chfast were not involved in this. However, the adjoining spam was unrelated to this, and I had nothing to do there.

In the end, I disagree with the renumbering: The EIP-1 does not forbid 'sniping', nor is there a precedent here (No merged EIP was renumbered due to sniping: see https://gist.github.com/hrkrshnn/9417b2f9d1ecc4365e39db3ec13a7513 for some data). There is a conflict of interest with Sam and 5000--he admitted to wanting 5000 for one of his own EIPs.

**sky.cactus** 13:25
Normally we tell the author "no" before merging the draft, as Sam did.  The problem here is that lightclient and the authors (unclear which of you) made some kind of private deal to overrule Sam's comment and the defacto policy of disallowing sniped numbers.

**hrkrshnn** 13:41
> Normally we tell the author "no" before merging the draft

If the data above is correct, no merged EIP was renumbered due to sniping so far.

> the defacto policy of disallowing sniped numbers. 

This policy is not documented in EIP-1, nor is it  enforceable. What is the minimum amount of time that has to pass between two issues for the second one to be not considered 'sniping'?

> made some kind of private deal to overrule Sam's comment

There were no private deals made here.

**sky.cactus** 13:43
See https://discord.com/channels/595666850260713488/746566142700814426/997128214298234901

**sky.cactus** 13:47
We have rejected many author attempts at number sniping in the past, and all of the editors know this which is why Sam told you no when you first submitted the EIP.  The problem here is that this EIP was given special treatment (for some reason), and one of the authors is an editor and the special treatment was agreed to in a private discussion (not public discussion like other authors who try to appeal).  The EIP process **must** remain credibly neutral first and foremost because it is a core part of the Ethereum governance process.  Even if everything that happened was completely innocent, the public record (which is all we have to go by) paints a pretty disturbing story that significantly damages the credible neutrality of the EIP process.

**hrkrshnn** 14:17
> We have rejected many author attempts at number sniping in the past, and all of the editors know this which is why Sam told you no when you first submitted the EIP.

Again, no evidence of an EIP in eips.ethereum.org that was renumbered due to sniping. Lack of precedence, and an ill-defined problem overall--should one wait an hour from the previous issue before it's sniping? Is the GitHub's centralized UI the only way to submit a proposal? 

There were also no private deals here. I did have a real life conversation with lightclient about `muldiv`, among other things. If you are comparing this to 'corruption in governments', 'attack', and 'bullying', you need concrete evidence of these 'deals'. If anything, it looks like the editors samwilsn and pandapip1 were bullied by you into approving https://github.com/ethereum/EIPs/pull/5255 as evident by their initial disagreement with your proposal, and eventual approval after your insistence.

**sky.cactus** 14:56
See https://github.com/ethereum/EIPs/pull/5222#pullrequestreview-1035115671 for a recent renumbering.  This is a recent one (this week), but this happens pretty regularly as number sniping is not at uncommon and if you dig through history you'll find a bunch.

**sky.cactus** 15:06
Credible neutrality is all about perception.  What *actually* happened behind closed doors doesn't matter.  What matters is that the defacto rule we (editors) have about disallowing number sniping was not followed for this EIP while it is followed for many others, and the reasoning and discussion around it was not held in a public place.  You can claim all you want that nothing sketchy happened behind the scenes, but what matters is whether or not the process *appears* to be captured or not.

A process can be neutral, but not *credibly* neutral if external people looking in on the system cannot tell whether it is neutral or not.  Similarly, a process can be credibly neutral while not actually being neutral if one can manage to hide corruption well enough.  We want the EIP process to be both actually neutral and credibly neutral.  At the least this event tarnishes the credibility of our neutrality, at the most it indicates a failure of actual neutrality (e.g., if you were given 5000 because you know lightclient in real life and were able to persuade him in a way that most authors cannot).

**hrkrshnn** 16:34
1. This is a ridiculous example: how is this number sniping? It was made 3 hours 25 minutes after the issue 3221--which coincidentally was opened by another editor. This keeps on showing how these unwritten-rules are so arbitrary.
2. I've the data on eips.ethereum.org: and none of them indicates a renumbering due to sniping: https://gist.github.com/hrkrshnn/9417b2f9d1ecc4365e39db3ec13a7513 Bringing up new/unmerged and currently open PRs is not adequate precedent.
2. This seems to showcase an even more dangerous issue here: there is the proposal to auction off EIP numbers: while I'm indifferent to the proposal, all these seem to give the perception that some editors are trying to earmark numbers that they want to be auctioned off in the future. Coincidentally, the number 5000 is also mentioned in the proposal. https://github.com/ethereum/EIPs/issues/5082

**sky.cactus** 16:39
Why does your script skip issues?

**hrkrshnn** 16:41
I can try to analyse issues as well.

**samwilsn** 16:42
The `GITHUB_SHA` environment variable specifies the hash that `actions/checkout` clones from git.

With a `pull_request` trigger, `GITHUB_SHA` contains the latest commit from the pull request's source branch. Also with `pull_request`, the authentication token only has read-only permissions.

With a `pull_request_target` trigger, `GITHUB_SHA` contains the latest commit from the pull request's target branch. With `pull_request_target`, the authentication token has read-write permissions.

**samwilsn** 16:46
I have also been somewhat concerned about the apparent conflict of interest between militantly preserving vanity EIP numbers, and the proposal to sell them.

**sky.cactus** 16:47
The militant opposition to EIP sniping came first, the sale was an idea to address the problem in a way that makes everyone happy.

**samwilsn** 16:48
So your script looks at the file name, and checks to see if the file name matches or doesn't match a PR?

**hrkrshnn** 16:49
Yeah, fetches all ids from eips.ethereum.org, checks the issue and see if you can parse the file name and if the ids mismatch. For example, for 5222, the script will tell you there is a mismatch.

**samwilsn** 16:49
Two further points:

I don't personally think there's anything wrong with preserving vanity numbers to sell them, I'm just worried about optics.

I don't believe that you, <@301186049323958275>, being militantly opposed to sniping has anything to do with raising more money through the sale of numbers.

**sky.cactus** 16:50
Well, the actual order was:
1. People spamming the repository to snipe numbers.
2. Editors following a flexible numbering strategy to override the defacto strategy when necessary.
3. People continuing to try to sneak past the censors and snipe numbers.
4. More aggressive anti-number sniping and discussions about how to deal with the problem.
5. Proposal to sell EIP numbers so people who want "special" numbers can get them, and we can use the proceeds to hire additional help to combat spam and generally provide better service.
6. More number sniping, and the first known successful petitioning of an editor to get away with a known snipe of a number.

**samwilsn** 16:51
Interesting. Besides 5222, I only remember one other EIP that was renumbered. I haven't been here that long though.

**leonardoalt** 16:52
About the optics part: if Micah is concerned about the optics of corruption, this should actually be a massive concern. Editors being arbitrarily harsh about obviously non sniped numbers like 5222 combined with the sale easily give bad optics

**sky.cactus** 16:52
I am pretty confident I have done it a few times at least.

**samwilsn** 16:52
_is a strong proponent of not picking an EIP number until the merge commit is created._

**sky.cactus** 16:53
What would that change?

**samwilsn** 16:54
It's much harder to control when an editor approves and the bot happens to run vs. the sequential issue number from GitHub

**sky.cactus** 16:54
How would the number be selected?

**leonardoalt** 16:54
<@301186049323958275> you're not the one who renumbered 5222 but you defended it

**samwilsn** 16:54
_left as an exercise to the reader_ 🤣

**leonardoalt** 16:55
That renumbering was completely arbitrary plus accused the poor authors of sniping even though there was zero evidence of it. That was basically bullying

**sky.cactus** 16:55
IMO it is less obvious to me that editors utilizing a scarce resource that they have to raise funds to actually pay people to do a job that is currently purely volunteer is not credibly neutral.  I can kind of see the argument, but I think it is fairly weak.

**samwilsn** 16:55
Completely arbitrary -> allowed
Implying sniping -> ehhh, probably unnecessary IMO

**sky.cactus** 16:56
For example, if we just asserted that "any number that is purely sequential, or a palindrome, or has two numbers in a row is not automatically assigned" I think that would be a reasonable and credibly neutral policy.

**samwilsn** 16:56
If I want to assign an EIP the number `2**256-1` I think I'm allowed, rules as written 😛

**sky.cactus** 16:57
I would politely request that you don't do that and you discuss with the other editors before going *that* far astray from our usual pattern.  😬

**leonardoalt** 16:58
Who exactly spammed the repo?

**sky.cactus** 16:59
If that is credibly neutral, then it is a small step to "if an editor thinks your number looks special in any way, they can assign a different number".  I can appreciate that is *slightly* less credibly neutral (anything that isn't autonomous is less credibly neutral) but as long as we apply the rule to everyone equally then I think we can maintain almost all credible neutrality.

**sky.cactus** 17:00
Spammers.  They are usually bot accounts, not people's real accounts.  For example, 4998 and 4999 were both spam issues/PRs (I forget which) that have since been deleted, and 5000 was sniped in the same minute that 4999 was created (which was within a minute of 4998).

**sky.cactus** 17:01
We cannot, of course, assert whether the author of 5000 was also the spammer or just waiting for 4999 to be taken with a bot and then quickly submitted the PR automatically, but if we allow that behavior then the obvious strategy here for number sniping is to run a spam bot to drive the number up to where you want and then snipe it and claim that you didn't run the bot.

**sky.cactus** 17:02
You can do a bit to obscure that, like running the bot for a bit *after* your snipe so it isn't totally obvious, or only run the bot for a small number of issues.

**hrkrshnn** 17:02
Issues 2531 until 2534 were spam created by a top 10 contributor to the repo (in commits).

**leonardoalt** 17:03
Diamond was spammed by the author himself and still got the number

**leonardoalt** 17:04
And that's a provable spam. 5000 and 5222 are not even close to that

**sky.cactus** 17:04
We don't catch everyone.

**axic3354** 17:04
I am just baffled with the process and discussions here, and really confused by the motivations. Want to first and foremost, with the strongest tone, reject the stark accusations made here about any of the EIP authors performing an "active attack".

I don't care about EIP numbers much. I do care about the direction this group is heading, and I am really worried about the direction.

As a side-note, https://github.com/ethereum/EIPs/pull/5270 is suggesting renaming to "5159", which actually is a number used by something else already (https://github.com/ethereum/EIPs/pull/5159). It seems the point here is to cause disruption and to make a point, at all costs.

Additionally this "5159" number seems to be selected on the basis that search engines would show "1559" instead of it (https://discord.com/channels/595666850260713488/746566142700814426/997141344294281286). The goal seems to be making the proposal obscure and forgotten. Is the aim for personal "punishment" more important than improving Ethereum?

Also refuting the claim of it being "advertised". Tweeting once, without even referring to the number beyond the URL (as that cannot be avoided), is far from advertising using the number.

**sky.cactus** 17:04
Which is why I argue we need to be more harsh when we *do* catch people.

**sky.cactus** 17:05
5159 isn't an EIP, which is all that matters for a valid alternative number.  That was just a PR someone submitted to make a change to an existing EIP.

**axic3354** 17:05
Potentially the editors have changed opinion and are willing to issue EIP numbers which were used as an issue or PR, but *did not create an EIP*. This may be the decision reached by the group, but I think it is a bad direction to go.

**axic3354** 17:06
When the numbering scheme was designed, it was clear that one could find the original PR by just going to the number.

**axic3354** 17:06
This will cease to be the case and people will be directed to random content if conflicting numbers are assigned.

**sky.cactus** 17:06
And then people started spamming and sniping to get special numbers.

**axic3354** 17:06
Do you have a list of spamming, and a separate list of "confirmed sniping"?

**sky.cactus** 17:06
This is considered very acceptable.  You can look at GitHub history quite easily, and it doesn't really matter.

**axic3354** 17:06
And also define what sniping means?

**sky.cactus** 17:07
5000 was sniped, already admitted to by your co-author above.

**axic3354** 17:07
I want to be on the same page understanding the term.

**sky.cactus** 17:07
2535 was spammed and sniped (I think maybe before my time, or I missed it).

**sky.cactus** 17:07
Sniped meaning you sit around waiting for `next-eip-number` to be the one you want and then you quickly swoop in to create your EIP so you get that number.

**samwilsn** 17:07
Sniping means posting a pull request with the intent to snag a particular issue number.

**sky.cactus** 17:10
You are correct, 5159 is intentionally chosen as punishment in order to regain credible neutrality since 5000 was acquired through sniping and private petitioning and against the suggestion of another editor in public.

**axic3354** 17:10
Can you explain objective issues with this? Assuming the persons are not disrupting the process spamming?

**sky.cactus** 17:10
It incentivizes spamming.

**axic3354** 17:11
Do you have this data?

**sky.cactus** 17:11
No, we don't keep track of it because historically all of the editors have agreed (more or less) on this topic and have followed the same set of loose rules.

**axic3354** 17:11
Can you remember at least 2 cases for each?

**sky.cactus** 17:12
2525 was brought up above as an example of both spamming and sniping.  5000 is spamming and sniping (though the author claims it they were not the spammer, but we cannot verify this claim).

**sky.cactus** 17:12
If someone wants to dig through history you will find more I think, only a few hundred EIPs to look at history for and the script above should help narrow the scope.

**leonardoalt** 17:13
I find it quite problematic that you keep implying that the authors also spammed it, especially when connected to your apparent wish to be a dictator

**sky.cactus** 17:13
I am stating that the fact that we can't know is *exactly* the problem.

**leonardoalt** 17:14
It's a quite serious accusation imo, which you don't seem to have any intention of actually finding the correct information

**sky.cactus** 17:14
I'm not accusing, I'm stating we cannot know so we have to design incentives around that fact.

**leonardoalt** 17:14
Innocent until proven guilty

**samwilsn** 17:14
It doesn't matter _who_ is spamming, allowing sniping creates an incentive to spam.

**leonardoalt** 17:15
Dictators might indeed go around that

**sky.cactus** 17:15
* We cannot know *who* a spammer is if they use a new account.
* Creating a GitHub account is quite cheap/easy.
* If someone wants to snipe a number they can create a new GH account, spam, and then snipe the number they want.
* By disallowing "special" numbers, we disincentivize the spamming behavior (which we know people will do to get a number).

**samwilsn** 17:16
If we were using violence to enforce our rules, I'd agree with this principle, but since all that is at stake is a handful of digits, I think we can allow more false positives 🤣

**sky.cactus** 17:16
Yes, the general premise here is that if *nobody* gets a special number then we don't have to worry about people spamming to get special numbers.

**leonardoalt** 17:16
Even when there's zero evidence like in 5222?

**axic3354** 17:16
What is your criteria of "special number" because it is not stated anywhere in EIP-1. One may find that a lot of numbers can have special meaning to people.

**kevaundray** 17:17
You could have the bot hold a counter and whenever an maintainer approves an EIP, the bot chooses the current counter number or the next one. So even if maintainers collude, they have a 50% chance of getting a particular number.

**sky.cactus** 17:18
It is intentionally vague to prevent gamification.  I *personally* do a bit of digging if I see a palindrome multiple consecutive digits, or repeated pairs.  I have some other criteria that I choose not to share specifically to prevent people from gaming the number selection process which is defined as "Editors pick the number".

**samwilsn** 17:18
Yeah, there's a ton of options for that. You could even just pick a random `N` digit number, and re-roll on collision. If it's done at merge time, there's no way two Pull Requests will collide (unlike picking randomly when the PR is created.)

**sky.cactus** 17:18
We have discussed changing the way number selection works, but up until today our existing strategy was super simple and worked well.

**sky.cactus** 17:19
Given that all EIP editors are volunteer and we already have way more work than time, we have opted to go with "simple" rather than "good".

**kevaundray** 17:19
I thought that the sequential property was desired? Since it implies that one EIP came before another?

**sky.cactus** 17:20
Tim likes it for that, I don't personally care about sequentiality.

**samwilsn** 17:20
Maybe we go with a `eip-yyyy-mm-dd-x.md` naming scheme lmao

**samwilsn** 17:20
(also don't change the numbering format, I just wrote a bunch of lints for it.)

**sky.cactus** 17:20
With time of merge as the date?  Given how slow EIP editors are to merge, this would definitely address the problem.  😛

**axic3354** 17:20
Btw <@301186049323958275>, could you explain how happened that your retained force-merge rights, but every single EIP editor got it revoked without notification in 2021?

**sky.cactus** 17:21
Lightclient and I both have them.  The idea was that we were (at the time) the most active editors and a security best practice is to *not* give privileges to everyone if you don't need to.

**axic3354** 17:21
That was one point which made me consider that the EIP editorship has some people as "more equals", and pushed me to the side of reducing my workload.

**samwilsn** 17:22
As a counterpoint, I've had to explicitly reject getting write-access to the repository.

**axic3354** 17:22
Security best practices may dictate that, but courtesy with the editor group would have dictated a discussion, but at the bare minimum notifying other editors about this "behind the door" discussion.

**samwilsn** 17:22
Several times

**sky.cactus** 17:23
You have passed up lightclient recently for contribution rate, so we may force it on you.  😆

**sky.cactus** 17:23
There was discussion, in the meetings that lightclient and I regularly attend and many of the others who were removed don't attend.

**sky.cactus** 17:24
(this was at the time the decision was made, now more editors attend which is good)

**axic3354** 17:24
I think that is a bad excuse. Notifying other editors here, prior to the decision, would have been a burden?

**axic3354** 17:24
I have just brought this point up, because it shows there are some weird dynamics here.

**sky.cactus** 17:27
I'm not sure why you are bringing this up now.  Greg brought it up quite a while ago and we engaged with him at the editor meetings and in here quite a bit on the subject.  It feels entirely unrelated to the discussion at hand regarding number sniping, spammers, and PR 5000.

**sky.cactus** 17:29
If your thinking that I'm trying to take over the EIP process and PR 5000 is somehow related to that, it is probably worth a reminder that I have been actively seeking someone to replace me for quite a while, and have been advocating heavily to reduce the scope of the EIP process as much as possible and transfer most of the content I care about to new locations (like the executable specs repository and JSON-RPC specs).

**axic3354** 17:30
I am not sure what to think, but there are various things happening in EIPs which I find curious.

**sky.cactus** 17:30
I only do EIP editing because I care about Ethereum, I care greatly about it remaining credibly neutral (non-compromised/captured governance and no appearance of capture) and no one else has stepped up to the task sufficiently for me to walk away and be confident things will continue to get done.

**sky.cactus** 17:30
We do have some new editors that have really helped a lot, and I'm optimistic that I can walk away "soon".  😬

**sky.cactus** 17:31
I strongly encourage you to come to the EIPIP meetings and engage more here.  That is the best way to both understand why we do what we do, and to influence the path taken.

**axic3354** 17:32
I have stated since they started that it is in conflict with my other meetings.

**sky.cactus** 17:32
Hmm, I don't remember that.  We might be able to move it to another day though.  I recommend talking to Pooja about that.

**axic3354** 17:33
To be honest, my motivations levels have plummeted especially since the tone of these accusations.

**axic3354** 17:34
To the point that I am not even sure anymore this is the right community for me trying to submit EVM improvements to.

**sky.cactus** 17:34
If you tell me that you weren't engaged in the number sniping, nor were you engaged in the spam, nor were you aware of the private petition to keep number 5000 I'll believe you.  It doesn't change anything in my eyes though because the issue here is in the credibility of our neutrality, and since your name is still on the editors list the standard needs to be set very high (above reproach) for EIPs you are an author on.

**sky.cactus** 17:35
The point here being that it doesn't matter if *I* believe you.  What matters is what a third party who doesn't know you or your motives thinks when they see visible behaviors (like your name on editor list, and your name on an EIP that received special treatment).

**axic3354** 17:39
I think what you wrote kind of feels like what a prosecutor and a judge would say 😅

**sky.cactus** 17:47
If by that you mean it is dispassionate, then that is the intent.  The goal here is to try to ensure that Ethereum governance (and by extension the EIP process) remains credibly neutral, regardless of my feelings on the matter or my connection with any of the parties involved.

**axic3354** 17:50
I mean it in a way where the trial is only held by the prosecutor and a judge, without anyone else on the accused's side.

**gcolvin** 21:10
https://github.com/ethereum/EIPs/pull/5255#issuecomment-1186534390

**gcolvin** 21:26
I've lost track of all of this, but would like to acknowledge that everyone has reasons to be upset, and then just drop it with the understanding that we need to do a better job of reaching consensus before acting and that we need to stay civil.

**gcolvin** 21:27
On the issue of PR numbers, they should simply be the PR number of the first Draft.  The only reason an editor should need to set them is if a bot can't.  And even then the editor has to use a PR# to maintain a *chronological* sequence of numbers *without duplicates*.  Making sham PRs to get to a nice number is obviously not OK.  (Keeping things chronological also precludes selling off unused numbers from the past.)

**leonardoalt** 21:32
> Making sham PRs to get to a nice number is obviously not OK

That is not what happened, both in 5000 and 5222.

**gcolvin** 22:05
I'm not talking about what happened.  I'm suggesting a  strong and simple policy to prevent problems going forwards.


### 2022-07-18

**sky.cactus** 06:00
What do you think we should do when people do spam the repository to get a desirable number?  What do you think we should do when people engage in not-quite-spam tactics to get a desirable number (like submitting unrelated but not entirely spam PRs to drive the number up)?

**gcolvin** 06:04
Use policy (and a bot?) to prevent the problem happening in the future and move on.  We Editors have survived far more consequential battles.  Thus the bot in the first place.

**sky.cactus** 07:02
If we automate the checks, people will just figure out ways to game them.  For example, if you disallow PRs within `n` minutes of a previous PR/issue, then people will just set their spam bots to wait `n` minutes.  If you disallow people from submitting multiple PRs in a row, they will just use multiple accounts.

**sky.cactus** 07:03
I don't think there is any specific policy we could come up with that cannot be gamed, which is why I favor the vague policy of "editors pick the numbers, not the authors" and then we trust editors to block any *perceived* attempts at sniping/spamming/gaming (it doesn't really matter if they are actual attempts, since false positives are not a problem as it just means someone gets a number other than the PR).

**sky.cactus** 07:06
Of course, that suffers its own problems as editors can choose when to enforce the policy and when not to, which is the failure that occurred here.  The standing policy of not allowing sniping/gaming was overridden by an editor because of what appears to be favoritism for the authors.

**sky.cactus** 07:07
So either we create a strict policy that prevents editors from playing favorites but enables authors to game the system, or we create a loose policy that allows editors to play favorites but prevents authors from gaming the system.

**sky.cactus** 07:08
Up until this incident, we had been going with the latter and it was working well (though we did miss some).  This incident created uncertainty that we can trust editors not play favorites, which complicates matters greatly because if we can't trust the editors to not play favorites then I feel like we have bigger problems.

**killari.** 16:01
Picking numbers at random, or merge timestap could be ones

**samwilsn** 16:33
How hard would it be to improve the EIP-Bot to create merge commits (a la bors)? My preferred policy is to only assign an EIP number at merge (either randomly or sequentially), followed by "editors can pick arbitrarily to disincentivize sniping".

**killari.** 16:35
hmm, I dont even know what EIP-Bot does or how its written

**samwilsn** 16:36
Oh, yeah. That was more a question for those that work on it, following up on your comment

**samwilsn** 16:37
It decides who are the required approvers for any PR

**samwilsn** 16:37
It's TypeScript, as far as I know.

**sky.cactus** 17:10
It is TypeScript.  Having the bot actually do commits is harder than having it comment/merge.

**sky.cactus** 17:10
I think it is possible, but more complicated than what we have right now.

**sky.cactus** 17:11
One option would be to have the bot pick a random unused number +/- 100 of the current PR, so you can't snipe with any amount of reliability and it is definitely credibly neutral.

**sky.cactus** 17:12
At this point though, I think the bigger issue is the process that allowed this specific EIP to get merged rather than the actual number sniping problem (though it seems like we need to solve the number sniping problem since it seems to be getting worse).

**samwilsn** 17:52
<.<
>.>

That's why `eipw` stays _far_ away from that

**samwilsn** 17:55
Have we not solved that? Don't unilaterally take actions you know to be controversial, and discuss such actions in public channels rather than private ones. I think <@543900561460822016> has agreed/will agree to those rules going forward.

**sky.cactus** 17:56
I don't think that will repair our credibly neutrality at all.  We see this in modern governments all the time where some politician or other person in a position of power will do a bad thing, then publicly apologize and promise not to do very specific bad thing again, then just do some other slight derivation of bad thing again in the future.

**sky.cactus** 17:56
I think to restore our credible neutrality we need to correct the "bad thing" at least, not allow it to stand and just apologize and move on.

**samwilsn** 17:57
Repairing is another issue. Yes, I think we need to renumber EIP-5000.

**samwilsn** 17:58
(delete, renumber, whatever)

**sky.cactus** 17:59
I *also* think that there would be value in ensuring we (editors) are ethos aligned on whether treating certain authors different than others is acceptable behavior or not.  This has come up in many contexts in the past (like Peter wanting to skip Last Call for ancient EIPs).

**lightclient** 18:09
Allowing a group of authors who followed the correct procedures for creating an EIP use the number they opened their PR under does not affect the credible neutrality of the EIP process. It is an open and fair system - anyone can obtain an interesting number if they desire. At the end of the day, the actual number is insignificant and only meaningful to the small number of people who follow EIPs religiously. This is turning into a much bigger deal than it actually is, and I request that you accept my acknowledgement that approving the EIP and overriding Sam without more public discourse was not appropriate and we move on.

**sky.cactus** 18:14
I think the root of our disagreement here is that you seem to hold the belief that a process can be credibly neutral while those in power exercise favoritism while I believe a process where favoritism is exercised by those in power is credibly non-neutral.

**sky.cactus** 18:16
(please correct me if my representation of your position is incorrect)

**lightclient** 18:18
I think the root of our disagreement is actually on the significance the number on an EIP carries. I think you're substantially overstating it. Your reaction seems more reasonable if an EIP was tacked onto a hard fork as a ride along for another favor.

**sky.cactus** 18:19
While the number sniping is what initially *triggered* my response, the significance I am placing on this issue is weighted very little by the number sniping and almost entirely on the rest of the process and the people involved.

**sky.cactus** 18:21
For example, I'm annoyed that 2535 got their number but I don't think there was a significant failure of credible neutrality on that one because it appears that it was just that none of us noticed the problem at the time.

**leonardoalt** 18:33
I guess you mean 2535, aka diamonds? Honestly it's not possible that that one was missed, everyone knew about the spamming back then. It was just decided to give the author a reprimand and go with it (I don't know who decided what)

**sky.cactus** 18:34
I don't believe we reprimanded them?  I looked through it recently and didn't see any indication that any editor noticed it until sometime after the fact.

**sky.cactus** 18:34
And yes, 2535 (edited).

**hrkrshnn** 19:01
This seems to be going in circles around three things: allegation of spam, number sniping and credible neutrality. Do you really think the EIP process is *credibly* neutral in the first place? The reviews are not even double-blind.

If you look at the issue 5222 in particular, the authors were accused of number squatting and had their EIP renumbered, despite no indication of the authors performing this. It's only after our protest that this decision was overturned. They seem to be two students and a professor trio, bullied by editors with arbitrary allegations. They were first time contributors and likely new to the space itself. 

To an outsider, all these sound deeply problematic. With calls for firing two other editors, bullying new contributors, renumbering / deleting EIPs, number policing, calling for a coup, and auctioning off numbers for profit.

**killari.** 19:39
I dont think he agrees on that. As he is fine in giving some people prefential treatment

**sky.cactus** 19:40
I think that is a separate point from the ones Sam listed?

**gcolvin** 19:45
We need to move on.   I hope we all agree that it won't happen again.  I hope we can agree that EIP numbers mostly were and going forward should be PR numbers.  Yes, people can still game that a little.  So be it.

**killari.** 19:46
cant they game it fully, and not a little?

**gcolvin** 19:48
How?

**killari.** 19:49
spam pr:s to get any number they like higher than current one

**killari.** 19:49
and someone needs to delete the spammed ones

**gcolvin** 19:55
Yes.  If it happens we have to deal with it.  If a little more (or less) automation would help, fine.  But we don't need to build a fortress that can repel all possible attacks, even rare ones.  Clean up the mess and block the user.

**killari.** 19:56
thats what happening in the current situation too?

**gcolvin** 19:57
>  Do you really think the EIP process is credibly neutral in the first place? The reviews are not even double-blind.
In an open-source word  reviews are not blind, they are open.

**killari.** 19:57
or are you saying we should block ppl involved with the sniping and move on?

**gcolvin** 20:04
I don't. much care about the current situation anymore, except wanting the dispute to end.  Going forward, yes, if somebody is causing problems with spam PRs, issues or other github abuse we can block them if need be.  But we can deal things as they arise.

**sky.cactus** 20:05
Things *have* arisen, and you are saying that we should ignore it and wait until things arise.

**gcolvin** 20:09
We have not ignored it.  We've been hashing over it for days.  I think the first Draft PR requires Editor approval, so people won't be in a position to start spamming PRs until they are already part of the community, as it were.  If they behave badly we deal with it.

**hrkrshnn** 20:09
That is completely fair. I wouldn't call it credibly neutral though. Here's a fun story: Donald Knuth once sent a paper under a woman's name to get more honest reviews. (See page 3 in http://www.math.upenn.edu/~wilf/website/dek.pdf)

**killari.** 20:11
thats because theres no single person that can just make a call how to deal with it. I guess theres no process in coming into consensus on what should be done here

**sky.cactus** 20:12
Anyone can create spam PRs/issues.  I know no one notices, but that is because I clean them up and report them every day of the week.

**gcolvin** 20:13
> no process in coming into consensus
Seems to be the real issue.  There used to be only three of us and the process was pretty informal.

**sky.cactus** 20:13
In this case, someone spammed the repository with issues using a brand new account immediately prior to PR 5000 being created.

**gcolvin** 20:14
> Anyone can create spam PRs/issues
We could start drawing EIP numbers off another sequence starting where we are now, so that at least the spam doesn't affect the EIP numbers.

**sky.cactus** 20:15
We can do a lot of different things to address the sniping issue in the future.  None of it will address the credible neutrality issue that is present here where the authors of PR 5000 were given special treatment that others are not given due to their connection to the EIP editors (this has been admitted to by the parties involved).

**gcolvin** 20:16
What's past is past.  Let's just establish a more neutral process going forward.

**sky.cactus** 20:16
We had a neutral process, and it was overruled by editors who don't think a neutral process is necessary.

**gcolvin** 20:17
Do they still think that?

**sky.cactus** 20:17
Yes.

**gcolvin** 20:17
Then that is what we need to discuss.

**sky.cactus** 20:17
Lightclient believes that it is acceptable behavior to give preferential treatment to well known members of the Ethereum community (as defined by the editor making a decision against the desire of other editors).

**sky.cactus** 20:17
I believe that is very unacceptable behavior.  Which is the impasse we are at now.

**gcolvin** 20:19
My latest suggestion makes spamming EIP numbers very difficult --  just take them sequentially as they come.

**sky.cactus** 20:20
As I mentioned, the number sniping isn't the real issue here IMO.  It is a combination of a disagreement on what is acceptable behavior for an editor, and (if it is decided that this was unacceptable behavior) whether it is important to "make it right" or a simple apology and pretend it didn't happen is appropriate.

**gcolvin** 20:22
To accept an apology is not to "pretend it didn't happen."

**lightclient** 20:24
I have already acknowledged that not discussing publicly my preference for accepting the EIP with the number under which the PR was made was a mistake on my part that I do not plan to repeat.

**lightclient** 20:30
However, I don't feel like the credible neutrality of the process has ever been up for debate. The authors contacted me about the number to contest Sam's decision, because they felt it was fairly obtained. I agreed that it was fairly obtained and approved it. I am easily reachable by anyone interested in contesting a decision made on their EIP, but I think we all prefer to discuss these things on the PR itself.

**sky.cactus** 20:31
This acknowledgement would ring more true IMO if it was accompanied by a willingness to agree to changing the number.  Just saying "muh bad" while continuing to lobby for your preferred outcome makes it come across as disingenuous.  To an outside observer, undoing the action reinforces the understanding that backroom dealings won't get you anywhere because even if you do get your PR merged, it'll just get reverted once it comes to light what happened.

**lightclient** 20:32
Because I still don't think there is anything wrong with the EIP getting the number it was opened under.

**sky.cactus** 20:32
I still think this is the real issue underlying this all.  You are OK with favoritism and preferential treatment which I consider to be wholly unacceptable for the any credibly neutral process.

**sky.cactus** 20:33
Sure, and this would be a relatively minor disagreement that we would discuss in the editor meeting if you were the one to originally review and merge it.  However, you weren't, Sam was, and he clearly and publicly assigned them a different number which you ignored after private discussions with them.

**sky.cactus** 20:35
I don't see how someone can see the process as credibly neutral when one editor just ignores editor number assignment without discussion because they think a particular EIP is "worthy".

**gcolvin** 20:42
Please, please.  Let us move on.  It's done. 

If PR numbers are problematic then I am proposing that the bot start assigning numbers from its own sequence.  I think we Editors agree we that we don't mess with the sequence - however derived -  or accept spam  PRs.  OK?

**sky.cactus** 20:47
If we do nothing we are incentivizing people to spam the repository (this is not a hypothetical, people have done this on multiple occasions in the past).  Also, this still doesn't address the core ethos disagreement on whether editors should be treating friends/well known authors differently from everyone else.

**gcolvin** 20:49
I really just want to find consensus on a policy going forward.

**gcolvin** 20:49
A policy that precludes that behavior.

**sky.cactus** 20:53
I have several problems with that strategy:
A. We had a policy (editor assigns the number, which Sam did) but it was ignored.  Creating a new policy doesn't stop editors from ignoring the policy again in the future.
B. If every time someone games the system we allow them to get away with it and then develop new rules going forward, we just incentivize people to game the system and we spend all of our time playing cat & mouse with them.  It would be much simpler to just not allow people to game the system in the first place (which is what our policy did previously by saying editors assign EIP numbers).
C. Ignoring the underlying ethos disagreement still leaves us in a situation where some editors think it is acceptable to treat friends/well known authors differently from unknown authors and this is very likely to cause tension again in the future.

**gcolvin** 20:56
This isn't game theory, it's people.   There were some unpleasant incidents and the people involved don't agree.  I don't care.

**gcolvin** 20:59
I'm suggesting a mostly automated system we agree to use and let the "ethos" question be.  Let the bot assign the numbers.  It's just a d@mn sequence already.


### 2022-07-19

**killari.** 04:02
thats what all this discussion is about trying to figure on what to do in the situation and then move forward. Theres just no consensus on how to do that

**killari.** 04:08
It's about that the editors did wrong and preferred their friends. I think such editors should  be removed, eip removed/renamed and then move on

**gcolvin** 04:13
There is no "be removed."  We work together by mutual consent.

**killari.** 04:17
well, it seems like the people are not ethos aligned. And EIP process should be completely different than other people believe. For me it sounds that lightclient believes that eip process should give preferential treatments for friends

**killari.** 04:18
I dont think eip editor should prefer friends over randoms

**sky.cactus** 09:22
<@683653554631868440> and <@543900561460822016>, you have both expressed that you think this issue is not worth spending a lot of time debating.  On the other hand, I believe this is a pretty critical issue that we really need to take the time to resolve properly.  If it is in fact the case that you think this doesn't matter and you just want the problem to go away so we can move on, then I recommend approving <https://github.com/ethereum/EIPs/pull/5255> and we can continue to address the ethos disagreement slowly over time in the calls and continued discussion here.  If, on the other hand, you think this is an important issue and it does matter, then we should continue discussing here and in the PR without the pretense that one or more parties involved in the discussion don't really care and think this isn't a big deal.

**gcolvin** 12:21
Yes.  Discussion of whether to merge this PR should go back to the PR, but I don't think the debate is helping anything and I don't care to engage.  It's so tedious I gave up reading it.  But as far as I can tell none of us acted in bad faith, and none of us want this to happen again.  I would once again suggest we concentrate here on getting our policy and tools together and move on.

**killari.** 13:17
I think it could be a good idea to generate EIP numbers somewhat randomly. And the number is only assigned when the eip is final, so its quite hard to grind

**killari.** 13:18
but it would be beneficial to have some kind of working name for the EIP before its final

**gcolvin** 13:55
>  it could be a good idea to generate EIP numbers somewhat randomly
Most organizations number documents sequentially, and documents are referred to by number.  That's how we've mostly been doing it, and no need to change.  Letting the bot assign sequential numbers gets rid of the gaps in the sequence.   Drafts are documents that need numbers too, and an editor's approval being needed to merge that first Draft makes sham transactions difficult enough, I think.

**killari.** 13:56
generally people don't value the documents numbers that highly

**killari.** 13:57
I think the issue is that the number is used as the name. If the number would not be used as the name of the document, we wouldn't have this issue

**gcolvin** 14:17
We have been following the RFC, BIP, and many other processes in assigning sequential document numbers, with occasional exceptions, and referring to documents unambiguously by number.  All I'm proposing is that we adopt (and automate) a policy of not making exceptions.  If we editors ignore our own policies we have a problem we can't fix with a bot.

**Deleted User** 14:38
I'm an outsider, but can't you just... ask for a nice number in your PR? This way everyone gets preferential treatment and their favourite numbers 🙂 With the assertion the EIP number will still stay close to the PR number to maintain sequentiality, e.g PR number 5042 => EIP-5050. This eliminates the need to snipe & accuse others.

According to EIP-1, the EIP Editors have the right to assign whatever number they want, so it's not a controversial change.

**sky.cactus** 15:21
That would leave editors in the position of deciding who gets the good numbers and who doesn't, which is a position I don't think we should be in.  I made a proposal a while back to auction off a bunch of good numbers, so people who care about that sort of thing have an avenue to acquire them and we don't have to make any decisions of who is deserving as editors.  Unclear if that will ever happen though.

**killari.** 15:25
a way to fund eip editor work and other stuff too

**gcolvin** 15:44
<@301186049323958275> are you OK with letting the bot assign sequential numbers?

**sky.cactus** 15:50
It will lead to gaming of the system still unless we do something to randomize it (which I'm fine with).

**gcolvin** 15:50
How is it gameable?

**sky.cactus** 15:50
People wait for number X to show up and then they quickly submit their draft.

**gcolvin** 15:51
That's fine by me.

**sky.cactus** 15:52
I'm not a fan of it because some people will create placeholder PRs (we have seen them do this in the past) when number sniping.

**sky.cactus** 15:52
We could wait to assign a number until merge time, which would help, but then it puts power of sniping in the hands of the editors and I would rather we didn't have that power.

**sky.cactus** 15:53
We could create some rule that says your EIP has to have some minimal level of completeness, but then we are basically back to the same situation we are in today where editors decide who gets what numbers (might as well not spend time authoring a bot in that case).

**gcolvin** 15:54
I'm suggesting we stop using PR numbers.  Let the bot assign them sequentially.

**sky.cactus** 15:54
I'm fine with that, but I don't think it changes any of the above arguments.

**gcolvin** 15:54
An editor has to approve the first merge of a Draft.

**sky.cactus** 15:54
And it requires engineering work, of which we don't have a lot of resources for (though Panda and Sam have been doing quite a bit lately, which is very nice).

**sky.cactus** 15:55
If we wait to assign a number until merge of the draft, then it gives editors the power to number snipe, which I would rather not have.

**gcolvin** 15:55
Editors can also agree to do it manually.

**gcolvin** 15:55
We have to trust each other.

**sky.cactus** 15:57
That would be ideal, but at the moment we are not ethos aligned on whether editors should be giving some authors special treatment or not.  If we don't resolve that, then I am pretty confident that under your proposed system some editors will number snipe for EIPs they like.  Not because we don't trust each other, but because we don't all agree on what is acceptable behavior for an editor.

**gcolvin** 15:59
I'm hoping we can agree to just number Drafts sequentially as they arrive.  How hard can that be?

**timbeiko** 15:59
Very weak opinion but monotonically increasing numbers are nice because they show relative age of EIPs

**gcolvin** 16:00
Exactly.

**sky.cactus** 16:00
Based on history, hard.

**sky.cactus** 16:00
I still don't think this is useful, but I also don't have a problem with it.

**sky.cactus** 16:01
EIPs all have a created date on them and we can present that more visibly if desired, or sort on EIPs page by that.

**gcolvin** 16:02
Sigh.

**timbeiko** 16:02
we don't refer to them by date, though 🙂

**sky.cactus** 16:05
This is the part I don't see value in.  If someone is talking about EIP-615, I don't find it valuable to know that it is older or newer than EIP-1559.

**sky.cactus** 16:05
(worth noting, 615 is Draft, 1559 is final; this choice is intentional for illustrating my point)

**atoulme** 16:06
Throwing an idea in the mix in the hope that it helps move things forward a bit:
How about making a list of "interesting EIP numbers" that may get sniped ahead of time?
Then the team should publish this list, and in the event that an EIP uses such a number, force folks to reissue.
This helps the problem at hand by explicitly communicating what the team doesn't want to see and allows to build consensus on the topic of interesting numbers. It's also relatively easy to enforce.

**sky.cactus** 16:07
Again though, I don't have a problem with sequential and wouldn't argue against it unless it brought with it complexity.

**atoulme** 16:07
I'll go mind my business elsewhere now, FWIW I do have an EIP that may look like sniping. I assure you it's more a reflection of my incompetence.

**sky.cactus** 16:08
This can help, though I'm confident we would "miss" some snipable numbers.  For example, 1337 is high value but wouldn't show up in an algorithmically generated list and it may get forgotten when generating the list.

**atoulme** 16:08
you can curate the list.

**gcolvin** 16:08
The first Draft hits.  The bot assigns the next number by a simple, useful rule. Editor must approve first merge, so spam is stopped.  If people "game" by waiting I'm not worried.  If editors game by overriding bot we have a different problem.

**sky.cactus** 16:09
For the proposal to work, we would need to identify the high value numbers in advance, and that is something I'm not confident we could do with 100% success.  Maybe we can do it with *enough* success that it doesn't matter, I'm just not sure.

**atoulme** 16:09
you are going to have to do it anyway. Why not do it in advance so it's done and well communicated?

**sky.cactus** 16:11
People can game this by creating placeholder PRs.  See <https://github.com/ethereum/EIPs/pull/3000/commits/e20d5f51e1c83fe32261565b246dcb4a397693df> for a historic example of this (the person squatted on EIP-3000).

**gcolvin** 16:12
The numbers _don't_ come from PR sequence.

**sky.cactus** 16:12
I *tend* to prefer fuzzy rules that are fairly enforced (like the one we have).  However, if they aren't fairly enforced then concrete rules are better, I agree.

**samwilsn** 16:12
So is this the current Best Known Solution: a bot that assigns a number in the draft merge commit sequentially, skipping a published list of known vanity numbers?

**sky.cactus** 16:12
Doesn't matter, a human can know what number is next and submit their PR as soon as that number comes up.

**gcolvin** 16:12
So what?

**sky.cactus** 16:13
I personally like "at draft merge, the bot picks a random number of PR +/- 100".

**gcolvin** 16:13
Do we disallow numbers with cool hex values?

**sky.cactus** 16:13
Do you find it to be acceptable behavior for people to create empty EIPs just to reserve a good number that they sniped?

**samwilsn** 16:13
Would that be okay with you <@683653554631868440>?

**gcolvin** 16:13
Simply waiting in line isn't spamming.

**sky.cactus** 16:14
I would also be fine with a number that is randomly selected +/- 100 but not based on PR and instead based on latest sequentially selected number.

**gcolvin** 16:14
The editors can reject spam EIPs.

**sky.cactus** 16:14
Then we are right back to subjectivity which is exactly the problem we have now.

**sky.cactus** 16:15
If we all agreed on how to fairly address spam/sniping/squatting then we could keep our current system and change nothing.  Any change we make should address the fact that the editors are not in agreement on what is appropriate behavior around number assignment, else we are better off making no change IMO.

**samwilsn** 16:15
How about:

a bot that assigns a number `N` in the draft merge commit, where `N` is the largest EIP number plus a random number, rerolling if it hits a published list of known vanity numbers.

**sky.cactus** 16:16
If it is sufficiently random and picked at merge time, I'm fine with allowing vanity numbers.  If you just get super lucky then congratulations.

**samwilsn** 16:16
(And as much as I don't want to, I'll implement it if we agree on it.)

**sky.cactus** 16:16
That was an unwise statement to make.  😆

**samwilsn** 16:17
Yeah, well this discussion is reaching the critical level of annoying me.

**samwilsn** 16:17
🤣

**sky.cactus** 16:17
I *personally* would prefer we just get the editors ethos aligned, but I acknowledge that is harder than just "engineering around the ethos disagreement".

**sky.cactus** 16:18
My worry is that if we engineer around the ethos misalignment, but that misalignment stays, then it'll just crop up somewhere else that may be even harder to engineer around.

**samwilsn** 16:19
Alright, so:

a bot that assigns a number `N` in the draft merge commit, where `N` is the largest EIP number plus a random number `R`, where `-101 < R < 101`, rerolling if it hits an existing EIP?

**linkorbust** 16:19
at this point it feels like a never ending "what-about-ism" of hypotheticals.. this needs to be put to bed. Also agree +1 with monotonically increasing makes it easy to tell the age/order.

**samwilsn** 16:20
Agreed. Using code to enforce philosophy will always be a workaround, but what else can we do, besides forking the EIP process?

**sky.cactus** 16:20
Talk more.  🙂

**linkorbust** 16:20
theres light at the end of the tunnel!

**linkorbust** 16:21
i think, im squinting

**sky.cactus** 16:21
These aren't "what-about-isms", they are "this-has-already-happened-before-and-will-happen-again-isms".

**samwilsn** 16:21
True, but we only get so much time on EIPIP meetings

**sky.cactus** 16:22
I would be fine with this, as I don't believe it is gameable.  I would also be fine with `N` being the largest monotonically increased number.  So if current EIPs are `1, 2, 3, 5, 10, 15` then `N=6`.  That would keep things more "compact" if that is a desirable property.

**sky.cactus** 16:23
My suggestion in *theory* could be gamed eventually if the dice rolls streaked in a way that you have a single hole in a string of 100 monotonically increasing numbers, but I'm fine with taking that risk.  😆

**samwilsn** 16:23
Er, so the smallest `N` that can be generated is the first hole, or that `N` is always the first hole?

**sky.cactus** 16:24
The first hole is `N` and `0 < R < 100` or something.

**samwilsn** 16:24
kk

**gcolvin** 16:24
Just append to the sequence, please.

**samwilsn** 16:25
Do you mean no randomness, or that new EIPs always have larger numbers than earlier EIPs?

**sky.cactus** 16:25
See https://discord.com/channels/595666850260713488/746566142700814426/998985389052276798

**gcolvin** 16:25
> new EIPs always come after earlier EIPs
Of course they do!

**samwilsn** 16:25
(edited)

**sky.cactus** 16:25
Greg is proposing that we just have a monotonically incremented number.  Basically the same as we have now, but instead of PR# it is some internally bot-tracked number.

**gcolvin** 16:26
yep

**sky.cactus** 16:26
I feel like we gain almost nothing from that, and it makes things harder.

**samwilsn** 16:26
So randomness is unacceptable <@683653554631868440> ?

**sky.cactus** 16:26
That is, it doesn't solve any problem we currently have and it requires engineering to implement.

**gcolvin** 16:27
The gaming mode that is most harmful is bogus Issues or PRs to bump the number.  Using an internal sequence stops that.

**sky.cactus** 16:28
It doesn't stop spam/squatting if you assign the number at PR creation time.
If you assign the number at merge time then it doesn't address the editor favoritism problem.

**gcolvin** 16:29
The solution to editor favoritism is for us to agree not to do that.

**sky.cactus** 16:30
That requires us to have a long and painful conversation that everyone in here seems to want to avoid.

**gcolvin** 16:30
We've already had that conversation.

**sky.cactus** 16:30
And the outcome is a realization that we are *not* ethos aligned right now.

**sky.cactus** 16:30
Some editors think favoritism is acceptable, some think it is unacceptable.

**gcolvin** 16:30
I've heard nobody say they want to play favorites going forward.

**sky.cactus** 16:31
So we have to continue talking until we can come to agreement, or we need to come up with a clever way to dodge the question, or we need to fork the EIPs repository.

**gcolvin** 16:31
I've heard nobody say they want to play favorites going forward.

**sky.cactus** 16:32
Lightclient has stated on multiple occasions that he thinks favoritism is appropriate and we should be treating long time/repeat contributors and core devs differently from drive-by EIP authors.

**sky.cactus** 16:32
This isn't a new position of theirs, and part of why we don't yet have a concrete rule on number sniping because we have never been able to reach full consensus on the topic.

**samwilsn** 16:32
I think this is the message <@301186049323958275> is referring to: https://discord.com/channels/595666850260713488/746566142700814426/997134746326941786

> [...] was inclined to give them the number on the basis of their contributions to the space over the last 7 years

**gcolvin** 16:33
I took that he was justifying past actions.  If not, <@543900561460822016>  can speak for himself.

**samwilsn** 16:33
True

**sky.cactus** 16:33
While I don't agree with this position, I do think he has a right to hold it and advocate for it.

**sky.cactus** 16:34
See https://github.com/ethereum-cat-herders/EIPIP/blob/9e967c97b7365f33411c33817b08e8c31fbff86e/All%20EIPIP%20Meetings/Meeting%20018.md#3-eip-number-squatting for a bit of history of this debate:
> [...] But I mean, this is this is Aragon, this isn't like some random group that has some random EIP. I think of all people to get the 3000th EIP, this is not the worst. [...]

**gcolvin** 16:37
I don't want to rehash this.  I've made a simple proposal.  If there are objections we can look at other proposals.  And I'm happy to wait for others to have time to think on this.  Next EPIP meeting is next week.

**samwilsn** 16:39
I'll open an issue _specifically_ for EIP numbering and summarize the two (?) options proposed so far. Sound good?

**samwilsn** 17:24
https://github.com/ethereum/EIPs/issues/5294

**killari.** 19:16
Its probably easier to create whitelist instead and try to explain why a number is not interesting :P

**gcolvin** 19:23
I like primes myself.  And Fibonacci numbers.


### 2022-07-20

**abcoathup** 02:13
EIP authors want numbers that have meaning to them. It is difficult to determine ahead of time what is meaningful to an author and what isn't.

I was formulating an EIP and ideally wanted a specific number.  I check the EIP repo almost every weekday, so when I saw the number I wanted coming up, I knew I needed to get my draft ready.
The number came up faster than I expected so I lunged at it when I saw it was available and manually opened a PR but didn't use bots and didn't create spam issues.

I was absolutely gutted to then get a different number issued by an editor but accepted it as a fair call.
 https://github.com/ethereum/EIPs/pull/4888#discussion_r823565852

I wanted a specific number and I opened a PR when it wasn't ready.  **I was guilty on two counts and the number was appropriately changed as per the current policy to reduce authors from attempting to snipe numbers.**

**abcoathup** 02:16
The perception is that "insiders" get treated differently rather than a consistent approach.
Random numbers would remove this perception around EIP numbers.

PR/4444 didn't have its number changed even though PR/4439, PR/4440, PR/4441, PR/4442, PR/4443, were all opened within a minute of each other, in possible attempt to farm a number.
https://github.com/ethereum/EIPs/pull/4444#discussion_r746638232

PR/4844 didn't have its number changed even though PR/4843 was missing for unknown reasons. (GitHub can remove spam issues/PRs)
https://github.com/ethereum/EIPs/pull/4844#issuecomment-1051648685

PR/4888 number was changed to a non-PR number for a manually created PR for a too early draft
https://github.com/ethereum/EIPs/pull/4888#discussion_r823565852

PR/5000 was requested to change its number for a bot created PR with spam issues prior and another editor merged the PR later without a number change
https://github.com/ethereum/EIPs/pull/5000#discussion_r850655921

PR/5222 number was changed to a non-PR number
https://github.com/ethereum/EIPs/pull/5222#discussion_r918475494

**samwilsn** 02:22
occasionally github completely removes spam issues/prs

**samwilsn** 02:24
so it's not entirely unusual

**abcoathup** 02:28
It is about perception, which is why my vote is for random numbers.  

The two PRs with numbers changed were for non-"insiders".  The two PRs which were merged without a number changed appeared to involve "insiders".

The goal is to reduce issue spam and any perception of preferential treatment.
EIP editors have enough to do without having to get into controversy about numbers which only the EIP authors care about.

**abcoathup** 02:35
I have removed the word suspicious and changed to missing for unknown reasons. (GitHub can remove spam issues/PRs)

**sky.cactus** 06:01
I think it is useful to include <https://github.com/ethereum/EIPs/pull/4444#pullrequestreview-802661243> in your list.  It was farmed, but by doing useful work leading up to the PR.  I use this as an example of how fuzzy the line can be between abusive behavior and helpful behavior around gaming the system.

**sky.cactus** 06:57
<@689161464829050960> I think I'm coming around to your PR to just renumber 5000 to 5159.  If we can get more support on that then on my PR I would be okay with it.

**killari.** 07:35
one option would be to always add `random(1,10)` to previously created EIP number. Then you get numbers that are increasing and a bit random

**killari.** 07:36
I dont see the increasing or sequentially that important thought

**abcoathup** 07:38
Added to the list in the Discord and in the repo: https://github.com/ethereum/EIPs/issues/5294#issuecomment-1189733761

**sky.cactus** 07:52
I think this is one of the options proposed by Sam (though 1,100 for a bit more variability and so someone can't just create 10 EIPs in hopes that one lands with the desired number).

**killari.** 07:55
if you create 10 eips, they will all be separated by [1,10]

**sky.cactus** 08:28
Ah, true.  So you get a few chances to hit the number you want, but once you pass it there is no going back.

**killari.** 08:34
right, and they have to be good enough eips to get a number

**sky.cactus** 08:38
Right, and be merged around the same time without anything else being merged in-between.  This is probably a sufficient deterrent for our needs.

**hrkrshnn** 09:17
Our data shows that none of the merged PRs so far were renumbered. This arbitrary renumbering seems to be something relatively new. You should fight for keeping 4888. In the case of 5222, the decision to renumber seems to be reverted after us pointing out how it looked like bullying new contributors with allegations of number squatting and forcefully getting their EIPs renumbered. With Micah's insistence on pursuing the auctioning idea, one needs to really ponder on what's the true motivation for this number policing.

**sky.cactus** 09:36
In case it isn't clear in the prior conversations, the issue here has little to do with the number sniping (though that is a problem, it isn't the primary one) and much more to do with how the sniping was handled by the editors.  Sam assigned a number (per our policy that editors assign numbers), and then lightclient overruled that without any public discussion from the authors or lightclient.

**killari.** 10:24
one can also ponder what kind of backroom deals were made for the number, was there money or other services exchanged?

**killari.** 10:25
I think both of these ponderings are just speculation

**leonardoalt** 10:38
Disagree. The former has a public issue talking about it and describing its workings.

**killari.** 10:41
both have public issue on github about them?

**leonardoalt** 10:43
Auctioning EIP numbers has been proposed by said editor in public, so it completely fits some editors harshly policing EIP numbers. A backroom deal and money exchange for a number are your invention.

**killari.** 10:45
hrkrsthnn ponders about the motivation of the EIP editor because of the NFT sale, my pondering was also about the motivation of the backroom deal

**leonardoalt** 10:45
A backroom deal that you made up?

**killari.** 10:45
no? I guess you havent followed the discussion

**leonardoalt** 10:46
I have. Please tell me what deal it was?

**leonardoalt** 10:46
What was offered and received?

**killari.** 10:47
thats the pondering about, we don't know as its not public. With the NFT sale, the money does not go to Micah as the plan would be to get rid of him and hire a replacement

**killari.** 10:47
but its public that there was a backroom deal, but what was exchanged is not public (except the eip number)

**leonardoalt** 10:49
No, it's public there was a conversation in real life. This exaggeration into making it into a "backroom deal" is simply dishonest.

**killari.** 10:49
is there a recording of the conversation?

**killari.** 10:49
I understood it was a chat discussion, not a meetup?

**leonardoalt** 10:50
There isn't. But if you want to accuse someone someone of anything, in this case of a deal, the burden of proof is on you.

**killari.** 10:50
I am not accusing?

**leonardoalt** 10:50
You are affirming here that there was a backroom deal.

**killari.** 10:50
right, this was confirmed by the participants

**leonardoalt** 10:51
No, the participants confirmed a conversation at a social setting. This is not a deal

**killari.** 10:51
maybe its because I am not native english speaker, but I consider those the same thing. So I guess its just semantics

**leonardoalt** 10:52
How can you say a conversation and a deal are the same thing? That makes no sense, and doesn't require one to be a native speaker

**leonardoalt** 10:52
What isn't "just semantics"...

**killari.** 10:53
deal can be spoken, written or implied. It can be a conversation

**leonardoalt** 10:53
A deal can be formed in the means of a conversation, but not every conversation is a deal

**killari.** 10:54
google says:

`an agreement entered into by two or more parties for their mutual benefit, especially in a business or political context.
"the government was ready to do a deal with the opposition"`

**leonardoalt** 10:54
Exactly!

**killari.** 10:54
right, so there was a deal to change the eip to 5000 while it was proposed to be something else

**leonardoalt** 10:55
What is the benefit to the editor?

**leonardoalt** 10:55
And to the author, fwiw?

**killari.** 10:56
author and editor got the eip number they wanted

**killari.** 10:57
one editor also mentioned how much they liked the authors and the eip itself, that it deserved a better number. Again driving their political agenda

**leonardoalt** 10:58
Huh, how is that a benefit to the editor?

**killari.** 10:59
people value special eip numbers, I guess thats quite clear by now?

**leonardoalt** 10:59
Oh you mean the one that was also an author

**leonardoalt** 11:00
Sure, that part I see, i still don't see what the approving editor got out of it

**killari.** 11:00
you can read here what they got out of it: <https://github.com/ethereum/EIPs/pull/5255#issuecomment-1187627833>

**leonardoalt** 11:04
That doesn't say anything about what they got out of it, only their policy when approving it

**killari.** 11:06
"I felt that this is an EIP that merits an interesting number as it has a high likelihood of becoming part of the public discourse (ACD, FEM, etc) and a reasonable chance of being included into the protocol."

"Had this been an EIP from an unknown author, I would've reacted more harshly to the spam."

**killari.** 11:07
they clearly want the EIP to be included, and they preferred the authors

**leonardoalt** 11:13
That's their policy, not a deal exchange.

**killari.** 11:19
right, that's how politics roll

**sky.cactus** 11:30
I think the argument could be formulated something like, "An in-person/private conversation resulted in the authors receiving EIP-5000.  We do not know what, if anything, the editor received in exchange as we can only see the publicly visible outcome of the private engagement."  I personally *suspect* that the editor received nothing except a thanks/reputation in exchange, but from a public perception point of view what I *suspect* happened doesn't matter.  The problem here is that the usual operating policy of "editors assign numbers" and "when editors disagree, they discuss publicly" wasn't followed and we don't know why so we can only guess as to the reasoning/motivations about what happened behind the closed doors.  This is why we prefer to do everything in public, to minimize the uncertainty around why decisions are being made.

**leonardoalt** 11:43
That's not enough to start accusing people without proof.

**killari.** 11:43
I am not accusing anyone

**leonardoalt** 11:45
Sure, I understand that. But what's happening here is also that from an internal perception accusations are being made without proof, or even evidence, that a deal happened. This is defamatory and dishonest.

**killari.** 11:45
we can use "An in-person/private conversation resulted in the authors receiving EIP-5000" sentence too, I think its just shorter to say "deal" or "private deal" or "backroom deal"

**sky.cactus** 11:45
I don't think anyone is asserting that a deal happened.  I believe the people mentioning deals are merely commenting that it is a possibility that we cannot prove or disprove.

**leonardoalt** 11:46
It's not shorter for because it's not the same.

**sky.cactus** 11:46
Though, one *could* argue that "desired EIP number for thanks" is a "deal", in which case I think this is not an unreasonable assumption to make.

**killari.** 11:46
well we can agree to disagree on the wording. Thats fine with me

**leonardoalt** 11:47
Why not call it a "request"? The accusatory tone of "backroom deal" has been used since the beginning

**killari.** 11:47
request is just asking, not about that it was agreed to be done

**sky.cactus** 11:47
I do think there is value in making it clear that the conversation was private.  "Request" doesn't provide that clarity, and I think it is important.

**killari.** 11:47
"agreement" works too

**leonardoalt** 11:47
Afaik the authors requested the editor to merge it as 5000?

**sky.cactus** 11:47
"Private agreement"?

**leonardoalt** 11:54
Still an assumption.

**sky.cactus** 11:55
Yes, though a reasonably safe one I think.  We know that the desired number was given, and I don't think it is unreasonable to assume that thanks were given in response.  🙂  If not that, then I think the requestors likely have a marginally more positive view of the fulfiller after the agreement as it is generally human nature to view someone more positively after they have helped you.

**sky.cactus** 11:56
None of this matters though, because the fundamental issue here is that the agreement was private and not open for public discussion/debate like every other issue where editors disagree on a course of action.

**killari.** 11:57
Is there a difference between words "deal" and "agreement"?

**killari.** 11:57
google says they are the same but agreement is more formal

**leonardoalt** 20:29
It's fine that that's the fundamental issue, but it's undeniable that the tone against the authors and the approving editor has been very accusatory from the first moment.


### 2022-07-21

**killari.** 05:26
because they did wrong, and you need to state that. How can you do that without accusing?

**sky.cactus** 05:50
I think the disagreement is whether anyone did anything wrong.  This is why I think we need to figure out how to ethos align, because as long as we aren't ethos aligned we'll likely continue to encounter these disagreements on what is acceptable behavior.

**sky.cactus** 05:52
"We have a scarce resource that people want, we should use that subjectively to incentivize/reward repeat/high-quality contributors in the ecosystem ."
"We have a scarce resource that people want, we should be very careful to ensure that resource is equitably distributed without any signs of favoritism."

**killari.** 05:59
isn't that already accusing? you are accusing that the ethos's are not aligned D:

**sky.cactus** 06:00
I think an accusation makes the assumption that one party is wrong and one is right?  I'm suggesting that we have different definitions of right/wrong.

**sky.cactus** 06:01
You can accuse someone of murder.
You cannot accuse someone of thinking that murder is acceptable behavior.

**sky.cactus** 06:01
I will admit, I'm still struggling to come up with a world model that supports the act of having the conversations in private rather than in public as we usually do.  The best I can come up with is something like, "Micah is evil and will block us from doing this good thing, so lets do this good thing out of sight so Micah doesn't block it."

Another world model that makes it not malicious is to chalk it up to laziness/simplicity, "I could post on the GitHub issue, but it would be quicker/easier to just handle the issue in DMs to resolve it quickly".  I find the laziness/simplicity model fairly uncompelling as it requires the parties involved all being unaware of our normal procedure to discuss these things publicly and I don't have a world model where that is the case other than everyone involved has amnesia or something.

I am open to other world models or improved models that fit the evidence though!

**leonardoalt** 09:25
You state what you're actually sure about.

**killari.** 09:27
thats accusation too

**leonardoalt** 09:28
Sure, but that's fair. Otherwise it's defamation/slander.

**leonardoalt** 09:30
If you're not following the principle of "innocent until proven guilty" then something much more fundamental is wrong. Which I'd not be surprised by given the dictatorship wishes I've seen around.

**killari.** 09:31
I lost the track of your reasoning here. I don't how this is related

**leonardoalt** 09:31
You're accusing and judging people without proof.

**killari.** 09:31
what is it that I am accusing?

**leonardoalt** 09:32
Tbh, I'm done. This is insane.


### 2022-07-22

**samwilsn** 18:40
Are people allowed to edit two EIPs in one PR?

https://github.com/ethereum/EIPs/pull/5299

**abcoathup** 22:48
Label is `updateEIP` when it should be `newEIPFile`. 
https://github.com/ethereum/EIPs/pull/5313

**samwilsn** 23:08
Raised an issue with EIP-Bot

**abcoathup** 23:31
Mixing a new EIP and an existing EIP is confusing.  
I assume this was done in error as they don't share authors, so you shouldn't do this.


### 2022-07-23

**sky.cactus** 01:02
Generally no, because the bot won't work in such cases.

**sky.cactus** 01:03
Also, as a general best practice PRs should be small and targeted.


### 2022-07-27

**poojaranjan** 01:37
**EIPIP Meeting 61**
Date and Time - Wednesday, July 27, 2022, at 14:00 UTC
Agenda - https://github.com/ethereum-cat-herders/EIPIP/issues/161

**poojaranjan** 13:30
(Starting in 30 mins)
Join Zoom Meetinghttps://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 14:00
starting now!


### 2022-07-28

**abcoathup** 05:19
Anything I need to do to get EIP4883 merged?
https://github.com/ethereum/EIPs/pull/4888

**sky.cactus** 05:59
I think just needs to wait for an ERC editor to review again.


### 2022-07-31

**potuz** 11:05
I know I'm off-topic but couldn't contain myself: having contradicting definitions of right and wrong implies that both parties are right and both parties are wrong. 😆


### 2022-08-01

**poojaranjan** 14:04
✨ EIPs Insight (July 2022) ✨ 

2 `Final` EIPs, 12 new EIPs, 19 Potential EIPs, 4/19 moved to `Draft`,  EIPW bot replaced EIPV, migrate Travis CI to GitHub Actions  and multiple other improvements. 

📒  https://hackmd.io/@poojaranjan/EthereumImprovementProposalsInsight/https%3A%2F%2Fhackmd.io%2F%40poojaranjan%2FEIPsInsightJuly2022


### 2022-08-10

**poojaranjan** 02:17
EIPIP Meeting 62 
Date and Time: Wednesday, August 10, 2022, at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/168

**poojaranjan** 13:33
Starting in 27 mins

**poojaranjan** 13:34
Join Zoom Meetinghttps://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2022-08-13

**lightclient** 03:48
i think it's most common to respond to all in one post, but no big difference either way IMO


### 2022-08-18

**xinbenlv** 12:16
<@456226577798135808> , in addtion to <@543900561460822016> said, I find it helpful to use "mention" and "quote" to each feedback when you need to address multiple comments at a time. My 2 cents


### 2022-08-22

**dohzya** 09:45
Hello 👋 
I proposed an idea of ERC in ethereum-magicians.org (https://ethereum-magicians.org/t/idea-erc-for-redeem-codes/10438), however I don't see any reaction (😅).

Could someone help me to understand why?
Is my post too long or not obscure? 🤔 

Quick summary: the idea is to have a standard for contracts allowing to redeem coupons in order to get tokens (like the amazon $10 card).

**killari.** 09:49
what would the function return if you want to redeem erc20 tokens?

**dohzya** 11:04
what would the function return if you

**xinbenlv** 13:39
(Update: already deleted by <@543900561460822016> ) 
<@425279588009246720> could you help close this spam issue when you get a chance https://github.com/ethereum/EIPs/issues/5519 ?


### 2022-08-24

**poojaranjan** 10:42
**EIPIP Meeting 63 **
Date and Time: Wednesday, August 24, 2022, at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/170

**poojaranjan** 13:31
**EIPIP Meeting 63 **
(starting in 30 mins)

Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2022-08-26

**pandapip1** 16:30
Is there no EIP Editor role here?


### 2022-08-27

**sky.cactus** 10:18
At the moment, no.


### 2022-09-02

**poojaranjan** 15:25
📊**EIPs Insight (August 2022**)📊
https://hackmd.io/@poojaranjan/EthereumImprovementProposalsInsight/https%3A%2F%2Fhackmd.io%2F%40poojaranjan%2FEIPsInsightAugust2022


### 2022-09-03

**xinbenlv** 01:40
Thank you Pooja, this is super helpful


### 2022-09-04

**alphavibes** 05:14
Guys, is anyone aware of EIP 3074? I'm looking for some help around authentication and bulk transactions.
 https://eips.ethereum.org/EIPS/eip-3074

**samwilsn** 13:47
It isn't available anywhere yet?

**alphavibes** 19:28
Nope. Best I know is it's part of Shanghai upgrade

**_shemnon** 19:52
It's not part of the shanghai upgrade at this time, it's not "Eligible for Inclusion" - https://github.com/ethereum/execution-specs/blob/master/network-upgrades/mainnet-upgrades/shanghai.md


### 2022-09-05

**samwilsn** 00:52
Ah, sorry, the question mark was meant to indicate that 3074 isn't deployed anywhere yet, so I'm not sure where you'd be authenticating or sending transactions.

**samwilsn** 00:54
I haven't really been pressing for its inclusion since there are so many higher priority proposals being discussed right now.


### 2022-09-06

**xinbenlv** 02:03
Hi editors and authors who care about links, there is an active discussion about an Editing policy whether to allow/prohibit/restrict external links from an EIP. I love to bring this to your attention and invite you to voice your opinions because I think the referencability of EIPs are important to the culture and technical composability of future EIP.
Here it is https://github.com/ethereum/EIPs/issues/5597


### 2022-09-07

**poojaranjan** 11:03
**EIPIP Meeting 64**
Date and Time - Wednesday, Sep 07, 2022, at 14:00 UTC
Agenda - https://github.com/ethereum-cat-herders/EIPIP/issues/174

**poojaranjan** 13:31
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2022-09-08

**gcolvin** 15:53
Sorry to miss this.  Was in discussion on with possible partner on paying work.


### 2022-09-20

**xinbenlv** 22:15
I am doing some history digging, and EIP-7 for example
```
// Specification of EIP-7
DELEGATECALL: 0xf4, takes 6 operands: 
...
in_offset: the offset into memory of the input;
in_size: the size of the input in bytes;
...
```

In what way is client implementation determining the data type and size of the `in_offset` and `in_size`?


### 2022-09-21

**poojaranjan** 02:26
EIPIP Meeting 65
Date and Time: Wednesday, Sep 21, 2022, at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/176

**poojaranjan** 02:26
The next meeting is tomorrow, if you are around, please join.

**poojaranjan** 13:31
**EIPIP meeting** (starting in 30 mins )
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**samwilsn** 17:48
All stack arguments are 256-bit values, usually unsigned integers.

**xinbenlv** 19:17
Is it a good idea to explicitly call out the size of operands in the EIP e.g. EIP-7? I can send a PR to update EIP-7 but just wanna run the idea through this group first

**samwilsn** 19:30
I don't think it's necessary for opcodes pulling from the stack. The EVM is a 256-bit word machine.

If your argument is anything other than a 256-bit unsigned integer, then yes, you should specify that.

**gcolvin** 21:10
How am I supposed to merge a PR that is blocked by other people's spelling errors?

**gcolvin** 21:10
I'm not editing any of these files.

**gcolvin** 21:10
Error: ./assets/eip-3448/MetaProxyFactory.sol:84: siz ==> size, six
19
Error: ./assets/eip-4886/contracts/ProxyRegister.sol:224: initiaties ==> initiates
20
Error: ./EIPS/eip-3000.md:115: vetod ==> vetoed
21
Error: ./EIPS/eip-2494.md:130: verfiy ==> verify
22
Error: ./EIPS/eip-2470.md:106: transction ==> transaction
23
Error: ./EIPS/eip-3525.md:614: appoving ==> approving
24
Error: ./EIPS/eip-3584.md:29: warmup ==> warm up, warm-up
25
Error: ./EIPS/eip-1967.md:118: initializating ==> initializing
26
Error: ./EIPS/eip-3368.md:41: Recomendation ==> Recommendation
27
Error: ./EIPS/eip-225.md:452: recenty ==> recently
28
Error: ./EIPS/eip-1923.md:156: Bu ==> By
29
Error: ./EIPS/eip-969.md:123: algorithim ==> algorithm
30
Error: ./EIPS/eip-3156.md:26: diferences ==> differences
31
Error: ./EIPS/eip-1922.md:199: Bu ==> By
32
Error: ./EIPS/eip-3607.md:44: constrainted ==> constrained
33
Codespell fo

**pandapip1** 22:38
We've bypassed codespell for now. Codespell passes even though it prints errors.

I agree though, we need a more permanent solution.

**gcolvin** 23:21
Aha.  Then the real blocker is this:
Run reitermarkus/automerge@a25ea0de41019ad13380d22e01db8f5638f1bcdc
2  with:
3    pull-request: 1
4    squash-title: false
5    dry-run: false
6 Error: Input required and not supplied: token

**gcolvin** 23:37
Closed PR, created new one with same content, succeeded.  Whatever 😉


### 2022-09-26

**xinbenlv** 20:50
Reporting a likely spam, and a speedy close is suggested: https://github.com/ethereum/EIPs/issues/5711


### 2022-09-29

**xinbenlv** 18:26
<@425279588009246720> and <@543900561460822016> and authors, I like to solicit your feedback on https://github.com/ethereum/EIPs/pull/5466 changing RFC 2119 to RFC 8174 on EIP-1, feedback are greatly appreciated.


### 2022-10-01

**poojaranjan** 16:03
📊EIPs Insight (September 2022)📊
-  5 'Final' EIPs 
-  3 'Last Call' EIPs
Full report for Sep 2022
 https://hackmd.io/@poojaranjan/EIPsInsightSeptember2022


### 2022-10-04

**xinbenlv** 00:06
Request a speedy delete for a likely spam https://github.com/ethereum/EIPs/pull/5745


### 2022-10-05

**poojaranjan** 02:22
EIPIP Meeting 66 
Date and Time - Wednesday, Oct 05, 2022, at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/181

**poojaranjan** 13:46
Join Zoom Meeting https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2022-10-13

**xinbenlv** 12:53
Toxic spam. Requesting a fast delete <@&754066708418920553>

**samwilsn** 19:57
<@&595685821026271242>

**ajsutton** 20:01
Thanks for flagging. Sometimes discord fails to delete all the messages when we ban a user - it's very annoying and means having to go through each individual channel manually deleting things. It's easy to miss some channels.

**pietjepuk** 20:36
Yeh, it's not great. A little easier is searching for messages of said user, and deleting them from there.


### 2022-10-17

**Deleted User** 10:34
Is EIP 712 the only eSignature document ?

**samwilsn** 18:44
eSignature?

**samwilsn** 18:47
https://eips.ethereum.org/EIPS/eip-191 is the generic signed text standard.
https://eips.ethereum.org/EIPS/eip-712 is for signing structured data.
https://eips.ethereum.org/EIPS/eip-5289 is a _draft_ for making legally binding contracts on-chain.

**Deleted User** 20:22
Woah so the EIP 5289 does exist, I had been made aware of it but i was also told it was never published, i may be able to help. Are there any experts i could interview as part of my research vetting process?

**samwilsn** 20:22
Legal experts or software experts?

**Deleted User** 20:23
the latter

**Deleted User** 20:24
unless there are also legal experts

**samwilsn** 20:24
I think you'll find an overabundance of software experts and a lack of legal ones in this discord 🤣

**samwilsn** 20:24
But <@267831837240328192> is the author of 5289 if you'd like to chat about its specifics

**Deleted User** 20:25
sending you a friend request

**pandapip1** 21:12
Sent you a friend request

**pandapip1** 21:13
Anyways - there's going to be plenty of updates to 5289

**Deleted User** 22:02
i want to know what those are and learn


### 2022-10-18

**xinbenlv** 16:31
Could any editors help approve this Core track EIP into review https://github.com/ethereum/EIPs/pull/5763

FYI: <@543900561460822016>

I think ChainId size and boundary would be important to decision to make, as we are increasingly have more chains. 

Here are two mutually exclusive scenarios the EIP try to prevent/resolve
1.  With the increasing number of chains, in particular in the post-sharding future of EVMs, some people want to use some hash function for collision resilient hashing functions e.g. `keccak256(<human-readable-string")` as a way to generate new chainIds which will be the full space of  `uint256`,
2.  `ChainId` was being used be added to the parity bit for signatures e.g. EIP-712 which has a ceiling of `floor(MAX_UINT64 / 2) - 36` unless we manipulate the algorithm.

It think it's important to decision is being made before Shanghai Hardfork

**xinbenlv** 17:29
Authors of EIPs that might be affected by having (or *not* having) a defined ChainID boundary are kindly invited to comment on EIP-2294 https://ethereum-magicians.org/t/eip-2294-explicit-bound-to-chain-id/11090. 
(turning off the mention to avoid mass mentioning)

- EIP-712: recmo et al
- EIP-1191: juli et al
- EIP-1271: frangio et al
- EIP-1344: rmeissner at al
- EIP-1959: wighawag at al
- EIP-3770: lukasschor at all

**gcolvin** 19:04
I think there is an EPIP meeting tomorrow.  I'll miss it, again.  I've been on the road for 3 weeks, attending conferences and visiting old friends in Colorado.  I won't be home until Thursday night at the earliest.

**samwilsn** 19:17
Hm, should we schedule an irregular meeting so we can get everyone on? It's been a while since we've had all active editors.

**xinbenlv** 20:02
Yeah

**samwilsn** 20:05
Would a Saturday work for everyone? I remember Panda saying weekdays were difficult.

**xinbenlv** 20:18
I am widely available on all Sundays. Saturday is usually a family duty day, but if we need to do on Saturday one-off, I think I can try to work it out

**xinbenlv** 20:19
We could also consider doing a rotating schedule

**samwilsn** 20:31
Sunday would also work for me

**samwilsn** 20:31
I have no life 😅

**gcolvin** 23:42
Most any day is fine for me, but not when I'm on the road.  And ACD tried a rotating schedule.  It didn't work well.  We need time machines.


### 2022-10-19

**Deleted User** 01:39
<@689161464829050960> do you think i could attend this call and any future EIP call? and just be a fly on the wall? meaning just listen in?

**Deleted User** 01:43
<@689161464829050960> i have gone over the EIP 5289 and i have started to read he thread and will start to comment by asking preliminary questions to other unanswered questions, i would then compile them in to a spreadsheet by the time i would like to get together and try to answer these questions and perhaps then we can start looking into the solutions that i think may work for completing this contract

**samwilsn** 02:05
Please do! There's also the EIP Office Hours on opposite Tuesdays

**Deleted User** 04:40
Do send them my way

**samwilsn** 05:16
https://github.com/ethereum-cat-herders/EIPIP/issues/186

**poojaranjan** 13:27
EIPIP Meeting 67 
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/185

**poojaranjan** 13:27
Starting in ~30 mins

**poojaranjan** 13:32
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 14:01
Starting now!

**Deleted User** 14:49
i have gone through the documents and the discussions and i think its time the <@267831837240328192> provides a demo as i have found feelings about this smart contract being a "notary" contract


### 2022-10-22

**gcolvin** 15:30
What is the the canonical link to the Yellow Paper?


### 2022-10-23

**sky.cactus** 05:32
I *think* it is https://github.com/ethereum/yellowpaper, which has a link to the rendered version in the readme (https://ethereum.github.io/yellowpaper/paper.pdf).


### 2022-10-24

**gcolvin** 20:51
Thanks.  But now I find ../../yellowpaper/paper.pdf works in Preview here:
https://github.com/ethereum/EIPs/blob/85499fc73666965e81eef544c2a184a5cdd317e2/EIPS/eip-2315.md
But fails the HTML proofer here:
https://github.com/ethereum/EIPs/actions/runs/3316022320/jobs/5477328461


### 2022-10-25

**abcoathup** 05:50
Spam issues which should ideally be deleted: 
https://github.com/ethereum/EIPs/issues/5825
https://github.com/ethereum/EIPs/issues/5824


### 2022-10-26

**pandapip1** 15:03
Why would it work?

**gcolvin** 15:15
I don't know, it just does somehow in Preview.  Clear to me now  it can't work elsewhere.  We've been discussing over on cat herders channel.  There appears to be no way to do relative link to the Yellow Paper.


### 2022-10-29

**pandapip1** 23:38
That is correct. The eip website and the yellow paper website don't even share a domain name.


### 2022-10-31

**killari.** 12:21
https://discord.com/channels/595666850260713488/745077610685661265/1036338357199962212 arent these all banned links in EIP's in general? <@689161464829050960>

**samwilsn** 13:46
Yes, but we're considering allowing them, at least in a limited form.

**killari.** 13:47
sounds bad unless copy of them is made available for readers

**samwilsn** 13:51
I don't disagree 🙂


### 2022-11-01

**poojaranjan** 13:40
📊EIPs Insight (October 2022)📊

Read full report here
https://hackmd.io/@poojaranjan/EIPsInsightOctober2022

**poojaranjan** 22:15
**EIPIP Meeting** 68
Date & Time: Wednesday, Nov 02, 2022, at **15:00** UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/187

**poojaranjan** 22:18
EIPIP meeting time has changed. 
The Protocol Calendar is updated. 
Please subscribe to Protocol Calendar, if you haven't done it already!
https://calendar.google.com/calendar/u/1?cid=Y191cGFvZm9uZzhtZ3JtcmtlZ243aWM3aGs1c0Bncm91cC5jYWxlbmRhci5nb29nbGUuY29t


### 2022-11-02

**poojaranjan** 13:55
(Starting in ~1 hr)

**poojaranjan** 14:52
We hope to discuss **External link policy** for EIPs in today's meeting. 

Would be nice to have all EIP editors joined the EIPIP meeting (starting shortly). cc: <@683653554631868440> <@689161464829050960> <@543900561460822016> <@425279588009246720> <@267831837240328192>

**poojaranjan** 14:52
Any client dev or community contributors are also welcome to join to share thoughts on the topic.

**poojaranjan** 14:53
Join Zoom Meeting https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 15:07
<@683653554631868440> <@425279588009246720>  <@267831837240328192> are you available to join?

**pandapip1** 15:07
No, I am not unfortunately.

**poojaranjan** 16:06
We are moving forward with merging this https://github.com/ethereum/EIPs/pull/5757

**poojaranjan** 16:06
Since this will be merged as `Draft`, we can hope a few iterations till it is moved to the next status.

**poojaranjan** 16:07
Thanks <@543900561460822016> <@689161464829050960> <@683653554631868440> <@474796222738202636>  for participating in the discussion.


### 2022-11-03

**smith001_** 20:07
Hello

**samwilsn** 21:03
Hi

**lightclient** 21:06
Hey


### 2022-11-07

**abcoathup** 23:21
Does anyone have rights to hide or remove spam issues?  I tried reporting to GitHub but they advised for maintainers to do this.

https://github.com/ethereum/EIPs/issues/5886

**lightclient** 23:24
I deleted


### 2022-11-09

**abcoathup** 02:56
Another spam issue: https://github.com/ethereum/EIPs/issues/5892

**abcoathup** 03:00
Has an EIP# been assigned for https://github.com/ethereum/EIPs/pull/5883

**orbmis** 14:04
Hi all! I've just submitted a PR for my first EIP, so still learning the process.  I'm getting an error from the EIP Walidator saying: "error[markdown-link-first]: the first match of the given pattern must be a link"

Has anyone come across this before?  I can't figure out what's throwing the error.

https://github.com/ethereum/EIPs/actions/runs/3428678213/jobs/5713282730

Any advice much appreciated 🙏

**orbmis** 14:07
P.S. apologies if this isn't the appropriate channel for support

**samwilsn** 14:12
Hey! That error means you have something like EIP-1234 in your proposal, and it isn't a link to that EIP.

**orbmis** 14:14
hmm, that's what I thought it meant, but when I change to a link - e.g. [EIP-123](https://eips.ethereum.org/eip-123) - then I get a "non-relevant link" error instead

**samwilsn** 14:14
Ah, you need to use `[EIP-123](./eip-123.md)`

**samwilsn** 14:14
I need to fix that error message so it's more helpful...

**orbmis** 14:17
gotcha - cool, thanks a lot Sam, I'll update it now.


### 2022-11-11

**jochembrouwer** 10:08
Hey all, I have a quick comment about EIPs. There are some terms in EIPs which are not defined, but it is assumed that everyone knows whatever it is. For instance, `//` is floor division, and `||` is byte concatenation. I would argue that it would be very beneficial if we have a reference document (or maybe even an EIP) where we put these definitions in.

**sky.cactus** 10:43
EIP-1 and/or eip-template.md.  I recommend getting buy-in from editors first by creating an issue in the repository though (assuming that is still the right place for such a discussion).

**jochembrouwer** 10:49
I do not see some kind of section in those which defines "common terms" for the EIPs. But I think it would make sense if this is listed in EIP1 since it also mentions those RFCs for the "MUST" and "SHOULD" terms (etc.)

**samwilsn** 14:19
EIPs probably should define whatever operators they use. I think I remember a few that use `..` or `+` for concatenation as well.

**samwilsn** 14:20
Maybe one day we'll have the execution-specs and use Python's operators 🤷


### 2022-11-12

**sambacha** 00:05
will my notes on ChainId overflow in certain wallets be mentioned in the EIP proper?

**sambacha** 00:05
Also links are now back on the menu?


### 2022-11-15

**wjmelements** 20:37
Why does the EIP linter want me to say EIP-20 instead of ERC20?
https://github.com/ethereum/EIPs/actions/runs/3473918774/jobs/5806493450

**lightclient** 21:14
because some of the editors don't think we should refer to "EIPs of the ERC category as 'ERC-X'"


### 2022-11-16

**poojaranjan** 05:05
**EIPIP Meeting 69**
Date and Time: Wednesday, Nov 16, 2022, at 15:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/192

**poojaranjan** 14:32
EIPIP meeting 
(Starting soon )
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 15:03
<@689161464829050960> <@683653554631868440> <@267831837240328192> <@425279588009246720>

**poojaranjan** 15:06
If anyone is around for EIPIP meeting, the meeting is in progress!

**poojaranjan** 17:01
Recording of the meeting is available on ECH YouTube
https://www.youtube.com/playlist?list=PL4cwHXAawZxpLrRIkDlBjDUUrGgF91pQw

**gcolvin** 17:37
Sorry -- my calendar beeped at me an hour too late.


### 2022-11-24

**pandapip1** 16:54
This should probably be moved out of the <#745077693502062633> category


### 2022-11-28

**chfast** 10:45
Is it still impossible to link to some git commit in an EIP?

**sky.cactus** 11:08
Possible, yes.  Allowed no.  😄

**sky.cactus** 15:34
<@552133098075193354> What happened to the idea to have Shanghai have both EIPs and executable spec side by side so people could compare?

**timbeiko** 18:18
I think Shanghai happened/is happening too fast 😅 ! But seems pretty realistic that before Shanghai goes live we have that? cc: <@689161464829050960> 🙂

**samwilsn** 19:04
You are allowed to link to consensus-specs currently

**samwilsn** 19:04
I don't think we'll have the "process" ready, but we should have the EIPs implemented.

**timbeiko** 19:06
Oh yeah, that's what I meant 🙂


### 2022-11-30

**poojaranjan** 03:01
**EIPIP Meeting 70**
Date and Time: Wednesday, Nov 30, 2022, at 15:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/195

**poojaranjan** 14:37
Join Zoom Meeting https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 14:56
(starting shortly)

**poojaranjan** 15:02
cc:  <@543900561460822016> <@683653554631868440> <@474796222738202636> <@267831837240328192>


### 2022-12-01

**poojaranjan** 15:19
📊**EIPs Insight (November 2022)**📊

7 `Final` , 19 `Draft` added this month. 34 EIPs are moved to 'Stagnant' status. 
Read full stats here - https://hackmd.io/@poojaranjan/EIPsInsightNovember2022

**abcoathup** 22:40
I get a 403 forbidden trying to view the HackMD

**poojaranjan** 22:43
Changed settings, thanks for flagging. May you want to try again.


### 2022-12-06

**abcoathup** 02:35
Can someone with admin rights delete the spam issues in the repo? 
https://github.com/ethereum/EIPs/issues?q=is%3Aissue


### 2022-12-07

**abcoathup** 02:52
Thanks for deleting the spam issues.  Probably worth deleting other recent spam so we can avoid any appearance of broken windows/graffiti
https://github.com/ethereum/EIPs/issues/6039
https://github.com/ethereum/EIPs/issues/5803

**Deleted User** 19:19
@everyone @here 
3 months of Discord Nitro free from STEAM
https://dcsord-app.com/drop

**axic3354** 19:43
eth-bot going crazy
[attachment: Screenshot_2022-12-07_at_20.42.59.png]

**axic3354** 19:51
[attachment: Screenshot_2022-12-07_at_20.51.29.png]


### 2022-12-09

**abcoathup** 07:39
Another spam issue: https://github.com/ethereum/EIPs/issues/6099


### 2022-12-13

**skosito** 00:14
hey, someone has experience with erc-1155 metadata? it appears that eth and polygon explorers (goerli etherscan, mumbai polygonscan) are not showing metadata such as name, decimals and so on for individual tokens

**poojaranjan** 23:46
**EIPIP Meeting 71 **
Date and Time: Wednesday, Dec 14, 2022, at 15:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/198


### 2022-12-14

**poojaranjan** 14:56
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 15:02
cc: <@543900561460822016> <@267831837240328192> <@425279588009246720> <@474796222738202636>


### 2022-12-15

**abcoathup** 02:43
More spam issues to delete: 
https://github.com/ethereum/EIPs/issues/6137
https://github.com/ethereum/EIPs/issues/6136
https://github.com/ethereum/EIPs/issues/6135


### 2022-12-17

**samwilsn** 02:46
<@425279588009246720> `EIP-NNNN` or `ERC-NNNN` for proposals with a category of ERC?

**pandapip1** 15:08
Should this channel be moved to the general category?


### 2022-12-19

**chfast** 10:43
Can you add "EIP-4750: " prefix to the title of https://github.com/ethereum/EIPs/pull/6168 ?


### 2022-12-21

**abcoathup** 04:39
Spam issues to delete:
https://github.com/ethereum/EIPs/issues/6175
https://github.com/ethereum/EIPs/issues/6162


### 2022-12-22

**sambacha** 04:55
there is a discussion for allowing archived links e.g links created using a service like https://perma.cc


### 2022-12-26

**arxis75** 14:45
Hi. Recently noticed that old EIP-155 transactions (ex: https://etherscan.io/tx/0xa8f503d99f9eef98e6619ba290b7bf0b55ec0bdce259cfc55734e4d1efc2d198) do not encode 9 fields, but only 6. It contradicts the same EIP that states that if v in {35,37}, it SHOULD encode 9 fields. Has this requirement been modified?

**samwilsn** 14:57
Legacy transaction do encode nine values: https://ethereum.github.io/execution-specs/autoapi/ethereum/paris/eth_types/index.html#legacytransaction

Etherscan doesn't seem to show the signature fields (`v`, `r`, and `s`)

**arxis75** 14:59
I was decoding the raw transaction displayed by etherscan. I did found v, r and s, but somehow the 3 following mandatory elements: ``chainid, 0, 0`` are not part of the raw transaction.

**samwilsn** 15:04
https://www.ethereumdecoder.com/?search=0xa8f503d99f9eef98e6619ba290b7bf0b55ec0bdce259cfc55734e4d1efc2d198

**samwilsn** 15:05
Ah, are you thinking about the signing hash? https://ethereum.github.io/execution-specs/autoapi/ethereum/paris/spec/index.html#signing-hash-155

**arxis75** 15:05
See https://etherscan.io/getRawTx?tx=0xa8f503d99f9eef98e6619ba290b7bf0b55ec0bdce259cfc55734e4d1efc2d198
nonce       0x0d
gasprice   0x03291dfe62
gaslimit    0x5208
to               0x912fd21d7a69678227fe6d08c64222db41477ba0
eth             0x02c558495caa80f0
data           0x  
v                  0x25 (37)    (EIP155)
r                   0x6b89e06433a6e7a0401051560b112a0bb6537c0ba229218036ceea43273eaa18
s                  0x5663272729cda3a852e50bc4cae7cd0bb2ae751c4154978a924682f20a58fb63

**samwilsn** 15:06
When signing, you use `chainId`, `0`, and `0` for `v`, `r`, and `s` respectively

**arxis75** 15:07
Ah ok, I get it now! It is embedded in the signature, but not in the signed transaction.

**samwilsn** 15:07
Yep!

**arxis75** 15:07
Great! Thanx for the clarification! 🙂


### 2022-12-27

**jochembrouwer** 18:03
Hi all, quick and simple suggestion: if an EIP requires another EIP, could these EIPs have URLs to the other EIPs? 🙂

**abcoathup** 22:24
There is already a requires section, see EIP1

> requires: EIP number(s) (Optional field)
https://eips.ethereum.org/EIPS/eip-1#eip-formats-and-templates

The EIP website then links to the required EIPs.


### 2022-12-28

**poojaranjan** 00:14
Highly encouraged to have "Requires EIP" in `Final` status or being actively pursued towards moving to `Final`.

**poojaranjan** 00:16
**EIPIP Meeting 72**
Date and Time - Dec 28, 2022 at 15:00 UTC
Agenda - https://github.com/ethereum-cat-herders/EIPIP/issues/202

**jochembrouwer** 04:00
Oh right I am sorry, I was reading the EIPs on the repository, not on the EIP site, thanks 🙂

**poojaranjan** 14:49
Starting in ~ 10 mins 
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 15:09
Due to limited participation, we are cancelling today's meeting. Hope to see everyone in the next scheduled meeting date: Jan 11, 2023. 
Happy Holidays!

**gcolvin** 15:17
Apologies for not being there.  Still have a house full of family for Christmas.

**poojaranjan** 20:20
No worries. I have updated date on agenda.  
Hope you have a good family time!


### 2022-12-29

**wjmelements** 19:33
I wish to un-stagnant my EIP https://github.com/ethereum/EIPs/pull/6226


### 2022-12-30

**sky.cactus** 04:42
Just submit a PR moving it back to Draft, along with any necessary changes.

**wjmelements** 22:38
It was previously Review. So I need to do Stangant -> Draft and then Draft -> Review and that will work?

**wjmelements** 22:38
(that's annoying)

**wjmelements** 22:42
<@301186049323958275> that doesn't work; it still requires approval https://github.com/ethereum/EIPs/pull/6243

**wjmelements** 22:42
So I'll close that PR

**wjmelements** 22:43
and keep pushing my original revert of the bad bot

**wjmelements** 22:45
It *should* be Review so I'm not inclined to make two PRs


### 2022-12-31

**sky.cactus** 02:52
The editors may allow direct to review.  I would just do the path you said though, just to avoid any conflict.

**sky.cactus** 02:53
You will need editor approval for any status change.

**wjmelements** 16:25
I went stagnant -> review earlier this year https://github.com/ethereum/EIPs/pull/4925 so I think it will be fine, unless it is a new policy


### 2023-01-02

**poojaranjan** 14:39
`Review` should be good as that was the status before `Stagnant`.

**poojaranjan** 14:39
📊**EIPs Insight (Dec 2022)**📊
- 5 EIPs to Final status
- 13 Draft EIPs
- 7 EIPs promoted to Review
- 3 EIPs in Last Call status
- 4 EIPs are moved to Stagnant status
Read full report here -  https://hackmd.io/@poojaranjan/EthereumImprovementProposalsInsight/https%3A%2F%2Fhackmd.io%2F%40poojaranjan%2FEIPsInsightDecember2022


### 2023-01-10

**xinbenlv** 22:30
Hi EIP friends, #EIP5269 EIP/ERC Detection and Discovery (compete with EIP-165) is out for review. https://eips.ethereum.org/EIPS/eip-5269  If you write smart contract and uses EIP standards, please comment on https://ethereum-magicians.org/t/erc5269-human-readable-interface-detection/9957 many thanks


### 2023-01-11

**poojaranjan** 02:08
**EIPIP Meeting 72**
Date and Time: Jan 11, 2023 at 16:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/202

**poojaranjan** 02:10
Please note the change of meeting time. 
Due to conflict with EOF Implementers Call, the EIPIP meeting is pushed by an hour and is now planned at 16:00 UTC.

**poojaranjan** 15:47
(Starting shortly) 
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2023-01-19

**coligall7** 11:35
Where can I do a wedding gift or picture for my grand daughter I want a bright dancing in the beach by herself

**coligall7** 11:36
Bride

**lightclient** 14:18
https://github.com/ethereum/pm


### 2023-01-25

**poojaranjan** 11:33
**EIPIP Meeting 73**
Date and Time: Jan 25, 2023 at 16:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/208

**poojaranjan** 15:29
Starting in 30 mins 
**Join Zoom Meeting** https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2023-01-29

**abcoathup** 23:15
There are a number of spam issues & PRs.  It would be good to get them deleted to discourage more people from trying.
I do like how <@267831837240328192> has been renaming issues to spam issue.


### 2023-01-30

**pandapip1** 17:41
None of us have permission to delete issues (only organization admins can, not collaborators, users with write access, *or* repo admins)

**samwilsn** 20:24
I do

**samwilsn** 20:24
Just tag me here on discord

**samwilsn** 20:27
> What happened?
> 
> asss

🤣

**samwilsn** 20:27
I hate it when ass happens.


### 2023-01-31

**abcoathup** 03:00
<@689161464829050960> can you delete 
spam issue: https://github.com/ethereum/EIPs/issues/6336
spam PRs: 
https://github.com/ethereum/EIPs/pull/6394
https://github.com/ethereum/EIPs/pull/6392
https://github.com/ethereum/EIPs/pull/6391

**samwilsn** 14:41
The issue is done, but PRs can't be deleted. I've reported them to GitHub however.


### 2023-02-02

**abcoathup** 03:22
Tim Beiko’s proposal to fork ERCs from EIPs repository
https://ethereum-magicians.org/t/proposal-forking-ercs-from-eips-repository/12804


### 2023-02-08

**poojaranjan** 03:37
**EIPIP Meeting 74**
Date and Time: Feb 08, 2023 at 16:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/210

**poojaranjan** 15:44
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2023-02-14

**abcoathup** 02:54
g11tech was added as a core eip editor: https://github.com/ethereum/EIPs/pull/6497

I assume this is part of the initiative to get consensus layer devs to use the EIP process and make it easier for them.  I can see that g11tech is a contributor to Lodestar,

Is there any public information on this, as couldn't see any in the PR?  More for transparency.

**lightclient** 13:25
* there is this post from Tim https://discord.com/channels/595666850260713488/598292067260825641/1072939550722236547
* the discussion on the subsequent CL call
* the discussion on the last EIPIP call
* the eip-editors chat https://discord.com/channels/916516304972824576/916713912970412103/1073264139826376735

**abcoathup** 19:37
Good to see CL teams being added as core EIP editors.

Thanks for the info, I hadn't seen any specifics in the EIPIP meeting summary notes: https://github.com/ethereum-cat-herders/EIPIP/issues/210#issuecomment-1423000053 and don't have access to the EIP-editors chat.


### 2023-02-16

**abcoathup** 04:11
I assume that the process for assigning EIP/ERC #s is still manual by EIP editors?
https://github.com/ethereum/EIPs/pull/6506#issuecomment-1432288507

I'd be happy to become an ERC editor just to get EIP/ERC #s assigned quickly (only if this was helpful), until this is automated.  
I am keen to avoid any perceived number gaming by ERC authors.  As an ERC author I had an ERC number changed due to number lunging (https://github.com/ethereum/EIPs/pull/4888#issuecomment-1064757848), so have a strong appreciation for perceived value of numbers and transparency of the number assigning process.

I visit the EIP repo most week days, but work in the Australian time zone so wouldn't want to attend EIPIP meetings at their current time.

**gcolvin** 09:05
I thought the bot was going to do it.  Please, please, can the bot just do it?


### 2023-02-21

**poojaranjan** 23:34
**EIPIP Meeting 75**
Date and Time: Feb 22, 2023 at 16:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/213

**poojaranjan** 23:38
We have started on the onboarding. A public announcement of  two new editors (1 ERC & 1 Core) will be going out tomorrow on ECH Twitter and a followed announcement in the EIPIP meeting. A recent PR updates this on EIP-1 https://github.com/ethereum/EIPs/pull/6528

**poojaranjan** 23:43
Appreciate the offer to help the process as an ERC editor. 
We understand the issue of time zone, thus there is a proposal added to tomorrow's agenda for a different meeting time. If you have got any proposal for time as well as if you'd like to formally propose your name for ERC Editor, please add a comment to the agenda and it can be discussed.

**poojaranjan** 23:45
Most of the EIP discussion happens in #eip-editors of ECH Discord. Here is the invite link 
https://discord.io/EthCatHerders


### 2023-02-22

**poojaranjan** 13:07
https://twitter.com/EthCatHerders/status/1628380724406456326

**poojaranjan** 15:47
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2023-02-23

**poojaranjan** 00:18
EIPIP meeting 75 (Summary)
https://github.com/ethereum-cat-herders/EIPIP/issues/213#issuecomment-1441018077

**poojaranjan** 00:18
An important announcement: The next EIPIP meeting is scheduled for **Mar 08, 2023 at 14:00 UTC**


### 2023-02-24

**abcoathup** 01:29
https://github.com/ethereum-cat-herders/EIPIP/issues/217#issuecomment-1442665320


### 2023-03-01

**poojaranjan** 16:47
**EIPs Insight (Feb 2023)**

4 `Final` and 20 `Draft` added to the repo in Feb 2023. 
Check out the latest EIPsInsight for details https://hackmd.io/@poojaranjan/EthereumImprovementProposalsInsight/https%3A%2F%2Fhackmd.io%2F%40poojaranjan%2FEIPsInsightFebruary2023


### 2023-03-04

**hackwithzach** 20:47
Gm 😊, I’m a little new to writing EIPs, but a huge emerging problem I see is NFT / SBT spamming / friction to burning NFTs. 

In Solana, there is a concept called Rent where on transaction you pay a fee which would cover the cost of gas to burn an NFT. 

Burning gives a small reward to incentivize reporting spam.

Do you think there would be interest in implement a similar improvement into Ethereum?

**hackwithzach** 20:51
The basic tl;dr of this EIP would be to increase the cost to mint a token to a wallet address to cover the gas to burn an token. I believe this should happen on the chain level regardless of the token standard.

**hackwithzach** 21:26
Here’s my post in Ethereum Magicians 😁

https://ethereum-magicians.org/t/demotivate-spam-and-incentivize-burning-unwanted-tokens/13167


### 2023-03-08

**poojaranjan** 02:51
**EIPIP Meeting 76**
Date and Time: Mar 08, 2023 at **14:00 UTC**
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/217

**poojaranjan** 13:42
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2023-03-10

**abcoathup** 01:48
Apparent number gaming: https://github.com/ethereum/EIPs/pull/6669
Update: PR closed by Sam


### 2023-03-13

**abcoathup** 06:47
<@689161464829050960>:  spam EIP issues:
https://github.com/ethereum/EIPs/issues/6677
https://github.com/ethereum/EIPs/issues/6674
https://github.com/ethereum/EIPs/issues/6519
https://github.com/ethereum/EIPs/issues/6445


### 2023-03-14

**kdenhartog** 18:36
Here's a bit of a conundrum - I was just reviewing the Sign in With Ethereum spec (EIP-4361)  and realized that they reference ISO 8601 date format and was thinking that would be a good spec that should be referenced out to, but it's a paid spec so not really possible. Does anyone know of another free place I could link out to in order to normatively reference that spec which would also be a stable link?

**kdenhartog** 18:38
Alternatively <@689161464829050960> <@301186049323958275> <@543900561460822016> this was one of the clear lines we didn't want to cross was requiring links that need to be paid for which I agree with. Would it be better to just reference this by name like they've already done https://eips.ethereum.org/EIPS/eip-4361#message-field-descriptions and not link? It seems there's sufficient amount of docs available for most devs to figure out what an ISO 8601 date is, but not ideal for spec writing to leave this up to the reader to assume.

**kdenhartog** 18:39
I was just trying to help the Spruce team out with a few details so it can go to final call and noticed this so wanted to get some other key people's opinion who weighed in on that topic.

**kdenhartog** 18:40
Also cc <@267831837240328192>

**samwilsn** 18:44
I think the best way to do it would've been to put the subset of ISO 8601 in the proposal. Also Micah is no longer an EIP editor.

**samwilsn** 18:53
Hm, looks like not all ISO standards have DOI numbers...

**samwilsn** 18:54
We'll need to add a new exception for ISOs.

**kdenhartog** 19:00
Ahh, I'll suggest to them that we just use this RFC instead: https://www.rfc-editor.org/rfc/rfc3339#appendix-A

**kdenhartog** 19:01
At least that's referencable

**kdenhartog** 19:01
And yeah main reason I tagged Micah was just because he had strong opinions on this originally when it was banned

**kdenhartog** 19:06
The alternative definition we could use is: https://www.w3.org/TR/xmlschema-2/#isoformats

Main reason things like this matter is to prevent issues like this from popping up: https://github.com/w3c/vc-data-model/issues/782

**pandapip1** 21:32
I really feel like we should not be allowing paid specs.

**samwilsn** 21:46
Yeah, the exact requirement from EIP-1 I'd copy for ISO standards is:

> The top-level URL field must resolve to a copy of the referenced document which can be viewed at zero cost.

So perhaps a preprint, or sci hub or something.

**wjmelements** 22:53
requesting approval to change eip status https://github.com/ethereum/EIPs/pull/6681


### 2023-03-15

**abcoathup** 01:33
EIP # query: https://github.com/ethereum/EIPs/pull/6682#issuecomment-1469126479
I can't wait to see EIP #s automated.

[UPDATE]: Sam assigned a number

**kdenhartog** 14:40
I'm in agreement with EIP-1. My question is more around what should we do about references to them? For example, we've got 3 EIPs that currently cite ISO 8601. EIP-1 (for date created template), EIP-4361 for various time related aspects for the message being signed, and EIP-6596 also for various time related aspects.

I'd propose that we change the date time format to reference RFC 3339 anytime we reference ISO 8601 specifically since that's a free RFC that's nearly the same. The alternative is to let people keep referencing ISO specs, but not link to them, which effectively the same as linking to it because the reader would still have to go buy a copy of the ISO spec if they want further details about how to remain compliant with it.

**kdenhartog** 14:47
Other examples I see citing ISO without linking are: EIP-3475 (assets/metadata.md), EIP-2019, EIP-2020, EIP-2021, EIP-5773. Looks like none of these have reached final call status yet either, so we still have a chance to update these.

**samwilsn** 14:48
For dates, yeah, I think switching to RFC 3339 is a good plan.

**samwilsn** 14:49
For other ISO standards... I think we can encourage people to find alternatives.

**kdenhartog** 14:53
Ok, I'll work on the EIP-4361 to get that changed and I can drop a message in EIP-5773 which is in final call to suggest changing it. All the 20** are stagnant and the EIP-3475 is final, but it references ISO country codes in the assets so I believe that's fine to update is that correct?

**samwilsn** 15:01
If it's final we generally don't allow changes unless they're to fix errata.

**samwilsn** 15:01
In this case, I don't believe that was a mistake at the time, just a result of changing rules.

**kdenhartog** 15:13
Ok, I'll leave that external asset alone then. EIP-1 could be updated to RFC-3339 as well (without a breaking change all the breaking changes occur with the time zones and more precise timing), thanks for the help in figuring out what to do with this

**kdenhartog** 15:15
Also, I can't find the EIP that defined the exceptions for linking that you wrote in alignment with 5757. Do you remember what number it was so I can copy it to write one to register IETF, W3C, and WHATWG so they can be added to the exception list

**kdenhartog** 15:17
Scratch that, just realized it's 5757 itself I must've been getting confused with a few of the other processes defined in alternative proposals


### 2023-03-16

**samwilsn** 14:04
The exceptions are in EIP-1, and the process for allowing a new one is defined in 5757.

**gullypenguin** 16:41
Brain fart - why don't we see 0 gwei high tip transaction bid?


### 2023-03-17

**timbeiko** 13:56
Why would a validator include your 0 gwei transaction?

**timbeiko** 13:57
(fwiw, we do sometimes see it in MEV blocks, where the fee is paid to a validator via smart contract transfer rather than tips)


### 2023-03-18

**atd007** 19:47
Hello Everyone, I am planning to create an EIP for a new token standard that would allow for cross chain compatibility and would love to hear your feedback on it 🙏 
https://ethereum-magicians.org/t/the-erc-21-standard-for-cross-chain-compatibility/13327


### 2023-03-19

**gullypenguin** 21:00
Thanks Tim!


### 2023-03-20

**kdenhartog** 19:26
Sorry, should have scratched that once I figured it out myself. Here's where I made the PR: https://github.com/ethereum/EIPs/pull/6691

Main concern was that there were other EIPs referencing ISO specs (without linking them) which seems like a bad practice to encourage as well since it suggests readers still need to go pay for the spec even if it's not linked.

**kdenhartog** 19:27
E.g. EIP-1 references ISO here, https://github.com/ethereum/EIPs/blob/master/EIPS/eip-1.md?plain=1#L145 (although this is self intuitive and slightly pedantic to say this requires some sort of change. I'm just doing it so we can set a precedent that we don't allow any links/references to ISO going forward)

**samwilsn** 19:43
Yeah, I think we can just drop the ISO mention there and go with `yyyy-mm-dd` 🤣

**samwilsn** 19:43
Not even sure what mentioning the standard gives us.


### 2023-03-21

**abcoathup** 02:21
EIP number query: https://github.com/ethereum/EIPs/pull/6732#issuecomment-1477188600


### 2023-03-22

**poojaranjan** 01:17
**EIPIP Meeting 77**
Date and Time: Mar 22, 2023 at 14:00 UTC
https://github.com/ethereum-cat-herders/EIPIP/issues/219

**poojaranjan** 13:45
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2023-03-23

**abcoathup** 03:19
**Questions from a newbie trial Editor**

Should this ERC be ERC6731 (closed PR) or ERC6732? https://github.com/ethereum/EIPs/pull/6732

<@267831837240328192>:
Why doesn't it have a c-new label?
ERC6734 (https://github.com/ethereum/EIPs/pull/6735) & ERC6735 (https://github.com/ethereum/EIPs/pull/6735) had their c-new labels removed.  I assume because they were both trying to use 00000 as a default ERC number?

<@642887713246150666> can I get access to post in Eth Cat Herders Discord eip-editors channel as a trial editor.  Is ECH Discord the better place to ask newbie questions?

**poojaranjan** 11:09
> Is ECH Discord the better place to ask newbie questions?

It should be fine.

> can I get access to post in Eth Cat Herders Discord eip-editors channel as a trial editor.

Everyone who has the access to read  eip-editors channel on ECH Discord has the access write on as well. If that's not the case, and you aren't allowed to write, let me know.

**pandapip1** 11:13
Not sure about the labeling. I'll investigate.

**pandapip1** 12:00
For the EIP numbering, it's at your discretion.


### 2023-03-24

**zhangkai.** 08:38
Hi, [EIP-2718](https://eips.ethereum.org/EIPS/eip-2718) add a TransactionType before the TransactionPayload. I had test the ethclient and ethers.js It seems when I pass Type 0 to Transaction the 0 will not included. so there is no the format 0x00||LegacyTxPlayload. am I correct?

**samwilsn** 14:48
>  legacy transaction types, which always start with a byte >= `0xc0`.

From: https://eips.ethereum.org/EIPS/eip-2718#transactiontype-only-goes-up-to-0x7f


### 2023-03-25

**zhangkai.** 00:07
Yes, so there is no TransactionType 0x00


### 2023-03-30

**abcoathup** 01:55
Draft PR 6800 (Verkle trees) was created two minutes after PR 6799
https://github.com/ethereum/EIPs/pull/6800
https://github.com/ethereum/EIPs/pull/6799

I have assigned number 6799, EIP editors feel free to override this.
https://github.com/ethereum/EIPs/pull/6800/files#r1152651674

Whilst we want the EIP process to be as easy as possible for EIP editors, we want to avoid any perception of special treatment for important core EIPs.

[UPDATE] assigned number 6800 by <@543900561460822016>: https://github.com/ethereum/EIPs/pull/6800/commits/43bb39436da52dbc5aaa46786da404e929224f86#r1152654153


### 2023-03-31

**wjmelements** 19:02
you're supposed to create the eip as eip-draft-XXXX.md and only number it once you have a PR number.

**abcoathup** 21:47
Where does it say that?

**wjmelements** 21:57
```
eip-template.md:18:  Note that an EIP number will be assigned by an editor. When opening a pull request to submit your EIP, please use an abbreviated title in the filename, `eip-draft_title_abbrev.md`.
```

**abcoathup** 22:01
The XXXX threw me, it is the abbreviated title.


### 2023-04-03

**abcoathup** 00:26
Spam issues to delete:
https://github.com/ethereum/EIPs/issues/6815
https://github.com/ethereum/EIPs/issues/6816
https://github.com/ethereum/EIPs/issues/6817

**poojaranjan** 15:31
📊 **EIPs Insight: March 2023**  📊

- 14 EIPs added in Draft status.
- 8 EIPs in Last Call status.
- 7 EIPs are promoted to Final status.

Detailed report here https://hackmd.io/@poojaranjan/EIPsInsightMarch2023


### 2023-04-05

**abcoathup** 00:43
Spam issue to delete: https://github.com/ethereum/EIPs/issues/6827

**poojaranjan** 02:58
**EIPIP Meeting 78**
Date and Time: Apr 05, 2023 at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/224

**poojaranjan** 14:01
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2023-04-06

**poojaranjan** 20:57
PRs for Shapella Core EIPs to be promoted to `Last Call`

**poojaranjan** 20:58
EIP-4895
May need approval from authors 
cc: <@539495253418180618> <@291925846556540928> 
https://github.com/ethereum/EIPs/pull/6836

**poojaranjan** 21:00
EIP-3855
cc: <@425279588009246720>  <@425343240212971521>  <@425274498732916736> 
https://github.com/ethereum/EIPs/pull/6837

**poojaranjan** 21:01
EIP-3860
cc: <@425279588009246720>   <@425343240212971521>   <@425274498732916736> 
https://github.com/ethereum/EIPs/pull/6835

**poojaranjan** 21:02
PR-6837 & PR-6835 is stopped by EIPW bot.
I removed the extra EIP mentioned there, still checks are failing.
<@689161464829050960> <@267831837240328192> please look into it. Thank you!


### 2023-04-07

**samwilsn** 01:24
The preamble header had `Last Call Deadline` instead of `last-call-deadline`.


### 2023-04-12

**gcolvin** 14:02
Meeting this morning?

**lightclient** 14:24
next week

**gcolvin** 14:24
Every other week the.  My calendar i wrong.

**lightclient** 14:28
there is a protocol calendar here where it is kept up to date if you prefer: https://calendar.google.com/calendar/u/0?cid=Y191cGFvZm9uZzhtZ3JtcmtlZ243aWM3aGs1c0Bncm91cC5jYWxlbmRhci5nb29nbGUuY29t


### 2023-04-13

**abcoathup** 00:41
<@689161464829050960> more spam issues to delete when you get a chance:
https://github.com/ethereum/EIPs/issues/6861
https://github.com/ethereum/EIPs/issues/6854


### 2023-04-19

**poojaranjan** 03:36
**EIPIP Meeting 79**
**Date and Time**: Apr 19, 2023 at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/226

**poojaranjan** 03:38
Add agenda items, if anyone will like to discuss anything specific.

**poojaranjan** 13:30
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2023-04-24

**abcoathup** 07:31
<@689161464829050960> spam issue in the EIP repo: https://github.com/ethereum/EIPs/issues/6915


### 2023-04-25

**abcoathup** 08:33
<@689161464829050960> another day, another spam issue, this one is a link to a crypto wallet: https://github.com/ethereum/EIPs/issues/6929


### 2023-04-30

**jessesawa** 15:09
I've noticed a limitation with per-transaction signed messages: contracts cannot verify if a signature is tied to the current transaction.

The following idea has been mentioned before, but with different motivations and not much traction. I'd like to resurface creating a new opcode for the transaction nonce again.

Use cases:

(Primary motivation) Address attestations up to a given transaction count: These attestations can be used for purposes like detecting illicit activity or one-time identity verification.

(Mentioned earlier) Future CREATE addresses.

(Just a thought) Off-chain transaction ordering: Transactions would only be valid if submitted in the agreed-upon order.


Thoughts/questions are appreciated!

**samwilsn** 15:23
If you'd like, you could resurrect https://github.com/ethereum/EIPs/pull/4742

**jessesawa** 15:35
Will do

**abcoathup** 22:28
<@689161464829050960> spammy issues:
https://github.com/ethereum/EIPs/issues/6961
https://github.com/ethereum/EIPs/issues/6959
https://github.com/ethereum/EIPs/issues/6952

Including phishing responses to Ethereum support scams
https://github.com/ethereum/EIPs/issues/6952#issuecomment-1528996844
https://github.com/ethereum/EIPs/issues/6952#issuecomment-1529044477


### 2023-05-01

**poojaranjan** 14:02
📊EIPs Insight (April 2023)📊

- 11 Final 
- 9 Draft
- 9 Review 
- 8 Last Call
- 1 Withdrawn EIPs

Read full report https://hackmd.io/@poojaranjan/EIPsInsightApril2023


### 2023-05-02

**abcoathup** 01:05
Potentially controversial EIP numbering, EIP editors can overrule if required:

I assigned **PR6953** as **EIP6953** (the PR number).  <@552133098075193354> had wanted to claim unrelated **6666** but standard practice from EIP1 is it should generally be the PR number.
https://github.com/ethereum/EIPs/pull/6953/files/14f0e3bd3d13acf10a38d81c96c5121f189696bf#r1180858685

I manually assigned **PR6969** as **EIP6968**.  Kevin and Zak wanted to claim **6969** but the PR didn't have a specification. **PR6968** is an unrelated renovate PR so using this to assign a number. https://github.com/ethereum/EIPs/pull/6969#issuecomment-1530710749
Precedent for manually assigning a number for an apparent number lunge when a draft EIP/ERC isn't ready was for an ERC I authored: https://github.com/ethereum/EIPs/pull/4888#pullrequestreview-905617398

**samwilsn** 04:50
I am in full support of these assignments.

**samwilsn** 04:51
I believe <@267831837240328192> turned on auto-assignments, so we'll see how that shakes out.

**poojaranjan** 21:59
**EIPIP Meeting 80**
Date and Time: May 03, 2023 at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/229


### 2023-05-03

**poojaranjan** 13:33
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2023-05-09

**abcoathup** 01:43
Kevin & Zak appear keen to claim **6969** even after a number was manually assigned.
https://twitter.com/owocki/status/1655631005800095763
https://twitter.com/0xzak/status/1655627598540550174

**samwilsn** 01:55
🤦

**lightclient** 02:36
🤦‍♂️

**abcoathup** 23:29
The really frustrating thing is if they had done a spec then they would have been issued the number they wanted.  
There were no apparent bots, no spam issues/PRs, there was even a time gap.


### 2023-05-11

**yperbasis** 08:50
Somehow there were weird CI failures for https://github.com/ethereum/EIPs/pull/7008. Could someone with admin rights re-run the failed jobs please?


### 2023-05-12

**samwilsn** 05:08
Looks like it'll merge once the link check is done. If not, ping me!


### 2023-05-16

**big_tech_sux** 14:08
can i get a review on https://github.com/ethereum/EIPs/pull/6847 ? i think it should be ready to merge at this point, maybe the last call deadline needs to be updated again

**big_tech_sux** 14:11
pinging <@689161464829050960> and <@267831837240328192> who have previously reviewed


### 2023-05-17

**poojaranjan** 00:24
**EIPIP Meeting 81**
Date and Time: May 17, 2023 at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/232

**poojaranjan** 00:25
Feel free to add topics if you'd like to bring any.

**poojaranjan** 13:43
Starting in ~17 mins
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**samwilsn** 14:58
Summary of today's EIPIP call:

Recommendation for <@552133098075193354> 's https://github.com/ethereum/EIPs/pull/6991: Change it from exhaustive to current, remove table of activations, and go towards final. Any future activation mechanisms can live in their own EIPs, and require this one.

License discussion: agreed we can prevent `UNLICENSED` code with the license checker. Lots of other discussion about licenses but no decision. Discussion here: https://ethereum-magicians.org/t/14329

EIP-4804: Substantial update, looking for input from author.

More details here: https://github.com/ethereum-cat-herders/EIPIP/issues/232

**samwilsn** 19:43
<@365300888354422794> just a heads up that I let the 6968 authors know they could open a new pull request and keep the same number, if they need to. I think Kevin is away for the time being (or something.)


### 2023-05-22

**abcoathup** 00:38
<@689161464829050960> spam issues to delete
https://github.com/ethereum/EIPs/issues/7051
https://github.com/ethereum/EIPs/issues/7048

**abcoathup** 21:51
<@689161464829050960> more spam issues to delete
https://github.com/ethereum/EIPs/issues/7058
https://github.com/ethereum/EIPs/issues/7042 (this has already been renamed but worth deleting too)


### 2023-05-24

**timbeiko** 15:24
Opened an issue about CL link validation: https://github.com/ethereum/EIPs/issues/7064


### 2023-05-25

**0xdev3dl** 00:50
hey guys! I have some questions related to Ethereum improvement proposals. Do you have a weekly call to answer questions? How does the approval process work?

**Deleted User** 01:13
Can you Dm for guy

**abcoathup** 01:57
There is an EIP Editing office hours https://github.com/ethereum-cat-herders/EIPIP/issues/234

**0xdev3dl** 03:58
Yes, for EIP 18 #234 editing file. This proposal has already been accepted and now they are discussing improvements, is that it? Because I haven't sent my proposal yet, but I would like to participate in the call, is that possible?

**abcoathup** 07:15
Suggest adding your questions (at least a high level overview) as a comment to the issue so they can be added to the agenda.

**samwilsn** 20:14
The issue linked there isn't an EIP itself, but an agenda for our biweekly call for authors to connect with editors and ask questions.

We'd love it if you came out on <t:1685458800:f> if you have any questions about the process!


### 2023-05-29

**abcoathup** 02:43
<@689161464829050960> spam issue to delete: https://github.com/ethereum/EIPs/issues/7086


### 2023-05-31

**poojaranjan** 02:31
**EIPIP Meeting 82**
Date and Time: May 31, 2023 at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/235

**poojaranjan** 13:30
Starting in ~30 mins 
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**samwilsn** 17:36
Meeting summary:
 * We're going to loosen the regex used for `consensus-specs` (and others) to allow `/tree/` links (so entire directories) and `/compare/` links (for pull request _contents_) so long as they are identified by commits.
* Discussed recommending/requiring one or more reference implementations for ERCs.
* No updates on automatically assigning EIP numbers yet.


### 2023-06-01

**poojaranjan** 13:33
📊**EIPs Insight (May 2023)**📊

- 7 Final
-18 Draft
- 6 Last Call
- 7 Review

Read full report: https://hackmd.io/@poojaranjan/EthereumImprovementProposalsInsight/https%3A%2F%2Fhackmd.io%2F%40poojaranjan%2FEIPsInsightMay2023


### 2023-06-05

**abcoathup** 01:22
Spam issues to delete <@689161464829050960> 
https://github.com/ethereum/EIPs/issues/7142
https://github.com/ethereum/EIPs/issues/7091


### 2023-06-14

**poojaranjan** 02:32
**EIPIP Meeting 83**
Date and Time: June 14, 2023 at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/241

**poojaranjan** 13:31
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 14:01
happening now!

**samwilsn** 15:08
- External Links
    - Allow links to: BIPs, W3C, IETF, WHATWG.
  - Undecided on yellow paper
- Define "EVM Equivalence" (PR #6269)
    - Staying closed. The EIPs repository cannot enforce a definition on layer 2 marketing teams.
- Renaming "Security Considerations" to "Security & Privacy"
    - Still has objections. Put privacy into security considerations.
- Splitting the repository.
    - No consensus.


### 2023-06-19

**abcoathup** 07:45
"ABI specification for REVERT reason string" PR 7186 (https://github.com/ethereum/EIPs/pull/7186) wants to create an EIP for ERC838 (https://github.com/ethereum/EIPs/issues/838) which only appeared to be an issue and revive the original number.

Anyone oppose reviving number 838?


### 2023-06-20

**samwilsn** 14:16
Fine by me! I think it's pretty established precedent to allow old issues to keep their number.


### 2023-06-21

**lightclient** 20:56
I opened a PR to begin the process of moving the ERCs into their own repo and separating the processes, please share your thoughts in the thread: https://github.com/ethereum/EIPs/pull/7206


### 2023-06-22

**abcoathup** 09:54
Is PR 7210 (https://github.com/ethereum/EIPs/pull/7210) claiming ERC 7210 a case of number sniping?

It looks like one of the files was renamed to 7210 before the PR was created? (But I am not confident in my reading of the Github history)
https://github.com/ethereum/EIPs/commits/ad64bc0c7a4ae684e3a8f0f6a2c57f9d56b12d08/assets/eip-7210/eip-7210-compat.md

There is nothing for 7209, 7208, so assume they were deleted by someone and the PR was created 35 minutes after PR 7207

If this was number sniping, I suggest manually renumbering to ERC7208

**samwilsn** 14:52
I didn't delete those issues 🤔

**samwilsn** 14:53
Since it's NFT related and "721" is a significant number, there are likely spam issues involved, and the short amount of time involved... I would suspect sniping.

**abcoathup** 22:20
I've manually reassigned, I had completely missed the 7210 relationship.

Is there any way to find what were the deleted issues 7208/7209?


### 2023-06-23

**samwilsn** 00:31
Not that I'm aware of


### 2023-06-28

**poojaranjan** 00:56
**EIPIP Meeting 84**
Date and Time: June 28, 2023 at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/245

**poojaranjan** 13:34
Join Zoom Meeting
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2023-06-29

**m.kalinin** 07:54
Can anyone help with the eth-bot? I tried to close and re-open a PR but it hasn't been merged after all https://github.com/ethereum/EIPs/pull/7237

What else should I try?

**g11tech** 07:58
let me see

**g11tech** 08:00
i think sometimes eth-bot takes a bit of time

**g11tech** 08:00
it it doesn't go with it, i will manually merge it

**g11tech** 08:29
may be change in author liist needs someone in the higherups to approve cc <@689161464829050960> <@543900561460822016>

**g11tech** 12:03
seems like there is a problem with the bot, even https://github.com/ethereum/EIPs/pull/7002 hasn't merged despite all things clear


### 2023-06-30

**chris_013.** 03:13
May I ask if there's any problem with the auto-merge feature of eth-bot? I noticed that the recently approved EIPs have not been merged.


### 2023-07-01

**dhaker.benkraiem** 15:01
Hello everyone, I need someone to help me How the base fee per gas are dynamic precisely how to decrease  with eip 1559


### 2023-07-03

**poojaranjan** 14:59
📊**EIPs Insight (June 2023)**

- 1 Final
- 2 Last Call
- 4 Review
- 18 Draft
Read full report 👇
https://hackmd.io/@poojaranjan/EIPsInsightJune2023


### 2023-07-05

**abcoathup** 02:43
Spam PR: https://github.com/ethereum/EIPs/pull/7278


### 2023-07-10

**spingel** 01:50
<@539495253418180618> I've noticed that your PR "Bound precompile storage" for EIP 4788 has been merged. I've been thinking about it more and would like to understand why timestamp was selected to retrieve the beacon root. In your PR you explain correctly that with the 98304 modulus we can only guarantee the last 8192 beacon roots to be available (~1 day). If we were to use the block number we could guarantee 12 days with the same amount of storage.
Another question that came to my mind was whether we have to worry about (invalid) beacon roots that could be left in the buffers after a reorg.

**ralexstokes** 14:30
any proofs using this precompile are going to be working in terms of slots, and timestamp was the closest thing to that without violating the separation of concerns bt/ EL and CL layers

**ralexstokes** 14:30
if we need more storage then we can just make the constant bigger but it seems like 1 day is plenty

**ralexstokes** 14:30
if there is a reorg then the EL should write all of the new roots into the chain

**spingel** 23:00
OK, so you are saying that we should not have to worry about removing "reorged" roots from the tables, is that right? <@539495253418180618>


### 2023-07-12

**poojaranjan** 01:25
**EIPIP Meeting 85**
Date and Time: July 12, 2023 at 14:00 UTC
https://github.com/ethereum-cat-herders/EIPIP/issues/248

**poojaranjan** 13:33
Zoom Meetinghttps://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**gcolvin** 16:33
Thanks for your time and patience this morning.  It strikes me now that the Core Devs really are a working group, and that in the IETF process official WGs are given a lot of responsibility for their own process and quality standards.  In some ways this is where we started -- Core EIPs had only three statuses: Draft, Final, and Withdrawn. The Core Devs could move proposals through their own workflow as they pleased -- all we asked is that in the end we had a Final EIP that described what actually went onto the mainnet.

**gcolvin** 16:38
Philosophically, my issue is this.  I think we can all see the divergence and feel the tension in the community.  It seems to me that most of us want to ease the tension by supporting the divergence of the communities. For myself, that is exactly what I do not want to happen.

**gcolvin** 16:39
It is at the core of my efforts that we are all of us Ethereum Magicians.

**_shemnon** 18:48
Other than personal preference what argument is there for keeping a unified process?


### 2023-07-13

**spingel** 05:46
OK so you are saying that we should not

**gcolvin** 18:50
<@789406585888833558>o, I've been making those arguments for years, and am not going down that rabbit hole.  As the last "founder" left I can say that we valued pulling the community together, and I fear this proposal is the start of a process of pulling it apart.  I am not fundamentally opposed to keeping ERCs and EIPs in separate "filing cabinets", but before we do that I want to know -- in some detail -- what changes that split enables and how they support maintaining a unified community of Ethereum developers.  If our philosophy has shifted so much that such a community is not a core value then I don't want to participate.

**_shemnon** 19:11
I’m tempted to go line by line, but I’ll start by quoting kdenhartog from the EIP-1 pain relief PR https://github.com/ethereum/EIPs/pull/7230#issuecomment-1633342493

> The biggest problem today is that we've created a governance pattern of vetocracy, where if an editor opposes a change within the EIP-1 process a single veto can nix forward progress.

Your appeal to authority (As the last “founder”) is an appeal to centralization, the antithesis of Ethereum’s core values.  Acceding to the requests of the community is more inline with decentralization.  The desire to compel people into one single community is another feature of centralization.

The process isn’t pulling apart, it has been pulling apart for years and the split is a late stage attempt to keep the EIP process before it completely unravels.  Ask your self: where are the Consensus Layer specifications?  Where are the CL change proposals?  Where is the Dencun meta-EIP?  They have all already left because the process doesn’t serve them.

**_shemnon** 19:15
For examples of how the split would help I gave three distinct examples in the pain relief PR,

**gcolvin** 22:53
I'm forgetting the PR number and not finding it in recent EIPIP agendas.

**gcolvin** 23:32
Do you mean the brief introductory comments to https://github.com/ethereum/EIPs/pull/7206 ?

**_shemnon** 23:47
https://github.com/ethereum/EIPs/pull/7230#issuecomment-1632943398

**gcolvin** 23:48
> Your appeal to authority (As the last “founder”) is an appeal to centralization, the antithesis of Ethereum’s core values.

I'm claiming authority on my own intentions, and memory of our discussions and values, that's all.  I've put years of my life into this work on the basis of those intentions and values.

**_shemnon** 23:50
1. Finite set of viable prototype (core, existing clients) vs. stand alone PoCs (ERC)
2. multiple levels of review: viability then detail focused (core, EIP6780) vs. last call "please read me" reviews (ERC)
3. Default WG (core) vs having to assemble a WG (ERC)

**gcolvin** 23:52
Those are differences, yes.

**_shemnon** 23:53
Lets's add #4 - the draft/EFI/CFI/testnet/mainnet workflow (core) vs. the current flow (ERC).  If wallets disagree on an RPC it won't break the network.  If core disagrees on a failure case in a precompile and it ships, the whole network stops.

**gcolvin** 23:55
I'm not wanting to get into this details tonight.   It's time for my dinner.  And I don't think we even disagree much at this level. 

But mainly, I'm past trying to argue my point, I'm explaining why I care enough to block consensus, and why I will be moving on if my intentions and values are badly misaligned with the other Editors.

My ask remains simple:  Do not merge this PR; do begin the dead-serious work of proposing a solution to our problems - social and editorial.  I am quite convinced the problems are real.  I'm not going to be convinced that splitting the repo will help absent such a proposal.

**_shemnon** 23:55
WTF?  You ask for details, I provide details, and then you dismiss them?  I am honestly having a hard time assuming good intentions.

**gcolvin** 23:56
I've been asking for a solid proposal.

**_shemnon** 23:56
More delays.

**gcolvin** 23:56
Fine.  How long would that take to write?

**_shemnon** 23:57
How do we know you will not just nit on some minor part of the proposal and still block?

**gcolvin** 23:58
I don't.  I just know that for me the brief comment on that PR is nowhere close to adequate justification more making it.

**_shemnon** 23:58
Here's the firm plan:  Have you even read it?

**_shemnon** 23:58
https://hackmd.io/A1zfRkO7RKKV6BIaSXpcbw

**gcolvin** 23:59
Yes.

**_shemnon** 23:59
What's missing?

**gcolvin** 23:59
Why I should want to do this.

**gcolvin** 23:59
(Yes, that's a frustrating response on my part.)


### 2023-07-14

**_shemnon** 00:00
Why is not a proposal.  That's a rationale.  That's what's been discussed in the past two weeks.  And my point is it's not about what Greg wants, it's about what the community wants.

**gcolvin** 00:00
I'm not trying to impose my will.

**_shemnon** 00:00
We have come with clear transition plans, many stories of how it isn't working, demonstrated evidence teams are __LEAVING__ the eip process.

**_shemnon** 00:01
And your complaint is it's not in a nice tidy doc?

**gcolvin** 00:02
Yes.  I want that to stop.  I want to give the core teams a lot more control of their process.  Splitting the repos might well be part of that approach.  It's only a part.

**_shemnon** 00:02
you keep moving the goal posts.  One of the greatest credibility concerns is that the editors are capricious and arbitrary.  This is a microcosm of the failure.  The core team wants a split.  That has been made clear.

**_shemnon** 00:05
You want to give core teams "a lot more control of their process" - yet when we express our will you block it.

**gcolvin** 00:09
I don't care about the split per se.  Yes, I want a document to go with PR that extensive.  It's a big change.  The motivation and rationale should be very clear.

**_shemnon** 00:10
Something like this - https://github.com/ethereum/EIPs/pull/7206?

**gcolvin** 00:10
That is not adequate, I'm sorry.

**_shemnon** 00:11
What's missing?  It's got the rationale.

**_shemnon** 00:11
It's got motivation, it's even got some history.  Does it need 1000 more words of prose?

**gcolvin** 00:14
If that showed up as an EIP I would tell the author that the specification was admirably clear and detailed, but that the Motivation was far too brief and that the Rationale didn't deal much with objections or alternatives.  For a comment on a PR that's fine.  For a proposal to make a big, controversial change to our process it's not.

**_shemnon** 00:18
So to be clear, your principal objection is that there isn't a doc.  What other objections would you like enumerated?  PR-7230 is an alternative, are there others you would like enumerated?

**gcolvin** 00:21
It's hard to object in advance to a document I haven't seen, but I don't think such a doc is a big ask.

**_shemnon** 00:22
Serously?  Now I have to play guess what greg is thinking?  After 3 weeks of this you can't list some objections and alteratives you would like me to address?

**_shemnon** 00:22
How can I consult with the community when the community says no?

**_shemnon** 00:23
The proposal is Lightclient's ERC task list.  I'm just formalizing this to appease you, to be clear.

**gcolvin** 00:26
I'm not looking to be appeased.  And I don't understand why asking for an actual proposal is a big deal, or requires a lot of direction from me.  You clearly know why you want to do this and why other courses of actions are inappropriate.  Just write it down, please.

**_shemnon** 00:27
I don't want to waste my time writing it down for you to come up with a new objection.  I feel like we've been on a treadmill for this for years trying to fix the process only for new roadblocks to be added.  I have a hard time believing that this is being done with the best intentions, but I will do my best.

**gcolvin** 00:28
An EIP on EIP-1 might be the best course.

**_shemnon** 00:28
I'll write a standalon explaining the split, then after the split the process changes can come in.

**gcolvin** 00:29
The process changes are where I feel the least clarity.

**_shemnon** 00:31
The process changes are where the most specialization between the two repositories will occur.  It's an old programming practice, don't make substantial changes when refactoring.

**_shemnon** 00:31
The split is the refactor step, then we will go bonkers with the proces changes.  Aligning them tightly with the draft/EFI/CFI/Testnet/Mainnet lifecycle.

**gcolvin** 00:37
This is where the circle starts -- and I don't want to go around it again any more than you do.  We are looking at a major change to the EIP repo, and I want to see a document justifying this change -- at the level of detail and quality we want from EIPs themselves -- before we proceed with the change.  Yes, that opens up a final debate on the merits -- it also says exactly what that final debate was about.

**gcolvin** 00:38
And I've already made it clear that I am _not_ wanting to drag this debate on, I'm trying to bring it to a fair and final conclusion.

**_shemnon** 02:45
Fun fact: Alternatives considered and Objections are not sections in the EIP template!

**_shemnon** 04:22
As requested: https://github.com/ethereum/EIPs/pull/7329

**_shemnon** 04:24
I'll be on a marching band bender for the next two days, so I won't be terribly available to address changes until Monday,  Don't let that stop anyone from adding as many comments as are deemed appropriate.

**gcolvin** 13:31
Thanks for this <@403707149043105803>
I'll make some time to review this weekend when I finish the work I'm actually paid for.

**_shemnon** 14:32
I would like this expeditiously moveded to last call, so we can start the two week clock as soon as possible.

**gcolvin** 15:29
If you make this a PR on the EIP repo I'd gladly move it directly to Last Call on Monday.  That gives us a core devs call and an eipip call to discuss it, and some days after that to wrap it up by months end.

**gcolvin** 15:57
> Fun fact: Alternatives considered and Objections are not sections in the EIP template!

From EIP-1:
> Rationale - The rationale fleshes out the specification by describing what motivated the design and why particular design decisions were made. It should describe alternate designs that were considered and related work, e.g. how the feature is supported in other languages. The rationale should discuss important objections or concerns raised during discussion around the EIP.

**_shemnon** 16:03
It covers objection but I am unsure what section alternatives considered goes

**gcolvin** 16:04
Your Rationale section looks fine so far as all that.

**gcolvin** 16:14
> The split is the refactor step, then we will go bonkers with the proces changes.  Aligning them tightly with the draft/EFI/CFI/Testnet/Mainnet lifecycle.

This is probably at the heart of my concerns -- what I'd like is actually to simplify the normal editing lifecycle for Core proposals to Draft -> Final.  The Draft is open to change throughout the editing process, and the Final document corresponds to what goes on the mainnet.   The Core process (currently EFI/CFI/Testnet/Mainnet) is not the Editors concern.

Following the IETF, I'd also want to give working groups a lot more say in the form of their proposals -- what sections are required etc.  The Editors maintain basic "style sheet" standards of spelling, citation format, etc.

**gcolvin** 16:21
Given control of form of the documents, it should be much easier for the protocol developers to adapt the process to meet their needs.

And having simplified the process (back to where it started) and separated the editorial and core development concerns its remains unclear to me that a separate EIP repo is needed (though Github might tie our hands.). Where an EIP is in the Core workflow should (IMHO) be tracked in the ethereum/pm repo, not the EIP repo.  But again, I'll need to study your document.

**gcolvin** 16:21
And again, thank you for giving us a document to engage with.

**_shemnon** 16:24
Please add these to the discussion to forum, if we are going to follow process.

**gcolvin** 16:45
I'm commenting on your draft now, if that's OK.


### 2023-07-17

**gcolvin** 15:05
I have added a discussions-to link to the Pain Relief proposal.
https://ethereum-magicians.org/t/update-eip-1-eip-pain-relief-7230/15082

**gcolvin** 15:06
We've added text to clarify the place of Working Groups in the editorial process and treat the Core Devs as the working group responsible for Core EIPs.  We've removed the Review and Last Call stages for Working Group EIPs -- working groups are responsible for their own process.  That means that the Editors maintain overall standards, but that the devs are free to keep Draft EIPs anywhere the want, move them through their process any way that they want, and impose any additional standards of quality, style, formatting etc. that they want.  We've added working-group fields to the Preamble they can use for that purpose, and they can add more if they want.

**gcolvin** 15:06
This is much closer to the original intent of our process, and I think satisfies most of the Core Devs needs without the risks and hassles of maintaining two repos.

**_shemnon** 22:33
Ready for last call.  Just needs an approval - https://github.com/ethereum/EIPs/pull/7349


### 2023-07-20

**gcolvin** 15:20
An idea for an alternative way to split things.
https://ethereum-magicians.org/t/update-eip-1-eip-pain-relief-7230/15082/12?u=gcolvin
Today:
```
   ethereum/EIPs/...
   ethereum/EIPs/EIPS
```
Proposed (or something like it): 
```
   ethereum/EIPs/...
   ethereum/EIPs/EIPS

   ethereum/WG-EIP/...
   ethereum/WG-EIP/EIPS/...
   ethereum/WG-EIP/EIPS/Core
   ethereum/WG-EIP/EIPS/Networking
   ethereum/WG-EIP/EIPS/Interface
  
   ethereum/WG-ERC/...
   ethereum/WG-ERC/ERCS/...
```

**gcolvin** 15:20
Here is how it might work:
* When an EIP is first merged as a Draft to the EIP repo a bot merges it to the appropriate WG repo.
* Ongoing editing happens in a WG repo.
* When a new stage in workflow is merged to a WG repo it gets published by a bot back to the EIPs repo.
  * For most EIPs, including all ERCs, the default stages include Draft, Review, Last Call, and Final.
  * For Core EIPs it's up to the devs, but Matt suggests Draft, Eligible for Inclusion, Considered for Inclusion, Testnet, Mainnet, and Final.
  * For Networking and Interface I'm not sure, but would happily let the Core Devs decide.

**gcolvin** 15:25
What happens in ethereum/WG-EIP is almost entirely up to the developers.  The Editors job is limited to enforcing standards of basic forming, Markdown, English usage, references that are correct and other things that have no reason to differ between kinds of EIP.  And even then I think the Developers should have the power to push EIPs into ethereum/EIPs/EIPS over the Editors objections.

**timbeiko** 15:47
I feel like you mostly agree that there are processes changes that may be specific to EIPs, but are "dying on the hill" of wanting to use a different repo structure. 

Would you be against doing: 
```
ethereum/eips
ethereum/ercs
```
and then maybe having another repo for `editors-pm` (or maybe just keep `EIPIP`?), either under `ethereum` or perhaps the `ethereum-cat-herders`? 

I think we'd be able to have a more productive conversation if you can work with the repo structure that client + research teams want to work towards, and then discuss substantive process changes vs. repo naming

**gcolvin** 16:13
I'm really wanting to leave the current repo alone, and use for those things which are in common to all proposals.  Whatever we decide is not in common can be moved to one side or another as we go.  We might wind up in almost the same place as doing full split, but I doubt it.

**timbeiko** 16:23
Right, but others feel the opposite way: my question is whether _that's_ the hill you want to die on, or if you can accept a repo structure you disagree with if it means getting the more substantial changes to the process done.

**gcolvin** 16:25
I have a meeting with the other principals in our startup in 5 minutes, so I'll have to get back to you later on that ...


### 2023-07-21

**gcolvin** 11:26
The bot has suddenly decided that the DOI example that's been there since sometime in 2022 has an error that must be fixed.  I didn't change it and can't fix it.  Could one of the first-class editors kindly push this PR past the bot until a botmeister can figure this out?

**gcolvin** 11:38
As a piece of engineering I find the proposed refactoring ugly --it clearly favors EIPs over ERCs, with the ERC repo becoming a strange half-zombie I don't really understand.  So part of my block is yes, to please clean that up.  If the other editors were enthusiastically supporting that change I could live with it, but they are not.

**gcolvin** 11:44
But what is literally giving me nightmares is that "the split" debate has never really been about the split.  It's about governance.  But the split proposal doesn't say a word about changing governance.  So what I get is, "Lets do major surgery to the repo to get the ERCs out of it and _then_ we can go back to disagreeing about governance."

**gcolvin** 11:51
My proposal attempts to resolve the governance issues, by clarifying that the Editors and the Core Devs are distinct organizations with their own governance and areas of responsibility.  And it provides a fail-safe for the core developers -- they are allowed to push PRs past the editors.

**gcolvin** 11:53
Having resolved the governance we can worry about how to arrange the repos to best support our work.  If we can't resolve the governance issues we have bigger problems.

**lightclient** 13:07
> "the split" debate has never really been about the split.  It's about governance
Not sure why you say this. I don't think it is about governance. The core devs aren't anticipating taking over the process. They want github notifications to work correctly like it does in every other repo they watch and they want to have more say in the process.

ERC devs need to take ownership of their process. We don't really allow them much because the editor set has never been terribly ERC focused. This is what the split is about. The editors still have the ultimate responsibility of ensuring a high quality collection of standards

**gcolvin** 13:12
When the split is done will there remain a single Editor organization responsible for both EIP and ERCs?

**lightclient** 13:40
there will be editor orgs for both

**gcolvin** 13:53
That is what I find unacceptable.

**lightclient** 13:57
if the world were perfect, i would also agree that both should be under the same umbrella and we should have a larger, more sophisticated organization + working group collective around standards

**lightclient** 13:59
the reality is that we don't and likely won't for the foreseeable future - the space is anti-establishment, hyper capitalistic. standards bodies don't fit so nicely into that picture. if we don't try to meet the community where they are at, we'll be left behind regardless

**_shemnon** 14:29
To allow the ERC process to grow it needs to not be under the shadow of the EIP process. The EIP process needs to change significantly to align with how core development has been done in the past 3 years.  A third, parent, organization that both groups can push PRs through over the parent orgs objection is just a figurehead organization that provides little value.  If there is a third org we need to re-think it’s relationship to two independent orgs.

**timbeiko** 14:43
+1 to that, but I also think "organization" makes it sound bigger than it is. It's not like we are talking about separate legal entities, staff, etc. It's basically just another repo, and that's it. Over time, maybe the processes diverge enough that it makes sense for each side to have separate coordination meetings or whatnot, but for now we can keep the overhead structure basically the same, and just have one more repo

**timbeiko** 16:04
<@683653554631868440> what do you think of this as a "single editor organization"?

> and then maybe having another repo for editors-pm (or maybe just keep EIPIP?), either under ethereum or perhaps the ethereum-cat-herders? 

I don't want to create useless overhead, but your proposal frames the editors as "above" the ERC+EIPs processes, which I think is wrong. Both these repos should be "first class citizens", but I'm not opposed to having a third more logistics-focused repo, which I think is effectively `eipip` today. 

That said, in practice the list of editors on each side will likely diverge, and so will some of the repos' policies. If _that's_ what you want to keep unified, I don't see a way where it's coherent with what client teams want.

**g11tech** 16:10
may be there is a group which has oversight over both repos regarding meta processes

**g11tech** 16:16
imo it seems to me that the governance is about such rights (and responsibilities) which could be meaningful to only a handful of editors (not really a bad thing) but irrelevant to the community at large ... so editing complexities can be hidden from the general community.

**gcolvin** 16:51
It's technical English.  Spelling, grammar, Markdown syntax, citation format.  The fields of the header the bot uses.  Basic format like having an Abstract and a Security section.  Sequential document numbers.  These are things that don't need to be at all different for ERCs and EIPs, and that for the most part nobody but the Editors cares to manage.  If the Editors are doing much more than that we have overstepped our role.

**gcolvin** 16:55
A serious problem has been that Core work can be (and has been) delayed by small disagreements between the Author and the Editors or our bots.  So the Editors can wind up with a veto over the Core Developers publishing their work.  I've proposed to let them override the veto.

**gcolvin** 17:03
So nothing in my actual proposal requires a split -- it just cleans up things like link rules that I and others have been complaining about for a long time, and tries to clarify the responsibilities and powers of the Editors and our users.

**gcolvin** 17:07
The proposal does make it easier for any person or group to publish their proposals as EIPs while doing most of the editing in their own repo.  I've informally laid out a refactoring that moves working drafts into separate WGEIP and WGERC repos so that the original EIPs repo can remain as the place where the Editors work together, and the Core Devs can manage their docs and workflow in the WGEIP repo.

**gcolvin** 17:09
I think something like this meets the needs that I have been hearing.

**g11tech** 17:15
imo most important role of editor is to make sure that the EIP is semantically correct meaningful and relevant. (at least thats what interests me, may be these roles can mean different things to different people)

everything else can be eventually done by bots (barring an AGI in which case we can just party) which is what you are proposing. But repo split is cleaner imo (and might  still end up using your proposed lint rules)

Also  having separate repos for drafts is worst of both worlds.

Publishing of the two repos can still be done under same url why do they have to stay in same github repo

**g11tech** 17:18
A decent compromise is that two repos have the same meta process repo , or same group of people governing the process in both repos however way one wants to implement it

**gcolvin** 17:20
> semantically correct meaningful and relevant
For Core EIPs we lean very much on the Developers for that.  We are only editors. And we do use bots where we can, but they can't do the whole job yet.

**gcolvin** 17:28
> Also  having separate repos for drafts is worst of both worlds.
I don' t think so, and I have to work in them.  Currently there is one repo where every EIP is maintained for its entire history.  Every single commit to every single file.  It's overwhelming in a number of ways.  But most of those commits the editors shouldn't need to care about -- it's just the authors fine-tuning their work, perhaps moving it through through the stages of the core development workflow from 'considered-for-inclusion' to 'mainnet'.  And the ERCs, being more numerous, create even more churn.  So I think it would be real improvement if the core devs and the ERCs had their own repos to work in, and used the EIPs repo only for publishing the major stages.

**gcolvin** 17:30
The only stages that are truly critical in the Editors repo are Draft and Final.

**g11tech** 17:34
for core EIPs we also have core editors

and this is why split is meaningful as editing the core EIPs might mean different thing. 

editor is the final peer reviewer of the proposal. one may lean on devs for clarity or for critique but if a core editor cant judge the technical merits of the EIP he/she has no purpose being core editor (at least for that EIP).

**g11tech** 17:40
why is there a need for merging approved proposals in a github repo when they can be auto published under same url --- essentially for community consuming proposals/EIPs -- thats what they be looking at (published url)

**_shemnon** 17:42
Don’t expect this to last long.  We need to adopt the ACD workflow (draft/EFI/CFI/devnet/testnet/final) as well as adding “fork” metadata flags on the ACD side. Changes which are meaningless to the ERC side.

**g11tech** 17:42
process can be different but process oversight committee can be same

**_shemnon** 17:43
In the past month my opinion of the value of oversight has fallen.

**g11tech** 17:46
i understand, there can be churn and chaos anywhere there are humans involved (or as a matter of fact chatGPT as well 😆  - recent significant fall in correctness as per twitter lol)

**g11tech** 17:47
hopefully we can bring back meaningful oversight to the entire editing process

**gcolvin** 18:08
> Don’t expect this to last long.  We need to adopt the ACD workflow (draft/EFI/CFI/devnet/testnet/final) as well as adding “fork” metadata flags on the ACD side. Changes which are meaningless to the ERC side

I'm saying that the editors need to get out of the workflow business and let the devs handle their own workflow in their own repo.  For the editors it should be just a flag in a header.

It seems like you want to kick the ERCs out of the EIPs repo so that it can be made into the repo that the devs want it to be.  If so, can't go with that.

**gcolvin** 18:12
> why is there a need for merging approved proposals in a github repo when they can be auto published under same url

It's at the point of merging into the Editors' repo that editors care about following the rules that we enforce, including with bots.  Changes to a file outside of our repo don't need our approval.

**g11tech** 18:21
essentially a bot/worflow (from individual repos) can publish PRs to editors repo for status change whch can be manutally approved. so no one has to hop across repos unless they want to (or bot malfunctons)

**g11tech** 18:21
i am ok with this

**gcolvin** 18:25
Yes, we can manage what gets displayed at what URL when however we like.  But I'd much prefer that what goes to https://eips.ethereum.org/ has been run by the Editors first.  Currently, the act of merging it to the EIPs repo does that automatically.

**_shemnon** 18:39
> It seems like you want to kick the ERCs out of the EIPs

If that was the goal we wouldn't be going through the processes, we would just ask the EF for the admin rights to the repository.  I want two different healthy processes running at the end of this.

Having two fundamentally different workflows in the same repository presents programming problems for the bots.  There will be too may "if EIP do this if ERC do that" clauses that will slip into each others workflows at some point.  And if we want to add even more gatekeeping relating to client preparedness (don't progress this EIP past CFI until there is a link to each client's PR or a link to a releases with it implemented, for example) then that's more headache to keep ERCs out of it and whole swaths of EIP 1 that is specialized for one set of working groups.

And then the working groups, they will be significantly different on the ERC side.  I don't expect standing working groups, and WG membership mediations could become a task the editors may need to wade into for hot community ERCs, especially separating out contributors with real value to add from the people only looking for a trophy seat to add to their resume and conference bio.

**_shemnon** 18:40
These concerns are too divergant to keep in one repo.

**gcolvin** 18:46
I feel like we are talking past each other completely, Danno.  Yes, the people and groups creating EIPs are highly divergent.  But I still can't see that their _editorial_ needs are so different as to need two teams of editors, (who will then need to coordinate on all that they have in common) and don't see why the _workflow_ of a group should concern the editors much at all.

**_shemnon** 18:46
I don't think we are talking past each other.  We are asking for a significant workflow change and an editor is vetoing it and blocking consensus.

**gcolvin** 18:54
I'm not vetoing, I'm just not consenting.  I'm trying we can find a solution we can all live with.  I agree -- the default editing workflow is an impediment to the Core Devs.  To us its just a field in a header.  Why does it not suffice (for that problem) to just get rid of that impediment and not put more back?

 It's not hard to say in EIP-1 that, "This is the default workflow.  Working groups are free to define their own."  So if you really want the stages of your workflow to be in a document managed by the Editors, why does that need a split?

**_shemnon** 18:58
If you are not vetoing why did you say on ACD "I veto this" why did you say "I block consensus" why did you say "If this happens I'm resigining"?  Those are not "I don't consent" statements, those are active and aggressive statements of blocking.  You cannot minimize your role and what you have been doing to this process.

It may not be hard to say it in EIP-1, but history has shown that editorial vetos can and will happen for less principled reasons that what is going on right now.  In theory it works, but in practice it has been shown to fail.

**_shemnon** 19:00
if you were simply not consenting this would have passed three weeks ago.

**gcolvin** 19:04
If I said "veto" I mispoke.  I'm blocking consensus.  It's not the same: the other editors are free to move on without me.  My proposal specifically grants the Core Devs the right to override the Editor's lack of consensus (which yes, does act as a veto on them).

**_shemnon** 19:04
Can we optimize the loop, invoke that override now, and proceed with the split?

**gcolvin** 19:05
Well, you would need to get consensus from the other Editors on that 😉

**gcolvin** 19:06
But really, if you split the repos you will still have a team of editors who can refuse to merge a core PR.

**_shemnon** 19:07
I'm expecting you will honor your statement you will resign if that happens.

**gcolvin** 19:08
I reserve the right to lift my block before that happens.

**_shemnon** 19:08
Such statements should not be said lightly.

**gcolvin** 19:09
Believe me, they are not.  Had your PR been merged last week over my objections I would already be gone.

**_shemnon** 19:10
It was merged.  Do you mean lightclient's PR?

**gcolvin** 19:10
Yes, excuse me.


### 2023-07-23

**g11tech** 07:29
ok so if i crystallize discussion what can/should be acceptable to all parties:

1. 3 repos, one for core, one for erc and the merged one  for editor's
2. core and erc repos have their own draft acceptance ruleset (with shared numbering system)
3. all changes in  core and erc repos are upstreamed by bots/workflows to editor's repo via auto PRs 
4. post drafts core and erc repo also applies editor's ruleset for PR acceptance - this way authros will never have to hop across different repos and can just work/focus/track their repos
5. editor's repo publishes to the eip url
6. core/erc editors are seeded to the editors of the core and erc repo respectively

**rudolf6** 09:52
To add a slightly different version of <@792822129019584562>’s suggestion above.. It sounds like a variation that might achieve most of what everyone wants is:

1. Fork out ERCs, so there are two repos total (as in Lightclient’s PR)

2. “EIP editors” and “ERC editors” are both made part of a larger “ethereum editors” group (using placeholder names). This can be under a 3rd repo such as Tim suggested (editors-pm or EIPIP)?

So after the split is done, there is a single “umbrella” editor organization that all editors are a part of. This mitigates Greg’s concern:
> When the split is done will there remain a single Editor organization responsible for both EIP and ERCs?

But also allows for things like unique lists of editors on each side, and supports other ways the repos may need to diverge, while still maintaining some unification for editors themselves and the editing process across all repos. (Since these should be mostly transparent to core devs anyways, and policies around spelling, grammar, link rules etc can be the same across both repos?) 

This would also address Danno’s concern of:
> We need to adopt the ACD workflow (draft/EFI/CFI/devnet/testnet/final) as well as adding “fork” metadata flags on the ACD side. Changes which are meaningless to the ERC side.

But I’m neither an editor nor a core dev. This is just my 3rd party (and possibly naive) take 😛

**g11tech** 11:16
we need third party voices to find netutral ground, so very much appreciated 👏. 

yea something like this should be workable, aim of the third repo is unification post drafts (99% of authors work should be done by the time EIP moves into review) where content of EIP isn't supposed to change much and is about status tracking (and enforcing stricter quality rules which can still be targeted based on if its core or erc eip)

**rudolf6** 11:34
Thanks! So I was imagining the purpose of the 3rd repo would mostly be as a logistics and coordination-focused repo specifically for the editors. (As opposed to a “publication repo”). The EIPs/ERCs would be 100% completed in each of their respective repos. 

But I can see how this “publication repo” version could make more sense.

**g11tech** 11:37
EIP/ERCs can still be completed 100% in their repos (thats where authors will propose state change from for e.g. review to final) and respective editor group will be notified and once they approve, the bot can auto PR updates in the editor's repo

**g11tech** 11:39
I mean its all details which we can figure out once we have  consensus on high level structure (and its purpose)

**_shemnon** 23:07
One concern about the "third" editor group by a core dev (not me, but I support) is that it would make it hierarchical. i.e. there should be no power over ERC or EIP editors or authors from this third group. If this can be done without a third group I think it would be an easier sell to ACDC and ACDE.

**rudolf6** 23:48
That’s very fair. Is the concern that EIP editors would have some amount of “control” over ERC editors, and vice versa? 

If so, perhaps that need not be a bad thing if the roles/responsibilities of all editors are scoped appropriately? (E.g. EIP/ERC editors agreeing on shared rules around grammar/links/etc)

Fwiw, rather than a *hierarchical* 3rd group (that sits above the other 2 groups), I view the 3rd group as more of a *unifying* group that simply brings the EIP and ERC editors together for coordination/communication purposes. The 2 editor groups could choose to operate as independently or collaboratively as they see fit within that structure.

(But I’m also a non-editor sitting here assuming this setup would make sense to the editors)

**rudolf6** 23:53
I suppose in a sense it would accomplish this.. but maybe I’m misunderstanding what you mean here 🙏 

> if this can be done without a 3rd group

**_shemnon** 23:58
Here's an Idea i drafted last week.  I was going to wait until the EIP/ERC settled to share this but given the desire for a "third group" it seems relevant.  A new group, Ethereum Community Archives, would aggregate and republish standards and document.  It would have no authority into anyone else's process.  Charter processes would be EIP and ERC.

https://hackmd.io/@shemnon/ECA


### 2023-07-24

**_shemnon** 00:00
If ECA doesn't feel a standard is publishable but wants it published, people in a new role "Curator" would be tasked to join the affiliated process and bring the spec into a desired ECA state, working within the affiliated processes mechanisms as a normal contributor.

**g11tech** 18:01
ths is what generally happens wth stale EIP revivals

**g11tech** 18:01
the third group's influence on EIP/ERC editing starts only post draft because standarzation is important for publishing

**_shemnon** 18:02
My main point is that is the _only_ lever the ECA would have aside from declining to republish and aggregate.  And curators could participate in EIP/ERC to try and bring pre-draft standards to something ECA would like, but in the end EIP/ERC control their destiny,

**g11tech** 18:04
and its better for authors of EIP/ERC to standardize the proposals, end to end ownership s important than passng the baton

**g11tech** 18:05
what does destny mean here? like "final"/incluson n hardfork?

**_shemnon** 18:06
What the spec looks like, what the lifecycle is, if it publishes,  Wether we use British or American spellings, two spaces or one space after a period.  Tabs or spaces to indent.

**g11tech** 18:07
ahh you mean structure of the EIPs and lint rules? for lifecycle ... i think its pretty straightforward

**_shemnon** 18:07
Where to publish, what URL scheme, etc.

**g11tech** 18:08
i thin third group will be sampled from EIP/ERC editors

**_shemnon** 18:08
What does the third group even do?

**g11tech** 18:08
one can always run theiir own local publishing workflows

**g11tech** 18:08
determine this only lol

**g11tech** 18:08
and track stages of movement

**_shemnon** 18:08
ACD shouldn’t have a “local” workflow.  That’s the level of autonomy it should have.

**g11tech** 18:13
don't understand above pont autonomy comes via ability to run repo level worflows

**_shemnon** 18:14
And that is why the physical repo split is what is needed. That is the standard of autonomy.  ERC would have full control over its repo and EIP would have full control over its repo.  Neither one nor a third party has power to compel action on ERC or EIP repo but ERC and EIP process itself.

**_shemnon** 18:16
And the process for EIP is the All Core Devs group.

**g11tech** 18:16
repo split is a given imo

**_shemnon** 18:17
I wish I shared your certainty.

**g11tech** 18:18
for standarizaton post draft constraints will/should be dictated/compelled/linted by the unifyng editors repo

**g11tech** 18:19
editors group should be sampled from ERC/EiP groups

**g11tech** 18:19
for reasonsable rules

**_shemnon** 18:20
that’s not autonomy.  ACD should have freedom to say things like no discussion-to link required and require a new fork header field. While alignment is likely it should not be compelled.

**g11tech** 18:21
i guess no one really wants to stop ACD from adding a for header field

**_shemnon** 18:21
But what about dropping discussion to and allowing telegram/discord links?

**g11tech** 18:22
but whats the raitionel for having links that can be modfed and deleted?

**_shemnon** 18:22
That’s for ACD to determine if the rationale is acceptable.

**_shemnon** 18:22
That’s what the autonomy means,

**g11tech** 18:23
not really some publishing standards need to be respected

**g11tech** 18:23
all that is fine tll draft stage

**g11tech** 18:24
post drafts we should have good standard document

**_shemnon** 18:25
That’s where we are losing authors.  They want to specify the proposed changes but when the friction around “you can’t link this” and “now you have to wait two weeks” happens they disappear.

**g11tech** 18:26
no friction is observed post drafts imo

**g11tech** 18:26
and yes there is some work that would need to be put in to standardize document

**_shemnon** 18:26
It’s also about return customers.  They will push it through and never return.

**g11tech** 18:26
may be some thing can be done le POAP to incentivize authors

**_shemnon** 18:27
That’s the wrong incentive, we will get unintended consequences.  We need the engineers deep in the weeds writing and reviewing these specs.  POAPs pull in NFT hunters.

**g11tech** 18:28
hmm its just an idea... but who then will put in tme to make the document follow decent standards?

**_shemnon** 18:30
If there is no spec, there is no document to ensure decent standards are followed in.

**_shemnon** 18:30
How many consensus layer EIPs can you point to?

**g11tech** 18:31
a handful but its not a plus point imo

**_shemnon** 18:31
That is the problem we are trying to address, first.

**g11tech** 18:32
yea but making it super easy for drafts and dscussons will solve it anyway

**g11tech** 18:32
its easier to put efforts into something you know is going nto the protocol

**g11tech** 18:33
and the effort becomes easier each time since its all linted rules, which again the sampled editor group can discuss and formulate and customize for each EIP

**_shemnon** 18:35
But if the the process of changing those rules is high-friction (like it is) and a highly contentious topic like external links comes up (which it has) we lose authors in the process.  I’m concerned a third group would maintain or level up this friction.

**_shemnon** 18:36
So if there is a third group, I want to see in its charter that it is explicitly not meant to slow down or impede the work of the ERC or EIP processes.

**_shemnon** 18:37
And it is up to the ERC or EIP process to determine what impede or slow down means,

**_shemnon** 18:38
If there is alignment on formatting and tools, fine, but it cannot and must not become sand in the gears.

**g11tech** 18:38
external links like allowing discord link etc ? how can you for e.g. allow a mutable/deletable lin n a document that is published world wide and s a reflecton of ethereum communty?

**_shemnon** 18:38
Because that is where the community operates.

**g11tech** 18:39
creates huge frcton for new people to get nto communty

**_shemnon** 18:39
That already exists.

**_shemnon** 18:40
The CL engineers see the rules, and are passively rejecting them by not participating.

**g11tech** 18:41
a broken link document is good for community?

**_shemnon** 18:41
Better than no document.

**g11tech** 18:42
yes so drafts are the place where all this happens

**g11tech** 18:42
and the status reflects the mutability and qualty of the document

**_shemnon** 18:43
In a real world I don’t see “link tree” documents existing and the standard would be the document would be self-contained, so the external links would be “flavor” to say things like “it’s based off of this prior impl” but with the whole spec in the doc.

**g11tech** 18:43
ACD can still merge the (this already happens) eip intp specs as eip nums are allocated

**_shemnon** 18:43
A full MLA/APA cite added by an editor later would suffice.

**_shemnon** 18:46
But also, an accepted and final ACD spec shouldn’t be blocked from going to final after a hard fork because someone forgot to write a MLA cite for a link.

**g11tech** 18:46
solve for the quality of the document one way or another (for e.g. dscusson to lins for github PRs/issues for ethereum/* repos can be accepted as communty can enforce non deletion)

**g11tech** 18:46
i don't thin this ever happens

**_shemnon** 18:47
Because all the CL specs never hit EIPs.

**g11tech** 18:47
even for EL eips

**g11tech** 18:47
i have seen status being flipped to final after it has been included and mostly Pooja keep tracks of these and PRs to flps the statuses

**_shemnon** 18:48
It's because the authors that do remain "play ball," but we lose authors who are burned by things like the two week review rule.

**g11tech** 18:48
these things can defintely be tailored to suit needs of a particular communiity

**_shemnon** 18:50
That's the autonomy EIP needs to have.  Suit the needs of EIP without ERC being able to block it.  And vice versa.  Such as if ERC decides it will explicitly accept and publish specs that don't apply to mainnet ethereum.  Or not, that's the ERC process's decision.

**_shemnon** 18:51
Or wether or not to accept breakable-link docs.  I expect the processes to be rational, but if one has a firm reason to change it they should have the freedom to.

**g11tech** 18:51
so what can be done is: in the EIP/ERC repos the statuses can move as per the repo workflows, however the changes wll be auto PRed to editor's repo  (and changes can be accumulated to same PR as the downstream document changes)

**g11tech** 18:51
editors can accept those PRs or wait or ask someone downstream to change or do it themselves

**timbeiko** 18:51
Why would the editors’ repo be “upstream”?

**timbeiko** 18:51
This makes no sense to me

**_shemnon** 18:51
I fully expect some EIP authors to ignore editors repo statuses.

**g11tech** 18:52
editors repo is a unfied view and publishes

**_shemnon** 18:52
The aggregator and republisher.

**timbeiko** 18:52
Why do we want a unified view?

**timbeiko** 18:52
They are two different things

**timbeiko** 18:52
We don’t even have an EL and CL unified view

**timbeiko** 18:52
It only adds confusion to couple consensus changes with application standards

**g11tech** 18:53
to allow for free movement within ERC/EIP repos

**timbeiko** 18:53
But why is that needed?

**g11tech** 18:53
to enforce publishing standards

**timbeiko** 18:54
Right but to Danno’s points, if the only common standards are trivial (like good English), why not have it live in each repo?

**g11tech** 18:54
there is contentiion regarding external links for e.g.

**timbeiko** 18:54
We don’t currently enforce “standards” across both the EL + CL specs and we end up with high quality documents on both sides

**g11tech** 18:54
or a two week review window

**timbeiko** 18:54
It can just be different?

**timbeiko** 18:54
That’s part of the point of splitting

**timbeiko** 18:55
The constraints aren’t the same for both sets of docs

**g11tech** 18:55
a mutable link will be allowed to be published?

**timbeiko** 18:55
So by defaulting to common standards we just create useless friction

**g11tech** 18:55
thats the kind of autonomy <@403707149043105803> wants

**timbeiko** 18:56
I dont know, and don’t want to anchor on a specific change. The meta point is that two groups of editors seems fine in terms of “quality control”: we already have this for the EL/CL/APIs specs

**_shemnon** 18:56
Github repo links are mutable.  (I'm looking at you DMCA) and will be essential.

**timbeiko** 18:56
I think it’s weird to have editors “above both processes” rather than embedded in each of them and potentially having a venue to coordinate common issues

**g11tech** 18:56
yes but we can all agree not to mutate/delete them and hence  control the destiny of the links

**timbeiko** 18:57
Another example: ERCs could have optional lists of deployments

**g11tech** 18:57
i am for this, but then standards will need to be enforced right in the EIP/ERC repos

**timbeiko** 18:57
Yes, that’s what I’d like

**timbeiko** 18:58
Like we do today, but a separate repo for ERCs to enforce standards which will start out the exact same, and will likely diverge, but still maintain a high overall quality

**timbeiko** 18:58
And we can keep EIPIP as the venue to discuss cross-repo issues

**g11tech** 18:59
that would work, but it would still expect author to work on document quality which is a good thing imo

**timbeiko** 18:59
Yes, 100%

**timbeiko** 18:59
But I don’t want the perception of top-down “management” by overarching editors

**timbeiko** 19:00
Both repos should have editors, which may be overlapping, but own their processes, and produce “canonical” docs, not “preprints” that need some other venue to rubber stamp it

**g11tech** 19:00
hmmm makes sense... as long as document quality can be enforced ...

**timbeiko** 19:01
And you can imagine “when” quality gets enforced varing by repo

**timbeiko** 19:01
For example if ERCs get a ton of spam, have a higher bar for drafts than EIPs

**g11tech** 19:03
yes, but again can't have rules like "discord links" etc... i am talking about this because this is the point that has been brought up for autonomy of the repos.

**timbeiko** 19:03
If you feel very strongly about that, you can be an editor on both sides 😄

**timbeiko** 19:03
(I’m also against those fwiw)

**g11tech** 19:04
i am just advocating for a good document quality ...

**g11tech** 19:05
my interest is mostly to review drafts EIPs.. so most likely EIP repo is what my playground would be lol 😆

**g11tech** 19:06
yes this  common editor group across repos would solve the problem

**g11tech** 19:07
not to be viwed as top down management...

**timbeiko** 19:08
Yeah, I think we could keep using EIPIP for this… and rename to editors-pm… or EIPRCIP 😂?


### 2023-07-25

**abcoathup** 05:51
<@689161464829050960> can you delete the spam issues.  They are closed but most of the recent closed issues are spam
https://github.com/ethereum/EIPs/issues?q=is%3Aissue+is%3Aclosed

**abcoathup** 20:48
Manually assigned PR 7400 EIP number 7399 due to number sniping: https://github.com/ethereum/EIPs/pull/7400/files#r1274105361


### 2023-07-26

**poojaranjan** 01:56
**EIPIP Meeting 86**
Date and Time: July 26, 2023 at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/252

**poojaranjan** 13:27
Zoom Meetinghttps://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2023-07-31

**dapplion** 17:09
To EIP editors, what would you recommend as author list for an EIP derived from a wide research effort with contributions from multiple researchers and cryptographers? This is a consensus layer only EIP that summarizes this etheresearch post https://ethresear.ch/t/whisk-a-practical-shuffle-based-ssle-protocol-for-ethereum/11763 , EIP pre-draft: https://github.com/dapplion/EIPs/pull/1

Note that the etheresearch post is meant to remain as the complete and canonical source of EIP background, rationale and security considerations.

**g11tech** 17:10
authors are generally people responsible to maintain the EIP and doesn't reflect the `credits` list

**g11tech** 17:11
(if that is the concern)

**dapplion** 18:31
is the credits list a field in the EIP?

**g11tech** 18:32
i don't think so, may be it can be added


### 2023-08-01

**abcoathup** 05:55
<@689161464829050960> spam issues to delete:
https://github.com/ethereum/EIPs/issues/7436
https://github.com/ethereum/EIPs/issues/7408

**kdenhartog** 23:08
Hey out of curiousity where would people here fall on this as a long term proposal for handling the split? https://hackmd.io/ww-kKeuvQeC__PWFd23nOQ

From listing to the last EIPIP call there's some concerns that <@403707149043105803> spoke about if we form a hierarchy which may make the idea of a Technical Architecture Board controversial to you all. Additionally, <@689161464829050960> pointed out in another channel that the idea of a spec scope may be just be additional red tape you're not interested in taking on.

I'd like to get all of your feedback on this to see if it might align with your vision of what a split might look like in the future as we get more coordination in the Wallet space and eventually getting something like this going for ERC devs too.


### 2023-08-02

**gcolvin** 03:54
If we don't split up the Editors in the first place we don't have the problem of hierarchy.
And splitting the repos doesn't require splitting up the Editors.


### 2023-08-04

**abcoathup** 22:18
<@689161464829050960> scam Ethereum support issue comment
Can these be deleted?  I have reported to GitHub.
https://github.com/ethereum/EIPs/issues/7455#issuecomment-1665883084

**samwilsn** 23:52
Looks like they took care of it.


### 2023-08-08

**samwilsn** 20:17
I've asked to put this on tomorrow's agenda for adoption: https://hackmd.io/@SamWilsn/B1fWU0Aqh


### 2023-08-09

**poojaranjan** 02:52
**EIPIP Meeting 87**
Date and Time: Aug 09, 2023 at 14:00 UTC

**poojaranjan** 02:52
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/255

**poojaranjan** 13:30
Zoom Meeting https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 16:19
Meeting Quick Summary https://github.com/ethereum-cat-herders/EIPIP/issues/255#issuecomment-1671727078

**_shemnon** 20:22
Amended split EIP as discussed in this morning's meeting. https://github.com/ethereum/EIPs/pull/7470


### 2023-08-11

**abcoathup** 06:32
<@689161464829050960> spam issues to delete:
https://github.com/ethereum/EIPs/issues/7474
https://github.com/ethereum/EIPs/issues/7475


### 2023-08-16

**abcoathup** 06:30
We have had multiple PRs for EIP-0 (Ground Zero)
https://github.com/ethereum/EIPs/pull/7488

It is an annoyance factor as well as using up EIP/ERC numbers (until we get to 7500)

There is an option to block a user from a public repository if it becomes necessary: https://github.blog/2016-04-04-organizations-can-now-block-abusive-users/


### 2023-08-18

**abcoathup** 01:01
<@689161464829050960> spam issue to delete:
https://github.com/ethereum/EIPs/issues/7491

**dragan2836472** 11:50
Hey there, does anyone know how are EIPs merged into "official" ethereum roadmap? Anyone can suggest an EIP, but how is the decision being made of which EIPs are confirmed etc. Can anyone point me to an article/blog post explaning this in details?

**samwilsn** 13:04
Deciding whether an EIP is accepted to go on mainnet happens on a biweekly call. The details are posted regularly in <#745077610685661265>

**abcoathup** 21:53
Apparent number sniping, 3 minutes after 7499, 1 minute after 7500

Though there is a spec in both PRs, so I am not manually renumbering (as per EIP6968):
https://github.com/ethereum/EIPs/pull/7500
https://github.com/ethereum/EIPs/pull/7501

I commented on both PRs
https://github.com/ethereum/EIPs/pull/7500#issuecomment-1684476709
https://github.com/ethereum/EIPs/pull/7501#issuecomment-1684475316

We are now in the sequential numbering era of EIP/ERC numbering


### 2023-08-19

**samwilsn** 23:09
That looks clearly like sniping.

**samwilsn** 23:09
a three minute gap, two prs?

**samwilsn** 23:10
I'd like to manually renumber them to 7496 and 7498 respectively.

**samwilsn** 23:10
<@365300888354422794> <@543900561460822016> <@267831837240328192> any objections?

**samwilsn** 23:17
[attachment: image.png]


### 2023-08-20

**pandapip1** 08:24
No objections


### 2023-08-21

**abcoathup** 01:48
My thinking was they had a spec (which was EIP6968's issue) and there was no spam issues created.  But no objections to renumbering.

We shouldn't use 7500 or 7501 for any other EIP/ERCs (unless/until we start issuing unused early numbers).

**samwilsn** 01:49
Still smells like a bot opened the PR

**abcoathup** 01:50
<@689161464829050960> spam issues to delete:
https://github.com/ethereum/EIPs/issues/7507
https://github.com/ethereum/EIPs/issues/7503
https://github.com/ethereum/EIPs/issues/7491

We shouldn't delete
https://github.com/ethereum/EIPs/issues/7498 as it is a supposed discussion on marking issues as SPAM.


### 2023-08-22

**samwilsn** 19:51
Are there any outstanding objections to [Update EIP-5069: Replace handbook with charter](https://github.com/ethereum/EIPs/pull/7468) ? I'd really like to ratify it on tomorrow's call.

Please **approve** the pull request or **request changes** as appropriate! Thanks :3


### 2023-08-23

**poojaranjan** 01:37
**EIPIP Meeting 88**
Date and Time: Aug 23, 2023 at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/257

**poojaranjan** 13:29
Starting in 30 mins! 
Zoom Meeting 
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2023-08-29

**_shemnon** 15:13
Per EIPIP meeting I moved https://github.com/ethereum/EIPs/pull/7517 to last call last wednsday, but it hasn't been reviewed by an editor.  What is the expected turnaround for such reviews?


### 2023-09-01

**poojaranjan** 23:44
📊EIPs Insight (August 2023)📊
EIP authors have added
- 1 Final
- 3 Last Call
- 7 Review
- 10 Draft EIPs
Read the full report here 👇
https://hackmd.io/@poojaranjan/EIPsInsightAugust2023

**poojaranjan** 23:46
If it isn't merged before Sep 5th, we will take it up on the next EIP Editing Office Hour
https://github.com/ethereum-cat-herders/EIPIP/issues/259


### 2023-09-06

**poojaranjan** 01:31
**EIPIP Meeting 89**
Date and Time: Sep 06, 2023 at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/260

**poojaranjan** 13:57
Zoom Meetinghttps://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**samwilsn** 15:07
We've ratified EIP-5069's new charter. We have several Calls for Input:

- [First Keeper of Consensus Election](https://github.com/ethereum-cat-herders/EIPIP/issues/263)
- [Editor Removal (@SamWilsn)](https://github.com/ethereum-cat-herders/EIPIP/issues/264)
- [Editor Removal (@lightclient)](https://github.com/ethereum-cat-herders/EIPIP/issues/265)
- [Editor Removal (@axic)](https://github.com/ethereum-cat-herders/EIPIP/issues/266)
- [Editor Removal (@gcolvin)](https://github.com/ethereum-cat-herders/EIPIP/issues/267)
- [Editor Removal (@pandapip1)](https://github.com/ethereum-cat-herders/EIPIP/issues/268)
- [Editor Removal (@g11tech)](https://github.com/ethereum-cat-herders/EIPIP/issues/269)
- [Editor Removal (@xinbenlv)](https://github.com/ethereum-cat-herders/EIPIP/issues/270)

The deadline for all of these Calls for Input is **October 6, 2023**.

**poojaranjan** 22:34
**Summary EIPIP meeting 89** 
https://github.com/ethereum-cat-herders/EIPIP/issues/260#issuecomment-1709212418


### 2023-09-13

**samwilsn** 14:30
Call for Input: https://github.com/ethereum-cat-herders/EIPIP/issues/274

**andrewhong5297** 17:37
Made an erc dashboard - where can I go to try and help make the erc process more data driven? 🙂 https://x.com/andrewhong5297/status/1698457574973055266?s=46&t=5HZUtpkwvua3hPnZXUkl6g

**samwilsn** 20:00
https://discord.io/EthCatHerders is probably the best place. We have https://eipsinsight.com which does provide a good chunk of data.

**samwilsn** 22:24
[Call for Input: Allow links to the Yellow Paper](https://github.com/ethereum-cat-herders/EIPIP/issues/275)
[Call for Input: Updating EIP-4804 (Web3 URLs)](https://github.com/ethereum-cat-herders/EIPIP/issues/276)


### 2023-09-14

**andrewhong5297** 20:19
This is count of proposals, mine is a count of actual deployments

**andrewhong5297** 20:20
Plenty of nft extension standards passed with 0 implementations on any chain lol

**andrewhong5297** 20:20
Tim pointed me here, but sure I will go to the other discord

**samwilsn** 21:21
So so so many.

**samwilsn** 21:23
Here is fine too, especially if you're focused more on implementations. The other server is where we (EIP Editors) discuss the EIP Process itself.

What kind of improvements would you like to bring to the process?


### 2023-09-17

**andrewhong5297** 10:28
Basically just figuring out which EIPs are top considerations so I can add them to the dashboard and help the editors prioritize

**andrewhong5297** 10:29
Kind of helping with a shortlist basically so they have more data to go off of when figuring out what to approve

**andrewhong5297** 10:30
I can’t figure out like the top 10 or 15 under review rn for example


### 2023-09-20

**poojaranjan** 02:22
<@494908382889639977>  EIP Editors do not prioritize EIPs in order to push it towards `Final`.  You may follow Do's and Don'ts for Editors here - https://eips.ethereum.org/EIPS/eip-5069 

The present EIP process is authors' driven. 
If an EIP author is incorporating comments suggested by editors/community and generally sticks around to promote EIPs, the proposal will become a standard for Ethereum ecosystem.  

So there may not be a list of top 10-15. However, IMO actual deployments data for proposals in `Last Call` maybe value adding for authors as well as EIP editors.

**poojaranjan** 02:23
**EIPIP Meeting 90**
Date and Time: Sep 20, 2023 at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/271

**poojaranjan** 02:25
Feel free to add PR/Issues or any other agenda items for EIP Editors discussion.

**poojaranjan** 13:32
Zoom Meetinghttps://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2023-10-03

**joeysantoro** 22:14
Hey all! Just made an EIP which I believe is standards track but could be argued to be Meta: https://github.com/ethereum/EIPs/pull/7808

keen for some feedback


### 2023-10-04

**poojaranjan** 01:27
**EIPIP Meeting 91**
Date and Time: Oct 04, 2023 at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/278

**poojaranjan** 01:27
Feel free to add items for discussion.

**abcoathup** 03:16
It's application layer, so an ERC in my mind.

**poojaranjan** 13:30
Zoom Meetinghttps://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**gcolvin** 14:50
The one thing I really have time to care about today is this:
> 6. determine the numbering rule for ERCs
> 
>     in the short term this will be a spreadsheet where the next sequential number is assigned by an editor. Though this still has issues of number gaming. Alternatively if editors have discretion then there could be a perception of preferential treatment to insiders.

**gcolvin** 14:52
I'm not sure how the editor's assigning numbers sequentially is open to gaming, and had thought that we were going to automate this.

**joeysantoro** 15:54
that was my instinct as well

**abcoathup** 19:14
Numbers are assigned sequentially from the spreadsheet but editors can assign to unnumbered EIP/ERCs in any order (which has already happened).  So there is potential for the perception of special treatment if a memorable number is assigned out of order.

Automation leads to the potential for author gaming to claim a memorable number by submitting a PR quickly (or using a bot) to claim the next sequential number.

**abcoathup** 23:43
The EIP/ERC numbering spreadsheet had duplicate numbers.  Pretty sure it must have been me dragging the column down and not checking they numbers were sequential.

<@474796222738202636> you issued a number that had already been issued.  I have issued a new number: https://github.com/ethereum/EIPs/pull/7815

There were two EIP/ERCs awaiting numbers, I believe we should issue in order of when PRs are created, but we don't have a rule on this.


### 2023-10-10

**gcolvin** 20:48
>Automation leads to the potential for author gaming to claim a memorable number by submitting a PR quickly (or using a bot) to claim the next sequential number.

I hadn't thought of using a bot.  But I somehow don't mind that a person might want a number badly enough to sit and wait for it.  And "memorable" is in the eye of the beholder.  Powers of 10?  Powers of 2?  Primes?  Same last digits as a related EIP?  Their mother's birthday?


### 2023-10-17

**samwilsn** 20:20
[Call for Input: Accidental Function in ERC-223](https://github.com/ethereum-cat-herders/EIPIP/issues/283)


### 2023-10-18

**poojaranjan** 01:47
**EIPIP Meeting 92**
Date and Time: Oct 18, 2023 at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/281

**poojaranjan** 13:37
Zoom Meetinghttps://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 15:31
Summary - https://github.com/ethereum-cat-herders/EIPIP/issues/281#issuecomment-1768740036

**_shemnon** 19:52
Missed the call for the RollCall L2 call.  I am disappointed about the merged website decision.  What I thought the agreement was for is two separate websites, one for EIPs and one for ERCs.  Two different top level domains, two different repos.  I'll have to watch the video to see how this decision came to be.

**_shemnon** 19:53
sites were notionally eip.ethereum.org, erc.ethereum.org, <wg>.ethereum.org, for example for RIPs rip.ethereum.org

**_shemnon** 19:53
RollCall (the L2 call) is interested in a separate rollup topic/working group.

**lightclient** 19:56
yeah i don't understand, we talked about this last EIPIP and I thought we already agreed on the separate website?

**lightclient** 19:58
from eipip 91 https://github.com/ethereum-cat-herders/EIPIP/issues/278#issuecomment-1747725103

> The subdomain erc.ethereum.org is ready. Just waiting to set up the correct files.

seemed pretty clear?


### 2023-10-19

**abcoathup** 00:18
I thought it was going to be separate sites for EIP and ERC.

**_shemnon** 01:21
Throw in RIPs, which aim to deviate from mainnet as well...  a shared website makes little sense in a working group world.


### 2023-10-20

**r.alxz** 17:00
hi <@689161464829050960>, hope you are well! i was wondering if you could give a review/approval/any more comments on:
  Add EIP: NFT Dynamic Traits https://github.com/ethereum/EIPs/pull/7500
  Add EIP: NFT Redeemables (uses Dynamic Traits) https://github.com/ethereum/EIPs/pull/7501
I made your requested changes for the EIP numbers.

**samwilsn** 17:22
I'll take a look, thanks for the poke!

**samwilsn** 19:48
[Call for Input: Ratify Editors Listed in EIP-1](https://github.com/ethereum-cat-herders/EIPIP/issues/286)

**samwilsn** 21:56
[Call for Input: Remove External Implementations from ERC-20](https://github.com/ethereum-cat-herders/EIPIP/issues/287)


### 2023-10-23

**joeysantoro** 22:34
<@689161464829050960> have a few EIP PRs outstanding:
https://github.com/ethereum/EIPs/pull/7879 move ERC-7528 to Review which should be straightforward. That EIP is simple and seems noncontroversial

https://github.com/ethereum/EIPs/pull/7846 ERC-7535 to Draft (imo ready for Review)

ERC-7540 to Draft (imo ready for review also) https://github.com/ethereum/EIPs/pull/7876 

I responded to your comment on EIP-7539 https://github.com/ethereum/EIPs/pull/7875

**samwilsn** 23:09
Took a quick look at the first one, but I have quite a backlog of EIPs. I'll do my best to get to these when I can!

**joeysantoro** 23:14
done, thank you!


### 2023-10-24

**r.alxz** 00:35
<@689161464829050960> thanks for your comments on the Dynamic Traits EIP, i have made the suggested changes 🙏  https://github.com/ethereum/EIPs/pull/7500#pullrequestreview-1691277921 i didn't resolve the conversations yet, feel free to as you review the updates. thank you!

**r.alxz** 00:39
<@267831837240328192> i have modified the asset files to be CC0 as you requested in the Dynamic Traits EIP (https://github.com/ethereum/EIPs/pull/7500#pullrequestreview-1685773111) if you could re-review based on the latest that would be greatly appreciated!


### 2023-10-25

**samwilsn** 22:31
[Call for Input: Withdraw EIP-7199](https://github.com/ethereum-cat-herders/EIPIP/issues/289)

**joeysantoro** 23:03
<@689161464829050960> <@543900561460822016> For EIP-7539 I'm unsure whether it stays in EIP repo or ERC repo because it is a metaEIP about ERCs https://github.com/ethereum/EIPs/pull/7875

**joeysantoro** 23:03
what do you think? I moved over the other 3 PRs to the ERC repo

**joeysantoro** 23:04
I also made EIP-7539 clearer without so many definitions per Sam's feedback

**samwilsn** 23:05
<@543900561460822016> is more familiar with the rules so I'll defer to him, but as I understand it, only ERC type proposals are moved.

**joeysantoro** 23:07
great yeah I'll wait for him. Fwiw I'm interested in doing the leg work to add the extensions tag + any additional clarifications to old ercs once the transition is complete in the new repo

**joeysantoro** 23:10
Also the linting is breaking because the internal links are broken now that the ERCs referenced are in a new repo. Not sure how to handle - edit will try to follow along between here and cat herders server


### 2023-10-26

**abcoathup** 02:21
👀  I'd argue that anything application layer (Meta/Informational) should be in ERCs, but will wait to hear.
e.g. "(Informational) ERC7544: Security Flaws in ERC-20 Transfer Patterns" should be in ERCs IMHO: https://github.com/ethereum/EIPs/pull/7915/files

**joeysantoro** 13:55
what about EIP-1 😂

**joeysantoro** 13:55
honestly maybe EIP-1 is in both repos and then the split is as you say <@365300888354422794>

**joeysantoro** 13:55
only core, networking, interface basically for EIP repo

**lightclient** 13:58
yeah technically meta eips will stay in eips for now


### 2023-11-01

**poojaranjan** 01:05
**EIPIP Meeting 93**
Date and Time: Nov 01, 2023 at 14:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/285

**poojaranjan** 13:38
Zoom Meetinghttps://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**samwilsn** 15:10
[Call for Input: Add Security Consideration to ERC-1271](https://github.com/ethereum-cat-herders/EIPIP/issues/291)

**poojaranjan** 22:44
**Summary EIPIP 93**
https://github.com/ethereum-cat-herders/EIPIP/issues/285#issuecomment-1789769529


### 2023-11-02

**abcoathup** 00:42
<@543900561460822016> can an ERC category be created in Eth Magicians: https://ethereum-magicians.org/t/create-a-new-erc-section-to-complement-the-existing-eip-category/16400

**abcoathup** 00:55
<@689161464829050960> SPAM issue: https://github.com/ethereum/EIPs/issues/7942

**lightclient** 01:32
It's been created!


### 2023-11-03

**abcoathup** 00:32
Apparent ERC file naming issues: https://ethereum-magicians.org/t/guidance-required-for-submitting-erc-what-filename-format-will-be-accepted/16414

**abcoathup** 00:36
EIP7549 Continuous Integration / HTMLProofer failing: https://github.com/ethereum/EIPs/actions/runs/6730370728/job/18292945155?pr=7944


### 2023-11-06

**abcoathup** 02:46
<@543900561460822016> seeing quite a bit of crypto recovery spam on Eth Magicians that I keep flagging.  
I check the forum most weekdays if you need an extra mod to remove spam.

**etan_status** 08:00
There seems to be a bug in eip-review-bot where modifying files inside `assets` folder triggers `e-consensus` label, and doesn't include any other labels (e.g., EIP related ones). Notably, `e-review` label is missing and the typical bot approvals don't work. e.g. https://github.com/ethereum/EIPs/pull/7936

**poojaranjan** 18:01
📊EIPs Insight (October 2023)📊

After a long discussion, editors have successfully separated #EIP #ERC GitHub repositories in October 2023. 
Authors have added 
- 6 Final 
- 5 Last Call 
- 6 Review 
- 11 Draft EIPs 
Report 👇
https://hackmd.io/@poojaranjan/EIPsInsightOctober2023

**samwilsn** 20:03
<@267831837240328192>


### 2023-11-07

**etan_status** 21:26
the ones that are stuck for me are #7936, #7938, and #7939. would be great if someone could approve them

**etan_status** 21:26
it seems all of them are stuck due to the `assets` folder issue

**etan_status** 21:27
as I'm only editing my own EIPs in the PRs


### 2023-11-08

**m.kalinin** 07:47
i have some issue with eth-bot running on #7951, probably it is a similar one


### 2023-11-10

**samwilsn** 02:48
[Call for Input: Merge EIP Describing Flaws in ERC-20](https://github.com/ethereum-cat-herders/EIPIP/issues/293)


### 2023-11-14

**poojaranjan** 21:55
**EIPIP Meeting 94**
Date and Time: Nov 15, 2023 at **
15:30 UTC**
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/292


### 2023-11-15

**poojaranjan** 15:18
Zoom Meetinghttps://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 22:16
Summary EIPIP Meeting 94 - https://github.com/ethereum-cat-herders/EIPIP/issues/292#issuecomment-1813310428


### 2023-11-20

**etan_status** 07:28
this is still an ongoing problem, several EIPs stuck due to `assets` folder problem, and due to ERCs repo introducing random unrelated CI failures that cannot be addressed by EIP authors.


### 2023-11-22

**etan_status** 15:34
The ERC bug seems to affect both repos:
– https://github.com/ethereum/ERCs/issues/110


### 2023-11-29

**poojaranjan** 02:49
**EIPIP Meeting 95**
Date and Time: Nov 29, 2023 at 16:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/297

**poojaranjan** 15:32
Zoom Meetinghttps://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 23:12
**Summary EIPIP Meeting 95**
https://github.com/ethereum-cat-herders/EIPIP/issues/297#issuecomment-1832843142


### 2023-12-01

**m.kalinin** 05:24
Could we please merge this PR? https://github.com/ethereum/EIPs/pull/7951

**poojaranjan** 16:43
📊EIPs Insight (November 2023)📊

https://hackmd.io/@poojaranjan/EIPsInsightNovember2023
[attachment: Screenshot_2023-12-01_at_11.22.25_AM.png]


### 2023-12-04

**soloist33_98078** 15:30
Buenos day <:eth2:595693639913570305> <:coinbase:975127600437559366>


### 2023-12-12

**poojaranjan** 16:10
**EIPIP Meeting 96**
Date and Time: Dec 13, 2023 at 16:00 UTC
Agenda: https://github.com/ethereum-cat-herders/EIPIP/issues/300

**poojaranjan** 16:10
Please add items for discussion in comments.

**ansgar.eth** 17:05
Hi all! As you probably know, <@550420431744794624> and I are working on creating an RIP (R for rollup) working group as part of our RollCall rollup EVM standardization effort. So far, we have created a barebones repo at https://github.com/ethereum/RIPS

The first small RIP we want to move through the process to get some experience is the secp256r1 precompile. As this was proposed before RIPs existed, it was initially proposed as an EIP: https://eips.ethereum.org/EIPS/eip-7212

We coordinated with the EIP authors and agreed that the best way forward would be to move the EIP to the RIPS repo, similar to what was done with ERCs. Do you think that would be reasonable here? Of course there are further long-term questions to be answered about the relation between EIPs and RIPs, but for now this seems like a pragmatic approach.

Also, as the authors feel some urgency around the EIP, if at all possible we would ideally move the EIP before the monthly RollCall tomorrow, so that we can then set it to last call on there.
We'd appreciate your feedback!

**poojaranjan** 17:37
<@415548822983278593> 

Thanks for sharing about RIP GitHub.

In order to advance any proposal to RIPs GitHub, we'd need related folders and editors to be able to merge them along with tooling support to ease reviewing/merging. I have opened a PR to add statuses & editors file in respective folders (https://github.com/ethereum/RIPs/pull/4).

Happy to see "RIP editors" listed in agenda for RollCall #1 meeting. I'll update the PR in case of any change from the meeting discussion.

**poojaranjan** 17:37
If eip-7212 has to be moved to RIP GitHub repo, it's better to do it now given updating proposal will not be ideal after moving to `Final` status. 

My recommendation will be to change "Category" to `RIP` instead of `Core` while keeping "Type" = `Standard Track`.

Standard 14 days wait can be applied to the `Last Call` unless other duration is decided in the Roll Call meeting.

**poojaranjan** 17:38
Furthermore, we can include RIP proposals for editorial review and promoting to different statuses in bi-weekly **EIP Editing Office Hour** lead by <@689161464829050960> .  (Proposals can be added here https://github.com/ethereum-cat-herders/EIPIP/issues/301)

But, it will make sense only if one of the RIP editors join the meeting or Sam agrees and he will be added as RIP editor to be able to merge proposals.


### 2023-12-13

**abcoathup** 03:52
Given EIP7212 is already in review (https://eips.ethereum.org/EIPS/eip-7212), I think we should issue a new number for this clone as a RIP.
https://github.com/ethereum/RIPs/pull/5

Update: I assigned RIP7576

**carlbeek** 05:36
So I don't necessarily agree that we need to carry over the exact processes here. I think the RIP process is still in enough flux that it doesn't make sense to just adopt the exact protocols used in EIPs/ERCs. For example, adding statuses when we may need different ones & editors files are used for CI which we currently don't have on the repo. Furthermore, it is not a given that they should be exactly the same as EIPs. Therefore, merging this now seems like unnecessary files to maintain.  If there is a desprate need for a list of editors, i think we can just pop it in the README

**carlbeek** 05:40
I think this is a mistake, maintaining multiple copies of the same file across different repos seems like unnecessary busy work. Furthermore, we would then have to start talking about different numbers for referring to the EIP vs the RIP (do we refer to both?). Porting over the EIP to an RIP seems like a much better process for all involved, it just requires updating the EIP process to allow for moving these things over.

**abcoathup** 05:50
My thoughts:
If the EIP is being moved (removed from EIP repo and created in RIP repo) then it should keep the same number.
If the EIP is being created also as a RIP, with potential for divergence in the spec now or in the future between EIP and RIP, then it should have a different number.
Same goes for a RIP moving to become an EIP.

Not trying to make busy work.  Trying to avoid confusion.

Update: discussion continues in RIP comments: https://github.com/ethereum/RIPs/pull/5/files#r1424823634

**poojaranjan** 11:48
I'd like to avoid having exceptions unless we have a strong reason to allow them.  
The EIP number **once allocated should be retained** and should not be reallocated unless the proposal is re-starting with `Draft` . 

Changing type/category is not new to Ethereum standards. It has happened with multiple EIPs in the past and we have always retained the same number 
eg. 
https://github.com/ethereum/EIPs/commit/ab6113b0443a26953eae5e79032fd6213dfbe8fb
https://github.com/ethereum/EIPs/commit/dfc23554cb84cafb5c34a2a5d213647450741f1f

**poojaranjan** 11:54
I am in favor of updating README to provide required information about the repo to help authors and the community to understand how to proceed. It was my recommendation in the last EIPIP meeting to avoid having Meta proposal 1 as the replica of EIP-1 and update EIP-1 to include RIPs / ERCs information back-linked with respective README files. 

I'd also be open to update RIPs Editors to EIP-1 just as ERCs Editors are listed.

**poojaranjan** 12:07
Agreed, we may not necessarily need to follow the exact process for RIPs as EIPs. The specifics may change depending on the repo/community's decision. 

However, if a proposal is proposed to https://github.com/ethereum repo to be an Ethereum Standard, the process must look uniform from a high level irrespective of type/ category.

To provide standards for projects to follow, it is a good idea to have a standard process for following. If there is any good practice on any standard repo, others may follow the lead. Like, CL is now having EIPs. 

Thus recommeding keeping the eip-preamble & eip-status same and create rules for when to move in that status as per the respective community agreement. 

eg. "Last Call deadline" can be today + 14 days for Networking/Interface/ERCs but  for the Core it will be the mainnet upgrade date. 

RIPs supporting community may specify their “Last Call deadline” but, it will be nice to keep this field in the preamble.

**poojaranjan** 12:16
I'd support having "Purpose and Guidelines" added to README rather than having a Meta for RIPs as EIP-1, which may accidentally include mention of "RIP-5757" (that will never exist)

https://github.com/ethereum/RIPs/pull/2/commits/e0ce6e9614d5bf152df9f34aee361b2456b3c752

If we must create a RIPs Meta, it should NOT duplicate the text of EIP-1 but SHOULD include that is specific to RIPs and EIP-1 (being a standard document across repositories) may not include.

**poojaranjan** 15:41
EIPIP meeting starting in ~20 mins

https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**smartprogrammer** 16:41
<@689161464829050960>

**danceratopz** 17:12
Many thanks for the chance to present our EIP Versioning idea in the meeting today.

I have a quick question about the PR's failing EIP Walidator Github Actions. Is it necessary to remove the external links from the EIP text pointing to ethereum/EIPs PRs? These are very useful in the Case Study sub-section. Thanks!

https://github.com/ethereum/EIPs/pull/8034

**samwilsn** 18:02
<@226589605816696832> <@547171287831805972> Hey! Like I said on the call, I'm 100% on board with author-maintained semantic versions for EIPs up until Final. Personally, I won't have time to work on this until after I get my working groups proposal finished 😅 

Love your Meta EIP. Thanks so much for putting that together. One thing to note is that these kinds of EIPs don't have to follow the sections the same way as non-Meta proposals. Security considerations, for example, doesn't make any sense. You can remove it. As for the links to GitHub pull requests, you will need to remove those. We're pretty strict about not depending on GitHub any more than we need to.

Since you mentioned wanting to help get this implemented, we'll need a few outputs: a document that other Editors and eventually authors can read describing the process (your EIP covers this perfectly), tooling upgrades in [eip-review-bot](https://github.com/ethereum/eip-review-bot) (TypeScript) and [`eipw`](https://github.com/ethereum/eipw) (Rust), and finally a Call for Input to officially make the change.

How would you like to co-ordinate this? Here? Telegram group?

**joeysantoro** 20:53
<@343796045895172102> et all, is there a reason ERC-1191 isn’t final? is it being adopted?

**smartprogrammer** 21:02
I believe the way to move forward is to first merge the EIP draft so we can present it to the EIP Authors and make sure they are in support of it  and collect feedback (probably in ACD). Moving forward we will try to help implementing the needed checks in the eipw. once we start with that we put the EIP in review. when we are done with the linter implementation we let the authors know and we mark the EIP as final signaling it is now required in any future edits. What do you think?
cc, <@547171287831805972>

**poojaranjan** 23:31
Summary EIPIP Meeting 96 
https://github.com/ethereum-cat-herders/EIPIP/issues/300#issuecomment-1854852064


### 2023-12-14

**samwilsn** 02:22
EIP Versioning


### 2023-12-17

**.galimba** 10:15
Hey guys, hope everythings running smoothly. I wanted to ask if there is an estimated timeline for `Add new ERC:` PRs to be reviewed by editors. We created this EIP in June, then it got skipped over in the notifications for migration, and we finally moved the PR to ERCs repository a few months ago. 

Here's the PR -> https://github.com/ethereum/ERCs/pull/90
and Magicians discussion -> https://ethereum-magicians.org/t/erc-7208-on-chain-data-container/14778


### 2023-12-19

**abcoathup** 09:38
<@689161464829050960> spam issues to delete
https://github.com/ethereum/EIPs/issues/8037
https://github.com/ethereum/EIPs/issues/8039
https://github.com/ethereum/EIPs/issues/8040

**poojaranjan** 23:23
Congratulations on the merge of the first RIP in the RIPS folder.

https://github.com/ethereum/RIPs/blob/master/RIPS/rip-7212.md

**poojaranjan** 23:24
I was hoping to get some understanding of the standardization process for Rollup proposals with the merge of the first proposal if the group intend to have it differently, but they are still open for me.

**poojaranjan** 23:26
Like does the Roll up community want to place Roll up proposal under “Standard Track” like shared in the diagram below or it is placed somewhere else?
[attachment: Screenshot_2023-12-19_at_6.26.17_PM.png]

**poojaranjan** 23:27
According to EIP-1, “**Standard Track-Core**”  proposals are proposals for upgrading Ethereum Mainnet (Execution or Consensus Layer). Then should we have “Standard Track-Core” in RIPS folder if there is no intent of it being deployed on the Ethereum Mainnet?

**poojaranjan** 23:29
I could have understood if Rollup Standards were out of Ethereum repository but IMO, under the same repo, one standard means differently at different folders can be confusing.

**poojaranjan** 23:29
This is not a hill, I’d like to die on but sincerely appreciate some documentation to be shared with the community.

**abcoathup** 23:49
Wen RIP website? https://eips.ethereum.org/

**abcoathup** 23:51
Its a precompile, so standards track-core feels ok as a RIP.  Especially as there is potential to make this an EIP in future too.


### 2024-01-03

**poojaranjan** 13:38
**EIPIP Meeting 97**
Date and Time: Jan 03, 2024 at 15:00 UTC
https://github.com/ethcatherders/EIPIP/issues/302

**poojaranjan** 14:01
📊EIPs Insight (December 2023)📊
3 Final, 5 Last Call, 4 Review and 9 Draft proposals received in Dec. Report 👇 
https://hackmd.io/@poojaranjan/EIPsInsightDecember2023

**poojaranjan** 14:36
Zoom Meeting https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 18:16
Summary https://github.com/ethcatherders/EIPIP/issues/302#issuecomment-1875775179


### 2024-01-08

**samwilsn** 20:11
[Call for Input: RFC-like back-references?](https://github.com/ethcatherders/EIPIP/issues/306)


### 2024-01-09

**samwilsn** 18:39
[Call for Input: Adding Additional Author to ERC-5169](https://github.com/ethcatherders/EIPIP/issues/308)


### 2024-01-10

**carlbeek** 13:35
Please can I get a review/approval for merging https://github.com/ethereum/EIPs/pull/8074

**carlbeek** 13:39
Also, <@642887713246150666>, you've had some ideas (eg. here: https://github.com/ethereum/pm/issues/931#issuecomment-1877120667) regarding how RIPs fit into the greater standards ecosystem, and generally it's a topic that  <@415548822983278593> and I would love to discuss further. Would us joining the next EIPIP call be a good platform for this?

**poojaranjan** 15:14
It will be great to have people on the EIPIP meeting planned on Jan 17th at 17:30 UTC

The item is already added to the agenda:
https://github.com/ethcatherders/EIPIP/issues/305


### 2024-01-17

**poojaranjan** 13:55
**EIPIP meeting**
Date & Time: Jan 17th at 17:30 UTC.

Agenda:
https://github.com/ethcatherders/EIPIP/issues/305


### 2024-01-31

**poojaranjan** 15:05
**EIPIP Meeting 99** 
Date and Time: Jan 31, 2024 at 17:30 UTC
Agenda: https://github.com/ethcatherders/EIPIP/issues/310

**poojaranjan** 15:07
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**lightclient** 15:42
damn unfortunately will also miss this one due to another conflict

**lightclient** 15:42
is this the time of eipip going forward?

**g11tech** 15:44
i am open to time change except slot of 16:00 UTC -17:30 UTC (before or after anything works) as I have ethereumjs calls scheduled on that slot

**poojaranjan** 16:53
This is the new time as agreed a few weeks ago.

**poojaranjan** 16:53
If we want to change, just FYI, 16:00 is EOF call we can keep it at 14:00 or 15:00 UTC as it was earlier?


### 2024-02-01

**abcoathup** 01:51
Is there any notes from the meeting?  Meeting are when I am asleep so I can't attend.

**poojaranjan** 02:33
EIPIP Meeting 99 Summary 
https://github.com/ethcatherders/EIPIP/issues/310#issuecomment-1920381874


### 2024-02-05

**chfast** 12:54
I'm not sure where to report this, but I'd like collect the names of the reviewers (people who actually reviewed) for "Review" EIPs.


### 2024-02-06

**samwilsn** 16:01
Like to bug them in the future for more reviews? 😛

**samwilsn** 16:02
We had a list of volunteers who wanted to be pinged, but most of them ghosted

**chfast** 16:29
I rather want to a confirmation anyone reviewed it (as in Pars). Otherwise there may be 0 reviews.


### 2024-02-07

**samwilsn** 22:08
Ah, that would be anyone on the discussion thread for a particular EIP, I suppose.


### 2024-02-09

**abcoathup** 02:59
<@689161464829050960> 11 spam issues created by Jackson368755
https://github.com/ethereum/EIPs/issues?q=is%3Aissue

**samwilsn** 03:04
Reported and deleted. Thanks!

**abcoathup** 03:12
<@689161464829050960> also spam PRs in EIPs & spam issues created by Jackson368755 in RIPs
https://github.com/ethereum/RIPs/issues?q=is%3Aissue

**samwilsn** 03:26
Can't help there unfortunately. Going to need to summon <@415548822983278593> or <@550420431744794624>
[attachment: image.png]

**abcoathup** 10:16
<@689161464829050960> the spamming continues in EIP issues by the same user.

**lightclient** 13:21
i sent a request to ban him from ethereum repos


### 2024-02-14

**abcoathup** 00:13
<@689161464829050960> multiple spam issues in EIPs/RIPs/ERCs by https://github.com/Vantu432
https://github.com/ethereum/EIPs/issues/created_by/Vantu432
https://github.com/ethereum/RIPs/issues/created_by/Vantu432
https://github.com/ethereum/ERCs/issues/created_by/Vantu432
They also did multiple quote replies in Eth Magicians topics.

I have reported to GitHub

**abcoathup** 00:15
<@543900561460822016> can you mod Eth Magicians https://ethereum-magicians.org/u/vantu24/activity

**poojaranjan** 05:09
**EIPIP Meeting 100**
Date and Time: Feb 14, 2024 at 17:30 UTC
https://github.com/ethcatherders/EIPIP/issues/312

**poojaranjan** 17:27
Zoom Meeting https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2024-02-15

**abcoathup** 00:17
Is there a summary of what happened on the call?

**poojaranjan** 02:20
Summary EIPIP 100 -https://github.com/ethcatherders/EIPIP/issues/312#issuecomment-1945261268


### 2024-02-19

**tomi2253** 14:20
Hi, how do I create a new ERC

**samwilsn** 20:29
Hey! The process is documented in detail here: https://eips.ethereum.org/EIPS/eip-1

The summary is:

1. Open a discussion thread on [Ethereum Magicians](https://ethereum-magicians.org/) to get initial feedback;
2. Open a Draft pull request [here](https://github.com/ethereum/ERCs/). We have [a template](https://github.com/ethereum/EIPs/blob/master/eip-template.md) to help get you started.

**samwilsn** 20:42
[Call for Input: Allow links to PQClean](https://github.com/ethcatherders/EIPIP/issues/318)


### 2024-02-20

**pdobacz** 13:39
Hi, is linking to the Yellow Paper allowed in EIPs? The EIP-1 as seen on the page doesn't mention it (https://eips.ethereum.org/EIPS/eip-1), but the source for it does https://github.com/ethereum/EIPs/blob/master/EIPS/eip-1.md#ethereum-yellow-paper

The linter eipw doesn't list it as an exception https://github.com/ethereum/eipw/blob/master/eipw-lint/src/lib.rs#L428, so I guess it is not allowed, but why would the EIP-1 source .md file include it? I stumbled upon that piece first and was convinced they were allowed.


### 2024-02-21

**samwilsn** 03:47
Ah that is likely a bug in `eipw`!

**samwilsn** 03:47
[Call for Input: Allow Links to CAIPs](https://github.com/ethcatherders/EIPIP/issues/320)

**pdobacz** 08:12
Thanks! any clue why would the section on Yellow Paper links not show in https://eips.ethereum.org/EIPS/eip-1 ?

**samwilsn** 15:40
Nope.  I'll open a bug. Thank you!

**samwilsn** 15:41
[Call for Input: Update ERC-6492 (Final) Reference Implementation](https://github.com/ethcatherders/EIPIP/issues/321)


### 2024-02-28

**poojaranjan** 12:14
Considering low attendance, EIPIP meeting today is cancelled. The protocol calendar is updated.


### 2024-03-09

**samwilsn** 01:04
[Call for Input: Update Author's Username in EIP-1193](https://github.com/ethcatherders/EIPIP/issues/325)


### 2024-03-11

**m.kalinin** 09:42
could someone merge this PR manually: https://github.com/ethereum/EIPs/pull/7951 ?

**mpaulucci** 15:48
Hi, any reason why the EIPs don't have a reference to the fork where they were implemented? Is there anywhere I can find this info for every EIP?

**samwilsn** 20:32
EIPs (currently) don't track implementation status, and are somewhat fork (in the Ethereum Classic sense of the word) agnostic.


### 2024-03-12

**m.kalinin** 06:23
thanks <@689161464829050960>, next time i'll try to re-open in the case of a similar issue

**samwilsn** 13:43
The whole system is super finicky 😅

**m.kalinin** 14:05
lol, indeed. i imagine the following voice message on the EIPs repo support line: If you have any issues with merging a PR into the EIPs repository please try to rerun the bot and reopen the PR


### 2024-03-13

**poojaranjan** 12:35
**EIPIP Meeting 101**
Date and Time - March 13, 2024 at 17:30 UTC
Agenda: https://github.com/ethcatherders/EIPIP/issues/316

**poojaranjan** 16:50
Zoom Meetinghttps://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 19:06
Summary EIPIP Meeting 101 
https://github.com/ethcatherders/EIPIP/issues/316#issuecomment-1995337477

**samwilsn** 19:15
[Call for Input: Change Solidity in Final ERC-7201](https://github.com/ethcatherders/EIPIP/issues/327)


### 2024-03-25

**joeyve** 02:58
Hi all! Just joined

**joeyve** 02:59
Co-creator of ERC-7621 yet to be published as a draft currently in forum and github


### 2024-03-27

**poojaranjan** 12:43
**EIPIP Meeting 102**
Date and Time: March 27, 2024 at 17:30 UTC
Agenda: https://github.com/ethcatherders/EIPIP/issues/326

**poojaranjan** 13:14
This PR for Rendering RIPs as a Website need attention of RIP group 
https://github.com/ethereum/RIPs/pull/17
I have added to the EIPIP meeting agenda. We can perhaps discuss if some one from the team maybe available to join the meeting. 
cc: <@415548822983278593> <@550420431744794624>

**poojaranjan** 17:13
Zoom Meeting https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2024-03-31

**wjmelements** 23:54
How is ERC number assigned now?


### 2024-04-01

**lightclient** 13:22
by editor


### 2024-04-02

**poojaranjan** 00:19
📊**EIPs Insight (March 2024**)📊

14 new proposals and 14 Ethereum Proposals were moved to `Final`. Read full report here

https://hackmd.io/@poojaranjan/EIPsInsightMarch2024


### 2024-04-03

**samwilsn** 01:47
[Call for Input: Change Author Username in ERC-6672](https://github.com/ethcatherders/EIPIP/issues/331)

**abcoathup** 09:05
and associates.  😄  

It is sequential since 7500.  

<@418000431814279181> I assigned your ERC a number.


### 2024-04-10

**poojaranjan** 13:09
**EIPIP Meeting 102**
Date and Time: April 10, 2024 at 17:30 UTC
Agenda: https://github.com/ethcatherders/EIPIP/issues/326

**poojaranjan** 16:50
Zoom Meeting https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**samwilsn** 21:12
[Call for Input: Change Author Username in ERC-5585](https://github.com/ethcatherders/EIPIP/issues/333)


### 2024-04-24

**poojaranjan** 14:04
**EIPIP Meeting 103**
Date and Time: Apr 24, 2024 at 17:30 UTC
Agenda: https://github.com/ethcatherders/EIPIP/issues/334

**poojaranjan** 16:52
Zoom Meeting https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2024-04-25

**_shemnon** 04:07
https://github.com/ethereum/EIPs/pull/8385 has been approved by an editor, but eth-bot isn't merging it.  What do I need to do to get the process un-stuck?

**_shemnon** 04:07
I suspect there are other similarly stuck EIPs as well.


### 2024-04-26

**samwilsn** 16:49
GitHub had been having some issues with Actions. If you notice any of your proposals are stuck, try to close/reopen them.


### 2024-05-01

**poojaranjan** 17:31
**EIPs Insight (April 2024)**
https://hackmd.io/@poojaranjan/EIPsInsightApril2024

**carlbeek** 21:12
I'd love to get ERCs 2333, 2334, & 2335 to final when someone get's a chance to approve. They're already the de facto standards (implemented in all CL clients), they just need to reflect that in the ERC `status` https://github.com/ethereum/ERCs/pull/386


### 2024-05-08

**wjmelements** 02:17
Please assign eip number https://github.com/ethereum/EIPs/pull/8529

**abcoathup** 09:44
<@418000431814279181> assigned 7703


### 2024-05-22

**poojaranjan** 17:13
**EIPIP Meeting 104**
Date and Time: May 22, 2024 at 17:30 UTC
Agenda: https://github.com/ethcatherders/EIPIP/issues/336
Zoom Meeting  https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 21:17
Summary: https://github.com/ethcatherders/EIPIP/issues/336#issuecomment-2125749884


### 2024-05-23

**smartprogrammer** 15:30
just noticed this was missed and thought id push an edit:
https://github.com/ethereum/EIPs/pull/8590


### 2024-06-03

**poojaranjan** 12:52
**EIPs Insight (May 2024)**
17 `Draft` proposals and 1 `Final` Ethereum Standard. Read full report  - https://hackmd.io/@poojaranjan/EIPsInsightMay2024

**wjmelements** 21:06
I have a markdown table for Test Cases that renders properly on github but not on ethereum.org. It might be because of unicode encoding.

github: https://github.com/wjmelements/ERCs/blob/9a03c165c22a673c0b1429d2bdd9131f89582a98/ERCS/erc-7673.md
org: https://eips.ethereum.org/EIPS/eip-7673


### 2024-06-04

**poojaranjan** 22:21
**EIPIP Meeting 105**
Date and Time: June 05, 2024 at 17:30 UTC
Agenda: https://github.com/ethcatherders/EIPIP/issues/337


### 2024-06-05

**poojaranjan** 17:23
Zoom Meeting https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2024-06-06

**poojaranjan** 00:38
Summary 
https://github.com/ethcatherders/EIPIP/issues/337#issuecomment-2151133185


### 2024-06-10

**ralexstokes** 20:43
hello! i'd like to merge this in, but it seems like the eth-bot is frozen or unresponsive

https://github.com/ethereum/EIPs/pull/8309

can one of the editors help please

**ralexstokes** 20:45
same thing here please: https://github.com/ethereum/EIPs/pull/8645


### 2024-06-19

**poojaranjan** 14:17
**EIPIP Meeting 106**
Date and Time: June 19, 2024 at 17:30 UTC
Agenda: https://github.com/ethcatherders/EIPIP/issues/340


### 2024-06-28

**potuz** 13:19
Can I get some help here to set up CI in my clone or locally so that I don't run in vain on the main repo?

**potuz** 14:09
cc <@543900561460822016> <@792822129019584562> you guys are in different timezones and may know this 😄

**g11tech** 14:48
<@689161464829050960> ?

**samwilsn** 15:56
You can run locally if you'd like

**samwilsn** 16:00
Something like:

```bash
cargo install --git https://github.com/ethereum/eipw.git
cd ~/ERCS/
eipw --config ./config/eipw.toml ERCS/erc-1155.md
```

**g11tech** 16:02
we should pin this to this channel <@642887713246150666> 😆

**potuz** 16:06
Thanks! There are instructions for eipv in the repo, is this the same? I got the impression that this only checks the preamble

**potuz** 17:00
Ohh no this is different! thanks a lot <@689161464829050960>, I ended up running with 
```
cd EIPs
cargo install eipw
~/.cargo/bin/eipw ./EIPS/eip-epbs.md
```

**potuz** 17:07
<@642887713246150666> This would be good to have in the README together with the other command, I'll add a PR directly to the repo

**samwilsn** 17:21
Just make sure you're using the `--config ./config/eipw.toml` option. The defaults aren't _exactly_ correct.

**samwilsn** 17:39
[Call for Input: Fix Comment in ERC-3448](https://github.com/ethcatherders/EIPIP/issues/343)

**potuz** 17:45
This panicks with a couldn't parse config file: Error

**potuz** 17:46
Is the crate not updated?

**samwilsn** 17:47
Probably not

**samwilsn** 17:47
I may have forgotten to publish it 😅

**potuz** 17:48
Let me try with the cargo install from git then 🙂

**samwilsn** 17:49
You're, like, the first non-editor to try it 🤣

**potuz** 17:50
nah, still panics, the config file seems not to be compatible with that version of eipw

**samwilsn** 17:50
Huh, lemme dig in


### 2024-07-02

**potuz** 12:52
Whom do I need to bribe to get this one to merge? https://github.com/ethereum/EIPs/pull/8711
It's green....

**potuz** 12:52
https://tenor.com/view/puss-in-boots-cat-cute-kitty-begging-gif-14848029646905247904

**samwilsn** 13:56
Could poke <@792822129019584562> or <@543900561460822016>


### 2024-07-03

**abcoathup** 01:22
<@755590043632140352> I've assigned a number, you need to rename the file.

**potuz** 06:00
Thanks a lot, will do when I wake up

**potuz** 10:47
Thanks! done

**poojaranjan** 14:17
**EIPIP Meeting 106** 
Date and Time: July 03, 2024 at 17:30 UTC
Agenda: https://github.com/ethcatherders/EIPIP/issues/340

**poojaranjan** 17:24
Zoom Meetinghttps://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**potuz** 17:48
And now the CL repo PR is also green 😄 can I get EIP 7732 merged so that I can start updating the links to the right CL repo files?

**samwilsn** 18:20
[Call for Input: Mark 7212 as "Moved"](https://github.com/ethcatherders/EIPIP/issues/345)


### 2024-07-04

**g11tech** 04:51
sorry was travelling, seems to be taken care of 🙂


### 2024-07-15

**magko_** 20:05
Gm


### 2024-07-17

**poojaranjan** 03:54
**EIPIP Meeting 107**
Date and Time: July 17, 2024 at 14:00 UTC
Agenda: https://github.com/ethcatherders/EIPIP/issues/346

**samwilsn** 14:38
[Call for Input: Allow Appending to Security Considerations in Final Proposals](https://github.com/ethcatherders/EIPIP/issues/349)

**poojaranjan** 15:19
[Call for Input: Merge Update to EIP-152](https://github.com/ethcatherders/EIPIP/issues/348)


### 2024-07-27

**smartprogrammer** 23:34
Left a comment about another `TBD` in a `Final` EIP. 
https://github.com/ethcatherders/EIPIP/issues/350#issuecomment-2254282106


### 2024-08-02

**poojaranjan** 10:50
📊**EIPs Insight (July 2024)**📊

66 PRs merged by 46 users to change the status of #Ethereum standards in #EIP #ERC #RIP repositories.
Follow the report for details 👇
https://hackmd.io/@poojaranjan/EIPsInsightJuly2024


### 2024-08-21

**poojaranjan** 13:39
**[EIPIP Meeting 108](https://github.com/ethcatherders/EIPIP/issues/350)**
Date and Time: Aug 21, 2024 at 14:00 UTC

**poojaranjan** 13:41
Zoom Meeting https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 15:52
Summary -  https://github.com/ethcatherders/EIPIP/issues/350#issuecomment-2302424606


### 2024-08-26

**samwilsn** 22:17
[Call for Input: Fix incorrect byte counts in EIP-712](https://github.com/ethcatherders/EIPIP/issues/357)


### 2024-09-12

**rekmarks** 17:06
Hello folks, is there a channel for ERCs anywhere? My coauthor and I are having trouble getting eyes on this PR to add an ERC: https://github.com/ethereum/ERCs/pull/585


### 2024-09-13

**abcoathup** 03:39
There isn't a separate channel for ERCs.  
Assuming there are no formatting issues for you to fix, you just need to wait for an ERC editor to review your ERC (I am not an ERC editor).

You could also try attending office hours:
https://github.com/ethcatherders/EIPIP/issues/359

**rekmarks** 05:52
That's helpful, thanks <@365300888354422794>!


### 2024-09-18

**poojaranjan** 12:37
**EIPIP Meeting 109**
Date and Time: Sep 18, 2024 at 14:00 UTC
Agenda: https://github.com/ethcatherders/EIPIP/issues/356
Zoom Meeting   https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2024-09-24

**magko_** 21:15
Gm


### 2024-09-25

**poojaranjan** 13:01
**EIPIP Meeting 109**
Date and Time: Sep 25, 2024 at 14:00 UTC
Agenda: https://github.com/ethcatherders/EIPIP/issues/356

**poojaranjan** 13:30
https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 17:52
Summary - https://github.com/ethcatherders/EIPIP/issues/356#issuecomment-2374776149


### 2024-10-01

**samwilsn** 19:08
[Call for Input: Allow Draft Patent-Encumbered Proposal](https://github.com/ethcatherders/EIPIP/issues/362)


### 2024-10-09

**potuz** 19:14
Got an e-mail pointing me to this run, which I don't understand https://github.com/ethereum/EIPs/actions/runs/11259521626


### 2024-10-13

**samwilsn** 20:14
Yeah. Random emails are the scourge of the EIPs repositories...

**samwilsn** 20:14
That one doesn't look like it requires your attention.

**samwilsn** 20:15
---

In other news, I've upgraded `eipw` to 0.9 on both ERCs and EIPs. Shouldn't cause too many problems, but if anyone notices anything, let me know.


### 2024-10-16

**poojaranjan** 13:09
**EIPIP Meeting 110**
Date and Time: October 16, 2024 at 14:00 UTC
Agenda: https://github.com/ethcatherders/EIPIP/issues/361

**poojaranjan** 14:02
https://www.google.com/url?q=https://us02web.zoom.us/j/82357016731?pwd%3DV0hLUWIvU2V2UTdUd216WHdGNFBKUT09&sa=D&source=calendar&usd=2&usg=AOvVaw3ttqep70DkAFK5E5D4DUPo

**samwilsn** 14:39
[Call for Input: Update Final ERC-7540](https://github.com/ethcatherders/EIPIP/issues/364)


### 2024-10-30

**potuz** 10:13
Hello, I think I'm the owner of 7732, if I open a PR against it will it auto merge? If so what's the proper etiquette to open a PR to showcase the differences and request a review before merging?

**samwilsn** 16:56
If you're listed in the authors field, your PR will merge automatically. If you want to leave it unmerged, use a draft PR.

**g11tech** 17:00
instead of automerge we should require a ✅ from any of the authors irrespective of the pr author being eip author.

**samwilsn** 17:08
Why the change?

**g11tech** 17:34
because most of times this draft hack needs to be applied to bundle updates/get reviews. anyway the PR of the EIP author just needs extra click approval to merge while creating PR if he wants instant merge so that doesn't worsen his draft PR UX as such

**samwilsn** 18:15
Can you approve your own PR?

**g11tech** 18:17
ahh lol you got me there 😆

**samwilsn** 18:28
You can't?

**g11tech** 19:52
yea seems like one can't approve their own PR

**g11tech** 19:59
but,,, you do get a `merge` button to merge it so i guess its a non issue if we can configure it. but not sure how we do that on a per document basis and with merge bot


### 2024-11-04

**samwilsn** 15:41
[Call for Input: Allow links to RFC 4217's currency list](https://github.com/ethcatherders/EIPIP/issues/367)

**samwilsn** 15:49
[Call for Input: Editor Removal (@gcolvin)](https://github.com/ethcatherders/EIPIP/issues/368)

**samwilsn** 15:56
[Call for Input: Editor Removal (@axic)](https://github.com/ethcatherders/EIPIP/issues/369)


### 2024-11-20

**poojaranjan** 13:49
**EIPIP Meeting 111**
Date and Time: November 20, 2024 at 14:00 UTC
Agenda: https://github.com/ethcatherders/EIPIP/issues/365

**poojaranjan** 13:57
Zoom Meeting https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2024-12-03

**samwilsn** 13:14
Last Call on [Call for Input: Editor Removal](https://github.com/ethcatherders/EIPIP/issues/369) ( <@425279588009246720> ) and [Call for Input: Editor Removal](https://github.com/ethcatherders/EIPIP/issues/368) ( <@683653554631868440> ). Deadline is tomorrow.


### 2024-12-18

**poojaranjan** 13:49
**EIPIP Meeting 111**
🗓️ December 18, 2024 at 15:00 UTC
Agenda: https://github.com/ethcatherders/EIPIP/issues/365

**poojaranjan** 14:57
Zoom Meeting https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 22:53
**Summary EIPIP Meeting 111** - https://github.com/ethcatherders/EIPIP/issues/365#issuecomment-2552419992


### 2025-01-14

**poojaranjan** 21:26
**EIPIP Meeting 112**
Date and Time: Jan 15, 2025 at 15:00 UTC
Agenda: https://github.com/ethcatherders/EIPIP/issues/375


### 2025-01-15

**poojaranjan** 14:46
Zoom Meeting https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09


### 2025-01-16

**robocopsgonemad** 17:51
where do we document rlp notation conventions used in EIPs?

**robocopsgonemad** 17:52
i.e. defining what symbols like `||` vs `++` mean in byte strings?

**jochembrouwer** 18:04
Heh are you also looking at https://github.com/ethereum/EIPs/pull/9248 ? 🙂 Was wondering about this as well. But in the EIP itself the ` || ` is used elsewhere so I guess it is more consistent now by using the same concat op

**robocopsgonemad** 18:07
I am, and was also assuming concat

**robocopsgonemad** 18:37
but it seems like tablestakes to have that defined and linkable from the EIP header. if there is a source i'm happy to open a pr for that


### 2025-01-17

**samwilsn** 16:00
If you'd like to write up an RLP informational EIP that defines those operations, that'd  be sweet!

**siladu** 19:11
Is there a particular syntax used for EIP code snippets? Thoughts on using python syntax to match EELS?

**samwilsn** 22:36
The goal of EELS is to be used in EIPs, so by all means do!

**siladu** 23:13
Ok so thoughts on this being an editing requirement for consistency across all EIPs?

**samwilsn** 23:19
We'd like to

**samwilsn** 23:20
Having an implementation in EELS is a requirement for filling tests now


### 2025-01-28

**gcolvin** 09:27
I come here so rarely that I only now notice that I have been moved to Emeritus status, which is OK by me.  If ever EOF Functions get in I'll be able to write the EVM compiler I set out to do in 2015.  Otherwise I doubt I'll be doing much work on Ethereum again.


### 2025-02-03

**robocopsgonemad** 19:11
We have a Security Consideration section which is mandatory to consider in the EIP template.

I propose we also add a Decentralization Considerations and Censorship Considerations sections as well.


### 2025-02-04

**robocopsgonemad** 15:29
Open to better, more specific alternatives to `Decentralization Considerations` which may be too broad


### 2025-02-05

**samwilsn** 00:42
We've considered renaming the section to just "considerations", but I'm sure that would just confuse authors too much... We've also been asked for a privacy considerations section.

**m.kalinin** 05:36
I opened a PR to the EIPs recently and the CI Save PR Number fails, https://github.com/ethereum/EIPs/pull/9317
could anyone help to understand what is going wrong?

**jochembrouwer** 06:13
I see it on different PRs as well, so I don't think it's a specific issue for that PR 🙂


### 2025-02-07

**m.kalinin** 04:11
potential fix https://github.com/ethereum/EIPs/pull/9325, <@689161464829050960> could you please take a look

**samwilsn** 04:20
Appreciate it. I've been quite distracted with another project ^^;;

**m.kalinin** 04:35
no worries, thanks for the quick merge. The issue has gone, PRs can be merged now 🎉


### 2025-03-03

**atanu_86105** 04:57
Hi

**atanu_86105** 05:59
can we  create  a content

**atanu_86105** 06:00
universal content verification engine based on open  timestamp  and  device ID  , location - which is literally unhackable


### 2025-03-26

**wjmelements** 16:03
please assign eip number: https://github.com/ethereum/EIPs/pull/9548

**wjmelements** 16:09
and maybe automate this step?


### 2025-03-27

**wjmelements** 03:34
thanks


### 2025-04-03

**pipermerriam** 20:04
What's the best way for me to get an EIP number assigned for https://github.com/ethereum/EIPs/pull/9572


### 2025-05-20

**robocopsgonemad** 14:32
is there a way to inline a file linked to the assets folder?

**robocopsgonemad** 14:32
the file is a json schema, not an image


### 2025-05-25

**sorpaas** 12:11
Question: how do I actually add a link to a reference implementation in the EIP? It seems that the validator forbids any external links? https://github.com/ethereum/EIPs/actions/runs/15237685125/job/42853749777?pr=9816

**felix314159_** 19:21
check out eip-5757


### 2025-05-28

**sorpaas** 06:57
Request to @editors: please help assign EIP numbers for the two following two PRs. Thank you!

https://github.com/ethereum/EIPs/pull/9819
https://github.com/ethereum/EIPs/pull/9821


### 2025-06-12

**big_tech_sux** 14:55
can i please get an EIP number allocated here - https://github.com/ethereum/EIPs/pull/9894


### 2025-06-13

**abrahem_79** 04:50
<:crazycry:932693133546889216> <:eth2:595693639913570305>


### 2025-08-03

**gcolvin** 08:47
I have hit the wall trying to get DOI links to work.  Could someone who understands them help me?  It's Sunday, so no hurry.  Thanks.
https://github.com/ethereum/EIPs/pull/9914

**gcolvin** 10:42
<@689161464829050960>


### 2025-08-05

**gcolvin** 17:17
Help!  It's Tuesday and the linter still refuses to accept my DOI JSON.  I'd really like to get this merged.


### 2025-08-06

**inspector.butters** 09:37
I added two comments. if you integrate them I think they should fix the linter issues.

**samwilsn** 13:02
No, unfortunately not.

**samwilsn** 13:02
The markdown linter is not a required check. You're all good!


### 2025-08-11

**gcolvin** 04:31
All checks now pass, so I think it "Requires 1 more reviewers from @g11tech, @lightclient, <@689161464829050960>" to merge.

**gcolvin** 04:35
Or, "Merging is blocked
Waiting on code owner review from eth-bot."  Which may amount to the same thing, I don't know.

**big_tech_sux** 12:39
https://github.com/ethereum/EIPs/pull/9894 can i get a review here


### 2025-08-12

**potuz** 19:30
dumb question: how can I request a review on an EIP update? I request it on my own Repo?

**potuz** 19:31
is that what people do?


### 2025-08-13

**frangio_** 11:57
if you ask because of the auto merge bot, what i usually do is open a draft PR

**potuz** 12:44
ahh that's better indeed

**gcolvin** 19:44
I really need someone to merge this:
https://github.com/ethereum/EIPs/pull/9914


### 2025-08-21

**abcoathup** 22:21
What is the background behind ERC8008?  Nico has assigned (but hasn't specified a PR)?
[attachment: image.png]


### 2025-08-22

**wjmelements** 09:27
Can someone unlock the discussion-to thread for ERC 3009 on Github? I think it was closed by mistake because the ERC still links the closed thread, though it’s also possible there is a new undocumented thread somewhere.

**wjmelements** 17:34
Please unlock discussion https://github.com/ethereum/EIPs/issues/3010

**wjmelements** 20:12
I ended up making a new thread in ethereum-magicians


### 2025-08-23

**abcoathup** 02:16
Might be best to start a new discussion thread on Eth magicians (this is where discussion threads are now). Linking to the ERC and the old discussion thread. 

If you want to revive the ERC could ask the authors to update and add you as an author.


### 2025-08-25

**wjmelements** 16:25
I haven’t been able to get in contact with the authors

**wjmelements** 16:25
I think in their mind the spec is final because it’s been deployed in USDC and it’s implemented in Base wallet


### 2025-10-17

**misilva73** 12:35
Does anyone know if https://eips.ethereum.org/ renders jupyter notebooks? I.e., if I add a jupyter notebook to the assets and someone clicks on it from the EIP page, what do people see? The raw file?

**raxhvl** 13:32
Browsers cannot render a jupyter notebook link, and so it shows a raw file.

**raxhvl** 13:32
Do you want it to be interactive or just render the contents?

**raxhvl** 13:35
If you don't want it to be interactive, then you could upload the notebook to assets. Then go to github url notebook in the assets folder and use that link in your EIP. 

for example: https://github.com/misilva73/evm-gas-repricings/blob/main/notebooks/0.1-eest_benchmarks_eda.ipynb

**raxhvl** 13:44
Sharing an interactive link is more involved, [you can follow the steps here](https://www.youtube.com/watch?v=owSGVOov9pQ) to create a link for that.


### 2025-10-20

**misilva73** 11:14
I don;t an interactive notebook, so this solution should work. Thanks!


### 2025-12-17

**big_tech_sux** 18:59
https://github.com/ethereum/EIPs/pull/10944#issuecomment-3666475435 review please


### 2025-12-24

**wjmelements** 16:39
please assign ERC number https://github.com/ethereum/ERCs/pull/1427

**abcoathup** 19:23
8111.  I normally assign on weekdays, except for major holidays, but I am waiting to go to lunch.  Happy holidays.


### 2025-12-27

**mudgen** 22:54
<@365300888354422794> Happy holidays.


### 2025-12-31

**wjmelements** 05:17
Why does this markdown table not render properly, and how can I fix it? https://eips.ethereum.org/EIPS/eip-7673#test-cases

**wjmelements** 14:04
It’s fine on Github so it might be a problem with ethereum.org


### 2026-01-01

**_shemnon** 18:24
Tpyo fixes need to be summarily closed by rule. Here we have someone whose fix was to remove a bullet point griefing on reddit when they didn't get credit for their non-subtative fix: https://www.reddit.com/r/ethdev/comments/1q11fbq/ethereum_erc_contributor_stole_my_pr_threatened/

**nixo.eth** 20:31
seems reasonable to me to deny a typo fix from a new contributor but merge one from a regular contributor who mostly does substantive PRs. i'm also seeing a ton of typo fix PRs in other repos from random new accounts that are likely sybils

**_shemnon** 23:48
Are there any AI auto-tpyo fixers the EF can point at the EIP repo and snipe the real low hanging fruit?


### 2026-02-16

**wjmelements** 08:16
If me and someone else wanted to adopt a withdrawn ERC/EIP and revive it, is there a way to do that or should we just make a new one?


### 2026-02-17

**abcoathup** 03:35
Note: I am not an editor.

Ask the original authors if you can revive with you & your friend as authors.
* If they reply, then once added, move it back to draft or review.  You get to use the OG number.
* If they don't reply then create a new EIP/ERC and add the OG authors.  You will be assigned a new number.  In the discussions topic, link to the old EIP/ERC and discussion.

Mostly the OG number is the main difference.


### 2026-02-20

**pdobacz** 17:10
Hello, so I need to ping here to have https://github.com/ethereum/EIPs/pull/11327 reviewed/merged or does this happen on a cadence?

**wjmelements** 22:10
Requesting ERC number https://github.com/ethereum/ERCs/pull/1554


### 2026-02-23

**abcoathup** 00:57
I assign numbers most weekdays.  I've assigned a number to your ERC.

**abcoathup** 00:58
You need to wait for an EIP editor to review.  (I am not an editor).


### 2026-02-24

**wjmelements** 04:38
The "Walidator" won't let me refer to an asset file by its name because its name contains "ERC8167"

**wjmelements** 04:38
https://github.com/ethereum/ERCs/actions/runs/22336796635/job/64631206606?pr=1554


### 2026-02-26

**wjmelements** 18:50
Please approve my draft
https://github.com/ethereum/ERCs/pull/1554


### 2026-02-27

**pdobacz** 13:33
Same here, can someone please review/approve https://github.com/ethereum/EIPs/pull/11327 ?

**gcolvin** 22:11
I need an  Editor to review and assign a number for this EIP.  Thanks.
https://github.com/ethereum/EIPs/pull/11353


### 2026-02-28

**gcolvin** 05:51
Done while I was sick and didn't notice.  Thanks Andrew.

One remaining issue.  I don't know how to change the filename.
https://github.com/ethereum/EIPs/pull/11353#discussion_r2858342123

**barnabasbusa** 09:41
bumping 7870 with realistic minimum requirements instead of using max requirements. https://github.com/ethereum/EIPs/pull/11356


### 2026-03-01

**wjmelements** 21:31
git mv


### 2026-03-03

**gcolvin** 07:47
8173 is an Informationl EIP, but the Walidater is demanding Specification, Rationale, and Security sections, which are irrelevant. And it is complaining about the sections it does have: Historical Context, Technical Foundations, Relationship to Ethereum Scaling, Conclusion, and References.  What to do?
https://github.com/ethereum/EIPs/pull/11353


### 2026-03-04

**gcolvin** 16:37
OK.  It's an Informational document.  It lays out history and concepts.  A Motivation section I can do.  There is no Specification: it's information.  And Rationale?  What does that mean?  Why I chose to inform the community about what I did instead of everything else in the world I might have?  I feel like I'm being forced to a hammer one round peg into three square holes.  I'll it do if I have no choie, but it will not improve the qualityof the document.  It will just waste my time .


### 2026-03-05

**gcolvin** 03:27
I moved part of the Abstract to Motivation, moved the Conclusion to Rationale, put the all of the information under Specification and it still reads OK, if a little strange.

**gcolvin** 03:34
All tests pass but it still won't merge, because this comment:
https://github.com/ethereum/EIPs/pull/11353#pullrequestreview-3870273142
was marked by <@792822129019584562> as a "requested change" .

Somebody with write access has to merge it.  Please.

**g11tech** 18:48
added my opinion there

**gcolvin** 20:26
Yes, <@508125616940515329> had a similar concern, which I answered there.  I think it's fits the requirements for an Informational EIP:
> An Informational EIP describes an Ethereum design issue, or provides general guidelines or information to the Ethereum community, but does not propose a new feature. Informational EIPs do not necessarily represent Ethereum community consensus or a recommendation, so users and implementers are free to ignore Informational EIPs or follow their advice.
  I am reposting my answer to Jochem here so we can discuss this.

**gcolvin** 20:26
> Proposals to provide for static control flow have repeatedly been rejected at very late stages in our process. EIP-2315 was actually removed from the code of a fork that was ready to ship. One reason for these years of wasted effort is that too many people in the community simply don't understand the very wide range of relevant industry experience and computer science. Computer architecture, graph theory, interpreters, compilers, formal analysis, blockchain security, cryptography, zero knowledge and more are all relevant, and people cannot be expected to be experts in all of them. I'm not. I do not want to see the current proposals fail for the same reasons. Therefore I insist on explaining the issues in a prominent, permanent document that can be carefully reviewed by experts and linked to by the proposals themselves.

**gcolvin** 20:32
Those of you who have been here as long as I have should understand how important this is to me, and how important I believe it is to the community.

**jochembrouwer** 20:33
Hi Greg, yes I know how important this to you. I also remember reading this text (maybe in another form) before. Let me get back to your reply to the EIP PR 🙂

**gcolvin** 20:49
Thanks, Jochem.

**gcolvin** 21:02
If possible, I'd really like to get this pushed soon so I can schedule a break-out call to discuss it and the related Core EIPs with client teams and researchers.  It can always be withdrawn later.


### 2026-03-09

**wjmelements** 17:28
My ERC draft has been awaiting review for 2 weeks
Edit: approved, thank you!


### 2026-03-10

**abcoathup** 02:04
For ERC authors: there are a limited number of ERC editors (I am not one of them).  It can take weeks to get a review.  In the meantime ensure that you don't have any validation errors and get other members of the community to review.

**gcolvin** 04:25
Again.  EIP-8173 is blocked because of this request to change the file name to eip-8173.md.
https://github.com/ethereum/EIPs/pull/11353#pullrequestreview-3870273142
 That change has been made.  The bot can't tell that it has been made, or it would have automatically merged already.  That is, it's blocked by a problem with the tooling.  It has been reviewed and passes all tests.  There is no other reason not to merge this, and it is delaying a breakout call I'd *really* like to schedule before EthCC.  Somebody *please* push the button.

**wjmelements** 06:39
The reason the bot won’t merge is because it’s not approved (see https://github.com/ethereum/EIPs/pull/11353#issuecomment-3963578088). Status changes such as draft creation require editor approval. There are 5 of them. Most recently, one of them deferred to the others. I don’t think EIP-1 has good standards for Informational EIPs and there aren’t many of them so they will have to make a call. Personally I think Informational EIPs should be ERCs but I am not an editor and as far as I can tell, you are doing it by the book.

**wjmelements** 06:41
I think your eip has some compelling arguments and is worthwhile

**gcolvin** 22:25
EIP vs ERC vs whatever doesn't matter much, so long as any EIP can link to it.  Seem's a bit strange for EIPs to link to an ERC for foundational concepts and motivation.

This draft is not yet up to final standards, but needs review by experts to get it there.  E.g. I don't know ZK and don't formal verification well enough to be sure I got them right.  An alternative for now is to make it a draft PR and link to it on the "Discussions To" Magician's thread.  If the draft does not find sufficient support among developers in the coming first breakout then it  won't matter.


### 2026-03-11

**nero_eth** 07:54
I'm recently often running into issues with the bot not automatically merging PRs. Would be great if this could be fixed.
Examples:
https://github.com/ethereum/EIPs/pull/11340
https://github.com/ethereum/EIPs/pull/11387


### 2026-04-17

**misilva73** 14:57
Can someone help with this [PR](https://github.com/ethereum/EIPs/pull/11536)? Why is it not automatically merged?

**potuz** 15:17
Hello, I'm in the process of updating 7732, should I move it away from draft?


### 2026-04-18

**txtiger** 16:47
You can force the bot to rerun with `@eth-bot rerun`


### 2026-04-22

**potuz** 20:34
whom do I need to beer-bribe for a number here? https://github.com/ethereum/EIPs/pull/11557


### 2026-04-23

**abcoathup** 05:11
I assign numbers week days (Australian time), except when on vacation (last week).  Feel free to ping me.  I assigned 8237


### 2026-05-04

**misilva73** 08:21
~~This [PR](https://github.com/ethereum/EIPs/pull/11573) got stuck again. Can someone help?~~

Nevermind. eth-boot rerun worked


### 2026-06-02

**robocopsgonemad** 21:40
general question for EIP editooors - if an EIP changes a behavior of a prior EIP, should that prior EIP be listed in the dependencies?

eg;  LUCID tweaks the behavior of SLOTNUM, however LUCID doesn't require the existence of SLOTNUM. Should EIP-7843 be added to the list of EIPs lucid depends on?


### 2026-06-03

**lightclient** 17:14
i usually write the EIP as required if it is referenced in the specification section


### 2026-06-09

**pdobacz** 09:44
I have this PR to Hegota meta awaiting merge for some time: https://github.com/ethereum/EIPs/pull/11568/. This EIP-8163 has been PFId for Hegota a couple of ACDs ago, what do I need to do to have it merged?


### 2026-06-29

**misilva73** 08:23
Hi EIP Editors!

Can I get a review on this [EIP](https://github.com/ethereum/EIPs/pull/11821) ? I wanted to propose it for Hegota on ACDE


### 2026-06-30

**minage_17933** 23:52
[attachment: image.jpeg]
[attachment: image.jpeg]


### 2026-08-03

**nflaig** 09:53
can anyone please help getting this merged https://github.com/ethereum/EIPs/pull/11869, the PR has been held hostage for multiple weeks now, the current EIP is outdated, there have been multiple occasions now where people pointed this out and even PRs by Matt (thanks for that btw) to update the EIP, but this PR is ready to merge for almost a month at this point, so all of this wasted time because the EIP is outdated due to the PR being held hostage, please help us merge this, maybe someone needs to be beer-bribed?

**nflaig** 09:53
also cc <@534934855113506836>


### 2026-08-04

**abcoathup** 08:35
<@642887713246150666> can you assist?

**jochembrouwer** 09:06
We need this https://github.com/ethcatherders/EIPIP/issues/411 to merge that PR.
<@689161464829050960> would you say currently there is rough consensus? Then we can merge those and merge PR 11869 as well

**poojaranjan** 12:53
<@365300888354422794> appreciate the flag. 
<@586161934425128960> It's been added to the Office Hour. Should be merged today.

**samwilsn** 15:35
We're supposed to wait for all editors to chime in ( <@474796222738202636> )

**jochembrouwer** 15:38
I assumed so, thanks 🙂


### 2026-08-05

**mzf11125** 05:50
Hey EIP editors, my PR is ready for a look whenever you have a moment: https://github.com/ethereum/ERCs/pull/1919. All CI checks are green, thanks for your time🙏🏻

**poojaranjan** 11:27
I hope it gets merged sooner, but just in case, I've added the PR to the next office hour. 
https://github.com/ethereum/pm/issues/2183

**mzf11125** 11:51
Thank you🙏

**poojaranjan** 12:45
<@586161934425128960> , We’ve now received responses from all editors on the [CFI #411](https://github.com/ethcatherders/EIPIP/issues/411), and we’re expecting that PR to be merged soon.

In parallel, I’ve opened this PR to move EIP-8282 (Glamsterdam EIPs) to `Review` status. It can be merged independently of the CFI PR.
https://github.com/ethereum/EIPs/pull/12108

I’d appreciate your approval so we can move the Glamsterdam Meta EIP to `Review` subsequently.

Thanks for your support!


### 2026-08-19

**dgusakov** 09:12
Gm! Looks like eth-bot is down https://github.com/ethereum/EIPs/pull/12193

What's the correct way to fix it?

**jochembrouwer** 17:13
gm! eth-bot is indeed down, we are looking into it, will likely be fixed today 🙂


### 2026-08-20

**wjmelements** 19:13
moving ERC-8167 to Last Call: https://github.com/ethereum/ERCs/pull/1958


### 2026-08-31

**wjmelements** 22:18
please approve PR


### 2026-09-01

**abcoathup** 06:59
I asked to add to office hours agenda
https://github.com/ethereum/pm/issues/2202#issuecomment-5490141214

**wjmelements** 11:33
I think it was also in the previous agenda

**wjmelements** 16:49
Thanks!


### 2026-09-21

**nflaig** 15:43
anyone knows why EIP-4444 is still draft? wanted to link to it in https://github.com/ethereum/EIPs/pull/12347 but due it being draft I am not allowed

**nflaig** 15:46
ah seems like <@427491045308235776> already has a PR here https://github.com/ethereum/EIPs/pull/12258

**redcoat_13003** 17:51
hi everyone, I don't see an Agenda for EIP Editing Office hours tomorrow?

**redcoat_13003** 18:10
I'm not sure what it warned against - I was simply pasting a set of links (all different in their PR number)

**nixo.eth** 19:22
it's cuz you're a new user / new account / never participated, posting links. i gave you a role so you can post links now

**redcoat_13003** 19:47
thanks so much!

**redcoat_13003** 19:58
We would appreciate editorial help with six related Last Call PRs for the titled-asset ERC family. Each has completed its Review period and has a proposed Last Call deadline of 5 October.

[Asset Anchor Registry — ERC-8325, PR 2019](https://github.com/ethereum/ERCs/pull/2019)

[Canonical Document Bundle Anchor — ERC-8326, PR 2020](https://github.com/ethereum/ERCs/pull/2020)

[Directional Transfer Domain Registry — ERC-8327, PR 2021](https://github.com/ethereum/ERCs/pull/2021)

[Subject-Linked Compliance Event Log — ERC-8328, PR 2022](https://github.com/ethereum/ERCs/pull/2022)

[Subject-Linked Impact Snapshot Log — ERC-8329, PR 2023](https://github.com/ethereum/ERCs/pull/2023)

[Subject-Linked NAV Snapshot Oracle — ERC-8330, PR 2024](https://github.com/ethereum/ERCs/pull/2024)

They are independently usable, with optional composition across a titled-asset deployment. Thanks for any editorial help.

