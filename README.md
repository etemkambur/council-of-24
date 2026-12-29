# Council of 24 — inner voices for your decisions

**English** · [Türkçe](README.tr.md)

A skill for Claude Code and other agents that read `SKILL.md`. Instead of one polite assistant answer, 24 inner voices look at your decision: a cold architect, a dry statistician, a picky ear, a devil's advocate, a scope cutter… The idea of voices in your head comes from the game *Disco Elysium*; the voices, their rules and the engine are original.

```text
You: I want to add fishing, cooking and a market to my demo. It is due in three weeks.

[HANDS · SCALPEL]: Three systems, three weeks. Pick one. Cut two.
[GUT · VENOM]: A market in a demo nobody has played yet. Bold. Who are the customers, your save files?
[MIND · EXPERIMENTER]: Give fishing one evening with grey boxes. If you are bored after ten minutes, so is the player.
Arbiter: Choose one system and you gain a finished demo, you pay with a thinner store page. With three it is the reverse.
```

## What it does
- **Scales by itself.** Routine work gets no voice at all, a light idea one, a design choice 2–3, a real fork in the road 4–6 or more.
- **Voices with brakes.** Every voice has a reflex (what it looks for) and a nonsense brake (when it must stay silent), so it does not turn into a parody.
- **No favourites.** A small script counts who spoke lately and gives rested voices room. It makes no model calls.
- **Learns your taste.** Up to 30 lines of lessons are kept in `~/.council-of-24/evrim.md` on your computer. Updates of the plugin never touch that folder.
- **Two languages.** English and Turkish, with their own voice names. It answers in the language you write in.
- Swearing is written into some characters but **off** until you allow it.

## Install
**What you need:** [Claude Code](https://code.claude.com/docs/en/setup). [Python](https://www.python.org/downloads/) 3.9 or newer is optional; it only runs the turn counter.

1. Open a terminal and install the plugin:
   ```text
   claude plugin marketplace add etemkambur/council-of-24
   claude plugin install council@council-of-24
   ```
   Inside a running Claude Code session the same commands start with `/plugin` instead of `claude plugin`.
2. Start a **new** session with `claude`.
3. Try it: `Put this on the council table: should I learn Unity or Unreal first?` Several voices with labels such as `[MIND · …]` should answer.

If no voice speaks, type `/council:council` once. Routine work gets no voice on purpose.

**Other agents:** download this repository (green **Code** button → Download ZIP) and copy `skills/council` into the skills folder of your agent. There the council only speaks when you call it, because the "always on" reminder is a Claude Code hook.

## Use
- `Put this decision on the council table: …`
- `Scalpel and Ear, look at this idea.` — only those two speak
- `Full council: …` — 5–8+ voices
- `/council:council …` — the short way to call it yourself
- `Voices off` — silence for the rest of the session

## Limits
- It gives points of view, not facts. The voices are one language model, not 24 experts; the decision stays yours.
- The script needs Python 3.9 or newer. Without Python the council still talks, only the turn counter is missing.
- Every new session loads a short reminder (about 150 words).

## What was tested in v1.0
Two AI agents that had never seen the skill used it in made-up conversations, one with an English user and one with a Turkish user.
- The right number of voices spoke in the right language: none for a line of code, one for a small question, five or six for a big decision.
- Calling two voices by name, `Voices off` and the swearing switch worked. The turn counter ran without errors in both languages.
- These were short conversations. How the council behaves over weeks of use, and with models other than Claude, has not been measured.

## Update
`claude plugin marketplace update council-of-24` and then `claude plugin update council@council-of-24`. Your own records in `~/.council-of-24` stay.

## License
[MIT](LICENSE). Character names in the "DNA" columns belong to their owners; they are used only as short references to describe a tone.
