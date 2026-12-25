# Data dictionary

Dataset: Stack Overflow 2025 Annual Developer Survey archive (49,191 unique source rows). Source schema: raw/source_schema.csv, original bytes verified against official Git LFS pointer. See source and retrieval URLs in raw/provenance.json.

## Source selection
| Source field | Type | Meaning / use |
|---|---|---|
| ResponseId | identifier | Used only in memory to verify uniqueness, not retained. |
| MainBranch | category | Source self-description; exactly professional developer identifies professional cohort population. |
| DevType | category | Current or most recent primary role; mapped to broad mutually exclusive groups only for professional developers. Missing/unmapped roles become Other professional developers. |
| LanguageChoice, DatabaseChoice, PlatformChoice | Yes/No/NA category | Source question-level screening; missing choice is audited, not a reason to discard valid paired selections. |
| LanguageHaveWorkedWith / LanguageWantToWorkWith | semicolon-separated categories | Languages used extensively in preceding year / desired for following year. |
| DatabaseHaveWorkedWith / DatabaseWantToWorkWith | semicolon-separated categories | Database environments used / wanted. |
| PlatformHaveWorkedWith / PlatformWantToWorkWith | semicolon-separated categories | Cloud, containers/orchestration, build/package tools and IaC used / wanted. |

Missing source representations are blank or NA. List tokens trimmed and deduplicated within each answer. Paired = both used and wanted lists have ≥1 valid option in the same category. Missing list not interpreted as no use or no interest. Each response can contribute to several technology counts but only once per option and domain. Separate domains are overlapping respondent populations.

## Cohort mapping
Professional developers are those whose MainBranch equals "I am a developer by profession." They are partitioned into:
- Data & AI professionals: Data engineer, AI/ML engineer, Data scientist, Data or business analyst, Applied scientist, Database administrator or engineer, Developer, AI apps or physical AI.
- Full-stack / back-end / front-end groups: each exact matching primary role.
- Platform & DevOps professionals: DevOps engineer or professional, Cloud infrastructure engineer, System administrator.
- Other professional developers: any other or missing role.
- Other respondents: all other MainBranch values, including people who code in work/studies, learners, hobbyists, former professional developers or people supporting developers. Not assumed to be unemployed or students.
Cohorts are disjoint and broad. All respondents = sum across these seven cohorts, never an extra overlapping fact row.

## Clean tables
| Table / field(s) | Type | Definition |
|---|---|---|
| DimCategory.CategoryKey / CategorySort | Whole number | Stable project key/order, one per domain. |
| DimCategory.Category | Text | Languages, Databases, Cloud & infrastructure. |
| DimCohort.CohortKey / CohortSort | Whole number | Stable project key/order. |
| DimCohort.Cohort | Text | Mutually exclusive group described above. |
| DimTechnology.TechnologyKey | Whole number | Category-specific surrogate key. |
| DimTechnology.Technology | Text | Source technology option. Duplicate name across different domains is allowed. |
| DimTechnology.CategoryLabel | Text | Source domain display label, not a relationship field. |
| FactCoverage.CategoryKey / CohortKey | Whole number | FK pair, grain category × cohort, unique. |
| FactCoverage.Respondents | Whole number | Full archive cohort base; repeated for each domain. |
| FactCoverage.HaveAnswered / WantAnswered | Whole number | Respondents with ≥1 nonempty list option in respective field, including paired. |
| FactCoverage.Paired | Whole number | Respondents who answered both lists. Denominator of technology rates. |
| FactCoverage.HaveOnly / WantOnly / Neither | Whole number | Non-paired coverage categories. Paired + these 3 equals Respondents. |
| FactTechnology.CategoryKey / CohortKey / TechnologyKey | Whole number | FK triple, grain category × cohort × technology, unique. |
| FactTechnology.UsedCount | Whole number | Number of paired respondents who selected the technology as used. |
| FactTechnology.WantedCount | Whole number | Number of paired respondents who selected as wanted. |
| FactTechnology.BothCount | Whole number | Paired respondents selecting it as used and wanted. |
| FactTechnology.NewInterestCount | Whole number | WantedCount minus BothCount. |
| FactTechnology.UsedOnlyCount | Whole number | UsedCount minus BothCount. |

Derived rates: Used / Paired, Wanted / Paired, NewInterest / Paired. Continuation = Both / Used if Used > 0; threshold Used≥100 for continuation ranking only. Net gap PP = 100 × (Wanted − Used)/Paired. These are stated preferences, not observed migration or future adoption forecasts. Rows with observed zero count retained. Coverage and technology counts must be aggregated across disjoint cohorts before computing rates, never average cohort rates unweighted.

## Raw and QA files
Official schema and raw/provenance.json preserve source SHA, byte count, URLs, retrieval date, license and validation. raw/coverage_extract.csv and raw/technology_extract.csv are anonymized pre-model aggregate extraction inputs, not original respondent data; exact source field labels and counts retained. quality/source_profile.csv profiles selected columns before extraction. Before/after profiles count missing/distinct values in aggregate rows; quality_report.json has checks and full cohort KPIs. quality/all_cohort_summary.csv reports current and desired shares by domain/tool across all cohorts; ratios are decimal fractions except GapPP (percentage points).
