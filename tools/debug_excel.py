import xlrd
from pathlib import Path

path = Path('reference/legacy_excel/RCC61 Basement Wall.xls')
wb = xlrd.open_workbook(path)
ws = wb.sheet_by_name('DATA')
for row_idx in range(ws.nrows):
    for col_idx in range(ws.ncols):
        if ws.cell_type(row_idx, col_idx) == xlrd.XL_CELL_FORMULA:
            cell = ws.cell(row_idx, col_idx)
            print('cell', xlrd.cellname(col_idx, row_idx), 'value', repr(cell.value), 'ctype', cell.ctype)
            break
    else:
        continue
    break
