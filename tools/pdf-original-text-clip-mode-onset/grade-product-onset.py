# SPDX-License-Identifier: MIT
# Adapt only retained verifier source lookup and case label; frozen oracle and grader logic unchanged.
from pathlib import Path
p=Path(__file__).resolve().parent
source=(p/'grade-product.py').read_text().replace('SeparateTextObjectClipTests.cs','TextClipModeOnsetTests.cs').replace('ISO-TEXT-CLIP-SEPARATE-OBJECTS-01','ISO-TEXT-CLIP-MODE-ONSET-01')
exec(compile(source,str(p/'grade-product.py'),'exec'),{'__file__':str(p/'grade-product.py'),'__name__':'__main__'})
