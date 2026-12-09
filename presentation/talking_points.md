# Talking points: Dallas Clearance Project

Final presentation, Wednesday December 9, 2026, 7 PM. Deck: `presentation/Dallas_Clearance_Project.pptx` (14 slides). Site: `python -m http.server -d site 8000`, then open http://localhost:8000.

**Time:** each person speaks for 1 to 2 minutes, about 6 minutes in total, plus questions. Noel clicks through both the deck and the site (or hand the clicker to whoever is speaking), so every other speaker just says "Next."

Every number comes from `site/data/site.json`, the same file the deck reads.

**Rules for everyone:**
- Say "went with" or "tended to." Never say "caused."
- No names. Only totals.
- If you can't answer why, say: "The public data doesn't let us test that. It's on our list of things to track."

Lines in quotes are meant to be said out loud. **(Flip)** means show the slide for a few seconds without talking about it.

---

## Utsab: the intro (slides 1 to 3, about 1.5 minutes)

- **Slide 1:** "Dallas police once cleared nine in ten murders: 89.4% from 1965 to 1974. From 2015 to 2024, it was 53.9%. Over sixty years, that's 4,060 more murders reported than cleared."
- **Slide 2:** "The red is the share left uncleared. The worst year was 2018, at 39.9%."
- **Slide 3 (flip):** "The murder rate fell to 9.1 per 100,000 in 2014 and rose to 18.6 in 2023."
- "Ground rules: aggregate data only, no names, and every finding is an association, not a cause."

**If asked:** *"Does a year's clearance include older cases?"* Yes. The FBI count can include earlier murders, so that's why we also compare ten-year blocks.

**Handoff:** "David, what does the city's own data show?"

---

## David: the data, gaps and cleaning (slides 4 to 7, about 1.5 minutes)

- **Slide 4:** "From 2015 to 2024 the FBI counts 1,909 Dallas murders. The city's public data lists 984. That's 925 missing, and we document that gap rather than explain it away."
- **Slide 5:** "There are also three definitions of 'solved,' and 98 murders are labeled HOMICIDE instead of MURDER, so we search for both."
- **Slide 6:** "We fixed four problems that would have changed our numbers. The biggest: four agencies are named Dallas, so we filter on one agency ID."
- **Slide 7 (flip):** "186,519 raw rows go in and come out as 61 years. We used pandas, requests, SQLite, statsmodels and scikit-learn, with every version pinned."

**If asked:** *"Is the city hiding murders?"* We can't say that. The city says it filters rows for privacy and reclassifies some later. Matching the two sources case by case is our first further-research item.

**Handoff:** "Peter, what did outside data show?"

---

## Peter: What-If and tests (slides 8 to 10, about 1.5 minutes)

- **Slide 8:** "In years when DART ridership was lower, Dallas tended to have more murders: r = −0.56, p = 0.005, over 23 years. But it fades year over year, so it's mostly a long-term trend. It's an association, not a cause."
- **Slide 9 (flip):** "With a 60% minimum clearance every year, 195 more murders would have been cleared. That's arithmetic, not a forecast."
- **Slide 10:** "Our tests came back empty. Poverty went the wrong way, and 0 of 3 models beat always guessing 'solved.'"

**If asked:** *"So does more transit reduce crime?"* We can't say that. Something else could drive both, and DART serves 13 cities, not just Dallas.

**Handoff:** "Noel, so what should Dallas do?"

---

## Noel: closing with the answer, uses and questions (slides 11 to 14, about 1.5 minutes)

- **Slide 11:** "Based on the data, here is what we think could lower the homicide rate if Dallas tracked it. There are seven things: weapon and victim relationship, every FBI-counted homicide in one public file, one clearance date, detective staffing, victim demographics in aggregate, ridership by station, and consistent labels with 911 calls."
- "It's data, not a policy. Tracking these is how Dallas could find out what works."
- **Slides 12 to 13 (flip):** "Council, police, journalists and other cities can rerun all of it. Further research is on the site."
- **Slide 14:** "Five public sources, and no numbers typed by hand. Thank you, we're happy to take questions."

**If asked:** *"Why not just recommend hiring detectives?"* The data can't show that any one policy works. Staffing is on our list because it's the variable we most needed and couldn't get.

---

## Rehearsal at 4:30

| Order | Speaker | Slides | Time |
|---|---|---|---|
| 1 | Utsab | 1–3 (intro) | 1.5 min |
| 2 | David | 4–7 (the data) | 1.5 min |
| 3 | Peter | 8–10 (What-If and tests) | 1.5 min |
| 4 | Noel | 11–14 (answer, uses, questions) | 1.5 min |

- **Run 1:** time it. Anyone over 2 minutes cuts their **(Flip)** lines first.
- **Run 2:** full speed, handoffs included.
- **Questions:** practice two. Why the city and FBI counts differ goes to David. Why DART is only an association goes to Peter. Noel leads the question-and-answer period and passes questions to whoever owns that section.
- **Backups:** a PDF of the deck and screenshots of each site page, in case the laptop or Wi-Fi fails.
- If time is cut short, skip slides 3, 7, 9, 12 and 13. The story still holds.
