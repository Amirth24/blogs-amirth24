---
title: "Teaching an agent to clear 1,201 emails without deleting one"
date: 2026-12-09
draft: false
tags: ["hermes", "agents", "automation", "email"]
description: "A scheduled agent cut my inbox from 1,201 messages to 83 without deleting one — the safety rules, the numbers, and what I got wrong first."
image: og/inbox-agent-that-doesnt-delete.png
---

My inbox had 1,201 messages in it. Not unread — just sitting there, because triage never wins against a queue that refills faster than you clear it. Gmail filters didn't help: they can sort by sender, but they can't answer "does this one need a decision from me?"

So I built an agent that runs at 9am, sorts mail into labels, archives what doesn't matter, and then writes me a briefing of the handful of things that do. It has archived over a thousand messages; the inbox is down to 83, every one of them deliberately kept.

Here's what made it work, and the four things I got wrong first.

<figure>
  <img src="/img/fig-3-before-after.svg" width="1040" height="250" loading="lazy" alt="Two horizontal bars comparing inbox size. Before: 1,201 messages fill the whole bar. After: 83 messages, a short segment about seven percent as long. A footnote reads: 0 deleted, read state untouched.">
  <figcaption>FIG. 3 — 1,201 down to 83. Nothing deleted, read state untouched.</figcaption>
</figure>

## Safety is a property of the tool layer, not the prompt

The first decision was the important one: **no deletes, no read/unread changes.** Archive means "remove the `INBOX` label" and nothing else.

"I'll tell the model not to delete" is not a safety property — it's a wish. So I removed the capability instead. The connector's delete, trash, batch-delete and label-delete tools are disabled at the account level, and the rules forbid the `UNREAD` label outright, so the agent cannot change what you've read. It physically cannot delete a message. When it reports "nothing deleted", that's checkable, not a promise.

The same reasoning applies to the audit trail: every group of archives is written to a log with counts and message IDs, and each group is re-queried afterwards to confirm zero remaining in the inbox. A run that says "archived 467" should be able to prove it, or the number is decoration.

<figure>
  <img src="/img/fig-2-keep-archive.svg" width="1040" height="400" loading="lazy" alt="Two columns. Left, stays in the inbox marked IMPORTANT: login and 2FA codes, money that needs action, real human mail, and deadlines. Right, archived to a label: newsletters and marketing to Newsletter, statements and receipts to personal-fin/statements, job alerts to Job-Alerts, vendor notifications to Tech/vendor. A footnote reads: ambiguous goes to a review bucket, never a guess.">
  <figcaption>FIG. 2 — The split the rules encode: anything a code or a decision depends on stays; the rest gets a label.</figcaption>
</figure>

## Cheap first, expensive almost never

Classification runs on metadata — sender, subject, date. A body read costs far more than an envelope match, so the agent reads a body only when the envelope isn't enough.

The caps are part of the design, not a limitation: 600 messages per run, 40 body reads, 25 batch calls, with a resume point saved between runs. On the big backlog pass it used **0 body reads** — 1,200+ messages classified from sender and subject alone, with 60-odd sender rules learned along the way.

The label map stays deliberately shallow: `Newsletter`, `Job-Alerts`, `Tech/<vendor>`, `personal-fin/<kind>`, `Personal`. A new vendor label is created only when nothing existing fits. A taxonomy that grows every run is unusable inside a month.

## Where it got it wrong

Three judgment calls and two delivery failures are worth writing down, because they're the ones that will recur:

- **Signup confirmations vs login codes.** Welcome emails and "confirm your email" links are marketing; they get archived. Login and 2FA codes are the exact opposite — they stay in the inbox with `IMPORTANT`, because a code is worthless anywhere else.
- **"Your credit report was accessed by…"** Genuinely ambiguous. It goes into a `review` bucket instead of a guess. Three runs later I still haven't decided — which is itself the answer: don't automate the call you haven't made yet.
- **A vendor notice saying a project will be deleted.** Archived on rules precedent (a dead 2023 import), and flagged as a judgment call in the log rather than silently filed. If that turns out to be wrong, it's findable instead of reconstructed from memory.

## The briefing was the hard part

The first version posted cleanup statistics into the channel: "426 archived, 13 label groups, 4 labels created". Nobody needs that at 9am. It reads like a log file because that's what it was.

The version that works answers one question — **what needs me today?** A date heading, then at most eight bullets, most urgent first: sender, subject, why it matters, and any deadline or amount stated in the mail. If nothing needs me, it posts one line saying so. Counts and label lists go to the audit trail, where an audit trail belongs.

## Two jobs, one file

The digest runs at 9am. A second job runs at 10am and opens a standup with the other agents. My first attempt assumed the 10am job would see the 9am job's output "injected as context". It doesn't work that way — jobs are separate sessions with separate context.

So the 9am job now writes `last-briefing.md` with `DATE:` on the first line, and the 10am job reads that file, checks the date is today or yesterday, and falls back to querying the mailbox itself if the file is stale. A file with an explicit freshness check beats an assumption about shared memory every time.

<figure>
  <img src="/img/fig-1-two-jobs.svg" width="1040" height="260" loading="lazy" alt="Timeline with three points on a horizontal line. 09:00 triage: sender and subject only, archive means removing the INBOX label. 09:05 one file: last-briefing.md, date checked before use. 10:00 standup: mail plus signals plus roll call, posted to #daily-standup.">
  <figcaption>FIG. 1 — Two jobs, one file. The 9am job leaves an artefact the 10am job can verify, instead of assuming shared context.</figcaption>
</figure>

Two more things bit me on delivery:

- **Check who is posting, not just whether it posted.** On Slack the hosted connector posted with a user-token identity, so the digests appeared under *my* name instead of the bot's. Bots should post as bots. I moved the feed to Discord, where the author is the bot. Read the author field on the first message, before anyone else sees the channel.
- **Rooms belong to a profile.** A team room in Bot Mode is registered in one profile's store. A scheduled job has to address `room:<id>@<profile>`; the bare room id fails from every other profile with `no live Group Chat with that id on this machine`. That message reads as "rooms are unreachable" and means "you asked the wrong profile".

## Why an agent and not a filter

A filter sorts senders. It can't decide that a vendor's "last warning before collection" matters and a newsletter doesn't, and it certainly can't write the briefing. The agent spends its tokens where the ambiguity actually is: sender rules most of the time, a body read when the envelope isn't enough, and a human decision — never a guess — when neither settles it.

1,201 to 83, with a log I can audit. I'll take it.

*If you want to run something like this yourself, the agent side is [Hermes Agent](https://hermes-agent.nousresearch.com) — it's what runs these scheduled jobs, and the setup that made it safe is the tool-level rule above, not a clever prompt.*
