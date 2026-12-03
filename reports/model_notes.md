# Model notes

- `lon` is associated with a higher probability of a case remaining unsolved in the 2007-2017 Dallas data (test accuracy 0.467 vs baseline 0.538); this may reflect case-mix drift rather than a causal effect.
- The literature says weapon and victim-offender relationship dominate nationally; WaPo's Dallas file carries neither field, so the model cannot find what it was not given.
- `victim_age` is "Unknown" for every row in this file and was dropped as a feature rather than used to drop rows, which would have emptied the table.

The two strongest attacks received in cross-examination were: ____ and ____. Our responses: ____.
