# The `epidemiology` pack

The `epidemiology` pack recomputes survival analyses with [lifelines](https://lifelines.readthedocs.io): a Cox
model's hazard ratio and a Kaplan-Meier median survival time. It builds on [`statistics`](statistics.md).

## Examples

### A first session

The example, in
[`docs/examples/epidemiology/`](https://github.com/georgedouzas/veriphy/tree/main/docs/examples/epidemiology), is a
synthetic trial of 240 patients followed for up to 36 months. The paper reports a hazard ratio of 0.63 for treatment,
adjusted for age, and median survival of 19.2 months in the control arm:

```console
$ veriphy layers step check-hazard-ratio trial.csv months died --covariate treated --covariate age \
    --claimed 0.63 --claim treatment-hr
check-hazard-ratio trial.csv: agrees
  found 0.625649, the claim says 0.63 (tolerance 0.005)
  level: recomputed (reproduction)
  record: .veriphy/runs/check-hazard-ratio/….json
$ veriphy layers step check-median-survival trial.csv months died --group arm=control --claimed 19.2
check-median-survival trial.csv: agrees
  found 19.2, the claim says 19.2 (tolerance 0.05)
  level: recomputed (reproduction)
  record: .veriphy/runs/check-median-survival/….json
$ veriphy layers step check-median-survival trial.csv months died --group arm=treatment --claimed 30
check-median-survival trial.csv: differs from the claim
  found 32.5, the claim says 30 (tolerance 0.5)
  record: .veriphy/runs/check-median-survival/….json
```

The data has a row per subject: the time to the event or to censoring, and whether the event happened. The hazard
ratio is the first covariate's, and the record keeps its 95% interval and the subjects and events counted. A median that
is not reached, because fewer than half had the event, fails rather than being guessed.
