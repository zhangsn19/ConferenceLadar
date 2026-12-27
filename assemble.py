"""Expand generated inputs so that all manuscript text is in one TeX file."""
from pathlib import Path
import re
root = Path(__file__).resolve().parent
source = (root/'paper/article.in').read_text()
text = re.sub(r'\\input\{results/([a-z]+)\}',
              lambda m: (root/'results'/(m[1]+'.tex')).read_text().strip(), source)
(root/'paper/main.tex').write_text(text)
