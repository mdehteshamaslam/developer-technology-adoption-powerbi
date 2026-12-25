# StackScope | Developer Technology Adoption & Skills Roadmap
### Technology analytics • Stack Overflow Developer Survey 2025 • Power BI-ready

**[Live Interactive Dashboard](https://mdehteshamaslam.github.io/developer-technology-adoption-powerbi/)** · [Source dataset](https://survey.stackoverflow.co/2025/technology)

![StackScope dashboard preview](preview.png)

## 1. Business problem

Engineering enablement teams need evidence to allocate learning budgets across established tools, emerging interests and role-specific needs. This independent project answers: Which technologies were used, which are wanted, where is incremental interest strongest, and how do these patterns differ across developer cohorts? It is an exploratory survey analytics project, not a market-share or demand forecast.

## 2. Source and provenance

- Publisher: Stack Overflow / Stack Exchange, 2025 Annual Developer Survey.
- Official technology results: https://survey.stackoverflow.co/2025/technology
- Methodology: https://survey.stackoverflow.co/2025/methodology
- Archive: https://github.com/StackExchange/Survey/tree/main/packages/archive/2025
- Exact CSV: https://media.githubusercontent.com/media/StackExchange/Survey/main/packages/archive/2025/results.csv
- Questionnaire schema: https://media.githubusercontent.com/media/StackExchange/Survey/main/packages/archive/2025/schema.csv
- Retrieved 25 December 2026 (IST). Official CSV: 140,893,245 bytes; SHA-256 `2d1f65308877282edfb4470520eabbc08cb499118432a3dcec6a66c086aa2baa` verified against publisher's Git LFS pointer. Schema SHA-256 and extraction hashes recorded in raw/provenance.json.
- License: publisher's ODbL 1.0 database license and DbCL 1.0 individual contents license; attribution and share-alike apply. See DATA_LICENSE.md and https://github.com/StackExchange/Survey#license-and-data-attribution.
- The downloaded source contains 49,191 unique response IDs and 172 columns. The published methodology describes 49,009 responses used on the site. The discrepancy is unresolved: our denominator follows the actual archived CSV and the explicit rules below, not the publisher's displayed charts. The original microdata were processed locally and not redistributed: IDs, free text, demographic, location and compensation fields are unnecessary. The included raw folder contains the verified official schema, provenance and two anonymous aggregate extracts. The original verified file can be obtained from the publisher via acquisition script.

## 3. Reproducible cleaning and transformations

1. Validate source byte count, SHA-256, CSV shape, response IDs and exact duplicate rows. Stop instead of silently deduplicating if a new source exhibits unexpected integrity failures.
2. Select only the respondent ID (for uniqueness validation), branch, developer role, and language/database/platform question indicators and multi-select answers. Never export source identifiers or individual records.
3. Create seven mutually exclusive role cohorts using MainBranch and DevType: Data & AI, full-stack, back-end, front-end, platform/DevOps, other professional developers and other respondents. See scripts/acquire.py for exact rules. Preserve other respondents as a separate denominator; do not assume professional status from role alone.
4. Parse semicolon-delimited answers; trim spaces, ignore blank/NA tokens, deduplicate within a response, preserve distinct case-sensitive source names. Treat blank/NA lists as unanswered rather than no usage. No technology label corrections were required. Record question-indicator inconsistencies; a missing indicator with actual selections is counted from the selections (640 language, 430 database, 689 platform cases); no explicit negative indicator with selections was found.
5. Require *both* nonempty used and wanted lists in the same category to enter its paired base. Missing answers are excluded rather than imputed; 27,079 languages (55.0%), 19,733 databases (40.1%), 19,415 cloud/platform (39.5%). These are overlapping domain samples, not three unique-person totals.
6. For each category, cohort and technology count the distinct paired respondent sets: Used, Wanted, Both, NewInterest = Wanted minus Both, UsedOnly = Used minus Both. Use zero only for actual absent selections in that paired group. Generate category, cohort and technology dimensions, and separate coverage and technology facts.
7. Validate non-negative integer counts, identities and bounds (Both ≤ min(Used,Wanted), Used and Wanted ≤ paired base). No continuous numeric metrics are used, so outlier winsorization is inappropriate. The minimum 100 current users for continuation ranking is a stability heuristic, not an exclusion from the dataset.
8. Run independent source verification and JavaScript calculation tests. 798 technology fact rows (114 category-specific options × 7 cohorts), 21 coverage rows, zero duplicate fact keys, null aggregate values or orphan keys. Zero duplicate IDs, exact duplicate source rows and malformed rows. All 114 option totals and all paired denominators independently reconcile. See quality/verification.txt, quality/quality_report.json, before/after profiles and quality/data_dictionary.md.

## 4. KPI definitions

| KPI | Definition |
|---|---|
| Paired base | Respondents with both nonempty used and wanted lists in the selected category/cohort |
| Coverage | Paired base / archive respondents in cohort |
| Used rate | Used count / paired base |
| Desired rate | Wanted count / paired base |
| New interest | Wanted count less respondents who already used and wanted this tool |
| Net gap | 100 × (wanted rate − used rate), percentage points |
| Continuation | Both / used count (among current users); blank if zero used |

Counts across technologies and categories are non-additive because each person can select multiple options. Cohorts are disjoint, so counts can be aggregated across cohorts for a single technology and category. A desired selection is stated interest, not observed adoption or retention.

## 5. Dashboard and analysis

Open index.html in a current desktop/mobile browser, no server or external libraries required. Use category, cohort, focus technology, ranking and search filters; compare used vs wanted and cohort benchmarks, view technology detail and export filtered results to CSV. Focus chart compares all seven cohorts for one tool regardless of the main cohort selector. Rankings and cards respect selected category/cohort; table search narrows detail rows. Reset restores baseline. The preview uses baseline language data. 

| Domain | Paired base | Key findings |
|---|---:|---|
| Languages | 27,079 | JavaScript used by 17,896 (66.1%); Python wanted by 12,419 (45.9%); Rust attracts 5,839 new-interest selections (21.6%), with desire 34.2% vs use 15.7% (+18.5pp) |
| Databases | 19,733 | PostgreSQL leads use (11,528), desire (11,863) and new interest (2,354) |
| Cloud & infrastructure | 19,415 | Docker leads usage (14,196; 73.1%); Kubernetes has 2,715 new-interest selections (14.0%), +6.4pp |

**Actions:** Prioritize Python and PostgreSQL fundamentals for analysts and engineers; keep Docker training accessible and pilot Kubernetes learning for interested teams. Among Data & AI professionals (1,296 paired language responses), Python already has 1,141 users (88.0%); among 1,037 paired database responses in that cohort, DuckDB attracts 160 new-interest selections. Treat these as reasons to test workshop demand, not to unconditionally adopt tools. Rust is a candidate for a targeted opt-in training pilot rather than an organization-wide mandate. Validate with internal skills inventory, costs, role constraints and measurable training outcomes.

## 6. Limitations

Self-selected, online, cross-sectional survey; response noncoverage is substantial and differs by domain and cohort. No survey weights or representative inference, no forecasting, and no causal conclusions. Use and desire are self-reported, options multi-select, and survey definitions may differ from actual work. Choice-question discrepancies are documented, not hidden. Archived/published row-count differences remain unresolved. Broad role groups are analyst-defined. The paired-answer approach improves comparability but may introduce selection bias. No confidential or person-level data are included.

## 7. Run and recreate in Power BI

Download and extract the complete project ZIP. The directory layout is authoritative for scripts; if GitHub's upload UI displays files flat, the ZIP preserves all folders. From the extracted root:

- Open `index.html` for the dashboard.
- Run `python scripts/clean.py` to rebuild from included aggregate extracts.
- Run `python scripts/verify.py` to independently validate aggregate identities and KPIs.
- Run `node scripts/test-logic.js` (Node 18+) to verify interactive calculations.
- To recreate the full ETL from the official source (internet access needed), run `python scripts/acquire.py --retrieved YYYY-MM-DD`, then clean and verify; optionally download the official CSV to a private temporary location and pass `--input /path/to/results.csv` to acquisition and `--source /path/to/results.csv` to verification. Match the recorded source hashes to reproduce this snapshot. The source archive may evolve.
- In Power BI Desktop, load the five CSVs in data/ using Get Data > Text/CSV. Establish the documented one-to-many single-direction relationships, import the theme, create each DAX measure, add slicers and charts according to powerbi/Model.md and powerbi/Measures.dax. Power BI Desktop was not available here; no native PBIX or DAX engine execution is claimed.
- Optional preview rebuild: install requirements.txt then run `python scripts/preview.py`.

## 8. Project files

- index.html / preview.png: functional self-contained dashboard and static preview.
- raw/: original questionnaire schema, provenance and anonymized aggregate extracts (not the source microdata).
- data/: dimensional model CSVs.
- scripts/: acquisition, cleaning, build template, verification, interactive logic test and preview generator.
- quality/: data dictionary, before/after profiling, cohort summary, integrity and verification report.
- powerbi/: model diagram instructions, relationship design, DAX definitions and theme.
- DATA_LICENSE.md: publisher attribution, reuse obligations and adaptation notes.

Independent analytics portfolio project for Mohd Ehtesham. Not affiliated with Stack Overflow.
