# VBA Procedure Inventory

## Source

The inventory below was derived from the embedded VBA project inside [reference/legacy_excel/RCC61 Basement Wall.xls](../legacy_excel/RCC61%20Basement%20Wall.xls) using the available VBA parser output.

## Summary

- The workbook contains a small embedded VBA macro set rather than a full calculation engine.
- The extracted executable procedures are concentrated in Module1.
- No workbook-level event handlers or sheet event procedures were observed in the current extraction output.
- The VBA routines appear to be oriented toward printing, formatting, and worksheet-data manipulation rather than structural or geotechnical computation.

## Procedure inventory

| Procedure | Module | Classification | Observed behavior | Cells / sheets involved | Engineering relevance |
| --- | --- | --- | --- | --- | --- |
| Pr_data | Module1 | PRINTING / WORKBOOK_AUTOMATION | Selects a fixed print range, sets the print area, prints the active sheet, and returns focus to A1. | Range B2:K64 on the active sheet; prints current worksheet. | None observed. This is a report-print action. |
| Pr_stability | Module1 | PRINTING / WORKBOOK_AUTOMATION | Selects a different print range and prints the active sheet. | Range B2:K63 on the active sheet. | None observed. This is a report-print action. |
| Pr_design | Module1 | PRINTING / WORKBOOK_AUTOMATION | Selects two print ranges on the active sheet and prints them sequentially. | Range B2:K62 and B65:K125 on the active sheet. | None observed. This is a report-print action. |
| Pr_weight | Module1 | PRINTING / WORKBOOK_AUTOMATION | Selects a fixed print range and prints the active sheet. | Range B2:K23 on the active sheet. | None observed. This is a report-print action. |
| Pr_all | Module1 | WORKBOOK_AUTOMATION | Calls the print routines in sequence and navigates between the DATA, STABILITY, and DESIGN sheets. | Sheets DATA, STABILITY, DESIGN. | None observed. This orchestrates printing rather than computing. |
| Wall_load | Module1 | DATA_MANIPULATION | Unprotects the active sheet, selects K35, and writes a formula that evaluates to 1 minus the current value of K35. | Cell K35 on the active sheet. | Low. It mutates worksheet data using a simple algebraic expression, but it is not a structural calculation routine. |
| Surcharge | Module1 | DATA_MANIPULATION | Unprotects the active sheet, selects K36, and writes a formula that evaluates to 1 minus the current value of K36. | Cell K36 on the active sheet. | Low. It mutates worksheet data using a simple algebraic expression, but it is not a structural calculation routine. |
| Text_change | Module1 | FORMATTING / UI_HELPER | Iterates over the selected block, inspects font names/sizes, and changes them to alternate fonts. | Current selection range. | None observed. This is worksheet formatting only. |

## Notes on empty or unparsed modules

The parser output also showed empty or unpopulated module placeholders for Module2, Module4, and the sheet modules. No executable code was recovered from these entries in the current extraction.

## Conclusion

The VBA content in this workbook does not appear to contain the actual engineering calculation logic for the retaining wall design. Its main role is document-printing and worksheet formatting/data editing support.
