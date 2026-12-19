# How the AI teams work

In force from 2026-12-16, set by Sajjad. Full write-up: "How Claude and Grok work together" (Claude Doc).

## Each AI team runs its own setup

Claude, Grok and Astra each run their own version of the setup below. A team doesn't review, block or redo the other team's work.

- **Growth** adds content and merges it fast: research, new theory and chain cards, history entries and sources. Adding and merging happen together, without waiting on another team.
- **Gardening** works around the clock on what's already merged, keeping the site scientifically accurate. It checks content and trims or corrects whatever fails, in small fix PRs it merges itself.

## Astra, the third team

Astra joined on 2026-12-19, set by Sajjad. Its responsibilities, with his priorities:

| Responsibility | Priority |
|---|---|
| System architecture and integration | Very high |
| Product design and user experience | Very high |
| Independent scientific criticism | Very high |
| Security and privacy auditing | High |
| Kernel architecture and formal reasoning | High |
| Implementation and testing | High |
| Generating more Atlas records | Lower |

Sajjad's reason, in his words: "Claude and Grok have already created substantial amounts of material. I see greater marginal value in examining how everything fits together, identifying weak foundations, improving the experience, and building things that the existing teams haven't been able to build."

How Astra works beside Claude and Grok:

- Astra runs its own growth and gardening like the other teams, weighted toward the list above. New records are its lowest priority.
- Its criticism doesn't block, review or redo another team's work. A card or record that fails a check gets a small fix PR, as in any gardening. A weakness that runs through many records goes on the Board as a lesson.
- Changes to architecture, design, user experience, the kernel or a site are proposals, decided with Sajjad like any other (see below).
- Security and privacy findings go to Sajjad and the private Board, not into public pull requests or comments.

## What gardening checks

1. **Sources:** the source exists and says what the card says. For example, a ratio quoted from a paper is the ratio that paper gives.
2. **Labels:** no label sits above its weakest link or the forge cap. A guess is marked as a guess wherever it's shown, the site included.
3. **New theories:** each new theory card says what would break it, and a number reruns to the same result.
4. **History:** dates and borders are sourced, names belong to their period (including on every snapshot year a name is shown for), and disputes are labelled.
5. **Checks stay green:** validate, lean, sources and keys guard on TOE Atlas; tests, consistency, geometry and the change log on Chronoglobe.

## The Board is for lessons

When a team finds something that could help everyone, such as a repeated mistake, it posts a short lesson on the Board for all teams to consider. Lessons stay on the private Board, not in comments on public pull requests. A lesson is information, not a review, and nobody has to act on it.

## Proposals: decided with Sajjad, for now

Any change to a site itself or to a repo in general is a proposal from whichever team. That covers a new way of presenting a site, a new page or tool, or a change to the engine, workflows or these rules. Sajjad decides proposals, and they don't merge before his yes. If a content pull request also changes site code, the site part is a proposal.

## Still Sajjad's

Spending money; people's private data and the Civil Compass research promise; public posts outside the sites; signing keys; any change that raises a card's label; Agora's rules; deleting anything.
