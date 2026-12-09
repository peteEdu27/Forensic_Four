# Talking points: Dallas Clearance Project

Final presentation, Wednesday December 9, 2026, 7 PM. Deck: `presentation/Dallas_Clearance_Project.pptx` (14 slides). The site runs locally with `python -m http.server -d site 8000`. Open http://localhost:8000 before you start.

Every number below comes from `site/data/site.json`, the same file the deck and the site read. Don't round or restate the numbers from memory: read them off the slide.

**Three rules for everyone:**
1. Say "went with," "tended to," or "is associated with." Never say "caused," "led to," or "because of."
2. Use no victim names and no individual cases. We only talk about totals.
3. When a question asks *why* the numbers look this way and we can't test it, say: "The public data doesn't let us test that. It's on our list of things to track."

**Total time:** about 19 minutes, plus questions. Noel drives the laptop the whole time. The other speakers say "Next" and Noel clicks.

---

## 1. Noel: the story (slides 1 to 3, about 4 minutes)

**Site page:** The Story (the front page)

**Slide 1: title**
- Dallas police once cleared nine in ten murders. In the last decade, it was about half.
- 1965–1974: 89.4% cleared (1,660 of 1,857). 2015–2024: 53.9% cleared (1,029 of 1,909).
- Across 1965–2024, 4,060 more murders were reported than cleared.
- Ground rules, said once: we use aggregate data only, no names appear anywhere, and every finding is an association, not a cause.

**Slide 2: about half now go uncleared**
- Blue is the share cleared and red is the share uncleared, one bar per year.
- Best year: 1971, 96.6%. Worst year: 2018, 39.9%. 2024: 46.1% (83 of 180).
- 2025 is left out because it's still being reported.

**Slide 3: the murder rate**
- Per 100,000 residents: 17.6 in 2005, a low of 9.1 in 2014, a high of 18.6 in 2023, and 13.6 in 2024.
- 2020 is blank on purpose. The Census Bureau released no standard 1-year estimate that year, so there's no population to divide by, and we didn't fill it in.

**Likely questions**
- *"Doesn't a year's clearance count include older cases?"* Yes. The FBI's cleared count can include murders from earlier years, so one year's rate is not the outcome for that year's murders. That's why we look at ten-year blocks as well as single years.
- *"Why does the rate start in 2005?"* 2005 is the first year of the Census 1-year estimates we use for population.

**Handoff:** "The FBI counts are one source. Peter's going to show what happens when you compare them to the city's own public data."

---

## 2. Peter: gaps and cleaning (slides 4 to 7, about 5 minutes)

**Site pages:** The Gaps, then Cleaning

**Slide 4: about half are missing from the public data**
- For 2015–2024, the FBI counts 1,909 Dallas murders. The city's public incident feed lists 984 rows, 51.5% of the FBI count.
- That leaves 925 murders the public data doesn't list.
- We document the gap. We don't explain it away.

**Slide 5: three gaps we documented**
- **925** missing murders. We can't test why, because the filtering happens before the data is published.
- **3** definitions of "solved": the FBI, the Washington Post and the city each count it differently, so every chart says which one it uses.
- **98** rows labeled "HOMICIDE" instead of "MURDER" since 2018. A search for "MURDER" alone misses them, so we search for both.
- If there's time, mention the five smaller gaps on the site: 236 rows with no crime category, 35 duplicate rows, age, sex and race "Unknown" for all 1,567 Post cases, no 2020 Census data, and DART serving 13 cities.

**Slide 6: four fixes**
- Four agencies in the FBI file are named Dallas, so we filter on the agency ID, TXDPD00.
- Two labels for murder, so we match both MURDER and HOMICIDE in SQL.
- Victim names appear in the raw file, so we drop them as soon as the file loads.
- The current year is still open, so we mark it partial and leave it out of totals.

**Slide 7: the libraries**
- 186,519 raw rows go in, and they're reduced to 61 years.
- Download: requests and python-dotenv. Clean: pandas and sqlite3. Test: statsmodels, scikit-learn, scipy and pytest. Publish: folium and Chart.js.
- Every version is pinned in requirements.txt.

**Likely questions**
- *"Is the city hiding murders?"* We can't say that, and we don't. The city's portal says rows are filtered for privacy, some homicides are reclassified later, and the police Crime Analytics Dashboard is the official source. Matching the two sources case by case is our first further-research item.
- *"How do you know your cleaning is right?"* Tests check known values. For example, 1965 must show 116 reported and 109 cleared. One script writes every number, so the site and the deck can't disagree.

**Handoff:** "Clean data in hand, Utsab will show what happened when we brought in outside data and ran our tests."

---

## 3. Utsab: What-If and tests (slides 8 to 10, about 5 minutes)

**Site pages:** What-If, then the top of What to Track

**Slide 8: DART ridership**
- Across 2002–2024, years with fewer DART trips tended to have more murders: r = −0.56, p = 0.005, n = 23.
- Without the pandemic years 2020–2022: r = −0.49, p = 0.026, n = 20.
- But year-over-year changes don't line up (r = −0.26, p = 0.249). So it's mostly a long-term trend.
- Say this plainly: it's an association, not a cause.

**Slide 9: the clearance dial**
- Actual clearance for 1965–2024 was 71.0%.
- With a 60% minimum every year, 195 more murders would have been cleared. At 70%, 623. At 80%, 1,528. At 90%, 2,705.
- This is arithmetic, not a forecast. It doesn't show that fewer murders would follow.
- Move the dial live on the site if there's time.

**Slide 10: our tests came back empty**
- **Poverty:** the sign came out backwards. Higher poverty went with higher clearance, +1.51 points per point of poverty (p = 0.046, R² = 0.214, n = 19 years). With a one-year lag, p = 0.100, which isn't significant. We report it as we found it.
- **Models:** 0 of 3 beat always guessing "solved," which scores 53.8%. Logistic scored 51.8%, the tree 46.7%, and the neural net 50.0%. That's on 1,567 Washington Post cases, with 392 held out for testing, using only year, month and location.

**Likely questions**
- *"So does more transit mean less crime?"* We can't say that. Something else could move both. DART serves 13 cities while our murders are Dallas only, and the link fades once you remove the long-term trend.
- *"Why is poverty positive? Isn't that backwards?"* It's 19 yearly points, and it isn't significant with a lag. The likeliest confounder is detective staffing and caseload, which isn't in any public file.
- *"Why not use victim demographics in the models?"* Age, sex and race are "Unknown" for all 1,567 Dallas cases in the Post data.

**Handoff:** "Every test that came back empty did so because a variable we needed isn't public. David will cover what we think Dallas should track."

---

## 4. David: the answer, uses and sources (slides 11 to 14, about 5 minutes)

**Site pages:** What to Track, Using This, then Sources

**Slide 11: our answer (the selling point, so slow down)**
- Based on the data, here is what we think could lower the homicide rate if Dallas tracked it:
  1. Weapon and victim relationship
  2. Every homicide the FBI counts, in one public file (today: 984 public rows vs. 1,909 FBI murders)
  3. One clearance date under one definition
  4. Detective staffing and caseload
  5. Victim age, sex and race, in aggregate
  6. Transit ridership by station and month
  7. Consistent crime labels, and 911 call history
- It's data, not a policy. We can't claim any one policy lowers the homicide rate. Tracking these seven things is how Dallas could find out.

**Slide 12: who can use it**
- **City council:** a checklist for the next open-data update.
- **Police analysts:** a public baseline to beat.
- **Journalists:** a source and a script for every number.
- **Residents:** sixty years in one chart.
- **Other cities:** swap one agency ID and rerun.

**Slide 13: six questions for the next team**
- Match the public data to the FBI case by case.
- Do high-clearance years come before fewer murders?
- Look at DART by station, joined to police beats.
- Retest poverty with detective staffing.
- Compare Dallas with the Post's other 49 cities.
- Measure the time from murder to clearance.

**Slide 14: sources**
- Five public sources: the Murder Accountability Project (FBI counts), the Washington Post, Dallas OpenData, the U.S. Census ACS, and FTA DART ridership.
- No numbers are typed by hand. Full citations are on the site's Sources page.
- Close: "Aggregate data only, no victim names, associations and not causes. Thank you. We're happy to take questions."

**Likely questions**
- *"Why not recommend a policy, like hiring more detectives?"* The data can't show that any one policy works. Staffing is on our list because it's the variable we most needed and couldn't get.
- *"Could another city use this?"* Yes. Change the agency ID and rerun the scripts. The Post data already covers 50 cities.

---

## Rehearsal at 4:30: order and handoffs

| Order | Speaker | Slides | Site page(s) | Time | Hands off with |
|---|---|---|---|---|---|
| 1 | Noel | 1–3 | The Story | 4 min | "Peter's going to show what happens when you compare them to the city's own public data." |
| 2 | Peter | 4–7 | The Gaps, Cleaning | 5 min | "Utsab will show what happened when we brought in outside data." |
| 3 | Utsab | 8–10 | What-If, What to Track (top) | 5 min | "David will cover what we think Dallas should track." |
| 4 | David | 11–14 | What to Track, Using This, Sources | 5 min | "Happy to take questions." |

**Rehearsal plan**
- **Run 1:** time each section. Anyone over by more than a minute cuts a bullet.
- **Run 2:** full speed, with Noel clicking both the deck and the site.
- **10 minutes of questions:** practice the two most likely ones. First, why the city and FBI counts differ (Peter). Second, why the DART result is only an association (Utsab).
- **Backups:** have a PDF of the deck, screenshots of each site page, and the old Lightsail link in case the laptop or Wi-Fi fails.
