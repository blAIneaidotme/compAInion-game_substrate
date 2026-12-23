# Incremental historical reconciliation protocol

Status: working method, not an architecture decision.

## Workflow
1. Pin source commit; inventory transcripts and paired raw archives, artifacts and code. Assign stable source IDs; record hashes, account, dates, coverage and gaps. Never count duplicate representations as separate conversations.
2. Establish chronology from transcript timestamps and raw metadata, not filename or export order. Distinguish creation date, message dates, referenced event dates and uncertain ordering. Overlapping conversations remain overlapping.
3. Group adjacent or thematically linked conversations within a bounded reading budget. Start with 2–5 ordinary transcripts; split oversized transcripts into contiguous message/line ranges. Adapt batch size to actual text volume and density, not count. Read every turn in scope; record exact ranges and incomplete reads. Do not substitute keyword search or summaries for full coverage.
4. For each batch, write a permanent findings record: source IDs, ranges, dates/confidence, chronological events, user intentions, explicit decisions, assistant proposals, implementation claims, verification evidence, contradictions, unresolved ideas, dependencies, and links to earlier batches. Cite source path plus line/message reference. Distinguish user statements from assistant claims. Preserve superseded ideas and rationale. Assign stable finding IDs. No silent resolution.
5. Commit batch record, source coverage updates, timeline additions and progress cursor together. Resume from progress and relevant prior findings, not the entire historical corpus. Cross-reference repeated ideas instead of copying them. Reopen original evidence when a conflict or ambiguity requires it.
6. After all transcripts are covered, consolidate timeline, idea register and decision evolution. Identify gaps, conflicting interpretations, and decisions requiring owner review. Audit coverage against pinned inventory.
7. Reconcile artifacts and code against the historical findings. Separate proposed, approved, implemented, offline-verified, live-verified, superseded and unknown. A chat claim is not implementation evidence. Preserve scope limits.
8. Draft README and PROJECT_STATUS only after coverage and artifact reconciliation; review with owner before canonical integration. README explains purpose and architecture; status records evidence, blockers and next authorized work.

## Batch record minimum
- Batch ID, baseline, source IDs and exact ranges; completion status.
- Earliest/latest dates and confidence; overlap and placement.
- Chronological findings with evidence pointers and stable IDs.
- Decisions/proposals/ideas/implementation claims classified separately.
- Contradictions, open questions, supersession candidates, follow-up sources.
- Next cursor and coverage update.

## Efficiency and integrity
Read primary Markdown once, check raw JSON for chronology and completeness; investigate raw-only content when relevant. Keep evidence pointers, not duplicated transcripts. Use small resumable commits. Never claim a batch complete if any range was truncated or unread. Newly added sources enter the register without silently changing the pinned baseline. No gameplay or governance authorization follows from reconciliation.

## Continuous execution and resumption
Once the owner authorizes reconciliation, execute successive batches in the same session without intermediate permission. After each committed checkpoint, provide a concise progress update and immediately continue with the next batch while execution capacity remains. Maximize reliable reading coverage per batch; do not impose an arbitrary small line limit. Stop only on completion, actual execution limits, or a blocker requiring owner intervention. On a new turn, a simple 'continue' resumes from PROGRESS.md without reauthorization. Report exact coverage and any limitations; never imply background execution after the session ends. Final canonical integration remains subject to owner review.

## Contextual episode and evolution-thread indexing
Reading batches are capacity/checkpoint units, not semantic units. Within every transcript identify meaningful context shifts (subject, goal, architectural question or decision), and record contiguous contextual episodes with stable IDs, source ranges, timestamps/confidence, subject, findings and transition rationale. Do not split merely because a batch ends: mark the episode open and resume it. Allow nested or overlapping topic tags when needed. When a topic returns, create a new chronological episode and link it to its prior evolution thread; distinguish explicit references from inferred relationships. Maintain reconciliation/synthesis/EVOLUTION_THREADS.md as a cross-source index of episode IDs, idea changes, decisions, contradictions and unresolved questions. TIMELINE.md preserves chronological episode order, while the thread index preserves conceptual evolution across accounts and conversations. Record uncertain boundaries provisionally and refine them without losing source coverage or stable IDs. Do not invent dates or force a single linear ordering for overlapping conversations. Backfill episode indexing for already reviewed ranges before claiming full reconciliation.
