"""Build shared publication text and citation figures from versioned data."""
from pathlib import Path
from datetime import date
import json
import re
import yaml
import bibtexparser
from bibtexparser.customization import convert_to_unicode
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
GEN = ROOT / "generated"
FIG = ROOT / "figures"
GEN.mkdir(exist_ok=True)
FIG.mkdir(exist_ok=True)
meta = yaml.safe_load((ROOT / "bibliography/output-metadata.yml").read_text())
parser = bibtexparser.bparser.BibTexParser(common_strings=True)
parser.customization = convert_to_unicode
db = bibtexparser.loads((ROOT / "bibliography/publications.bib").read_text(), parser=parser).entries
def clean(s):
    return s.replace("{", "").replace("}", "").replace("--", "–")
def author(s):
    s = clean(s.strip())
    if s.lower() == "others": return "et al."
    if "," not in s: return s
    last, first = [x.strip() for x in s.split(",", 1)]
    initials = " ".join("".join(x[0] + "." for x in n.split("-") if x) for n in first.split())
    name = f"{last}, {initials}"
    return "**" + name + "**" if last == "Escobar-Sierra" else name
def ref(e):
    key=e["ID"]
    authors = ", ".join(author(a) for a in e["author"].split(" and "))
    if key == "vos2023asymmetric":
        authors = "Vos, M., et al. [**Escobar-Sierra, C.**, author 26 of 60]"
    if key in meta["corresponding"]:
        authors = authors.replace("**Escobar-Sierra, C.**", "**Escobar-Sierra, C.** (CA)")
    title=clean(e["title"])
    for species in ("Gammarus pulex","Gasterosteus aculeatus"):
        title=title.replace(species, f"*{species}*")
    venue=clean(e.get("journal",e.get("booktitle","")))
    details=", ".join(clean(e[k]) for k in ["volume","pages"] if k in e)
    if e.get("publisher"): details=", ".join(filter(None,[details,clean(e["publisher"])]))
    link=f" [DOI](https://doi.org/{e['doi']})." if e.get("doi") else (" ISBN "+e["isbn"]+"." if e.get("isbn") else "")
    return f"{authors} ({e['year']}). {title}. *{venue}*"+(f", {details}" if details else "")+"."+link
articles=[e for e in db if e["ENTRYTYPE"]=="article"]
chapters=[e for e in db if e["ENTRYTYPE"]=="incollection"]
first=sum(e["author"].startswith("Escobar-Sierra,") for e in articles)
ca=sum(e["ID"] in meta["corresponding"] for e in articles)
lines=["## Publications and research outputs","","Applicant's name in bold; CA = corresponding author.","","### Peer-reviewed journal articles",""]
for i,e in enumerate(sorted(articles,key=lambda e:-int(e["year"])),1):
    lines.extend([f"{i}. {ref(e)}",""])
lines.extend(["### Scholarly book chapters",""]+[f"{i}. {ref(e)}\n" for i,e in enumerate(chapters,1)])
lines.extend(["### Manuscripts under review",""])
for x in meta["manuscripts"]:
    lines.extend([f"{x['authors']} ({x['year']}). {x['title']} *{x['status']}*",""])
lines.extend(["### Software, datasets and research compendia",""])
for x in meta["outputs"]: lines.extend([x,""])
lines.extend(["### Science communication",""]+meta["communication"]+["","### Policy-brief contributions (publication status not confirmed)",""]+["- "+x for x in meta["policy_briefs"]])
(GEN/"publications.qmd").write_text("\n".join(lines)+"\n")
d=json.loads((ROOT/"metrics/scholar-metrics.json").read_text())
m=d["metrics"]
approx=d["annual_status"]!="verified"
years=np.array([x["year"] for x in d["annual"]])
counts=np.array([x["citations"] for x in d["annual"]])
current=int(d["as_of"][:4])
plt.rcParams.update({"font.family":"serif","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.linewidth":0.6,"svg.fonttype":"none","pdf.fonttype":42})
for projection in (False,True):
    fig,ax=plt.subplots(figsize=(5.8 if projection else 5.4,2.25))
    ax.bar(years,counts,width=.58,color=["#176b70" if y<current else "#9ab4b3" for y in years],zorder=3)
    ax.set_ylabel("Approx. annual citations" if approx else "Annual citations")
    ax.set_xticks(years)
    if projection:
        mask=years<current
        if mask.sum()>=3:
            slope,intercept=np.polyfit(years[mask]-years[mask][0],counts[mask],1)
            xx=np.arange(years[mask][0],current+4)
            yy=slope*(xx-years[mask][0])+intercept
            ax.plot(xx[xx<current],yy[xx<current],color="#3e4747",lw=1)
            ax.plot(xx[xx>=current-1],yy[xx>=current-1],color="#3e4747",ls="--",lw=1,label="Exploratory linear trend")
            ax.set_xticks(xx)
            ax.legend(frameon=False,fontsize=7,loc="upper left")
    ax.set_xticks(ax.get_xticks(), [f"{int(y)} (YTD)" if int(y)==current else str(int(y)) for y in ax.get_xticks()])
    ax.set_ylim(bottom=0)
    ax.grid(axis="y",color="#dddddd",linewidth=.5,zorder=0)
    ax.tick_params(length=3,width=.6)
    fig.tight_layout(pad=.6)
    name="citations-trend" if projection else "citations"
    for ext in ("svg","pdf"): fig.savefig(FIG/f"{name}.{ext}",bbox_inches="tight")
    plt.close(fig)
updated=date.fromisoformat(d["as_of"]).strftime("%d %B %Y").lstrip("0")
(GEN/"metrics.qmd").write_text(f"""## Research output and citation record

{len(articles)} peer-reviewed journal articles; {first} first-author articles; {ca} first- and corresponding-author articles; {len(chapters)} scholarly book chapter.

Google Scholar: {m['citations']['all']} citations; h-index {m['h_index']['all']}; i10-index {m['i10_index']['all']}.

![](figures/citations.svg){{width=75% fig-alt="Annual Google Scholar citations"}}

*Source: Google Scholar. Updated {updated}.*
""")
