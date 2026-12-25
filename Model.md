# Build StackScope in Power BI Desktop

The model is a **two-fact dimensional model** with conformed category and cohort dimensions. Both facts contain aggregate counts, not source respondents. Multi-select counts are non-additive across tools and domains. No person-level bridge, row IDs or exact respondents are published.

## CSV imports and relationship design
Use Get Data > Text/CSV; import the five files from the data folder after extracting the ZIP. Rename tables to the filenames without extensions. All keys, sort columns and counts are Whole number; labels are Text. Set key columns to Do not summarize. The category label in DimTechnology is for display / filtering choices only, not a relationship to DimCategory. Do not create a fact-to-fact or many-to-many link.

| One side | Many side | Cardinality |
|---|---|---|
| DimCategory[CategoryKey] | FactCoverage[CategoryKey] | 1:* |
| DimCategory[CategoryKey] | FactTechnology[CategoryKey] | 1:* |
| DimCohort[CohortKey] | FactCoverage[CohortKey] | 1:* |
| DimCohort[CohortKey] | FactTechnology[CohortKey] | 1:* |
| DimTechnology[TechnologyKey] | FactTechnology[TechnologyKey] | 1:* |

Each relationship is active, single-direction from dimension to fact. DimCategory has three rows, DimCohort seven, DimTechnology 114 category-specific tool rows. FactCoverage has 21 category/cohort combinations; FactTechnology has 798 category/cohort/tool combinations. The same tool label (e.g. Supabase) may appear in different categories: use the surrogate TechnologyKey, not the display label, for relationships. Set DimCategory[Category] Sort by CategorySort and DimCohort[Cohort] Sort by CohortSort.

## Measures
Copy one definition at a time from Measures.dax into Power BI. Format counts integer with thousand separators, rates percent to 1 decimal, Net Gap PP number to 1 decimal with "pp" label. All counts require a single domain, and tool metrics require one TechnologyKey. This prevents summing across overlapping technologies or repeated domain-level respondents. Coverage base stays unchanged when a technology is selected because the technology dimension only filters FactTechnology. Avoid visual totals that imply unique people across tools.

## Recreate report
1. Use a custom 16:10 canvas or 16:9 widescreen and import theme.json via View > Themes. Add navy title bar with source attribution, cohort and extraction date.
2. Slicer DimCategory[Category] single-select, default Languages. DimCohort[Cohort] dropdown, allow clear for all or single cohort. For technology-focus slicer, create a second discrete disconnected table via Modeling > New Table:
       FocusTechnology = SELECTCOLUMNS ( DimTechnology, "TechnologyKey", DimTechnology[TechnologyKey], "Technology", DimTechnology[Technology], "CategoryLabel", DimTechnology[CategoryLabel] )
   Use same category selection as visual filter on this slicer (or filter manually to category) and choose one focus key. For the cohort comparison chart use copies of [Used Rate] and [Wanted Rate] wrapped with CALCULATE(..., TREATAS(VALUES(FocusTechnology[TechnologyKey]), DimTechnology[TechnologyKey])) and guard HASONEVALUE(FocusTechnology[TechnologyKey]). Set focus slicer interaction only on cohort chart. Alternatively use the ordinary DimTechnology slicer for the cohort chart only via Edit interactions.
3. Four cards: [Paired Respondents], [Top Used Technology], [Top Wanted Technology], [Top New Interest Technology]. Add [Paired Coverage Rate] subtitle or nearby reference. Default domain values: 27,079 / JavaScript / Python / Rust.
4. Horizontal clustered bar: axis DimTechnology[Technology], [Used Rate], [Wanted Rate], Top 8 by [Used Count], descending. In this single-domain visual technology labels resolve to unique keys. Change visual Top N measure or add a field parameter for desired rate/new-interest count/gap/eligible continuation rank. Format 0–100% fixed x axis and distinct colors.
5. Cohort chart: DimCohort[Cohort] with focused [Used Rate]/[Wanted Rate], matching selected technology. Turn off cohort slicer interaction for this panel so the seven cohort benchmarks remain visible; show paired base in tooltip. Use selection as focus review instead of mixing cohorts.
6. Matrix: DimTechnology[Technology] rows, [Used Count], [Wanted Count], [Both Count], [New Interest Count], [Used Rate], [Wanted Rate], [Net Gap PP], [Continuation Rate]. Sort descending by desired metric, apply conditional formatting to Net Gap PP, disable misleading totals. Apply [Used Count] >=100 only when ranking continuation; this threshold is an analyst-selected stability rule (not a statistical test).
7. Coverage cards: [Have List Respondents], [Want List Respondents], [Outside Paired Base]. Reset bookmark to Languages, all cohorts, current use; select Rust in focus slicer. Provide explanatory notes: paired denominator excludes missing lists; stated interest is not adoption forecast; self-selected survey sample.
8. Verify: Languages base 27,079; JavaScript used 17,896 (66.1%); Python wanted 12,419 (45.9%); Rust new interest 5,839 (21.6%). Databases base 19,733; PostgreSQL used 11,528 and wanted 11,863. Cloud base 19,415; Docker used 14,196; Kubernetes new interest 2,715. Data & AI professionals, Languages base 1,296, Python used 1,141. Data & AI professionals, Databases base 1,037, DuckDB new interest 160.

Native Power BI Desktop and DAX runtime were not available; no PBIX claimed. Measures are provided for manual import and Power BI recreation. The browser dashboard is a separately verified interactive implementation of the same formulas.
