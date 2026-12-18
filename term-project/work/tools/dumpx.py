import sys, zipfile, re
p = sys.argv[1]
z = zipfile.ZipFile(p)
for n in z.namelist():
    print(n, z.getinfo(n).file_size)
try:
    import openpyxl
    wb = openpyxl.load_workbook(p)
    for ws in wb:
        print("== sheet", ws.title, ws.dimensions, "merged:", ws.merged_cells.ranges)
        for row in ws.iter_rows():
            for c in row:
                if c.value is not None:
                    print(c.coordinate, repr(c.value))
except Exception as e:
    print("openpyxl fail", e)
