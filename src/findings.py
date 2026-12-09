"""Text for the Recommendations, Limits and Next Steps pages.

Plain data, no streamlit import. Every claim is a link in the data, not proof of a cause.
"""

PITCH = "Based on the data, here is what Dallas could track or do differently."

CAVEAT = ("Our data shows which murders get solved. It can't show what prevents them. "
          "So most ideas here are about tracking better data, so Dallas can find out.")

# title, what we found, what we suggest, where to see it
RECOMMENDATIONS = [
    {
        "title": "Record the weapon and how the victim knew the killer",
        "found": "Our models couldn't predict which cases go unsolved. The public data "
                 "leaves out the weapon and the relationship, which matter most in "
                 "national studies.",
        "do": "Add both to the public data, as totals. Then Dallas can see which cases "
              "tend to go cold and act early.",
        "see": "Model page",
    },
    {
        "title": "Make the city's numbers match the FBI's",
        "found": "The city's public data shows about half the murders Dallas reports "
                 "to the FBI.",
        "do": "Publish a yearly table that matches the two counts and explains every "
              "difference.",
        "see": "Cleaning page",
    },
    {
        "title": "Show when and how each case was solved",
        "found": "The FBI counts a case as solved in the year it closes, even if the "
                 "murder was years earlier. That blurs the yearly rate.",
        "do": "Add the date solved and how it was solved. Then we can see what share "
              "of each year's murders get solved.",
        "see": "Cleaning and Series pages",
    },
    {
        "title": "Track how many detectives work these cases",
        "found": "Staffing is the most likely thing behind changes in solve rates, "
                 "but there's no public data on it.",
        "do": "Publish detective headcount and cases per detective each year.",
        "see": "Methodology page",
    },
    {
        "title": "Study neighborhoods, not just the whole city",
        "found": "Home prices and unemployment line up with solve rates, but city-wide "
                 "yearly numbers are weak proof.",
        "do": "Compare police data with housing, jobs and transit data by beat.",
        "see": "What-If page",
    },
]

BRIEFING = [
    ("The hook", "Overview"),
    ("The evidence", "Series · Map · What-If · Model"),
    ("The honesty", "Limits"),
    ("The handoff", "Recommend · Next Steps"),
]

CANT_CLAIM = [
    "**No causes.** Everything here is a link in the data, not proof that one thing "
    "causes another.",
    "**Our model lost.** It did no better than just guessing \"solved.\"",
    "**Poverty went the other way.** We expected more poverty to mean fewer solved "
    "cases. The data showed the opposite, and the result is weak (only 19 years).",
    "**The FBI's yearly rate mixes in old cases.** A case solved this year counts this "
    "year, even if the murder happened earlier.",
    "**We don't know why the city and FBI counts differ.** We list possible reasons "
    "and don't pick one.",
    "**Home prices and unemployment are city-wide.** Things that both change slowly "
    "over decades can look linked when they aren't.",
]

CONFOUNDERS = [
    ("Detective staffing", "Could rise and fall with the economy and solve rates at the "
     "same time. No public data on it."),
    ("Rule changes", "The FBI changed how it counts crimes over these same years."),
    ("Type of murder", "The mix of gang, family and drug killings changes over time. "
     "Public data doesn't record it."),
    ("Time to solve", "Recent cases have had less time to be solved, so recent years "
     "look worse."),
]

# (challenge, our answer): the hardest questions we expect
CROSS_EXAM = [
    ("\"Your model lost. So what's the point?\"",
     "That's the finding. Time and place don't predict unsolved cases. The details that "
     "do aren't in the public data, which is our first recommendation."),
    ("\"Maybe you just got unlucky.\"",
     "We re-ran it 50 more times. It still lost on average."),
    ("\"Poverty can't help solve murders.\"",
     "We don't say it does. We report what we found, even though it surprised us."),
    ("\"Why does the city's missing data matter?\"",
     "It's what the public can see. If half the murders are missing, anyone studying "
     "it from the open data starts out wrong."),
]

USES = [
    ("Briefings", "Show the solve-rate trend for any range of years."),
    ("Data checks", "Re-run the Cleaning page after each new download to spot gaps."),
    ("Planning", "See how many more cases a target solve rate would have meant."),
    ("Transparency", "Every number can be rebuilt from public data. No victim names."),
]

FURTHER_RESEARCH = [
    "Get solve rates by police beat to test neighborhood factors.",
    "Add weapon and relationship data, then re-run the models.",
    "Find detective staffing numbers and add them to the poverty test.",
    "Compare Dallas with Houston, San Antonio and Fort Worth.",
    "Add DART ridership by beat as another outside factor.",
    "Ask the police records unit why the city and FBI counts differ.",
]
