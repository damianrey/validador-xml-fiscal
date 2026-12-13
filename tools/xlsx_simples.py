"""Leitor mínimo de .xlsx (sem dependências): devolve {planilha: [linhas]} com valores como texto."""
import sys, zipfile, re
import xml.etree.ElementTree as ET
NS={"m":"http://schemas.openxmlformats.org/spreadsheetml/2006/main","r":"http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
def col(ref):
    s=re.match(r"[A-Z]+",ref).group(0); n=0
    for c in s: n=n*26+ord(c)-64
    return n-1
def ler(path):
    z=zipfile.ZipFile(path)
    ss=[]
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si",NS):
            ss.append("".join(t.text or "" for t in si.iter("{%s}t"%NS["m"])))
    wb=ET.fromstring(z.read("xl/workbook.xml"))
    rels={r.get("Id"):r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    out={}
    for sh in wb.find("m:sheets",NS):
        tgt=rels[sh.get("{%s}id"%NS["r"])]; tgt=tgt.lstrip("/"); tgt=tgt if tgt.startswith("xl/") else "xl/"+tgt
        rows=[]
        for row in ET.fromstring(z.read(tgt)).iter("{%s}row"%NS["m"]):
            d={}
            for c in row.findall("m:c",NS):
                v=c.find("m:v",NS); t=c.get("t")
                if t=="s" and v is not None: val=ss[int(v.text)]
                elif t=="inlineStr": val="".join(x.text or "" for x in c.iter("{%s}t"%NS["m"]))
                else: val=v.text if v is not None else ""
                d[col(c.get("r"))]=val
            rows.append([d.get(i,"") for i in range(max(d)+1)] if d else [])
        out[sh.get("name")]=rows
    return out
if __name__=="__main__":
    for n,rows in ler(sys.argv[1]).items():
        print("== sheet",n,len(rows))
        for r in rows[:int(sys.argv[2]) if len(sys.argv)>2 else 5]: print("  ",[x[:45] for x in r][:14])
