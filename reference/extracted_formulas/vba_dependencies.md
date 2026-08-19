# VBA Dependency Notes

## Scope

This note records the workbook dependencies implied by the extracted VBA code in [reference/legacy_excel/RCC61 Basement Wall.xls](../legacy_excel/RCC61%20Basement%20Wall.xls). The goal is to distinguish worksheet automation and presentation behavior from true engineering dependencies.

## Observed worksheet dependencies

| VBA routine | Reads from | Writes to | Sheets affected | Notes |
| --- | --- | --- | --- | --- |
| Pr_data | None in the macro body; uses fixed ranges and current sheet state | Print area / print command | Active worksheet | The routine is a print-setup helper that targets a fixed worksheet block. |
| Pr_stability | None in the macro body; uses fixed ranges and current sheet state | Print area / print command | Active worksheet | Same pattern as Pr_data but for a different print region. |
| Pr_design | None in the macro body; uses fixed ranges and current sheet state | Print area / print command | Active worksheet | Uses two print regions on the same sheet. |
| Pr_weight | None in the macro body; uses fixed ranges and current sheet state | Print area / print command | Active worksheet | Same pattern as other print routines. |
| Pr_all | Calls Pr_data, Pr_stability, Pr_design | Selection/navigation only | DATA, STABILITY, DESIGN | Orchestrates printing across multiple sheets. |
| Wall_load | Reads the current value in K35 | Writes a formula to K35 | Active worksheet | Uses a simple algebraic rewrite of the cell value. |
| Surcharge | Reads the current value in K36 | Writes a formula to K36 | Active worksheet | Uses a simple algebraic rewrite of the cell value. |
| Text_change | Reads the current selection and font metadata | Font formatting in the selection | Current selection | Pure formatting helper. |

## Sheet and workbook interactions

- The macros reference workbook sheet names directly: DATA, STABILITY, and DESIGN.
- They do not appear to invoke external workbooks, add-ins, or hidden calculation services.
- The macros do not expose a call chain into any Python or backend implementation in this repository.

## Engineering relevance assessment

- The extracted VBA routines do not appear to implement the retaining-wall engineering calculations themselves.
- The only formulas introduced by VBA are trivial worksheet expressions of the form $1 - cellValue$ for K35/K36.
- The macros are best understood as workbook UI/printing helpers that support document output and worksheet presentation.

## Recommended interpretation for the reverse-engineering effort

Treat the workbook as a legacy reference artifact for layout and report structure, not as a direct source of engineering algorithm implementation. Any future calculation reverse-engineering should rely on manual inspection of workbook cells, formulas, and sheet contents, not on these VBA routines alone.
