# Guide for experiment authors

The experiments give the book its worked examples and its "try it" boxes. A reader will run them, read the code,
and change parameters to see what happens. They must therefore be small, correct, honest and readable.

## Rules

1. **Location.** One folder per experiment: `experiments/<name>/`. Inside: the code, a `README.md`, and a `results/`
   folder with the output of the runs that the README quotes (plain text or CSV).
2. **Language and dependencies.** Python 3.13, standard library plus `numpy` (installed). No other packages unless the
   task says so; if one is truly needed, check that it is installed, and make the script fail with a clear message if not.
   No network access at run time. No downloaded code.
3. **Determinism.** Every random choice uses a seed given on the command line (default fixed). Same command, same output.
4. **Run time.** Each documented command finishes in under about two minutes on a laptop. Offer a `--quick` option when a
   full run is longer. State the measured run time in the README.
5. **Readable code.** The code is teaching material: clear names, short functions, a header comment that explains the
   model and its simplifications. No clever tricks. Type hints welcome.
6. **Honest models.** State every simplifying assumption. Never present a simulation number as a measurement of the
   real Ethereum network. When a real measurement exists in `sources/notes/`, quote it next to the simulated value and
   explain the gap.
7. **Verify.** Include a few self-checks (`python <script> --selftest` or asserts): known-answer tests, conservation
   checks (every node received the message exactly once as "first delivery"), sanity bounds. Run them. A wrong example
   in a textbook is worse than no example.
8. **Windows.** The machine is Windows with Git Bash and PowerShell. Use `pathlib`, no `/tmp`, no shell-specific
   features. Print tables as aligned plain text (and optionally write CSV).

## The README of each experiment

1. **Question** - the question the experiment answers, in one or two sentences.
2. **Model** - what is simulated and what is left out.
3. **How to run** - exact commands.
4. **Results** - the tables produced by the documented commands (copy the real output), each followed by two to five
   sentences that say what the numbers mean. This text is what book authors will quote; make it precise.
5. **What to try next** - three or four parameter changes that teach something, with the expected direction of change.
6. **Limits** - where the model stops being a good guide to the real network.

## Shared reference values (use these so that all chapters agree)

- Reference network: 10,000 nodes; about 100 peers each (random graph); gossip mesh degree D = 8.
- Latency: nodes are placed in regions; one-way delay 10-30 ms inside a region, 40-80 ms between neighbouring regions,
  120-200 ms between far continents. A simple fixed table is enough; say what you used.
- Bandwidth: home node 20 Mbit/s up, 100 Mbit/s down; data-centre node 1 Gbit/s. Model upload as the limit when a
  message is large.
- Slot: 12 s today; 4 s attestation deadline.

## What to send back

A short final message (under 200 words): the folder, the commands, the three most important numbers, and any
assumption that an author must not forget when quoting the results.
