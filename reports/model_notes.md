# Model notes: Forensic Four (week 13)

## The three models we tested

We built three different algorithms, each trying to predict whether a Dallas murder case would go unsolved. Think of them as three different approaches to the same problem:

- **Logistic regression** — the simplest. Draws a mathematical line between "solved" and "unsolved" cases and sees which side each new case falls on.
- **Decision tree** — works like a flowchart. Asks yes/no questions ("was this north or south of X street?") until it makes a prediction.
- **Neural net** — the most complex. Runs the data through multiple layers of calculations, loosely inspired by how the brain processes information.

All three were given the same inputs: **year, month, and GPS location** of each case.

## The finding

**None of them beat just guessing "solved" every time.**

| Model | Accuracy | vs. always guessing "solved" (53.8%) |
|---|---|---|
| Logistic regression | 51.8% | −2.0 pts |
| Decision tree | 46.7% | −7.1 pts |
| Neural net | 50.0% | −3.8 pts |

If you just predicted "solved" for every single case, you'd be right 53.8% of the time — because most cases do get closed. All three of our models did *worse* than that.

## Why

The two things that actually predict cold cases nationally — **what weapon was used** and **the relationship between the victim and the suspect** — are not in the public data. The Washington Post's file has neither. Without those, there's no real signal for the models to find. Location and time alone aren't enough.

This isn't a modeling failure. It's a data gap.

