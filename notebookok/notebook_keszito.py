"""A roller_notebook.py ("# %%" cellahatáros fájl) átalakítása Jupyter notebookká.
Használat (WSL, symbrim-dev): python notebook_keszito.py roller_notebook.py kimenet.ipynb [kormanyzas|hajtas|onstabil] [parameterkeszlet1|parameterkeszlet2|mindketto]
A lefuttatott notebook: jupyter nbconvert --to notebook --execute --inplace kimenet.ipynb"""
import re
import sys

import nbformat as nbf

src, dst = sys.argv[1], sys.argv[2]
mode = sys.argv[3] if len(sys.argv) > 3 else None
param_set = sys.argv[4] if len(sys.argv) > 4 else None
text = open(src, encoding="utf8").read()
if mode:
    text = re.sub(r'^MODE = "[a-z]+"', f'MODE = "{mode}"', text, count=1, flags=re.M)
if param_set:
    text = re.sub(r'^PARAM_SET = "[a-z0-9_]+"', f'PARAM_SET = "{param_set}"', text, count=1, flags=re.M)
chunks = re.split(r"^# %%", text, flags=re.M)
cells = []
for ch in chunks[1:]:
    first, _, body = ch.partition("\n")
    if first.strip().startswith("[markdown]"):
        md = "\n".join(l[2:] if l.startswith("# ") else l.lstrip("#") for l in body.strip("\n").splitlines())
        cells.append(nbf.v4.new_markdown_cell(md))
    else:
        title = first.strip()
        code = (f"# {title}\n" if title else "") + body.strip("\n")
        cells.append(nbf.v4.new_code_cell(code))
nb = nbf.v4.new_notebook()
nb.cells = cells
nbf.write(nb, dst)
print("cells:", len(cells), "->", dst)
