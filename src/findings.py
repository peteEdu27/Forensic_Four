"""Text for the Recommendations and Use & Next Steps tabs.

Plain data, no streamlit import. Every recommendation points to the evidence
on this site that motivates it. All claims are associations, not causes.
"""

PITCH = ("Based on the data, here is what we think could help lower the homicide rate "
         "if Dallas tracked it, or did it differently.")

CAVEAT = ("Our data measures clearance: whether a murder was solved. It does not measure "
          "whether a policy prevents murders. So our recommendations are mostly about "
          "what to record and publish. Tracking these things would let Dallas test which "
          "efforts are linked to fewer homicides and more solved cases. Everything here "
          "is an association in public, aggregate data, not proof of a cause.")

# title, what we found (evidence), what we suggest, where to see it on this site
RECOMMENDATIONS = [
    {
        "title": "Record the weapon and the victim–offender relationship",
        "found": "None of our three models beat the simple baseline at predicting which "
                 "Dallas cases went unsolved (best 0.518 vs 0.538). The Washington Post's "
                 "Dallas file has neither the weapon nor the relationship. National "
                 "research says those two matter most.",
        "do": "Publish both fields, in aggregate form, in the public incident feed. Then "
              "Dallas could see which kinds of cases go cold and send investigators "
              "to them early.",
        "see": "Model tab",
    },
    {
        "title": "Reconcile the city feed with the FBI counts every year",
        "found": "The city's public incident feed lists far fewer murders than Dallas "
                 "reports to the FBI for the same years. We documented this gap. We did "
                 "not explain it away.",
        "do": "Publish a yearly table that matches the two counts and labels every "
              "difference, such as reclassified cases, justifiable homicides or late "
              "entries. Trends can't be judged on counts that don't agree.",
        "see": "Data Cleaning tab",
    },
    {
        "title": "Publish how and when each case was closed",
        "found": "The FBI counts a clearance in the year it happens, even for older "
                 "murders. It also counts \"exceptional means\" as cleared. On the same "
                 "Post cases, the solved share changes a lot depending on which rule is used.",
        "do": "Add the closure date and the closure type (arrest or exceptional) to the "
              "feed, linked to the year of the incident. Then a cohort clearance rate, "
              "meaning the share of one year's murders that are eventually solved, can be "
              "measured honestly.",
        "see": "Data Cleaning tab, Series tab",
    },
    {
        "title": "Track investigative resources next to the outcomes",
        "found": "Our poverty test came out positive, the opposite of what we predicted. "
                 "Detective staffing and budget were the first confounder we named, but "
                 "there is no public yearly series for them.",
        "do": "Publish yearly homicide detective headcount and caseload per detective. "
              "That's the variable most likely to explain changes in clearance, and the "
              "one the department can actually change.",
        "see": "Methodology tab",
    },
    {
        "title": "Look at outside conditions, carefully",
        "found": "On the What-If tab, Dallas clearance is plotted against home prices and "
                 "county unemployment from FRED. Any link with yearly city-wide numbers "
                 "is weak evidence on its own.",
        "do": "Pair police data with economic, transit and housing data at the beat "
              "level, not the city level. That would show where conditions and outcomes "
              "move together.",
        "see": "What-If tab",
    },
]

BRIEFING = [
    ("The hook", "Overview"),
    ("The evidence", "Series · Map · What-If · Model"),
    ("The honesty", "What We Can't Claim"),
    ("The handoff", "Recommendations · Use & Next Steps"),
]

CANT_CLAIM = [
    "**No causes.** Every link on this site is an association in yearly or per-case "
    "public data. None of it shows that one thing causes another.",
    "**Our model lost.** None of our three models predicted unsolved cases better than "
    "always guessing \"solved.\" The importance chart shows what the tree leaned on, "
    "not what makes a case go cold.",
    "**Poverty came out backwards.** We predicted that higher poverty goes with lower "
    "clearance. The data showed the opposite (p = 0.046, 19 years), and the result was "
    "not significant with last year's poverty (p = 0.100). We report it as we found it.",
    "**The FBI's \"cleared\" isn't one year's cases.** It counts clearances in the year "
    "they happen, including older murders, and it includes exceptional means. So a "
    "year's rate is not the share of that year's murders that were solved.",
    "**We don't know why the city feed and the FBI disagree.** We list possible "
    "explanations on the Data Cleaning tab and don't pick one.",
    "**Outside factors are city-wide trends.** Home prices and unemployment move over "
    "the decades, and so does clearance. A strong correlation between two trending "
    "series is weak evidence on its own.",
]

CONFOUNDERS = [
    ("Detective staffing and budget", "This could move with the economy and with "
     "clearance at the same time. There's no public yearly series for it."),
    ("Changes to counting rules", "The FBI's move to NIBRS reporting, and changes in how "
     "exceptional clearances are counted, happened over the same years."),
    ("Case mix", "The share of gang, domestic or drug-related killings changes over time. "
     "None of our public sources record it for Dallas."),
    ("Time to close", "Recent cases have had less time to be solved. This makes later "
     "years look worse in the per-case Post data."),
]

# (challenge, our response): the strongest attacks we expect in cross-examination
CROSS_EXAM = [
    ("\"Your models lost to the baseline, so the model is pointless.\"",
     "The loss is the finding. Time and place alone don't predict which Dallas cases go "
     "cold. The fields that matter nationally, weapon and relationship, aren't in the "
     "public file. That's our first recommendation."),
    ("\"One random split could be luck.\"",
     "We re-ran it on 50 other splits, and on a split that kept linked victims together. "
     "The models stayed 1.1 to 1.6 points below the baseline on average."),
    ("\"Poverty can't raise clearance, so your result must be wrong.\"",
     "We don't claim it does. It's an association over 19 years, the opposite of what we "
     "predicted, and we reported it as we found it instead of changing the model until it "
     "agreed with us."),
    ("\"The city feed is just incomplete. Why does the gap matter?\"",
     "Because the public feed is what residents, reporters and researchers can see. If "
     "half the murders aren't in it, any public analysis of Dallas homicide starts out "
     "wrong. We document the gap and don't guess why it exists."),
]

USES = [
    ("Briefings", "Show the clearance trend over any range of years, with the partial "
                  "year and suspicious years marked."),
    ("Data audits", "The Data Cleaning tab is a checklist of where public sources "
                    "disagree. Re-run it after each new download."),
    ("Planning", "The What-If tab shows how many more cases a target clearance rate "
                 "would have meant in past years."),
    ("Teaching and transparency", "Every number can be reproduced from public sources "
                                  "with the scripts in src/. Victims are never named."),
]

FURTHER_RESEARCH = [
    "Get beat-level clearance data, so neighborhood conditions can be tested where they happen.",
    "Add the weapon and relationship fields and re-run the week-13 models to see if they beat "
    "the baseline.",
    "Find a public yearly series for detective staffing and add it to the poverty regression "
    "as a control.",
    "Compare Dallas with similar cities (Houston, San Antonio, Fort Worth) on the same FBI definition.",
    "Add transit (DART) ridership or service changes at the beat level as another outside factor.",
    "Follow up on the city-vs-FBI gap with the department's records unit, to learn which "
    "explanation holds.",
]
