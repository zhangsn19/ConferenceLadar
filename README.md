# ConferenceLadar

[Read the working paper (PDF)](paper/main.pdf) · [LaTeX source](paper/main.tex) · [Estimates](results/estimates.csv) · [Policy inventory](data/policies.csv)

**Submission growth at AI conferences under author quotas**

ICLR listed 42,762 public submissions in its 2027 edition, up 115.8% from 19,814 in 2026 in the same Paper Copilot snapshot. A four-edition log-linear model puts the first capped edition 40.6% above trend. Allowing prior growth to accelerate reduces that gap to 17.9%. A single post-policy observation cannot establish how many submissions the quota deterred.

This is an independent working paper. The study is retrospective. The snapshot date is 27 December 2026. Conference labels refer to editions, which can precede or follow a submission deadline in calendar time.

## Reproduce offline

From the repository root with Python 3.10 or newer, no third-party Python packages or network access are needed.

```sh
python3 -m unittest -v  # verify the committed estimates before regenerating
python3 reproduce.py
python3 -m unittest -v
```

To rebuild the manuscript run **make all**. This additionally requires Make and pdfLaTeX with TeX Live packages for geometry, PSNFSS, T1 fonts, microtype, booktabs, TikZ, fancyhdr and hyperref. On Debian the usual package groups are texlive-latex-extra, texlive-pictures and texlive-fonts-recommended. A prebuilt PDF is included. TeX versions, fonts and creation timestamps may change PDF bytes.

## Evidence and provenance

The inputs are frozen aggregate transcriptions with row-level URLs. Reproduction begins with these files. Live pages may change. No private submissions, author identifiers or raw OpenReview database dumps are included.

| Input | Unit and use |
|---|---|
| [counts.csv](data/counts.csv) | 165 edition counts from 18 conferences. The scope column contains Chinese measurement notes. Counts span 2017–2027 with gaps. |
| [iclr.csv](data/iclr.csv) | Six additional ICLR observations from the Total column of the [legacy Paper Copilot table](https://legacy.papercopilot.com/statistics/ICLR-statistics/). The 2024 value is 7,304 in this specific table. |
| [status.csv](data/status.csv) | Withdraw and Desk Reject columns from that table for 2026 and 2027. |
| [events.csv](data/events.csv) | Five selected venues and one alternative ICLR series. Roles and cutoff evidence are explicit. |
| [policies.csv](data/policies.csv) | 26 Chinese policy summaries. A documented edition need not be the adoption year. |
| [SHA256SUMS](data/SHA256SUMS) | Input hashes verified before fitting. |

The six ICLR observations overlap existing editions. The panel ICLR series is renamed ICLR_OA and kept separate. No sources are spliced within the ICLR analysis. The 2026 [organizer count](https://blog.iclr.cc/2026/03/31/a-retrospective-on-the-iclr-2026-review-process/) of 19,525 format-compliant papers has a different definition. Cross-venue totals are inappropriate because sources can describe received, compliant or reviewed submissions. ARR commitment counts are not independent submissions. The security venues cover all topics.

## From inputs to the paper

1. **reproduce.py** checks hashes and unique positive counts, produces [171 series-year observations](results/annual.csv), and estimates 114 specifications including historical placebo fits. Growth is absent across gaps. The chronological models require consecutive editions.
2. **figures.py** writes [Fig. 1](results/trends.tex), [Fig. 2](results/placebos.tex), [Table 1](results/table.tex) and [headline values](results/numbers.tex) from the unrounded estimates. The [status check](results/status.csv) subtracts reported labels. Its remainder does not measure external review.
3. **test_replication.py** checks the published estimates, a known synthetic step, singular designs, historical windows and agreement with a separate pre-period linear regression. CI checks committed values before regeneration and compares the rendered TeX inputs.
4. **paper/main.tex** incorporates the generated inputs. The prose interprets a fixed snapshot. Any data revision requires updating hashes, reviewing the prose and updating regression tests.

## Reading the model output

The response is log submissions. Time is edition minus cutoff, D indicates time at or after zero. Columns alpha, slope and tau multiply the intercept, time and D. The extra column is zero, time squared or time times D for linear, quadratic or split models respectively. Pre and post count observations on each side. Baseline is exp(alpha). Gap_pct is 100 times exp(tau) minus 100. SE is the conventional standard error of tau, df is residual degrees of freedom, and lower95 and upper95 transform the two-sided Student interval into percentages. The critical values in the script cover df 1–4 only.

With one post observation, tau is algebraically the first out-of-sample log forecast error. The split specification requires two or more post observations. Intervals assume independent Gaussian disturbances of constant variance and correct trend shape. No adjustment for multiple testing, autocorrelation, source changes or policy endogeneity is possible here. Earlier cutoffs serve as diagnostics. Other venues are contextual comparisons, not untreated controls.

The existing Apache-2.0 license is preserved. Third-party sources retain their respective rights.
