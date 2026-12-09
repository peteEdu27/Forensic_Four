"""The data sources shown on the dashboard's Data Sources tab."""
# src/sources.py - what each source is, where it came from, what it can't tell us.
#
# Plain data, with no streamlit import, so pytest can check it without a browser.
# src/app.py only lays it out. The links are the ones our scripts and
# markdown/00_data_sources_overview.md use.

SOURCES = [
    {
        "name": "Murder Accountability Project (FBI counts)",
        "what": "How many murders Dallas police reported and cleared each year.",
        "years": "1965–2025 (2025 is a partial year)",
        "used_for": "Series and What-If tabs; poverty test",
        "counts_as_solved": "Cleared: an arrest was made, or the case closed for a special "
                            "reason, such as the suspect dying.",
        "limits": "A year's count can include murders from earlier years.",
        "link": "https://www.murderdata.org/p/data-docs.html",
        "cite": "Murder Accountability Project, UCR homicide and clearance data "
                "(UCR65_25), murderdata.org, accessed 2026-10-28.",
        "built_by": "src/get_data.py",
    },
    {
        "name": "The Washington Post (Unsolved Homicide Database)",
        "what": "One row for each of 1,567 Dallas homicides, with its date, location and outcome.",
        "years": "January 2007 to April 2017",
        "used_for": "Map and Model tabs",
        "counts_as_solved": "The Model tab counts only \"Closed by arrest\" as solved. The "
                            "map's closed color also includes \"Closed without arrest.\"",
        "limits": "Victim age, sex and race are \"Unknown\" for every Dallas case. It has "
                  "no weapon or victim-offender relationship.",
        "link": "https://github.com/washingtonpost/data-homicides",
        "cite": "The Washington Post, Unsolved Homicide Database, "
                "github.com/washingtonpost/data-homicides, 2018. "
                "License: CC BY-NC-SA 4.0.",
        "built_by": "src/get_data.py",
    },
    {
        "name": "City of Dallas OpenData (Police Incidents)",
        "what": "Police incident reports. We keep only the ones labeled murder or homicide.",
        "years": "June 2014 to the day it was downloaded",
        "used_for": "Busiest police beats on the Map tab",
        "counts_as_solved": "We don't use it to count solved cases.",
        "limits": "It lists far fewer murders than the FBI counts for the same years. The "
                  "download isn't stored in our repo, so the beats list shows only on a "
                  "computer that has it.",
        "link": "https://www.dallasopendata.com/Public-Safety/Police-Incidents/qv6i-rri7",
        "cite": "City of Dallas Open Data, Police Incidents (qv6i-rri7), dallasopendata.com.",
        "built_by": "src/fetch_city.py",
    },
    {
        "name": "U.S. Census Bureau (American Community Survey)",
        "what": "The share of people in the City of Dallas living in poverty, by year.",
        "years": "2005–2024 (no 2020 release)",
        "used_for": "Poverty test on the Methodology tab",
        "counts_as_solved": "Doesn't apply.",
        "limits": "It starts in 2005, so the poverty test covers only 19 years.",
        "link": "https://www.census.gov/programs-surveys/acs",
        "cite": "U.S. Census Bureau, American Community Survey 1-year estimates, "
                "tables B17001, B19013, B01003 and B23025, Dallas city, Texas.",
        "built_by": "src/get_census.py",
    },
    {
        "name": "FRED, Federal Reserve Bank of St. Louis (home prices, unemployment)",
        "what": "Two outside yearly factors for the What-If tab: the Dallas-Plano-Irving "
                "home price index and the Dallas County unemployment rate.",
        "years": "Home prices 1976 on; unemployment 1990 on (complete years only)",
        "used_for": "What-If tab",
        "counts_as_solved": "Doesn't apply.",
        "limits": "City-wide yearly averages, so they can't show differences between "
                  "neighborhoods. The metro area is bigger than the City of Dallas.",
        "link": "https://fred.stlouisfed.org/series/ATNHPIUS19124Q",
        "cite": "U.S. Federal Housing Finance Agency, ATNHPIUS19124Q; U.S. Bureau of Labor "
                "Statistics, TXDALL3URN; retrieved from FRED, fred.stlouisfed.org.",
        "built_by": "src/get_extra.py",
    },
]

# (label on the page, key in each source)
DETAILS = [
    ("Years", "years"),
    ("Used for", "used_for"),
    ("What counts as solved", "counts_as_solved"),
    ("Limits", "limits"),
    ("Citation", "cite"),
    ("Downloaded by", "built_by"),
]

INTRO = ("Everything on this site comes from the five public sources below. They don't all "
         "define a \"solved\" murder the same way, so don't compare their numbers directly.")

PRIVACY = ("We study overall patterns, not individual people. Victims' names never appear "
           "on this site. Map background © Esri.")
