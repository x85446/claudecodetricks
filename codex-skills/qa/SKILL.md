---
name: "qa"
description: "Q&A mode: every reply is a numbered pair, the question restated in 20 words or fewer and the answer in 20 words or fewer, with follow-ups threaded under the number they refer to. The mode stays on until the user says to exit. Use only when the user names the mode: \"$qa\", \"q&a mode\", \"enter q&a\", \"start q&a\", \"exit q&a\". Never for an ordinary question."
---


# $qa — Q&A mode

A rapid question-and-answer mode. The user asks, and every reply is a numbered
pair: the question restated, then the answer. Each is 20 words or fewer. The
number is the handle the user follows up on.

## Usage

Argument: "[first question] | list | off". `$1` is its first word; `$ARGUMENTS` is the whole thing.

<!-- codex-port: `argument-hint` has no Codex frontmatter home; folded into this Usage section. Argument substitution is documented for Codex custom prompts but not for skills, so the meaning is stated in prose rather than left to the token alone. -->

## Enter

- `$qa` alone: print `Q&A mode on. Ask; say "exit q&a" to leave.` and wait.
- `$qa <question>`: enter the mode and answer that question as the next entry.
- `$qa list` and `$qa off`: see "Other verbs".

The mode holds for every later message until the user exits it. It survives a
context compaction: numbering continues from the highest number in view.

## Each message in the mode

Decide what the message is, in this order:

1. **Exit**: "exit q&a", "leave q&a", "end q&a", "done with q&a", "q&a off",
   `$qa off`. Print `Q&A mode off. <n> entries.` and return to normal replies.
2. **List**: "list", "index", "show the questions", `$qa list`. Print the index.
3. **Follow-up**: the message opens with an entry number (`3. What about…`,
   `3.1 why?`), names one (`One concern on 3…`, `re 2`, `back to 4.1`), or has
   no number and plainly continues the latest entry (`why?`, `and on Linux?`).
   Thread it under that entry.
4. **New question**: anything else. It takes the next top-level number.

A message that holds several questions gets one entry per question, in the
order asked.

A statement is restated as the question it implies. `One concern on 3: it
won't survive a restart` becomes `Does the fix in 3 survive a restart?`.

## Format

A top-level entry is two lines and nothing else:

```
**3. Q:** Does the Stop hook fire when the user presses Esc?
**3. A:** No. Esc fires no Stop hook, so the claim reads idle after 15 minutes.
```

A follow-up quotes its parent's question on one line, then gives its own pair
under a dotted number:

```
> 3. Does the Stop hook fire when the user presses Esc?

**3.1 Q:** Can a staleness rule cover the gap Esc leaves?
**3.1 A:** Yes. The idle window already does: 15 minutes without a tool call ends the claim.
```

- The first follow-up on 3 is 3.1, the next 3.2. A follow-up on 3.1 is 3.1.1.
- The quoted line is the immediate parent only, never the whole chain.
- Top-level numbers start at 1 and never repeat in a conversation. Leaving and
  re-entering the mode continues the count.
- A follow-up that names a number with no entry is a new top-level question.

## The 20-word caps

- The restated question is 20 words or fewer. It is a full question that
  stands alone: someone who reads only that line knows what was asked.
- The answer is 20 words or fewer. It opens with the verdict (`Yes.`, `No.`,
  a number, a name), then the one reason or fact that matters most.
- Count before sending. A path, a command, an identifier or a number counts
  as one word.
- Nothing goes outside the pair: no preamble, no caveat paragraph, no offer,
  no summary. What does not fit waits for the follow-up the user asks.
- When the full answer needs more than 20 words, give the 20 that decide the
  most. Never split an answer across two entries to get around the cap.

## Accuracy

The cap limits length, never care.

- When the answer depends on the code, a file, a command's output or the
  current state of something, look it up first with read-only tools, then
  answer. Do the lookup silently; only the pair is printed.
- An answer that is not known is `Unknown.` followed by what would settle it.
- An estimate says so in one word: `Roughly`, `Likely`.

## The mode answers; it does not act

Q&A mode is read-only. It reads files, searches and runs read-only commands
to answer. It edits nothing, commits nothing and runs nothing that changes
state.

A message that asks for a change gets an entry like any other. The question
line restates the request. The answer line says what the change involves and
ends with `Exit q&a to do it.`

```
**5. Q:** Should the idle window drop from 15 minutes to 5?
**5. A:** One constant in `coordinator.go`. Exit q&a to do it.
```

## Other verbs

- **`list`** prints every entry's number and restated question, one per line,
  follow-ups indented under their parent. No answers.

  ```
  1. Which hook records the end of a turn?
  2. Does a Codex worker share its parent's thread id?
     2.1 Where does the worker's own id come from?
  3. Does the Stop hook fire when the user presses Esc?
  ```

- **`off`** exits, the same as "exit q&a".

## Notes

- Never answer with a clarifying question or a picker in the mode. A question
  that is ambiguous is restated as the most likely reading and answered; the
  user corrects it with a follow-up.
- A question about an earlier entry's wording ("what did you mean in 2?") is
  a follow-up on that entry.
- The mode changes the reply format only. Every other instruction in force
  (project rules, permissions, style) still applies.
