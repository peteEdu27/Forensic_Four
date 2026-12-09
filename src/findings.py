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
    "Add weapon type and victim-offender relationship to the data, then re-run the models.",
]
