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
        "used_for": "Overview chart, the Gaps table, What-If, poverty test",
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
        "used_for": "Case map and the prediction models",
        "counts_as_solved": "The models count only \"Closed by arrest\" as solved. The "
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
        "used_for": "The Gaps page: city feed vs. FBI count, year by year",
        "counts_as_solved": "We don't use it to count solved cases.",
        "limits": "It lists far fewer murders than the FBI counts for the same years, and "
                  "the city updates it daily. The download isn't stored in our repo; "
                  "src/fetch_city.py rebuilds it with a free app token.",
        "link": "https://www.dallasopendata.com/Public-Safety/Police-Incidents/qv6i-rri7",
        "cite": "City of Dallas Open Data, Police Incidents (qv6i-rri7), dallasopendata.com.",
        "built_by": "src/fetch_city.py",
    },
    {
        "name": "U.S. Census Bureau (American Community Survey)",
        "what": "The share of people in the City of Dallas living in poverty, by year.",
        "years": "2005–2024 (no 2020 release)",
        "used_for": "Poverty test and the homicide rate per 100,000",
        "counts_as_solved": "Doesn't apply.",
        "limits": "It starts in 2005, so the poverty test covers only 19 years.",
        "link": "https://www.census.gov/programs-surveys/acs",
        "cite": "U.S. Census Bureau, American Community Survey 1-year estimates, "
                "tables B17001, B19013, B01003 and B23025, Dallas city, Texas.",
        "built_by": "src/get_census.py",
    },
    {
        "name": "Federal Transit Administration (DART ridership)",
        "what": "Trips taken on DART buses, trains, vanpools and on-demand service, by month.",
        "years": "2002 to the most recent reported month",
        "used_for": "The What-If page: DART ridership next to murders",
        "counts_as_solved": "Doesn't apply.",
        "limits": "DART serves 13 cities, not only Dallas. The FTA estimates recent months "
                  "an agency hasn't reported yet. Citywide yearly totals can't show where "
                  "or when riders and crimes meet.",
        "link": "https://data.transportation.gov/d/8bui-9xvu",
        "cite": "Federal Transit Administration, National Transit Database, Complete "
                "Monthly Ridership (with adjustments and estimates), dataset 8bui-9xvu, "
                "data.transportation.gov; DART NTD ID 60056.",
        "built_by": "src/get_dart.py",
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
