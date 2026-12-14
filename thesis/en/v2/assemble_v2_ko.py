"""Assemble the Korean companion (v2/ko/*_KO.md) into v2/THESIS_V2_KO.md, the counterpart of assemble_v2.py.
Run: python3 thesis/en/v2/assemble_v2_ko.py"""
import pathlib
import re

v2 = pathlib.Path(__file__).parent
ko = v2 / 'ko'
NOTE = re.compile(r'\n> 영어판 `[^`]*`의 한글판이다\.[^\n]*\n')
head = ('# Beyond the Reported Sharpe Ratio: Reproducing Reinforcement-Learning Portfolio Methods from Their Official Code (한글판)\n\n'
        '> 영어판 `THESIS_V2.md`의 한글판을 하나로 합친 파일이다. 영어판이 기준이다.')
parts = [head]
for f in ['abstract', 'ch1_introduction', 'ch2_related_work', 'ch3_motivating_case', 'ch4_reproduction',
          'ch5_reevaluation', 'ch6_discussion', 'ch7_conclusion',
          'appendix_A_benchmark', 'appendix_B_author_system', 'appendix_C_repro_details']:
    s = (ko / f'{f}_KO.md').read_text()
    first, rest = s.split('\n', 1)
    s = first.replace(' (한글판)', '') + '\n' + NOTE.sub('\n', rest, count=1)
    parts.append(s.strip())
s = '\n\n---\n\n'.join(parts) + '\n\n---\n\n' + (v2 / 'references.md').read_text().strip().replace('# References', '# References', 1) + '\n'
s = re.sub(r'\]\(figures/', '](../figures/', s)
(v2 / 'THESIS_V2_KO.md').write_text(s)
print('ok', len(s))
