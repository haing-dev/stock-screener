# Second addendum to REFEREE_V1.5.md: the replay of the live screens (2026-12-25)

The fact put to me is right, and my note left it out. Checked in the repository copy: V04_REGISTRATION.md, A20 item
10, gives the figures; screens/data/verified.json gives the criteria of v_zla (fcfm high, dopm high, b01 low, c04q
low, size high; frozen 2026-12-22); the ranges of its field are the same, range for range, as those of rule ZLA in
tools/equity/verified/sectors.py, which is the desk's field. The same record stood in my own standing context. I did
not weigh it. Part 3 of the note gains an item 11: the proposal's section 0 named the replay without its figures,
and its sentence "No return of the desk's companies has been computed under any definition proposed below" is also
untrue for the list of v_zla: desk-field companies chosen on five forms of the engine, three of them forms of F2.

## 1. Paragraphs that change, each in full

20.10 What had been seen when this was written.
- The judgment pilot set plain figures of the 40 largest desk companies against the stock's return from 30 June to
  30 November 2026. The rank correlations were: net profit against market value +0.57; the price against its
  12-month high -0.44; the 12-month price change -0.76; price to sales -0.34; gross margin +0.15; size +0.06. A
  return on capital, in the pilot's own form and not the engine's, had +0.22.
- The replay of the live screens, seen at their first run on 2026-12-22. It covers the eight quarter-end lists from
  2024-12-31 to 2026-11-30, at equal weight, before costs, with the criteria as they stood that day. The lists
  returned: v_zla +61.8%, v_nyg +42.3%, v_kan +42.2%, v_rob +23.4%, the older recipe screen kan +14.8%. All
  companies of the screens' set returned +27.8% and SPY +27.3%. The screen v_zla picks inside the field of rule ZLA,
  which is this desk's own field. Its list held 7 to 9 companies. Its five criteria are forms of the engine: fcfm
  high, dopm high, b01 low, c04q low, size high. The screens' criteria had been fixed with these years in view. The
  record gives no return of the field itself over those lists. So it does not say how much of the +61.8% is the
  sector and how much is the choice inside it. The plan that named this desk as the first is of 2026-12-23.
- The reference book on WRDS, 2010 to 2025, whole market: book to price had the wrong sign.
- The counts of 20.11.
Not seen: any of the three composites set against a return.

20.12 Said plainly. The lists were not picked on those results. Every form of the engine went to the idea it
belongs to, at equal weight. The results seen speak for some forms and against others.
- For. Three of the seven forms of F2 are criteria of the screen v_zla, with the same direction: fcfm, b01 and
  c04q. Its list had done far better than all companies in the replay. The three are in F2 because they are quality
  forms, like the four others. Together they carry about 6 of the 100 points. The least plain of them is c04q. It is
  also the criterion that most of the screens share. It carries about 2 points.
- Left out. The two other criteria of v_zla, dopm and size, are recorded at weight zero (F4, F5). So is the
  screen's own match score (section 4). So are the growth forms and capital spending, which the screen v_kan uses.
- Against. The price against its high stayed in F3 with "high is good". The pilot's figure for it was -0.44, and
  the screens that use it ask for a low value. Book to price stayed in F1, though the reference book had it with
  the wrong sign.
The forms of screens/ver.py were written for these screens. So any composite made from them shares forms with a
screen. A neutral person bound by section 4 would have made the same lists.

21.9 What had been seen. Counts only: no figure of any company's stocks of goods, orders or deferred revenue. The
plan of 23 December named "stock-building against sales, order trends" for this desk. It was written with the
pilot's result and the replay of 20.10 known. Neither holds anything on stocks of goods or orders. The exact forms
and the two directions are fixed here. They are starting beliefs, not findings.

22.24 What had been seen when this was written. The judgment pilot of 23 December on the 40 largest desk companies,
30 June to 30 November 2026. The judges' return chances ran with the 12-month price change (+0.17 to +0.43) and
against the later return. Their four scores ran against the 12-month price change (-0.41 to -0.55); their link with
the return (+0.30 to +0.47) was about zero once the price change was taken out. Their business chances ranked what
happened (+0.33 to +0.51); the figures-only runs did about as well. Quotes were found in 544 of 544 cases. No judge
has run from a workflow. No decoy has been judged. The results listed in 20.10 had been seen as well. None of them
is a result of a judge. Three of the forms the screen v_zla uses (fcfm, b01, c04q) are among the six figures of the
pack's 'Other' line, which the pilot's packs already had.

Why 21.9 and 22.24 change at all: each is headed "what had been seen", and each was incomplete by the standard I
held the proposal to. No choice in section 21 or 22 rests on the replay.

The row for CHANGES.md, two phrases:
- under SEEN BEFORE, replace "the replay of the live screens over eight quarter-ends;" by "the replay of the live
  screens over the eight quarter-end lists from 2024-12-31 to 2026-11-30, seen 2026-12-22 (v_zla, 7 to 9 companies
  of the desk's own field chosen on fcfm, dopm, b01, c04q and size: +61.8%; v_nyg +42.3%, v_kan +42.2%, v_rob
  +23.4%, kan +14.8%; all companies of the screens' set +27.8%, SPY +27.3%);"
- under SAID PLAINLY, add "three of the seven forms of F2 are criteria of v_zla, with the same direction; its two
  other criteria and its match score are recorded at weight zero (20.12);"
- in the referee's cell, name REFEREE_V1.5_ADDENDUM_2.md beside the first addendum.

## 2. Do the answer to question 1 and M11 stand?

Both stand. What changes is what has to be said, not what was chosen.
- Where the forms of v_zla sit. fcfm, b01 and c04q are three of the seven forms of F2, with the screen's own
  directions. dopm is in F4 and size in F5, both recorded at weight zero. None is in F1 or F3. The screen's match
  score was already set to "recorded" by section 4.
- What a lead bent by +61.8% would have done: weight dopm and size, weight the match score, or give quality more
  than its third. None of that is in the proposal. What v_zla shares with the weighted signals is about 6 of 100
  points, and it shares it because quality forms are quality forms.
- Against the results seen: growth, size and capital spending are left at zero though the lists that use them did
  well; F3 keeps "high is good" though the screens that did well ask for the opposite.
- The one soft spot is c04q. A company's dilution can be called quality or a thing of its own. A neutral person
  would still put it under quality in a three-way split. I leave it, and 20.12 now names it. Moving it now, with the
  figures known to me too, would itself be a choice made on a result.
- The +61.8% is set against all companies, not against the field. No return of the field over those lists is on
  record. So the figure says little about choosing inside the desk, which is what F2 does.
- M11 stands, and its last clause widens: the registered text lists the replay's figures as well as the pilot's.
- Outside sections 20 to 22: the plan that made this field the first desk is dated a day after the replay was
  seen. That is section 2's matter. I do not reopen it. 20.10 now gives both dates.

## 3. Ruling and count

Unchanged: approved with corrections M1 to M16, read with both addenda. The running count stays 1. OPEN-F is still
closed before any live month, and no registered definition changes. The fact adds to what had been seen. It does
not add a change.
