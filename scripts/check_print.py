"""Verify the typeset edition against the single text source with pdftotext."""
import re,subprocess
from pathlib import Path
text=subprocess.check_output(['pdftotext','-layout','content/ARL-1.0.pdf','-']).decode()
pages=text.strip().split('\f')
assert len(pages)==5
result=[]
for i,page in enumerate(pages,1):
 rows=page.strip().splitlines()
 assert rows[0].split()==['AlephN','ARL-1.0','/','ENGLISH']
 assert rows[-1].split()==['alephn.org/licenses/arl-1.0',str(i).zfill(2),'/','05']
 result+=(' '.join(rows[1:-1])).split()
assert result==Path('content/ARL-1.0.txt').read_text().split()
print('All five pages match the text after removing running heads, folios and whitespace.')
