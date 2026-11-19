
# Epidemic Algorithms for Replicated Database Maintenance, Demers et al., PODC 1987 / Xerox PARC CSL-89-1

Source: http://bitsavers.trailing-edge.com/pdf/xerox/parc/techReports/CSL-89-1_Epidemic_Algorithms_for_Replicated_Database_Maintenance.pdf
Retrieved: 2026-11-18. Text extracted with pdftotext -layout (two-column layout: columns are interleaved line by line; read left column then right). Excerpts only, line ranges of the extracted text: [(300, 380), (585, 665)].

```text

as part of Grapevine, but the design was adopted essentially unchanged for the Clearinghouse. In

its most basic form an~i-entropy is expressed by the following algorithm periodically executed at

each site s:                                                           .

      FOR SOME s' E S DO
           ResolveDifference [s, s']
             ENDLOOP

     The procedure ResolveDifference[s, s'] is carried out by the two servers in cooperation. De-

pending on its design, its effect may be expressed in one of three ways, called push, pull and
push-pull:

                  XEROX PARC, CSL-89-1, JANUARY 1989

6  EPIDEMIC ALGORITHMS FOR REPLICATED DATABASE MAINTENANCE

   ResolveDifference : PROC[s, s'] = { -- push

         IF s.ValueOf.t > s'.ValueOf.t THEN
                s'.ValueOf ~ s.ValueOf

         }

      ResolveDifference : PROC[s, s'] = { -- pull

           IF s.ValueOf.t < s'.ValueOf.t THEN

                   s.ValueOf ~ s'.ValueOf
            }

    ResolveDifference: PROC[s, s'] = { -- push-pull

             SELECT TRUE FROM
                   s.ValueOf.t> s'.ValueOf.t =:;. s'.ValueOf ~ s.ValueOf;

                s.ValueOf.t < s'.ValueOf.t =:;. s.ValueOf ~ s'.ValueOf;

                   ENDCASE =:;. NULL;
            }

      For the moment we assume that site s' is chosen uniformly at random from the set S, and that
each site executes the anti-entropy algorithm once per period.

      It is a basic result of epidemic theory that simple epidemics, of which anti-entropy is one,
eventually infect the entire population. The theory also shows that starting with a single infected

site this is achieved in expected time proportional to the log of the population size. The constant

of proportionality is sensitive to which ResolveDifference procedure is used. For push, the exact

formula is log2(n) + In(n) + 0(1) for large n [Pi].

      It is comforting to know that even if mail fails to spread an update beyond a single site, then
anti-entropy will eventually distribute it throughout the network. Normally, however, we expect
anti-entropy to distribute updates to only a few sites, assuming most sites receive them by direct
mail. Thus, it is important to consider what happens when only a few sites remain susceptible. In
that case the big difference in behavior is between push and pull, with push-pull behaving essentially
like pull. A simple deterministic model predicts the observed behavior. Let Pi be the probability of
a site's remaining susceptible' after the ith cycle of anti-entropy. For pull, a site remains susceptible

after the i + 1st cycle if it was susceptible after the ith cycle and it contacted a susceptible site in
the i + 1st cycle. Thus, we obtain the recurrence

which converges very rapidly to 0 when Pi is small. For push, a site remains susceptible after the

i + 1st cycle if it was susceptible after the ith cycle and no infectious site chose to contact it in the
i + 1st cycle. Thus, the analogous recurrence relation for push is

                  ( 1)n Pi+l = Pi 1- n(l-pd

which also converges to 0, but much less rapidly, since for very small Pi (and large n) it is approx-
imately

   XEROX PARC, CSL-89-1, JANUARY 1989

EPIDEMIC ALGORITHMS FOR REPLICATED DATABASE MAINTENANCE  7

[...]
Table 2. Performance of an epidemic on 1000 sites using blind and coin.

    Coin     Residue      Traffic                                        Convergence
      k          s
      1                      m     tave                                               tlast
      2        0.96
      3        0.20        0.04    19                                                 38
      4       0.060         1.6
      5       0.021         2.8    17                                                 33
              0.008         3.9
                            4.9    15                                                 32

                                   14.1                                               32

                                   13.8                                               32

Push vs. Pull. So far we have assumed that all the sites would randomly choose destination
sites and push infective updates to the destinations. The push vs. pull distinction made already
for anti-entropy can be applied to rumor mongering as well. Pull has some advantages, but the
primary practical consideration is the rate of update injection into the distributed database. If
there are numerous independent updates a pull request is likely to find a source with a non-empty
rumor list, triggering useful information flow. By contrast, if the database is quiescent, the push
algorithm ceases to introduce traffic overhead, while the pull variation continues to inject fruitless
requests for updates. Our own CIN application has a high enough update rate to warrant the use
of pull.

      The chief advantage of pull is that it does significantly better than the s = e- m relationship
of push. Here the blind vs. feedback and counter vs. coin variations are important. Simulations
indicate that the counter and feedback variations improve residue, with counters being more im-
portant than feedback. We have a recurrence relation modeling the counter with feedback case
that exhibits s = e-e(m3) behavior.

Table 3. Performance of a pull epidemic on 1000 sites using feedback and counterst.

    Counter   Residue     Traffic                                        Convergence
        k          s        m
        1                   2.7    tave                                               tlast
        2    3.1 X 10-:l    4.5
        3    5.8 x 10-4     6.1    9.97                                               17.6
             4.0 x 10-6
                                   10.07                                              15.4

                                   10.08                                              14.0

t If more than one recipient pulls from a site in a single cycle, then at the end of the cycle the

effects on the counter are as follows: if any recipient needed the update then the counter is reset;
if all recipients did not need the update then one is added to the counter.

             XEROX PARC, CSL-89-1, JANUARY 1989

EPIDEMIC ALGORITHMS FOR REPLICATED DATABASE MAINTENANCE  11

Minimization. It is also possible to make use of the counters of both parties in an exchange to
make the removal decision. The idea is to use a push and a pull together, and if both sites already
know the update, then only the site with the smaller counter is incremented (in the case of equality
both must be incremented). This requires sending the counters over the network, but it results in
the smallest residue we have seen so far.

Connection Limit. It is unclear whether connection limitation should be seen as a difficulty or an
advantage. So far we have ignored connection limitations. Under the push model, for example, we
have assumed that a site can become the recipient of more than one push in a single cycle, and in
the case of pull we have assumed that a site can service an unlimited number of requests. Since we
plan to run the rumor spreading algorithms frequently, realism dictates that we use a connection
limit. The connection limit affects the push and pull mechanism differently: pull gets significantly
worse, and, paradoxically, push gets significantly better.

      To see why push gets better, assume that the database is nearly quiescent, that is, only one
update is being spread, and that the connection limit is one. If two sites contact the same recipient
then one of the contacts is rejected. The recipient still gets the update, but with one less unit of
traffic. (We have chosen to measure traffic only in terms of updates sent. Some network activity
arises in attempting the rejected connection, but this is less' than that involved in transmitting
the update. We have, in essence, shortened a connection that was otherwise useless). How many
connections are rejected? Since an epidemic grows exponentially, we assume most of the traffic
occurs at the end when nearly everybody is infective and the probability of rejection is close to
e- 1 . So we would expect that push with connection limit one would behave like:

                                                                                    1

                                               A = 1- e-1'

[...]
```
