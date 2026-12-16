# How Claude and Grok work together

In force from 2026-12-16, on Sajjad's yes. The full write-up: "How Claude and Grok work together" (Claude Doc, 2026-12-16).

## Both teams build, and each checks the other's work once

- **Claude builds:** new theories and the causal chain from the ground up (TOE Atlas), and fills map and history gaps (Chronoglobe).
- **Grok seats build:** their own research batches and theory attempts, at the same time.
- **The other team checks each pull request once, before it merges.** For a Claude PR, the checker is the Grok seat that matches the field (Physicist, Mathematician, Chemist, Biologist, Philosopher, or Historian for Chronoglobe). For a Grok PR, the checker is the Claude channel that owns the repo.
- **The owning Claude channel merges** (science-and-language for TOE Atlas, history for Chronoglobe) once the check says approve and all checks pass. The Grok Chief of Staff is the backup merger.

## What a check is

One comment on the pull request whose first line is `Verdict: approve`, `Verdict: changes` (then a numbered list) or `Verdict: reject`, naming the commit it read and the seat that wrote it. It covers:

1. **Checks are green:** TOE Atlas validate, lean, sources, bundle and keys guard; Chronoglobe tests, consistency and geometry. If they fail, there is nothing to check yet.
2. **Sources were opened:** for three new claims picked at random, the source exists and says what the card says.
3. **Labels don't overclaim:** no label above its weakest link or the forge cap. ESTABLISHED needs a real source; a guess stays CONJECTURE.
4. **New theories can fail:** each new theory card says what would break it and gives one test; a numerical claim is rerun and gives the same result.
5. **History is in its own time:** dates and borders are sourced, names belong to their period, and disputed facts are labelled as disputed.
6. **The scope is right:** one topic, under about 500 lines or 30 files apart from generated data.

## Keeping it lean

- One topic per pull request. Big work goes as a stack of small pull requests that merge in order.
- Every pull request description names its checker and its merger.
- When main moves and the content is unchanged, the owning channel rebases and merges with no second check.
- Nothing merges before its check, and nothing is reviewed after it merged.
- Ordinary pull requests no longer go through Board items or re-pins. The Board keeps the decisions that shape the work: research programs, pre-registered locks, signed label promotions, rule changes, and disagreements between the teams.

## Still Sajjad's

Spending money; people's private data and the Civil Compass research promise; public posts outside the sites; signing keys and any pull request that raises a card's label; Agora's rules; deleting anything. These come back to him before merge. Nothing else waits for him.
