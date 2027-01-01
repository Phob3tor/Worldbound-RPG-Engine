"""Compile the hand-curated original taxon catalog. Group names are game categories."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
src=ROOT/'scripts/wild_animals_source.txt'
rows=[]
for num,line in enumerate(src.read_text().splitlines(),1):
 if not line or line.startswith('#'):continue
 if line.startswith('@'):
  grp,an,size,mov,hab,tag=line[1:].split('|');continue
 p=line.split('|')
 if len(p)==9:p.append('')
 assert len(p)==10,(num,line)
 n,g,sc,kind,a,z,m,h,v,t=p
 rows.append([grp,n,g,sc,kind,a or an,z or size,m or mov,h or hab,v,t or tag])
(ROOT/'scripts/wild_animals.tsv').write_text('\n'.join('|'.join(r) for r in rows)+'\n')
print('Taxon records:',len(rows))
