"""Text for the Recommendations and Use & Next Steps tabs."""

PITCH = "Five things Dallas could change. All of them are about what gets recorded — not what gets predicted."

CAVEAT = "We track whether cases got solved, not what caused them. These are data recommendations, not policing recommendations."

RECOMMENDATIONS = [
    {
        "title": "Add weapon type and victim–offender relationship to the public data",
        "found": "Our models couldn't beat a coin flip. Those two fields — weapon and relationship — are the strongest cold-case predictors nationally. Neither is in the public data.",
        "do": "Put both in the public incident feed.",
        "see": "Model tab",
    },
    {
        "title": "Show when and how each case was closed",
        "found": "The FBI clearance rate counts old cases and 'exceptional means' — not just this year's arrests. It's fuzzier than it looks.",
        "do": "Add closure date and closure type to the public feed, tied to the incident year.",
        "see": "Data Cleaning tab, Series tab",
    },
    {
        "title": "Publish detective headcount and caseload",
        "found": "Staffing probably drives clearance more than any economic factor — but there's no public data on it.",
        "do": "Publish annual detective headcount and cases per detective.",
        "see": "Methodology tab",
    },
]

# A separate section on the Recommendations tab: how Dallas could lower the homicide rate.
PITCH = "Five things Dallas could change. All of them are about what gets recorded — not what gets predicted."

CAVEAT = "We track whether cases got solved, not what caused them. These are data recommendations, not policing recommendations."

LOWER_RATE = [
    {
        "title": "Add weapon type and victim–offender relationship to the public data",
        "found": "Our models couldn't beat a coin flip. Those two fields — weapon and relationship — are the strongest cold-case predictors nationally. Neither is in the public data.",
        "do": "Put both in the public incident feed.",
        "see": "Model tab",
    },
    {
        "title": "Show when and how each case was closed",
        "found": "The FBI clearance rate counts old cases and 'exceptional means' — not just this year's arrests. It's fuzzier than it looks.",
        "do": "Add closure date and closure type to the public feed, tied to the incident year.",
        "see": "Data Cleaning tab, Series tab",
    },
    {
        "title": "Publish detective headcount and caseload",
        "found": "Staffing probably drives clearance more than any economic factor — but there's no public data on it.",
        "do": "Publish annual detective headcount and cases per detective.",
        "see": "Methodology tab",
    },
]

# A separate section on the Recommendations tab: how the city could lower the homicide rate.
LOWER_RATE_LOWER_RATE_PITCH = ("Based on the data, here is what we think could lower the homicide rate if Dallas "
         "tracked it or did it differently.")

LOWER_RATE_LOWER_RATE_CAVEAT = ("The path runs through solving more murders: research shows the certainty of being caught "
          "deters crime more than harsh punishment (National Institute of Justice). Our own data shows "
          "associations, not causes.")

LOWER_RATE = [
    {
        "title": "Publish every murder in the city's public feed",
        "found": "About half of the murders Dallas reports to the FBI never appear in the city's public "
                 "crime feed. Anyone outside the department is working from half the picture.",
        "do": "Publish every homicide the FBI counts, or a yearly table that reconciles the two counts.",
        "see": "Overview tab, Data Cleaning tab",
    },
    {
        "title": "Record weapon type and victim–offender relationship for every case",
        "found": "With only year, month and location, none of our three models beat simply guessing "
                 "\"solved\". Weapon and relationship are the strongest cold-case predictors nationally, "
                 "and they aren't available for every case.",
        "do": "Record both for every homicide, so likely cold cases can be flagged in the first days.",
        "see": "Model tab",
    },
    {
        "title": "Record when and how each case was closed",
        "found": "The FBI rate mixes old cases into new years and counts 'exceptional means' as solved. "
                 "2017's spike looks like a bulk closing of old cases, so it's hard to tell what's working.",
        "do": "Record the closure date and type for every case, and track the time from murder to clearance.",
        "see": "Series tab, Data Cleaning tab",
    },
    {
        "title": "Monitor detective workload",
        "found": "Clearance hit its record low in 2018, when the homicide unit was down to 14 detectives. "
                 "Staffing likely matters more than any economic factor we tested.",
        "do": "Track open cases per detective as they happen, and add help before caseloads reach the "
              "point where cases go cold.",
        "see": "Series tab",
    },
    {
        "title": "Aim detectives at the cases most likely to go cold",
        "found": "Our What-If shows that holding clearance at 62% every year would have solved about 260 "
                 "more murders.",
        "do": "Use the fields above to flag at-risk cases early, work those first, and report progress "
              "against a yearly clearance target.",
        "see": "What-If tab",
    },
    {
        "title": "Bring in independent analysts when the evidence runs short",
        "found": "Cases that stall for insufficient evidence are the ones that go cold. Our own review "
                 "caught problems an outside reader can spot: other cities named Dallas, impossible dates, "
                 "mismatched definitions of solved.",
        "do": "When a case stalls for insufficient evidence, have independent analysts review and clean "
              "its data and report their findings back to Dallas PD.",
        "see": "Data Cleaning tab",
    },
]

BRIEFING = [
    ("The hook", "Overview"),
    ("The evidence", "Series · Map · What-If · Model"),
    ("The honesty", "What We Can't Claim"),
    ("The handoff", "Recommendations"),
]

CANT_CLAIM = [
    "**We don't claim causes.** Everything on this site is an association. Nothing here "
    "shows that one thing causes another.",
    "**Our models lost.** None beat just guessing 'solved' every time. The feature "
    "importance chart shows what the model grabbed onto, not what actually drives a cold case.",
    "**The FBI clearance rate isn't what it sounds like.** It counts cases closed in a "
    "year — including years-old cases — and it counts 'exceptional means' as solved. "
    "It doesn't mean X% of that year's murders got solved.",
    "**Outside economic trends could be coincidence.** Home prices, income, and unemployment "
    "all trend over decades — so does clearance. Correlation doesn't always mean causation.",
]

CONFOUNDERS = [
    ("Detective staffing and budget",
     "No public yearly series exists for it. It probably moves with the economy and "
     "with clearance at the same time — which would explain a lot — but we can't test it."),
    ("Reporting rule changes",
     "The FBI switched from UCR to NIBRS and changed how exceptional clearances are "
     "counted during the same years we're analyzing."),
    ("Case mix",
     "The share of gang, domestic, and drug-related killings probably shifted over the "
     "years. None of our sources capture it for Dallas."),
    ("Time to close",
     "Recent cases have had less time to be solved. That alone makes later years look "
     "worse in the per-case Post data."),
]

CROSS_EXAM = [
    ("\"Your models lost to the baseline — the model is pointless.\"",
     "That's the finding. With only year and location, there's no signal. The fields "
     "that predict cold cases nationally — weapon type and victim-offender relationship — "
     "aren't in the public data. That's why recommendation one is to add them."),
    ("\"That could just be one lucky split.\"",
     "We ran 50 different splits and one that kept linked cases together. The models "
     "stayed 1–2 points below baseline on average."),
    ("\"Poverty can't raise clearance. Your result is wrong.\"",
     "We don't claim it does. It went the wrong direction from what we predicted, and "
     "we reported it as-is instead of tweaking the model until it fit the theory."),
    ("\"The city feed is just incomplete. Why does it matter?\"",
     "Because the public feed is what everyone outside the department sees. If half the "
     "murders aren't there, any outside analysis starts from a broken number. We document "
     "the gap — we're not guessing why it exists."),
    ("\"Why are you using Washington Post data — that's not official DPD data.\"",
     "The city's public feed has no case outcomes. The Post's database is the only "
     "public source with case-level disposition data for Dallas. We'd have used official "
     "records if they were public."),
    ("\"Half your 'missing' cases are justifiable homicides or reclassifications.\"",
     "That's one of four explanations we list. We can't verify any of them from public "
     "data alone — which is exactly why we recommend publishing a reconciliation table."),
    ("\"Your What-If assumes more clearances lowers crime.\"",
     "It doesn't. The slider shows how many additional cases would have been closed at "
     "a higher rate. It's arithmetic, not a causal model."),
]

USES = [
    ("Briefings", "Show the clearance trend over any date range, with partial and suspicious years flagged."),
    ("Data audits", "See exactly where the public sources disagree. Re-run after each new download."),
    ("Planning", "Use the What-If tab to show how many more cases a target clearance rate would have meant."),
    ("Teaching", "Every number is reproducible from public sources. Victims are never named."),
]

FURTHER_RESEARCH = [
    "Compare Dallas with Houston, San Antonio, and Fort Worth on the same FBI definition.",
    "Implement and analyze murder-to-clearance times.",
]
