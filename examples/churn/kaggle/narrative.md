# Predicting is not deciding: Telco churn, from probability to a contact policy

<!-- Narrativa del notebook de Kaggle (tarea T31, rol producto). Cada sección H2 se
     convierte en una celda de texto; build_notebook.py coloca el código detrás. -->

## Predicting is not deciding

Almost every notebook on this dataset ends with a ROC-AUC around 0.84-0.85 and a
confusion matrix at a 0.5 threshold. This one reaches the same AUC, and that is
the point: on this data the ranking quality is saturated. What is still open is the
question a retention team actually asks: **whom should we call, and is it worth it?**

This notebook goes from churn probability to a contact decision, with three things
most notebooks skip: honest validation, calibration, and a cost-based decision
compared against the trivial policies (call everyone, call no one), plus a
sensitivity analysis showing when the model really pays off.

All the code comes from a tested repository and runs here offline, top to bottom.

## The data, and one cleaning decision

7,043 customers, 21 columns, about 26.5 % churn (IBM sample data).
`TotalCharges` arrives as text with 11 blanks. They are customers with tenure 0
who have not been billed yet, so their true value is **0**, not the mean.
Every correction is counted, not silently imputed.

## What the model is not allowed to use

The customer ID (an identifier), the target itself (leakage) and **gender** (a
protected attribute) are excluded by configuration. The check below reads the
columns the fitted pipeline was actually trained on, not what the code intends.

## Validating without fooling ourselves

- A 20 % stratified test set is set aside first and used once, at the end.
- Model selection uses 5-fold stratified cross-validation on the remaining 80 %.
- A `DummyClassifier` (always predicts the base rate) is the reference to beat.
- Candidates: logistic regression and histogram gradient boosting.

On this data the logistic regression and gradient boosting tie within noise, so the
simpler, more explainable model wins.

## Is a 30 % really a 30 %? Calibration

The decision below uses the probability as is, so it has to mean what it says.
We group test customers by predicted-probability decile and compare the mean
prediction with the observed churn rate in each decile.

## From probability to a contact decision

Contacting a customer costs `c`. If the customer was about to leave, the offer
retains them with probability `s`. A retained customer is worth 12 months of their
monthly charge. Contact when the expected recovery beats the cost:

`p · s · value > c`

The threshold is not 0.5 and not the same for everyone: it depends on each
customer's value. Policies are compared on the test set with the real outcomes.
The default assumptions (c = 10 €, s = 30 %) are **hypothetical**.

## When does the model actually pay off? Sensitivity

With cheap contacts, calling almost everyone is nearly optimal and the model adds
little. As contacting gets more expensive, being selective matters and the model's
value grows, unless the offer rarely works: with a low success rate and an expensive
contact, calling almost no one becomes the reasonable policy and the gap shrinks again.
This table is the conversation to have with the business before deploying anything:
agree on `c` and `s` first, then read the saving.

## How this notebook was built: a team of agents

This case was built with an orchestrated team of AI agents: a product agent wrote
the functional document and user stories, and roles such as data engineering,
AI engineering, AI evaluation, QA, security review and compliance each took
their tasks. A router sent each task to the smallest model that could do it well,
or to no model at all when a template or a deterministic utility was enough.
Every task had explicit validation (tests, metric thresholds, security rules,
an LLM judge with a closed rubric, human approval). This notebook itself is
generated from the repository and checked to reproduce its metrics.

Repository: https://github.com/gvalverd/agentic-dev-team

## Limitations

- The economic assumptions are hypothetical; the sensitivity table shows how much
  the conclusion depends on them.
- The data has no dates, so there is no time-based validation; in production you
  would train on the past and test on the future.
- `SeniorCitizen` is an age indicator and is kept; a real deployment should review it.
