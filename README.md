# ConferenceLadar

[Read the working paper (PDF)](paper/main.pdf) · [LaTeX source](paper/main.tex) · [Estimates](results/estimates.csv) · [Policy inventory](data/policies.csv)

**Submission growth and changing coauthorship across AI conferences**

[Browse all 18 conferences with links to the original tables and policies](results/sources.md) · [Download comparison CSV](https://raw.githubusercontent.com/zhangsn19/ConferenceLadar/main/results/coverage.csv) · [Download 165-row panel](https://raw.githubusercontent.com/zhangsn19/ConferenceLadar/main/data/counts.csv) · [ICLR main series](data/iclr.csv) · [Source audit](data/source_audit.csv)

**TLDR** ICLR and CVPR received more submissions under author caps, yet both fell below their projected trends relative to peers. Rising counts alone cannot establish whether the caps failed. Each analysis in the paper opens with a short finding before the supporting estimates.

**Policy comparison.** ICLR submissions grew 115.8% from 2026 to 2027. After conference and edition-year fixed effects and a focal linear trend, the estimated relative discontinuity is −3.7% (model-based 95% interval −59.1% to +126.7%). Only AAAI also has 2027 data. The estimate changes sign with the trend or source. These are descriptive comparisons, not identified causal effects.

**Table 1** reports the latest observed growth for all 18 conferences. **Table 2** gives event-specific fixed-effects estimates. **Sections 3–4** pool accepted papers before linking authors across editions. **Table 3** decomposes partner gains and **Figure 2** compares them under paper sampling and fixed individual output. **Appendix A** gives the original models without fixed effects on the same focal years. **Appendix B** varies the comparison, trend and window. **Appendix C** aligns technology releases and CCF classifications to submission deadlines. **Extended Data Table 1** links policies and statistics.

## Annual change and joint event fit

[中文简报](paper/brief.pdf) · [Yearly growth](results/yearly_growth.csv) · [Actual and fitted records](results/joint_fit.csv) · [Model comparison](results/joint_metrics.csv) · [Coefficients](results/joint_coefficients.csv)

Appendix D keeps the same 12 venues throughout 2022–2026. Median annual growth rises from 14.7% to 43.8%. Only two 2027 observations are available. Appendix E jointly fits 34 observations at six venues with verified submission dates, including [CVPR 2026](https://cvpr.thecvf.com/Conferences/2026/Dates). The joint model uses calendar-year and venue indicators, relative slopes, conference events and tool availability at the full-paper deadline. Its parameters differ from those of the event-specific panels. Exact aliases are dropped in a fixed order and recorded in the absorbed column. ICLR listing and quotas coincide. IJCAI has no count after the classification change. The joint coefficients use 2021 as the omitted year and AAAI as the reference slope.

**longitudinal.py** reports log RMSE in sample and leave-one-out RMSE on the same 25 estimable cells across all seven fits. Blank leave-one-out predictions are outside this common set. With 24 parameters in the 90-day model, many entries are mechanically fitted. The best window was selected after comparison. These are reconstruction diagnostics, not prospective forecasts or causal estimates. For an optional independent numerical check, install NumPy and run **python3 verify_loo.py**. It refits each possible deletion with least squares and checks the leverage identity.

The analysis also generates [a standalone Chinese HTML brief](paper/brief.html). Print at A4, no margins, background graphics enabled, headers off to generate the reading PDF.

## Fixed-effects replication

* [Model estimates](results/fixed_effects.csv) · [Exact panel rows](results/panel_rows.csv) · [Same-sample single-venue fits](results/unadjusted.csv) · [Implementation](fixed_effects.py)
* Each event uses the four preceding editions and first policy edition. Peers have complete annual counts and no focal or candidate event in events.csv at or before the cutoff. A conference may have other policies. The alternative ICLR series substitutes for the primary one and never serves as its peer. Repeated venue-years across event panels are not independent observations.
* The design contains venue and edition-year indicators, a focal-specific linear trend and a focal-by-post indicator. On each balanced panel the last coefficient equals the jump in the focal log count minus the mean jump across peers. We check the dummy-variable regression against the annual log-ratio fit to 1e-10. Model-based intervals use five annual contrasts and two residual degrees of freedom. They are not cluster robust. The no-relative-trend diagnostic reports point estimates only.
* The main results use 13 peers for CVPR, eight each for the 2026 events and one for ICLR. Both ICLR series use AAAI alone. An unadjusted gap of +40.6% at ICLR and +46.1% at AAAI gives an adjusted ratio gap of −3.7% after subtracting log gaps. The interval and direction are sensitive to assumptions.
* There are 67 adjusted estimates including diagnostic variants, 225 event-panel rows and 45 unadjusted fits including repeated peers and the alternative series. The original 114 single-venue specifications remain in [estimates.csv](results/estimates.csv). The unadjusted sensitivity regressions are fitted separately by venue and contain only an intercept, time and post indicator.

## Competing events and deadlines

[Six-venue deadline calendar](data/deadlines.csv) · [Release dates](data/milestones.csv) · [CCF PDF links, pages and hashes](data/ccf.csv) · [Timing estimates](results/timing.csv) · [CCF overlap](results/rank_overlap.csv)

The CCF seventh catalogue lists ICLR as A and moves IJCAI from A to B. The draft (5 March 2026) and final list (31 March 2026) give the same event coding. Both were after the IJCAI 2026 deadline. The next IJCAI deadline has no observed count. The ICLR listing and quota generate identical indicators. No separate ranking coefficient is identified.

**timing.py** computes signed calendar days from each release to each full-paper deadline. Positive means the deadline came later. The [offset matrix](results/deadline_offsets.csv) includes 34 observed venue-years plus one prospective deadline. Dates follow posted calendar dates without timezone normalization. The six selected release milestones are access proxies, not measurements of usage, diffusion or productivity. No comprehensive inventory of software releases is implied.

For each of three events we refit the baseline on a restricted sample with documented dates and add indicators for releases at least 0, 30, 90 or 180 days before each submission deadline. These auxiliary fits do not replace the larger comparison panels. The same sample is used for each row of Table C2. The independent and redundant columns identify retained and dependent nuisance indicators in input order. Changing the order can change the selected basis. Tests verify that this does not change the fitted jump. A blank jump means exact collinearity. Residual degrees of freedom in timing.csv refer to the panel design, whereas the main intervals use the annual contrast. The diagnostic models provide no causal tool-effect estimates.

## Reproduce offline

From the repository root with Python 3.10 or newer, no third-party Python packages or network access are needed.

```sh
python3 -m unittest -v  # verify the committed estimates before regenerating
python3 reproduce.py
python3 -m unittest -v
```

## Nature Portfolio manuscript

The manuscript uses the Springer Nature **sn-jnl** class with pdflatex and sn-nature options. This is a single-column author manuscript, independent of journal editorial or production systems. It uses inline numbered references. All tables and vector figures are expanded into the [single TeX file](paper/main.tex), following the [Nature formatting guide](https://www.nature.com/nature/for-authors/formatting-guide).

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
2. **fixed_effects.py** writes [Fig. 1](results/relative.tex), [Table 2](results/twfe.tex) and [Table B1](results/checks.tex). **figures.py** writes [Fig. A1](results/trends.tex), [Fig. B1](results/placebos.tex), [Table A1](results/table.tex) and [unadjusted values](results/numbers.tex) from the unrounded estimates. The [status check](results/status.csv) subtracts reported labels. Its remainder does not measure external review.
3. **test_replication.py** checks the published estimates, a known synthetic step, singular designs, historical windows and agreement with a separate pre-period linear regression. CI checks committed values before regeneration and compares the rendered TeX inputs.
4. **coverage_panel.py** generates Table 1, the policy appendix and the linked source index. **assemble.py** expands all inputs into paper/main.tex, which incorporates the generated inputs. The prose interprets a fixed snapshot. Any data revision requires updating hashes, reviewing the prose and updating regression tests.

## Reading the single-venue sensitivity output

The response is log submissions. Time is edition minus cutoff, D indicates time at or after zero. Columns alpha, slope and tau multiply the intercept, time and D. The extra column is zero, time squared or time times D for linear, quadratic or split models respectively. Pre and post count observations on each side. Baseline is exp(alpha). Gap_pct is 100 times exp(tau) minus 100. SE is the conventional standard error of tau, df is residual degrees of freedom, and lower95 and upper95 transform the two-sided Student interval into percentages. The critical values in the script cover df 1–4 only.

With one post observation, tau is algebraically the first out-of-sample log forecast error. The split specification requires two or more post observations. Intervals assume independent Gaussian disturbances of constant variance and correct trend shape. No adjustment for multiple testing, autocorrelation, source changes or policy endogeneity is possible here. Earlier cutoffs serve as diagnostics. Other venues are contextual comparisons, not untreated controls.

The existing Apache-2.0 license is preserved. Third-party sources retain their respective rights.

## Coauthorship analysis (Appendix F)

[Chinese summary](paper/network.pdf) · [Annual graphs](results/network_annual.csv) · [Returning pairs](results/network_links.csv) · [Matched samples](results/network_matched.csv) · [Coverage](results/network_coverage.csv)

Run `python3 networks.py downloads` separately from the repository root with Python 3.14 and curl. This retrieves twelve JSON files from the [Paper Copilot snapshot](https://github.com/papercopilot/paperlists/tree/c9e8ea38d659b1bac5afd31e1c21d8054ec6d4f9) and checks SHA-256 against [the manifest](data/network_sources.csv). To run offline put the listed files in downloads/ first. Use full Git LFS files. The repository distributes aggregates only. The default make target uses the saved results. Print paper/network.html to A4 with backgrounds enabled and headers disabled to regenerate the Chinese note.

Main track only. Deduplicate by paper ID keeping the last row. ICLR all includes withdrawals and desk rejections. Accepted includes Poster, Oral, Spotlight and the two 2023 ICLR top groups. Keep distinct nonempty tilde-prefixed profiles for every author in the ID analysis. The separate name analysis folds case and whitespace and excludes apparent comma-only lists. Names can merge people or split identities. Missing profile coverage varies by edition. The 2024 ICLR snapshot has 7,404 papers versus 7,304 in the volume series. We do not splice these sources.

Each team forms a clique. Degree is the mean number of unique collaborators. Giant, multi and repeat are percentages of nodes in the largest component, nodes on multiple papers and distinct pairs on multiple papers respectively. The links table conditions on both profiles appearing in both years. The conditional percentage divides reunited pairs by earlier pairs whose two members return. Newly observed pairs refer only to the two editions compared. Matched differences are later minus earlier, in percentage points except degree. Each comparison uses 50 independent draws without replacement within each team size, resetting the generator to seed 20261228 per comparison. Minima and maxima are simulation ranges. Thinning a larger graph can remove connecting paths. This sensitivity exercise does not estimate a policy effect.

## Effect sizes (Appendix G)

After downloading the network snapshot, run `python3 effects.py downloads` and `python3 effect_note.py`. Print paper/effects.html with A4 backgrounds enabled and browser headers disabled for [the Chinese note](paper/effects.pdf). The optional path is the folder holding the twelve JSON files. The calculations use the saved annual, link, fixed-effects and joint model tables.

- [Network changes](results/network_effects.csv) use 2026 minus 2024. The three paired measures restrict focal profiles to the intersection of both years. Outside partners lie outside that intersection. The two partner groups partition each annual degree. Team size uses pooled SD and proportions use Cohen's h. Percentage level differences are in points.
- [Window contrasts](results/network_window_effects.csv) compare 2024–26 to 2022–24. Network dependence precludes treating edges as independent replicates.
- [Model blocks](results/network_model_effects.csv) give partial R-squared from the squared training RMSE ratio on identical rows and relative changes in held-out log RMSE. Negative error changes indicate better reconstruction. The tool rows use the policy model as reference. Effects of individual releases can be aliased.

## Pooled collaboration networks (Appendix H)

[Chinese note](paper/pooled.pdf) · [Sources and retained counts](results/network_pool_sources.csv) · [Effect sizes](results/network_pool_effects.csv) · [Persistence and switching](results/network_pool_links.csv) · [Balanced draws](results/network_pool_balanced.csv) · [Two windows](results/network_pool_windows.csv)

Run `python3 pooled.py downloads` from the repository root, then `python3 pool_note.py`. Print paper/pooled.html to A4 without browser headers. Use Python 3.14 with curl. A separate cache is optional. For archived replication retain the JSON files plus the ten VENUEYEAR.source files in downloads/. The public pages for IJCAI, USENIX Security and NDSS can change. Check the resulting manifests against Git before interpreting differences. The SHA-256 in the source table is computed from sorted normalized author teams (JSON serialization), independent of HTML layout. No author roster is published.

ID3 uses main-track acceptances from ICLR, ICML and NeurIPS. Name3 uses all parseable names. Suffix _same restricts both ID and name matching to identical papers with both fields. Name6 adds ACL long and short papers, EMNLP main and IJCAI main and research tracks up to but excluding Survey Track. Name8 adds NDSS accepted papers and USENIX Security technical sessions with author lists. Security bylines are parsed heuristically with affiliation removal. Name matching uses whitespace normalization and case folding. A repeated identifier within a paper excludes that list. No cross-venue manuscript text deduplication is attempted. Only paper records are counted with multiplicity. The two-window table uses names for the three conferences because ICML 2022 lacks IDs. The 18-venue submission series has different coverage and is kept separate.

Switch-only profiles have disjoint venue sets across years. Returning identities are recomputed after pooling and after each matched draw. The outside share divides a signed change by total net change and can exceed 100% when within-group degree falls. The same_sizes rows instead hold the full graph fixed and restrict focal authors to identical sorted team sizes across years. Repeated edge counts use all teams. Reproduction of the separate network module uses the original manifest, with two additional early files listed in data/pool_early.csv for this module.
