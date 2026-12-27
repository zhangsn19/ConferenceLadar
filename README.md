# ConferenceLadar

[Read the working paper (PDF)](paper/main.pdf) · [LaTeX source](paper/main.tex) · [Estimates](results/estimates.csv) · [Policy inventory](data/policies.csv)

**Submission growth under author quotas at artificial intelligence conferences**

[Browse all 18 conferences with links to the original tables and policies](results/sources.md) · [Download comparison CSV](https://raw.githubusercontent.com/zhangsn19/ConferenceLadar/main/results/coverage.csv) · [Download 165-row panel](https://raw.githubusercontent.com/zhangsn19/ConferenceLadar/main/data/counts.csv) · [ICLR main series](data/iclr.csv) · [Source audit](data/source_audit.csv)

**Table 1** compares all 18 conferences. The last two available editions show increases at 17 venues. Twelve latest counts exceed a projection fitted to the four preceding observations. **Table 2** uses policy dates for five selected venues. The distinction matters for ICML, where the panel ends before the 2027 quota. **Extended Data Table 1** links each venue to its own policy and source tables.

ICLR listed 42,762 public submissions in its 2027 edition, up 115.8% from 19,814 in 2026 in the same Paper Copilot snapshot. A four-edition log-linear model puts the first capped edition 40.6% above trend. Allowing prior growth to accelerate reduces that gap to 17.9%. A single post-policy observation cannot establish how many submissions the quota deterred.

This is an independent working paper. The study is retrospective. The snapshot date is 27 December 2026. Conference labels refer to editions, which can precede or follow a submission deadline in calendar time.

## Reproduce offline

From the repository root with Python 3.10 or newer, no third-party Python packages or network access are needed.

```sh
python3 -m unittest -v  # verify the committed estimates before regenerating
python3 reproduce.py
python3 -m unittest -v
```

## Nature Portfolio manuscript

The manuscript uses the Springer Nature **sn-jnl** class with pdflatex, iicol and sn-nature options. This is a two-column author manuscript, independent of journal editorial or production systems. It uses inline numbered references. All tables and vector figures are expanded into the [single TeX file](paper/main.tex), following the [Nature formatting guide](https://www.nature.com/nature/for-authors/formatting-guide).

* On Overleaf, open the [Springer Nature official template](https://www.overleaf.com/latex/templates/springer-nature-latex-template/myxmhdsbzkyd), replace the main file with paper/main.tex and compile twice with pdfLaTeX.
* Locally, install the [publisher template](https://www.springernature.com/gp/authors/campaigns/latex-author-support) or place its sn-jnl.cls at the repository root. The external class is not redistributed. The tested class has SHA-256 afdd709e43a76c1452c8696429d428b1c35a9339de050c7ca8a9b6f32c180556. Use a full TeX Live installation including threeparttable, cuted, wrapfig, natbib and TikZ. Run **make all**. The prebuilt PDF requires none of these dependencies.
* Edit paper/article.in, then run **make analysis** to regenerate the single-file manuscript. Changes made directly to paper/main.tex will be overwritten. PDF timestamps and font versions may change binary output.

## Download and check the sources

The original data were compiled from conference-level tables and reports. The [frozen audit](data/source_audit.csv) records a second retrieval on 27 December 2026. It checks 155 OpenAccept counts, 6 Paper Copilot totals and 4 Paper Copilot status fields by matching structured cells. For 10 organizer records it checks that the cited text contains the number. That check cannot establish the meaning of the number. All source URLs are included. The audit does not verify the policy summaries or reproduce the platforms' internal data collection.

To independently download the public tables and reports and compare them with the frozen inputs, run the following with curl and Python 3.10+. The optional pypdf dependency is needed for the two NDSS reports.

~~~sh
python3 -m pip install pypdf
python3 audit_sources.py --output live-audit.csv
~~~

Read the extracted and frozen columns side by side. A missing, unavailable, different or manual_review result requires a source check. Websites can change. KDD uses the first table (research, before ADS). The script never updates the study inputs. Network failures were retried for the published audit. A rerun can yield different site availability or figures. The data set does not include full articles or private author records.

## Evidence and provenance

The inputs are frozen aggregate transcriptions with row-level URLs. Reproduction begins with these files. Live pages may change. No private submissions, author identifiers or raw OpenReview database dumps are included.

| Input | Unit and use |
|---|---|
| [counts.csv](data/counts.csv) | 165 edition counts from 18 conferences. The scope column contains Chinese measurement notes. Counts span 2017–2027 with gaps. |
| [iclr.csv](data/iclr.csv) | Six additional ICLR observations from the Total column of the [legacy Paper Copilot table](https://legacy.papercopilot.com/statistics/ICLR-statistics/). The 2024 value is 7,304 in this specific table. |
| [status.csv](data/status.csv) | Withdraw and Desk Reject columns from that table for 2026 and 2027. |
| [events.csv](data/events.csv) | Five selected venues and one alternative ICLR series. Roles and cutoff evidence are explicit. |
| [policies.csv](data/policies.csv) | 26 Chinese policy summaries. A documented edition need not be the adoption year. |
| [coverage.csv](data/coverage.csv) | Venue order, policy edition and English description for each of the 18 rows. |
| [SHA256SUMS](data/SHA256SUMS) | Input hashes verified before fitting. |

The six ICLR observations overlap existing editions. The panel ICLR series is renamed ICLR_OA and kept separate. No sources are spliced within the ICLR analysis. The 2026 [organizer count](https://blog.iclr.cc/2026/03/31/a-retrospective-on-the-iclr-2026-review-process/) of 19,525 format-compliant papers has a different definition. Cross-venue totals are inappropriate because sources can describe received, compliant or reviewed submissions. ARR commitment counts are not independent submissions. The security venues cover all topics.

## From inputs to the paper

1. **reproduce.py** checks hashes and unique positive counts, produces [171 series-year observations](results/annual.csv), and estimates 114 specifications including historical placebo fits. Growth is absent across gaps. The event models require consecutive annual observations. The separate [18-venue comparison](results/coverage.csv) uses actual calendar spacing for biennial and irregular editions. Its rolling forecasts can include post-policy years, unlike the event baselines.
2. **figures.py** writes [Fig. 1](results/trends.tex), [Fig. 2](results/placebos.tex), [Table 1](results/table.tex) and [headline values](results/numbers.tex) from the unrounded estimates. The [status check](results/status.csv) subtracts reported labels. Its remainder does not measure external review.
3. **test_replication.py** checks the published estimates, a known synthetic step, singular designs, historical windows and agreement with a separate pre-period linear regression. CI checks committed values before regeneration and compares the rendered TeX inputs.
4. **coverage_panel.py** generates Table 1, the policy appendix and the linked source index. **assemble.py** expands all inputs into paper/main.tex, which incorporates the generated inputs. The prose interprets a fixed snapshot. Any data revision requires updating hashes, reviewing the prose and updating regression tests.

## Reading the model output

The response is log submissions. Time is edition minus cutoff, D indicates time at or after zero. Columns alpha, slope and tau multiply the intercept, time and D. The extra column is zero, time squared or time times D for linear, quadratic or split models respectively. Pre and post count observations on each side. Baseline is exp(alpha). Gap_pct is 100 times exp(tau) minus 100. SE is the conventional standard error of tau, df is residual degrees of freedom, and lower95 and upper95 transform the two-sided Student interval into percentages. The critical values in the script cover df 1–4 only.

With one post observation, tau is algebraically the first out-of-sample log forecast error. The split specification requires two or more post observations. Intervals assume independent Gaussian disturbances of constant variance and correct trend shape. No adjustment for multiple testing, autocorrelation, source changes or policy endogeneity is possible here. Earlier cutoffs serve as diagnostics. Other venues are contextual comparisons, not untreated controls.

The existing Apache-2.0 license is preserved. Third-party sources retain their respective rights.
