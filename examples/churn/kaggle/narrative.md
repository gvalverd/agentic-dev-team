# Predicting is not deciding: Telco churn, from probability to a contact policy

<!-- Narrativa del notebook de Kaggle (tarea T31, rol producto). Cada sección H2 se
     convierte en una celda de texto; build_notebook.py coloca el código detrás. -->

## Predicting is not deciding

Almost every notebook on this dataset ends with a ROC-AUC around 0.84-0.85 and a
confusion matrix at a 0.5 threshold. This one reaches the same AUC, and that is
the point: on this data the ranking quality is saturated. What is still open is the
question a retention team actually asks: **whom should we call, and is it worth it?**

This notebook goes from churn probability to a contact decision, with things most
notebooks skip: honest validation, calibration, and a cost-based decision compared
against the trivial policies (call everyone, call no one), plus a sensitivity
analysis showing when the model really pays off.

The second part asks a better question: not *who will leave*, but *whose decision
changes if we act*. It covers customer value, the four kinds of customers, why
actions must be assigned at random, a clearly labelled simulated experiment and the
design of the real one. None of the actions changes prices.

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

## Who is missing from this data

`Churn = Yes` marks customers who left **within the last month**. Customers who left
in earlier months are not in the file at all: it is a snapshot of the people who were
customers when that month started. For predicting next month's churn that is fine.
For customer value it matters: reading `tenure` as a survival curve would only see
survivors and overstate how long customers stay. So we estimate value from the
model's **monthly** churn probability instead.

## What a customer is worth (LTV)

With monthly churn probability `p`, retention `r = 1 - p`, margin `m`, monthly
discount rate `d` and a 36-month horizon:

`LTV = fee · m · Σ_{t=1..36} (r / (1 + d))^t`

Margin (50 %) and discount rate (1 %) are **hypothetical**. In this fictional
dataset churn is very high (26.5 % in a month), so most customers are worth little:
that alone tells you most retention actions must be cheap.

## Four kinds of customers

| Kind | What happens if we act | What to do |
|---|---|---|
| Sure things | They stay anyway | Nothing: any spend is wasted |
| Lost causes | They leave anyway | Nothing |
| Persuadables | They stay only if we act | Act |
| Sleeping dogs | They leave **because** we contacted them | Do not disturb |

A churn probability cannot tell a persuadable from a lost cause: both look high-risk.
Telling them apart needs the *effect* of the action, not the risk.

## Why the actions must be random

If the retention team chooses whom to call, they will call the customers they think
are leaving. Then the effect of the call is mixed with that selection, and no model
can separate them. Assigning actions **at random** (a lottery, stratified by risk)
makes the groups comparable, so the difference in churn between them *is* the effect
of the action. The actions here never touch prices: a retention offer (a perk or a
service upgrade), priority service (answered first) or a care call from a senior
agent. Nobody gets less than the standard service.

## A simulated experiment (clearly labelled)

This dataset has no record of any action, so we **simulate** six monthly campaigns
with random assignment and a known "truth": rules that decide each customer's kind
and how each action changes their churn probability. The truth is invented to teach
the method, **not** a claim about real customers. Its value is that we can check
whether the method recovers it.

Two learners estimate the effect of each action from the experiment: a T-learner
(one churn model per action) and simple business segments with shrinkage. The
learner and a safety margin are chosen using only the experiment (inverse
propensity weighting), never the hidden truth.

## Which action for whom

Each customer gets the action with the highest expected value,
`-effect · LTV - cost`, or none if nothing pays. Compare it with the usual practice,
making the offer to the highest-risk customers: that policy spends on lost causes and
wakes up sleeping dogs. On small experiments, a few stable segments beat a complex
per-customer model, and estimates chosen on the same data are optimistic: evaluate
the final policy on a campaign not used to learn it.

## Designing the real experiment

The minimum sample size to detect a 3-point reduction in monthly churn with
α = 0.05 and 80 % power follows from a two-proportion test. Keep a permanent control
group to measure the long-run effect.

## Risks of acting per customer

Choosing who gets extra attention can become unequal treatment. Controls: no one goes
below the standard service, no gender or identifiers, and the share of extra actions
for senior customers is monitored against the rest. The simulated results must not
be used to decide anything until the real experiment has run.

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

## What this dataset can't do

It is a single snapshot: one row per customer, the services and charges at that
moment, the accumulated tenure, and whether they left in the last month. There are
no monthly cut-offs, no "will they leave next month" labels across history, and no
evolution of usage, complaints or payments before leaving. So:

- no time-based validation (train on the past, test on the future);
- no early-warning signals such as falling usage or rising support calls;
- no measure of how far ahead the model warns;
- customer lifetime can only be approximated, because earlier leavers are missing.

With real data you would build a panel of monthly cut-offs: at each cut-off, only
active customers, features computed with information available up to that date
(last 1, 3 and 6 months, trends, days to contract end), label = churn in the next
30 days, many cut-offs stacked, cross-validation grouped by customer, and a
rolling-window evaluation on the most recent cut-offs.

## Limitations

- The economic assumptions are hypothetical; the sensitivity table shows how much
  the conclusion depends on them.
- The data has no dates, so there is no time-based validation; in production you
  would train on the past and test on the future.
- `SeniorCitizen` is an age indicator and is kept; a real deployment should review it.
- The uplift part is a **simulation** with invented effects. It shows the method and
  its pitfalls; it says nothing about how real customers respond.
