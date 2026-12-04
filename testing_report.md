# External User Testing Report

## Product and scope

- Product: Investment Club Research Dashboard
- Public URL: https://investment-club-dashboard.onrender.com/
- Repository: https://github.com/Yousef-fouad/investment-club-dashboard
- Test date: 4 December 2026
- Sources of evidence: actual terminal output, browser checks recorded before the interruption, and resumed local/public checks. External feedback is reported separately from developer tests.

## External feedback: all five recommendations

A finance professional outside OIM6301 tried the deployed product. Initial feedback requested more colour and hover options; subsequent feedback identified table synchronisation, mobile layout and clearer AI rejections. The tester's identity and employment details are omitted from this public report. No external retest is claimed.

| Recommendation | Implementation | Verification |
| --- | --- | --- |
| More colour | Blue revenue, teal income, purple margin; matching KPI accents; green selected comparison company and grey peers. | Prior local browser canvas checks confirmed colours; audit runs all company/metric combinations. |
| Hover options | Both charts show company, fiscal year, metric and formatted values; comparison also shows ticker. Historical points enlarge; comparison bars gain an outline. | Prior browser checks read Apple 2020 revenue $274.515 billion and Apple 2025 comparison revenue $416.161 billion; pixel counts changed on hover. |
| Table synchronisation | Every financial/verification/benchmark table carries one shared company/year/metric context. Marimo stale/loading outputs are hidden behind “Updating results…” during reactive refreshes. | Eight automated state changes check row coverage, labels, ranking order and Python/SQL agreement. Prior browser checks observed hidden stale rows and updating messages. |
| Mobile layout | Below 700 pixels filters stack; selected start/end years remain visible. Table containers allow horizontal scrolling and page sections can shrink. | Prior browser checks at 390×844 showed one filter column and page width equal to viewport width (390). Desktop 1280×900 retained three columns and no page overflow. |
| AI rejection messages | Explicit out-of-range years are rejected before an API call; messages identify the year, list supported companies/years and explain that forecasts are unavailable. Validated rejection metadata identifies unsupported companies. | Offline tests cover 2019, 2030 and 2026–2030, Tesla and Berkshire Hathaway. Recorded live requests accepted Apple and rejected Tesla explicitly. |

The source data, financial calculations, four fixed SQL queries, question-mark parameters, independent Python calculation, API provider/model and dependency files are preserved. The only new question parsing converts explicit year tokens to integers; it does not change financial rows. No source rows are removed or rewritten.

## Actual automated results in the resumed run

Commands executed from the project root:

```powershell
uv run marimo check dashboard.py
uv run python audit_checks.py
uv run python feedback_checks.py
uv run python dashboard.py
```

Actual completion output:

```text
Marimo check passed
Local audit checks passed; no source data rows changed
Feedback regression checks passed; no paid API calls or source data changes
Notebook execution passed
```

The audit verified:

- Seven expected table counts: 15, 18, 12, 13, 3340, 344 and 30.
- Two views; seven primary keys, six foreign keys, 13 CHECK constraints, 41 NOT NULL constraints and two UNIQUE constraints.
- Financial join: 30 rows before, 30 after; no duplicate or missing company-year combinations.
- Five companies × six annual periods, USD, source-address structure and margin calculations.
- All five supplied 2025 revenue/income reference pairs.
- Initial AI form, 12 invalid-response cases, fenced/duplicate JSON rejection, required model settings and service-error handling.
- Mocked interpretations through the real DuckDB query: Apple revenue $416.161 billion, Microsoft income $101.832 billion, NVIDIA margin 55.85%, and six Amazon revenues.
- Five companies × three metrics for 2024–2025.
- No environment/database paths in available history and no configured key/token patterns in committed files.

The additional feedback checks passed these eight states, including returning to earlier selections:

| Company | Years | Metric |
| --- | --- | --- |
| Apple | 2020–2025 | Revenue |
| Microsoft | 2021–2023 | Net income |
| NVIDIA | 2025 | Net profit margin |
| Amazon | 2022 | Net income |
| Alphabet | 2020–2024 | Revenue |
| Apple | 2025 | Net profit margin |
| Microsoft | 2020–2025 | Revenue |
| Apple | 2020–2025 | Revenue |

Each state checked all three table contexts, financial/verification row counts, five benchmark rows, ranking order and independent verification. Amazon's negative 2022 income and margin are retained.

## Browser evidence and limits

Before the interruption, local browser regression checks passed three mobile transitions (Microsoft 2021–2023 income, NVIDIA 2025 margin, Amazon 2022 income) and three desktop transitions (Alphabet 2020–2024 margin, Microsoft 2025 income, Apple 2020–2025 revenue). The initial Amazon browser assertion expected a trailing zero that the table formatter omitted; correcting the test expectation from -0.529590 to -0.52959 produced a passing rerun. Financial values did not change.

A browser mutation observer recorded all three stale table outputs hidden with “Updating results…”. Tooltips, point enlargement, bar outlines, visible green/grey bars and changes to purple margin charts were observed.

In the resumed run, the integrated browser connector repeatedly lost page access. Native Chrome access recovered the Render console and public application. The console initially showed successful live deployment of the earlier benchmarking commit `52be856`; public Apple KPIs, financial rows, Python/SQL PASS, AI form and benchmark rows were visible. Updated deployment verification is recorded below after publication.

These are viewport/browser checks, not physical-phone or touch-device certification. There is no Render 512 MB memory/load-test certification. Historical SEC figures were not independently authenticated against filings, and the original download date remains unrecorded.

## Assignment evidence and remaining submission work

| Requirement from the supplied instructions and README draft | Evidence/status |
| --- | --- |
| Plan committed before implementation | `998d4b3` precedes database implementation `a7827e5`; original plan text preserved. |
| Usable product on the student's own database | DuckDB-backed Marimo dashboard; public Render URL. |
| Real external data and SQL join | SEC financial CSV; company/asset/current-ticker join retains 30 rows. |
| Independent Python verification | CSV loop versus SQL margins; PASS and year/row coverage checks. |
| Required AI step | OpenRouter + anthropic + exact required DeepSeek model/base URL/thinking/token settings; validated parameters and fixed SQL. |
| External testing and implemented feedback | Five recommendations documented above; no invented external retest. |
| Seven README sections, title, public/code links | Final README includes the seven named sections from the existing draft and current source line references. |
| Going Further | Cross-company ranking and unweighted benchmark average. |
| WebEx walkthrough and submission | Outstanding: user must record, add the link and submit. |

The professor's complete original assignment brief was not present in this repository or the inspected course folder. Attempts to retrieve the course website did not succeed. Consequently this report checks the supplied requirements and seven-section draft; it does not claim independent verification of an unavailable full marking rubric.

## Security, files and deployment

- The environment file and DuckDB database remain ignored and are not staged.
- Worktree and history scans check credentials without printing their values.
- Source CSVs, database builders and dependency files are unchanged.
- Six byte-identical files in `db/data/data/` are pre-existing, tracked, unused copies; retained rather than deleted. Ignored caches and the virtual environment are not published.
- No course-repository files were modified.
- Deployment status: redesigned public dashboard successfully opened and manually checked on 4 December 2026.

## Final public deployment verification — 4 December 2026

Manual checks were performed on the public Render dashboard following the redesign and publication of the stylesheet and dark theme configuration.

| Test | Result |
| --- | --- |
| Public website accessibility | PASS |
| Dark theme and redesigned interface | PASS |
| Colour-coded KPI cards | PASS |
| Company filter: Apple to Alphabet | PASS |
| Historical chart updates | PASS |
| Interactive hover tooltips | PASS |
| Apple 2025 revenue through AI | PASS: $416.161 billion |
| Alphabet 2025 revenue | PASS: $402.84 billion |
| Alphabet 2025 net income | PASS: $132.17 billion |
| Alphabet 2025 net profit margin | PASS: 32.81% |
| Independent Python versus SQL verification | PASS: all six annual periods |

A temporary "Failed update value" notification appeared during initial inspection but did not prevent the subsequent demonstrated functions from working.

The redesigned interface was visually inspected on desktop. Mobile responsiveness and exhaustive regression tests were not repeated after the final redesign.

The demonstrated core functionality is operational on the public deployment. No further feature development is planned.


## Final public deployment verification — 4 December 2026

Manual checks were performed on the public Render dashboard following the redesign and publication of the stylesheet and dark theme configuration.

| Test | Result |
| --- | --- |
| Public website accessibility | PASS |
| Dark theme and redesigned interface | PASS |
| Colour-coded KPI cards | PASS |
| Company filter: Apple to Alphabet | PASS |
| Historical chart updates | PASS |
| Interactive hover tooltips | PASS |
| Apple 2025 revenue through AI | PASS: $416.161 billion |
| Alphabet 2025 revenue | PASS: $402.84 billion |
| Alphabet 2025 net income | PASS: $132.17 billion |
| Alphabet 2025 net profit margin | PASS: 32.81% |
| Independent Python versus SQL verification | PASS: all six annual periods |

A temporary "Failed update value" notification appeared during initial inspection but did not prevent the subsequent demonstrated functions from working.

The redesigned interface was visually inspected on desktop. Mobile responsiveness and exhaustive regression tests were not repeated after the final redesign.

The demonstrated core functionality is operational on the public deployment. No further feature development is planned.

