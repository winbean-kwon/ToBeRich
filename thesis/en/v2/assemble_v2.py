"""Assemble the restructured thesis (v2) into one Markdown file.
Run from thesis/en: python3 v2/assemble_v2.py -> v2/THESIS_V2.md"""
import pathlib
import re

v2 = pathlib.Path(__file__).parent
refs = (v2 / 'references.md').read_text()
parts = ['# Beyond the Reported Sharpe Ratio: Reproducing Reinforcement-Learning Portfolio Methods from Their Official Code\n', (v2 / 'abstract.md').read_text()]
for f in ['ch1_introduction', 'ch2_related_work', 'ch3_motivating_case', 'ch4_reproduction',
          'ch5_reevaluation', 'ch6_discussion', 'ch7_conclusion',
          'appendix_A_benchmark', 'appendix_B_author_system', 'appendix_C_repro_details']:
    parts.append((v2 / f'{f}.md').read_text())
parts.append(refs)
s = '\n\n'.join(p.strip() for p in parts) + '\n'
s = re.sub(r'\]\(figures/', '](../figures/', s)
(v2 / 'THESIS_V2.md').write_text(s)
body = s[s.index('# Chapter 1.'):s.index('# Appendix A.')]
print('total words', len(s.split()), '| main text (Ch1-7)', len(body.split()))
for path in sorted(set(re.findall(r'\]\(\.\./(figures/[^)]+)\)', s))):
    print('ok' if (v2.parent / path).exists() else 'MISSING', path)
