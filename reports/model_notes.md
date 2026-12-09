# Model notes: Forensic Four (week 13)

## The finding

**None of our three models beat always guessing "solved."** In this file, when and where
a Dallas homicide happened did not help us predict whether it went unsolved.

| Model | Test score | Compared with the baseline (0.538) |
|---|---|---|
| Logistic regression | 0.518 | 2.0 points lower |
| Decision tree | 0.467 | 7.1 points lower |
| Neural net (MLP) | 0.500 | 3.8 points lower |

The feature importance chart shows what the tree leaned on. Because the tree lost to the
baseline, **the chart does not show what makes a Dallas case go cold.**

## The data

- **Source:** Washington Post Dallas file, 1,567 cases, January 2007 to April 2017. We used all of them.
- **Unsolved** means any outcome other than `Closed by arrest`. That includes 78 cases marked
  `Closed without arrest`. This is not the FBI definition. By our rule, 48.1% are unsolved.
- **Features:** year, month, latitude, longitude.
- **Missing features:** age, sex and race are "Unknown" for all 1,567 Dallas cases. The handout's
  code drops rows with no age, which would have left 0 cases. We dropped those three columns instead.
- **Split:** 1,175 training cases and 392 test cases, `random_state=42`. All quoted scores are test scores.
- The neural net stopped at its 500-round limit before settling. We report its score as is.

## Three careful sentences

1. **East-west location (longitude)**, the feature the tree used most (importance 0.569), is associated
   with a slightly lower probability of a case remaining unsolved farther east in the 2007–2017 Dallas
   data (logistic coefficient -0.054; logistic test accuracy 0.518 vs baseline 0.538); this cannot be
   compared with the national pattern, which is about weapon and relationship, and may reflect chance
   rather than a real difference between neighborhoods.
2. **North-south location (latitude)** is associated with a slightly lower probability of a case
   remaining unsolved farther north in the 2007–2017 Dallas data (logistic coefficient -0.060; logistic
   test accuracy 0.518 vs baseline 0.538); this also cannot be compared with the national pattern, and
   may reflect chance or the mix of cases in each area rather than the place itself.
3. **Year** is associated with a slightly higher probability of a case remaining unsolved in later
   years of the 2007–2017 Dallas data (logistic coefficient +0.052; logistic test accuracy 0.518 vs
   baseline 0.538); this does not test the national pattern either, and may reflect newer cases having
   had less time to be closed rather than any change in detective work.

## What the model could not see

Research says the weapon and the victim-offender relationship matter most nationally. The Post's
Dallas file has neither. Our model cannot find what it was not given, so this result does not
disagree with the national pattern. It never tested it.

## Is the result just bad luck?

- **50 other random splits:** on average every model was still 1.1 to 1.6 points below the baseline.
  Logistic beat it in 12 splits, the tree in 22, and the neural net in 15.
- **Linked victims:** we kept victims from the same day and place on the same side of the split.
  The neural net then scored 0.549 vs a baseline of 0.521, but the other two models still lost
  (logistic 0.492, tree 0.518). One win in one split is not strong evidence, so our finding stands.

## Cross-examination

The two strongest challenges we expect, and our answers:

1. **"Your models lost to the baseline, so what is the point of the model at all?"** Our response:
   the loss *is* the finding. Time and place alone do not predict which Dallas cases go cold. The
   features that matter nationally (weapon, victim-offender relationship) are missing from the public
   file, which is why our first recommendation is to record them.
2. **"One random split could be luck."** Our response: we re-ran it on 50 other random splits and on
   a split that kept linked victims together. The models stayed 1.1 to 1.6 points below the baseline
   on average, so the result is not one unlucky split.
