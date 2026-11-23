# Bibliography

Texts on experiment design behind `plugins/experiment/skills/experiment/templates/EXPERIMENT.md`. Each note says
what the text is used for here; section numbers refer to the template.

## Design of experiments

- Fisher, R. A. *The Design of Experiments*. Oliver and Boyd, 1935.
  Randomization, replication and blocking; the null hypothesis fixed before
  the data.
- Box, G. E. P., Hunter, J. S., and Hunter, W. G. *Statistics for
  Experimenters: Design, Innovation, and Discovery*. 2nd ed. Wiley, 2005.
  Sequential experimentation, and how to keep a change of plan between
  experiments from becoming one within an experiment.
- Montgomery, D. C. *Design and Analysis of Experiments*. 10th ed. Wiley,
  2019. Standard reference for factorial designs, blocking and sample size.
- Shadish, W. R., Cook, T. D., and Campbell, D. T. *Experimental and
  Quasi-Experimental Designs for Generalized Causal Inference*. Houghton
  Mifflin, 2002. Threats to validity, including instrumentation change (section
  5) and the gap between the population sampled and the one claimed (section 2).
- Cohen, J. *Statistical Power Analysis for the Behavioral Sciences*. 2nd ed.
  Lawrence Erlbaum, 1988. Runs per arm fixed in advance from a target effect
  size (section 6).

## Protocols and pre-registration

- Chan, A.-W., et al. "SPIRIT 2013 Statement: Defining Standard Protocol Items
  for Clinical Trials." *Annals of Internal Medicine* 158(3), 2013, 200–207.
  A protocol checklist from clinical trials, and the closest existing analogue
  of EXPERIMENT.md. A 2025 revision exists; not reviewed here.
- Schulz, K. F., Altman, D. G., and Moher, D. "CONSORT 2010 Statement: Updated
  Guidelines for Reporting Parallel Group Randomised Trials." *BMJ* 340, 2010,
  c332. Reporting counterpart to SPIRIT; covers section 8.
- Nosek, B. A., Ebersole, C. R., DeHaven, A. C., and Mellor, D. T. "The
  Preregistration Revolution." *PNAS* 115(11), 2018, 2600–2606. Separates
  confirmatory from exploratory analysis, and covers deviations reported
  openly (section 9).
- Chambers, C. D. "Registered Reports: A New Publishing Initiative at Cortex."
  *Cortex* 49(3), 2013, 609–610. Design reviewed and accepted before the data
  exists; the freeze in sections 1–7 is a lightweight version of this.

## Analyst degrees of freedom

- Simmons, J. P., Nelson, L. D., and Simonsohn, U. "False-Positive Psychology:
  Undisclosed Flexibility in Data Collection and Analysis Allows Presenting
  Anything as Significant." *Psychological Science* 22(11), 2011, 1359–1366.
  Choosing the measure, the stopping rule or the subset after the fact (sections 5 and 7).
- Gelman, A., and Loken, E. "The Statistical Crisis in Science." *American
  Scientist* 102(6), 2014, 460–465. The garden of forking paths: bias without
  conscious fishing, when the analysis would have been different on different
  data.
- Kerr, N. L. "HARKing: Hypothesizing After the Results Are Known."
  *Personality and Social Psychology Review* 2(3), 1998, 196–217. A question
  rewritten to fit the result (section 1).
- Steegen, S., Tuerlinckx, F., Gelman, A., and Vanpaemel, W. "Increasing
  Transparency Through a Multiverse Analysis." *Perspectives on Psychological
  Science* 11(5), 2016, 702–712. Reports every defensible analysis instead of
  a chosen one.
- Rosenthal, R. *Experimenter Effects in Behavioral Research*.
  Appleton-Century-Crofts, 1966. Unblinded measurement by the person who
  wrote the intervention (section 5, the coder).
- Ioannidis, J. P. A. "Why Most Published Research Findings Are False." *PLoS
  Medicine* 2(8), 2005, e124. Small samples, small effects and flexible
  designs combined.
- Wasserstein, R. L., and Lazar, N. A. "The ASA Statement on p-Values:
  Context, Process, and Purpose." *The American Statistician* 70(2), 2016,
  129–133.

## Machine learning and LLM evaluation

- Miller, E. "Adding Error Bars to Evals: A Statistical Approach to Language
  Model Evaluations." arXiv:2411.00640, 2024. Clustered standard errors, paired
  comparisons and sample-size planning for evals.
- Card, D., et al. "With Little Power Comes Great Responsibility." *EMNLP*,
  2020. Most NLP comparisons are underpowered; relevant to n = 3 per arm.
- Dror, R., Baumer, G., Shlomov, S., and Reichart, R. "The Hitchhiker's Guide
  to Testing Statistical Significance in Natural Language Processing." *ACL*,
  2018. Choosing a test for the metric.
- Bouthillier, X., et al. "Accounting for Variance in Machine Learning
  Benchmarks." *MLSys*, 2021. Sources of run-to-run variance and how many runs
  it takes to separate two systems.
- Cawley, G. C., and Talbot, N. L. C. "On Over-fitting in Model Selection and
  Subsequent Selection Bias in Performance Evaluation." *JMLR* 11, 2010,
  2079–2107. Selecting on the evaluation set biases the estimate (section 4).
- Kaufman, S., Rosset, S., Perlich, C., and Stitelman, O. "Leakage in Data
  Mining: Formulation, Detection, and Avoidance." *ACM Transactions on
  Knowledge Discovery from Data* 6(4), 2012, article 15. Information from the
  target reaching the model (section 6, isolation).
- Kapoor, S., and Narayanan, A. "Leakage and the Reproducibility Crisis in
  Machine-Learning-Based Science." *Patterns* 4(9), 2023, 100804. Leakage
  taxonomy, and model info sheets as a pre-declared checklist.
- Kohavi, R., Tang, D., and Xu, Y. *Trustworthy Online Controlled Experiments:
  A Practical Guide to A/B Testing*. Cambridge University Press, 2020. Guardrail
  metrics, sample-ratio checks and pre-declared decision criteria (section 7).
