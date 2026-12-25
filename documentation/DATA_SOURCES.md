# Data sources and redistribution

Policy and source pages checked 2026-12-25. Original download dates are not known.

## EPA environmental monitoring

- Provider: U.S. Environmental Protection Agency (EPA), Air Quality System (AQS), AirData.
- Source portal: https://www.epa.gov/outdoor-air-quality-data
- Daily files: https://www.epa.gov/outdoor-air-quality-data/download-daily-data
- File-format documentation: https://aqs.epa.gov/aqsweb/airdata/FileFormats.html
- Reuse statement: https://www.epa.gov/outdoor-air-quality-data/do-i-need-request-permission-use-monitoring-data-and-graphics-airdata
- Citation guidance: https://www.epa.gov/outdoor-air-quality-data/how-do-i-cite-data-and-graphics-obtained-airdata-website

EPA identifies AQS ambient monitoring data as public domain. The supplied county-filtered source files use the standard AQS daily summary layout and contain three parameter codes: 88101 (PM2.5, micrograms per cubic meter at local conditions), 62101 (outdoor temperature, degrees Fahrenheit), and 62201 (relative humidity, percent). The rows identify Massachusetts (state FIPS 25), Suffolk County (county FIPS 025).

The deposit includes 26,135 records from 21 local county/parameter/year files spanning 2013–2019, consolidated with field names and source-member/row identifiers. The large national CSVs, duplicate EPA ZIPs, redundant master table and 2020–2023 environmental records were not used for the final benchmark and are not redistributed. Original AQS date-of-last-change fields are preserved; they are source record timestamps, not download dates.

All 2,556 daily observed aggregates and site counts produced by the preprocessing script were verified against both supplied synthetic inputs within numerical rounding precision. See `validation/`. The local files were supplied by the researcher; the exact national-file download dates and original filtering/export procedure have not been independently established.

Suggested citation: U.S. Environmental Protection Agency. Air Quality System Data Mart (AirData). https://www.epa.gov/outdoor-air-quality-data. Add the original access date when known.

## Annual asthma case counts

Likely source: Massachusetts Department of Public Health, Environmental Public Health Tracking (MA EPHT) asthma data.

- Public data portal: https://www.mass.gov/info-details/ma-epht-asthma
- Public data and confidentiality: https://www.mass.gov/info-details/about-ma-epht
- EOHHS terms: https://www.mass.gov/policy-advisory/executive-office-of-health-and-human-services-terms-of-use
- EOHHS reproduction policy: https://www.mass.gov/policy-statement/permissions-to-reproduce-content-or-images

The supplied screenshot shows an aggregated Suffolk County table for both sexes and total age group, 2013–2023. The case counts were transcribed into `data/raw/suffolk_annual_asthma_case_counts_2013_2023.csv`; the seven model-year totals, summing to 46,267, match both supplied input datasets exactly. Years 2020–2023 are retained solely to document the excluded period. No age-adjusted rates, statewide counts, photos, webpage design or screenshot are reproduced.

MA EPHT publishes aggregated county ED-visit and hospitalization counts. The table's cropped heading does not establish which endpoint was selected, and the precise export, download date, agency-specific conditions, and independent match to the current portal have not been verified. The original study figures used the label "ED visits"; that is the researcher's stated interpretation, not an independently confirmed diagnosis/endpoint. **Before public deposit, verify the exact source and outcome definition and any data-specific restrictions.** Confirm with the original export or MA EPHT (DPH-MA-EPHT@state.ma.us). If the endpoint differs, correct the poster and archived figure labels before publishing.

The U.S. Copyright Office distinguishes individual facts from protected original presentations and compilations (https://www.copyright.gov/register/tx-databases.html). The deposit selectively transcribes numerical counts, not the original webpage or report layout. No patient-level records, medical charts, addresses of patients, or identifying health information are present. No exclusive rights are claimed over the reported annual facts.

## Derived data and figures

The paired synthetic cases are produced by the study's generator and must never be misrepresented as observed daily encounters. The result tables and original figures are generated from those inputs. The code is MIT and original authored figure/text contributions are CC BY 4.0; the underlying data retain their source rights.

## Deposit policy

Zenodo requires depositors to possess appropriate dissemination rights and state the applicable license(s):
- https://about.zenodo.org/terms/
- https://about.zenodo.org/policies/
- https://help.zenodo.org/docs/deposit/describe-records/licenses/

The EPA component is cleared by its published reuse statement. The aggregate annual outcomes have no direct patient-level identifiers; exact MA EPHT provenance/conditions and endpoint must be checked before making the deposit public. The package does not include third-party article PDFs, the copyrighted table presentation, or licensed illustration assets.
