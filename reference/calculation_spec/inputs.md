# Inputs specification

## Status

- Documented from workbook evidence.
- This section records the workbook input variables and their apparent meanings.
- Confidence levels indicate how strongly the meaning is supported by workbook evidence.

## Workbook input variables with confidence levels

### Project metadata

- DATA!C2, DATA!C4, DATA!C5, DATA!C6: copied into downstream sheets
- Apparent meaning: project name or description
- Confidence: High (clearly copied through workbook)

### Geometry-related variables

- \B\ (→ DATA!E24): used in expressions like \(B/2-BI-TW/2)/1000  - Apparent meaning: width dimension
  - Confidence: Medium
- \TW\: used as \TW-CO-DIA/2  - Apparent meaning: thickness dimension
  - Confidence: Medium
- \H\: used in \H-Hw\, \IF(H>3500+Tb,...)  - Apparent meaning: height
  - Confidence: Medium
- \Tb\: used alongside \H\ in height checks
  - Apparent meaning: Uncertain (top thickness? base thickness?)
  - Confidence: Low
- \Hw\: used in pressure formulas with height scaling
  - Apparent meaning: Uncertain
  - Confidence: Low
- \HE\: used as segment or effective height
  - Apparent meaning: Uncertain
  - Confidence: Low
- \BI\: used in offset expressions
  - Apparent meaning: Uncertain
  - Confidence: Low

### Pressure and load variables

- \Ka\, \Kac\: used as multipliers in pressure formulas
  - Apparent meaning: coefficient
  - Confidence: Low (name suggests coefficient but purpose unstated)
- \q\, \QS\: used in pressure formulas; treated differently
  - Apparent meaning: Uncertain (load? surcharge? unit weight?)
  - Confidence: Low
- \COH\: used in pressure reduction with \Kac  - Apparent meaning: Uncertain
  - Confidence: Low

### Material variables

- \FCU\: used in strength checks and crack formulas
  - Apparent meaning: concrete strength
  - Confidence: Medium
- \FY\: used in reinforcement formulas
  - Apparent meaning: steel yield strength
  - Confidence: Medium
- \DIA\, \_DIA2\, \DIABB\, \DIABT\: used in circle-area formulas
  - Apparent meaning: bar diameter
  - Confidence: High
- \AS\, \ASS\, \ASBB\, \ASBT\: used as force/moment multipliers
  - Apparent meaning: reinforcement area
  - Confidence: Medium
- \d\, \dd\, \DBB\, \DBT\: used in crack-width formulas
  - Apparent meaning: effective depth
  - Confidence: Medium
- \CO\: subtracted from thickness expressions
  - Apparent meaning: cover
  - Confidence: Medium
- \Acr\: used in crack calculation
  - Apparent meaning: Uncertain
  - Confidence: Low

### Load combination variables

- \WGK\, \WQK\, \SGK\, \SQK\, \LGK\, \LQK\: used with factors 1.4 and 1.6
  - Apparent meaning: load components
  - Confidence: Low (names suggest different load types but not confirmed)

### Validation constraints in DATA sheet

The workbook imposes hard-coded limits:

- DATA!L26: wall height limit 3500 mm
- DATA!L29: concrete strength range 25–99 MPa
- DATA!L30: steel strength range 250–500 MPa
- DATA!L31: cover limit 40 mm

These constraints are workbook-specific with no stated code justification.

## Traceability

All input variables are traceable to workbook cells and named ranges.

## Note

Many variable names suggest engineering categories, but exact meanings require code reconciliation.
