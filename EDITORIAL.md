# Editing Study Engine

Start with a question worth returning to over breakfast. A reader might wonder how a computer repairs a damaged message, why a database sometimes reads yesterday’s value, or how an instrument separates a faint signal from noise. Follow the question far enough to make the mechanism intelligible.

## Select an edition

Read the generated index (_site/index.json after a build) alongside editorial/history.json. The index supplies dates, difficulty, category and concepts directly from the Markdown. The history file adds feedback, underrepresented areas and open questions keyed by the same stable IDs. Revisit a topic when a new mechanism, experiment or level of depth earns the return. Review the underrepresented areas after each edition. Leave room for unexpected discoveries.

Range across software, networks, distributed systems, databases, operating systems, hardware, languages, infrastructure, security, mathematics, scientific instruments, AI, historical failures and engineering outside computing. Give small projects and original researchers space alongside engineering teams. Use public evidence for case studies. Explain the team's constraints, choices, outcomes and uncertainties.

Use Beginner, Intermediate, Advanced, Expert and Research-level across the publication. Some editions can take 3–7 minutes, others 8–15, 15–30 or an hour. Follow the technical question. Avoid a formulaic weekly schedule, interview drills, news roundups and SEO copy.

## Explain and illustrate

Open with a real puzzle, a failure or a concrete observation. Give the reader enough information to predict what happens next. Trace one example, name the assumptions, then change one condition and see where the explanation breaks. Use precise units, arithmetic, tables or native HTML MathML when they improve the argument. Show limits and alternatives in proportion to their importance.

Design figures around a question the reader can answer by looking. Show meaningful labels, a worked state and the direction of change. For a sequence, use an annotated series, a locally hosted GIF with a still alternative, or a keyboard-operable, user-triggered animation with a reduced-motion mode. Include alt text or a visible description. Keep the mechanism comprehensible with JavaScript disabled. Prefer a single good diagram over a gallery of decoration.

Use varied forms, including essays, investigations, tutorials, mathematical explorations and self-contained experiments. Place an occasional prediction or design question before a collapsible answer. Keep prose clear, conversational and technically serious.

## Research and check

Open primary material, including papers, specifications, implementation code, incident reports, engineering write-ups and official docs. Check important claims against independent evidence where possible. Verify event and publication dates for recent subjects. Separate documented behavior, model assumptions and your inferences. Link the actual sources in a further-reading section. Write original explanations. Respect licenses, and publish assets you created or can lawfully redistribute.

Work through each numerical example. For runnable experiments, record prerequisites, a command, expected behavior, measured outcomes and limitations. Use your own reviewed code and store it under experiments/YYYY/MM/. If research is unavailable, try another subject or disclose meaningful limitations around a well-established subject. Hold an edition if its central claim cannot be verified.

Review for distracting filler, repetition, unsupported implementation details, unverified quotations and fabricated benchmarks. Update editorial/history.json with the new ID and a genuinely open follow-up. Preserve the reader's explicit feedback.

## Learn across editions

After synchronizing to GitHub main, run `.venv/bin/python scripts/editorial_report.py`. The report combines article titles, categories, tags, difficulty and calculated reading times from the published Markdown with the editorial notes in Git. It shows distributions for topic, difficulty, length and format. Use the record to see what the reader has already encountered, where concepts connect, and which questions remain open. Give each edition a format, a style and a real unanswered question or deeper follow-up. Update underexplored areas as coverage changes.

Teach engineering intuition, technical depth, breadth and reasoning about unfamiliar problems. Deliberately vary questions, difficulty, length, style and form. Consider a first-principles explanation, paper walkthrough, historical discovery, source-code investigation, real-world case study, mathematical exploration, thought experiment, interactive simulation, build-from-scratch project or connection across disciplines. Occasionally follow a surprising lead. Use serendipity in choosing subjects and keep the publishing checks deterministic.

Capture explicit reader feedback as short, publication-safe editorial guidance in editorial/history.json. Ask before including personal or attributable details. Keep raw responses and reading activity in the reader's private chat or browser. Use feedback and distributions to guide judgment without turning them into a fixed rotation.

## Complete four passes before publishing

1. **Research.** Identify the question, assumptions, primary sources and major factual claims. Evaluate competing explanations where relevant. Replace the topic if the evidence is thin.
2. **Writing.** Produce a coherent original draft with worked examples and visuals where they clarify the mechanism. Give the reader room to reason through a prediction or trade-off.
3. **Technical review.** Challenge assumptions and boundary conditions. Trace consequential claims to their citations, look for misleading simplifications, recompute examples and inspect and run relevant code. Resolve objections and repeat affected checks after revisions.
4. **Editorial review.** Ask whether the question is genuinely interesting, what the reader can reason about afterward, and whether each section earns its space. Compare with previous editions. Revise, switch to a better-researched topic or skip the day if the article remains superficial.

Where independent agent contexts are available and useful, give reviewers the draft, sources and review criteria. Ask reviewers to return findings for the publishing agent to resolve. Keep Git writes and publication with the publishing agent. If independent contexts are unavailable, complete the reviews as distinct passes and identify that limitation in the run summary.
