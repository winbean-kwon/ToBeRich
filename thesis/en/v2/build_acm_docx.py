"""Build the ACM-format final report (.docx) from thesis/en/v2/THESIS_V2.md using the course template."""
import re, os, shutil, struct, zipfile, sys, json
from xml.sax.saxutils import escape

ROOT = '/Users/seungbin/school/4-1/졸업프로젝트'
TPL = ROOT + '/[DS_AI_PRJ]_4_Final_Report_[StudentID]_[Name]_ACM_format1_acknowledgments_new-1.docx'
MD = ROOT + '/thesis/en/v2/THESIS_V2.md'
REFS = ROOT + '/thesis/en/v2/references.md'
FIG = ROOT + '/thesis/en/figures/'
WORK = os.environ.get('WORK') or '/private/tmp/claude-501/s/888082652332/scratchpad/tpl/build'
OUT = sys.argv[1]
LANG = sys.argv[2] if len(sys.argv) > 2 else 'en'
KO = LANG == 'ko'
if KO:
    MD = ROOT + '/thesis/en/v2/THESIS_V2_KO.md'

TITLE = 'Beyond the Reported Sharpe Ratio: Reproducing Reinforcement-Learning Portfolio Methods from Their Official Code'
SHORT = 'Beyond the Reported Sharpe Ratio'
AUTHOR = 'Seungbin Kwon'
# Cover details (advisor, period, team members with student IDs, e-mails and phones) live in an untracked local file,
# so personal data never reach the repository. Without it the cover keeps only the author's name.
_INFO = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cover_info.local.json')
INFO = json.load(open(_INFO, encoding='utf-8')) if os.path.exists(_INFO) else {}
AUTHORS = INFO.get('authors', [AUTHOR])
AUTHOR_LINE = ', '.join(AUTHORS)
AUTHOR_REF = AUTHORS[0] if len(AUTHORS) == 1 else ', '.join(AUTHORS[:-1]) + ' and ' + AUTHORS[-1]
VENUE = 'Graduation Project Final Report, Hanyang University, 2026'
SUMMARY_EN = ("Portfolio methods based on reinforcement learning (RL) are often reported to beat market indices. We ask "
           "whether the official code regenerates the reported result, whether the result exceeds an equal-weight (1/N) "
           "portfolio of the same assets under the same conditions, and whether any remaining advantage is due to training. "
           "Of 73 papers we followed, 41 exited at the code check, and the "
           "official code of twelve was run under criteria set before the runs. Two were reproduced, six partially reproduced "
           "and four not reproduced. Six were ahead of 1/N in at least 80% of our runs. For three of these six, the "
           "advantage came from sources other than training, and for the other three the source was not identified. Two of three "
           "official environments did not charge their configured cost. From these cases we propose a minimum checklist of four steps.")
SUMMARY = SUMMARY_EN
L = dict(abs_md='## Abstract', ch1='# Chapter 1.', abs_head='ABSTRACT', ccs_head='CCS CONCEPTS', kw_head='KEYWORDS',
         reffmt_head='ACM Reference format:', ref_head='REFERENCES', table='**Table ', figure='**Figure', notes='*Notes.*',
         ccs='• Computing methodologies → Reinforcement learning; • General and reference → Evaluation; • Applied computing → Economics',
         kw='reinforcement learning, portfolio allocation, reproducibility, equal-weight benchmark, transaction costs, evaluation checklist',
         reffmt='%s. 2026. %s. %s.' % (AUTHOR_REF, TITLE, VENUE), venue=VENUE, short=SHORT, title=TITLE)
if KO:
    KTITLE = '보고된 샤프 지수 너머: 강화학습 포트폴리오 방법을 공식 코드로 재현하기'
    SUMMARY = ('강화학습(RL) 포트폴리오 방법이 시장 지수보다 낫다는 보고가 자주 나온다. 이 연구는 세 가지를 묻는다. 저자의 공식 코드를 돌리면 '
               '보고된 결과가 다시 나오는가, 그 결과가 같은 조건에서 같은 자산의 동일 비중(1/N) 포트폴리오보다 나은가, 남은 우위가 학습 덕분인가. '
               '자격 확인부터 판정까지 따라간 논문 73편 중 41편은 코드 확보 단계에서 빠졌고, 12편의 공식 코드를 미리 정한 기준으로 돌렸다. '
               '2편은 재현, 6편은 부분 재현, 4편은 미재현이었다. 6편은 우리 실행의 80% 이상에서 1/N을 앞섰다. 이 6편 중 3편의 우위는 '
               '학습이 아닌 데서 나왔고, 나머지 3편은 그 원인을 밝히지 못했다. 공식 환경 3개 중 2개는 설정된 거래 비용을 물리지 않았다. '
               '이 사례들로부터 네 단계의 최소 점검표를 제안한다.')
    L.update(abs_md='## 초록', ch1='# 1장 ', abs_head='초록', ccs_head='CCS 분류', kw_head='키워드', reffmt_head='인용 형식:',
             ref_head='참고문헌', table='**표 ', figure='**그림', notes='*주.*',
             kw='강화학습, 포트폴리오 배분, 재현성, 동일 비중 벤치마크, 거래 비용, 평가 점검표',
             reffmt='%s. 2026. %s. 졸업프로젝트 최종 보고서, 한양대학교 데이터사이언스대학.' % (AUTHOR_REF, KTITLE),
             venue='졸업프로젝트 최종 보고서, 한양대학교, 2026', short='보고된 샤프 지수 너머', title=KTITLE)
    TITLE = KTITLE

if os.path.exists(WORK):
    shutil.rmtree(WORK)
zipfile.ZipFile(TPL).extractall(WORK)
W = WORK + '/word/'
doc = open(W + 'document.xml', encoding='utf-8').read()

# ---------------------------------------------------------------- helpers
FONT = '<w:rFonts w:ascii="Linux Libertine" w:hAnsi="Linux Libertine" w:cs="Linux Libertine"%s/>' % (' w:eastAsia="Batang"' if KO else '')

def run(text, b=False, i=False, vert=None, sz=None, font=True):
    if text == '':
        return ''
    rpr = (FONT if font and sz else '') + ('<w:b/>' if b else '') + ('<w:i/>' if i else '')
    if vert:
        rpr += '<w:vertAlign w:val="%s"/>' % vert
    if sz:
        rpr += '<w:sz w:val="%d"/><w:szCs w:val="%d"/>' % (sz, sz)
    parts = text.split('\t')
    out = []
    for k, p in enumerate(parts):
        if k:
            out.append('<w:tab/>')
        if p:
            out.append('<w:t xml:space="preserve">%s</w:t>' % escape(p))
    return '<w:r>%s%s</w:r>' % ('<w:rPr>%s</w:rPr>' % rpr if rpr else '', ''.join(out))

GREEK = {'alpha': 'α', 'beta': 'β', 'gamma': 'γ', 'epsilon': 'ε', 'lambda': 'λ', 'rho': 'ρ', 'sigma': 'σ',
         'tau': 'τ', 'top': '⊤', 'dots': '…', 'geq': '≥', 'leq': '≤', 'times': '×', 'in': '∈', 'pm': '±',
         'sum': 'Σ', 'lVert': '‖', 'rVert': '‖', 'delta': 'δ', 'cdot': '·'}

def latex(s):
    """Convert a small LaTeX subset to [(text, vert)] segments."""
    s = s.replace('\\,', ' ').replace('\\left', '').replace('\\right', '')
    s = re.sub(r'\\(mathrm|text|mathbf)\{([^}]*)\}', r'\2', s)
    s = re.sub(r'\\tilde\s*\{?(\w)\}?', lambda m: m.group(1) + '\u0303', s)
    # \frac{a}{b}
    def frac(m):
        return '%s / (%s)' % (m.group(1), m.group(2))
    for _ in range(3):
        s = re.sub(r'\\frac\{((?:[^{}]|\{[^{}]*\})*)\}\{((?:[^{}]|\{[^{}]*\})*)\}', frac, s)
    s = re.sub(r'\\([A-Za-z]+)', lambda m: GREEK.get(m.group(1), m.group(1)), s)
    s = s.replace('-', '−')
    segs = []
    i = 0
    buf = ''
    while i < len(s):
        c = s[i]
        if c in '_^':
            if buf:
                segs.append((buf, None)); buf = ''
            vert = 'subscript' if c == '_' else 'superscript'
            if i + 1 < len(s) and s[i + 1] == '{':
                depth = 0; j = i + 1
                while j < len(s):
                    if s[j] == '{': depth += 1
                    elif s[j] == '}':
                        depth -= 1
                        if depth == 0: break
                    j += 1
                inner = s[i + 2:j].replace('{', '').replace('}', '')
                segs.append((inner, vert)); i = j + 1
            else:
                segs.append((s[i + 1:i + 2], vert)); i += 2
            continue
        if c in '{}':
            i += 1; continue
        buf += c; i += 1
    if buf:
        segs.append((buf, None))
    return segs

TOK = re.compile(r'(\*\*.+?\*\*|\$[^$]+?\$|(?<![\w*])\*(?!\s)[^*]+?\*(?![A-Za-z0-9_*])|`[^`]+`)')

def inline(text, b=False, i=False, sz=None):
    text = re.sub(r'(?<![$\\\w])([\u03b1-\u03c9\u0391-\u03a9])_([A-Za-z]+)', r'$\1_{\2}$', text)
    out = []
    pos = 0
    for m in TOK.finditer(text):
        out.append(run(text[pos:m.start()], b, i, sz=sz))
        t = m.group(0)
        if t.startswith('**'):
            out.append(inline(t[2:-2], True, i, sz))
        elif t.startswith('$'):
            for seg, vert in latex(t[1:-1]):
                out.append(run(seg, b, i, vert, sz))
        elif t.startswith('`'):
            out.append(run(t[1:-1], b, i, sz=sz))
        else:
            out.append(inline(t[1:-1], b, True, sz))
        pos = m.end()
    out.append(run(text[pos:], b, i, sz=sz))
    return ''.join(out)

def para(text, style='Para', extra_ppr='', **kw):
    return '<w:p><w:pPr><w:pStyle w:val="%s"/>%s</w:pPr>%s</w:p>' % (style, extra_ppr, inline(text, **kw))

def plain(t):
    return re.sub(r'[*$`\\{}]', '', t)

# ---------------------------------------------------------------- section breaks
sects = re.findall(r'<w:sectPr\b.*?</w:sectPr>', doc, re.S)
SECT_TITLE, SECT_AUTH, SECT_ONE, SECT_TWO = sects
SPAN_ON = '<w:p><w:pPr><w:spacing w:before="0" w:after="0"/><w:sectPr>%s</w:sectPr></w:pPr></w:p>' % re.sub(r'^<w:sectPr[^>]*>|</w:sectPr>$', '', SECT_TWO)
SPAN_OFF = '<w:p><w:pPr><w:spacing w:before="0" w:after="0"/><w:sectPr>%s</w:sectPr></w:pPr></w:p>' % re.sub(r'^<w:sectPr[^>]*>|</w:sectPr>$', '', SECT_ONE)


# ---------------------------------------------------------------- floats (wide tables and figures at the top of a page)
PAGE_H = 15840 - 1500 - 1600
def _txt(x):
    return re.sub(r'<[^>]+>', '', x)
def est_height(grp):
    """Rough height in twips of the blocks of a float, used only for the initial box size and the fallback."""
    h = 0
    for x in grp:
        if x.startswith('<w:tbl>'):
            ws = [int(w) for w in re.findall(r'<w:gridCol w:w="(\d+)"/>', x)]
            for tr in re.findall(r'<w:tr>.*?</w:tr>', x, re.S):
                cells = [_txt(c) for c in re.findall(r'<w:tc>.*?</w:tc>', tr, re.S)]
                lines = max([-(-len(c) * 72 // max(w - 100, 200)) or 1 for c, w in zip(cells, ws)] or [1])
                h += lines * 175 + 40
        elif 'drawing' in x:
            h += int(re.search(r'<wp:extent cx="\d+" cy="(\d+)"', x).group(1)) // 635 + 40
        else:
            t = _txt(x)
            size = 14 if 'TableFootnote' in x else 18
            per = 10080 * 10 // (size * 45)
            h += (-(-len(t) // per) or 1) * size * 13 + 300
    return h
def float_box(grp, h=None):
    h = h or int(est_height(grp) * 1.3)
    cy = h * 635
    cx = 10080 * 635
    docpr[0] += 1
    d = docpr[0]
    return ('<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="20" w:lineRule="exact"/></w:pPr><w:r><mc:AlternateContent><mc:Choice Requires="wps"><w:drawing>'
            '<wp:anchor distT="0" distB="180000" distL="0" distR="0" simplePos="0" relativeHeight="%d" behindDoc="0" locked="0" layoutInCell="1" allowOverlap="0">'
            '<wp:simplePos x="0" y="0"/><wp:positionH relativeFrom="margin"><wp:align>center</wp:align></wp:positionH>'
            '<wp:positionV relativeFrom="margin"><wp:align>top</wp:align></wp:positionV>'
            '<wp:extent cx="%d" cy="%d"/><wp:effectExtent l="0" t="0" r="0" b="0"/><wp:wrapTopAndBottom/>'
            '<wp:docPr id="%d" name="Float %d"/><wp:cNvGraphicFramePr/>'
            '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.microsoft.com/office/word/2010/wordprocessingShape">'
            '<wps:wsp><wps:cNvSpPr txBox="1"/><wps:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln><a:noFill/></a:ln></wps:spPr>'
            '<wps:txbx><w:txbxContent>%s</w:txbxContent></wps:txbx>'
            '<wps:bodyPr rot="0" vert="horz" wrap="square" lIns="0" tIns="0" rIns="0" bIns="0" anchor="t" anchorCtr="0"><a:spAutoFit/></wps:bodyPr></wps:wsp>'
            '</a:graphicData></a:graphic></wp:anchor></w:drawing></mc:Choice></mc:AlternateContent></w:r></w:p>'
            ) % (251659264 + d, cx, cy, d, d, cx, cy, ''.join(g.replace('<w:keepNext/>', '') for g in grp))
SPAN_OFF_NEWPAGE = SPAN_OFF.replace('<w:type w:val="continuous"/>', '<w:type w:val="nextPage"/>')
def float_table(grp, slot):
    """Wrap a caption, table or figure and its notes in a one-cell floating table that spans both columns, pinned to
    the top or the bottom of the page its anchor falls on. Text flows in its columns around it. A floating table
    sizes itself to its content, so nothing is clipped, and Word draws tables and pictures inside it."""
    body = [g.replace('<w:keepNext/>', '') for g in grp]
    if body[-1].startswith('<w:tbl>'):
        body.append('<w:p><w:pPr><w:spacing w:before="0" w:after="0"/></w:pPr></w:p>')
    gap = 'w:topFromText="0" w:bottomFromText="300"' if slot == 'top' else 'w:topFromText="300" w:bottomFromText="0"'
    return ('<w:tbl><w:tblPr><w:tblpPr w:leftFromText="0" w:rightFromText="0" %s '
            'w:vertAnchor="margin" w:horzAnchor="margin" w:tblpXSpec="center" w:tblpYSpec="%s"/><w:tblOverlap w:val="never"/>'
            '<w:tblW w:w="10080" w:type="dxa"/><w:tblLayout w:type="fixed"/>'
            '<w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="0" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tblCellMar>'
            '<w:tblLook w:val="0000"/></w:tblPr><w:tblGrid><w:gridCol w:w="10080"/></w:tblGrid>'
            '<w:tr><w:trPr><w:cantSplit/></w:trPr><w:tc><w:tcPr><w:tcW w:w="10080" w:type="dxa"/></w:tcPr>%s</w:tc></w:tr></w:tbl>'
            '<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="20" w:lineRule="exact"/></w:pPr></w:p>') % (gap, slot, ''.join(body))
WIDE = []
FLOATS = {}
MEASURE = os.environ.get('MEASURE')          # set to build a page-per-block document for measuring heights
HEIGHTS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'float_heights_%s.json' % LANG)
HEIGHTS = json.load(open(HEIGHTS_FILE)) if os.path.exists(HEIGHTS_FILE) and not MEASURE else {}
def place(grp, span):
    """Narrow blocks stay in the column. Wide tables and figures are taken out of the text flow and placed at the
    top of the page in a box that spans both columns, so the text keeps flowing in its columns. The box height is
    measured height of each block (float_heights_*.json) decides how many fit on one page."""
    if not span:
        return grp
    WIDE.append(grp)
    key = re.sub(r'<[^>]+>', '', grp[0])[:60] or 'figure %d' % len(WIDE)
    h = HEIGHTS.get(key)
    marker = '<!--FLOAT %d-->' % len(WIDE)
    FLOATS[marker] = (grp, (h if h is not None else est_height(grp)) / PAGE_H)
    return [marker]

# ---------------------------------------------------------------- numbering
num = open(W + 'numbering.xml', encoding='utf-8').read()
max_abs = max(int(x) for x in re.findall(r'w:abstractNumId="(\d+)"', num))
max_num = max(int(x) for x in re.findall(r'<w:num w:numId="(\d+)"', num))
ABS_BUL, ABS_DEC = max_abs + 1, max_abs + 2
abs_xml = ('<w:abstractNum w:abstractNumId="%d"><w:multiLevelType w:val="singleLevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/>'
           '<w:numFmt w:val="bullet"/><w:lvlText w:val="•"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="300" w:hanging="200"/></w:pPr>'
           '<w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial"/></w:rPr></w:lvl></w:abstractNum>' % ABS_BUL +
           '<w:abstractNum w:abstractNumId="%d"><w:multiLevelType w:val="singleLevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/>'
           '<w:numFmt w:val="decimal"/><w:lvlText w:val="%%1."/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="300" w:hanging="300"/></w:pPr>'
           '</w:lvl></w:abstractNum>' % ABS_DEC)
num_defs = []
next_num = [max_num + 1]
def new_num(abs_id, restart=False):
    n = next_num[0]; next_num[0] += 1
    over = '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/></w:lvlOverride>' if restart else ''
    num_defs.append('<w:num w:numId="%d"><w:abstractNumId w:val="%d"/>%s</w:num>' % (n, abs_id, over))
    return n
BUL_NUM = new_num(ABS_BUL)

# ---------------------------------------------------------------- images
rels = open(W + '_rels/document.xml.rels', encoding='utf-8').read()
img_rels = []
docpr = [1000]
def image(path, width_in):
    name = os.path.basename(path)
    shutil.copy(path, W + 'media/' + name)
    rid = 'rIdImg%d' % (len(img_rels) + 1)
    img_rels.append('<Relationship Id="%s" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/%s"/>' % (rid, name))
    b = open(path, 'rb').read(32)
    pw, ph = struct.unpack('>II', b[16:24])
    cx = int(width_in * 914400)
    cy = int(cx * ph / pw)
    if cy > 4.2 * 914400:
        cy = int(4.2 * 914400); cx = int(cy * pw / ph)
    docpr[0] += 1
    d = docpr[0]
    return ('<w:p><w:pPr><w:pStyle w:val="Image"/><w:keepNext/></w:pPr><w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
            '<wp:extent cx="%d" cy="%d"/><wp:docPr id="%d" name="Figure %d"/><wp:cNvGraphicFramePr>'
            '<a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
            '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="%d" name="%s"/><pic:cNvPicPr/></pic:nvPicPr>'
            '<pic:blipFill><a:blip r:embed="%s"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            '<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
            '</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>') % (cx, cy, d, d, d, name, rid, cx, cy)

# ---------------------------------------------------------------- tables
FULL_W, COL_W = 10080, 4800
def table(lines):
    rows = []
    aligns = None
    for ln in lines:
        cells = [c.strip() for c in ln.strip().strip('|').split('|')]
        if all(re.fullmatch(r':?-+:?', c) for c in cells if c):
            aligns = ['center' if c.startswith(':') and c.endswith(':') else 'right' if c.endswith(':') else 'left' for c in cells]
            continue
        rows.append(cells)
    n = max(len(r) for r in rows)
    rows = [r + [''] * (n - len(r)) for r in rows]
    aligns = (aligns or ['left'] * n) + ['left'] * n
    longest = max(sum(len(plain(c)) for c in r) for r in rows)
    span = n >= 5 or longest > 90
    width = FULL_W if span else COL_W
    sz = 14
    wts = []
    for j in range(n):
        lens = [len(plain(r[j])) for r in rows]
        wts.append(min(max(lens), 60) * 0.6 + min(sum(lens) / len(lens), 60) * 0.4 + 4)
    tot = sum(wts)
    widths = [int(width * w / tot) for w in wts]
    widths[-1] += width - sum(widths)
    x = ['<w:tbl><w:tblPr><w:tblW w:w="%d" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>'
         '<w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/><w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
         '</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="50" w:type="dxa"/><w:right w:w="50" w:type="dxa"/></w:tblCellMar>'
         '<w:tblLook w:val="0000" w:firstRow="0" w:lastRow="0" w:firstColumn="0" w:lastColumn="0" w:noHBand="0" w:noVBand="0"/></w:tblPr><w:tblGrid>' % width]
    x += ['<w:gridCol w:w="%d"/>' % w for w in widths]
    x.append('</w:tblGrid>')
    for ri, r in enumerate(rows):
        x.append('<w:tr>%s' % ('<w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>' if ri == 0 else '<w:trPr><w:cantSplit/></w:trPr>'))
        for j, c in enumerate(r):
            border = '<w:tcBorders><w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/></w:tcBorders>' if ri == 0 else ''
            x.append('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/>%s</w:tcPr><w:p><w:pPr><w:spacing w:before="20" w:after="20" w:line="220" w:lineRule="auto"/>'
                     '<w:jc w:val="%s"/></w:pPr>%s</w:p></w:tc>' % (widths[j], border, aligns[j] if ri else ('left' if aligns[j] == 'left' else 'center'),
                                                               inline(c, b=(ri == 0), sz=sz)))
        x.append('</w:tr>')
    x.append('</w:tbl>')
    return ''.join(x), span

# ---------------------------------------------------------------- markdown -> blocks
md = open(MD, encoding='utf-8').read()
abstract_md = md.split(L['abs_md'], 1)[1].split(L['ch1'], 1)[0].strip().strip('-').strip()
body_md = L['ch1'] + md.split(L['ch1'], 1)[1].split('\n# References', 1)[0]

FOOTSTART = tuple('ᵃᵇᶜᵈᵉ¹')
blocks = []   # (kind, payload)
lines = body_md.split('\n')
i = 0
buf = []
def flush():
    if buf:
        blocks.append(('p', ' '.join(s.strip() for s in buf)))
        del buf[:]
while i < len(lines):
    ln = lines[i]
    s = ln.strip()
    if not s:
        flush(); i += 1; continue
    if s == '---':
        flush(); i += 1; continue
    m = re.match(r'^(#{1,4}) (.*)$', s)
    if m:
        flush(); blocks.append(('h%d' % len(m.group(1)), m.group(2))); i += 1; continue
    m = re.match(r'^!\[[^\]]*\]\(([^)]+)\)$', s)
    if m:
        flush(); blocks.append(('img', m.group(1))); i += 1; continue
    if s.startswith('|'):
        flush()
        tl = []
        while i < len(lines) and lines[i].strip().startswith('|'):
            tl.append(lines[i]); i += 1
        blocks.append(('table', tl)); continue
    if s.startswith('$$'):
        flush()
        eq = s
        while not (eq.endswith('$$') and len(eq) > 2):
            i += 1; eq += ' ' + lines[i].strip()
        blocks.append(('eq', eq.strip('$').strip())); i += 1; continue
    m = re.match(r'^- (.*)$', s)
    if m:
        flush(); blocks.append(('li', m.group(1))); i += 1; continue
    m = re.match(r'^\d+\. (.*)$', s)
    if m:
        flush(); blocks.append(('ol', m.group(1))); i += 1; continue
    buf.append(s); i += 1
flush()

# ---------------------------------------------------------------- blocks -> xml
out = []
k = 0
prev_list = None
cur_ol = None
def heading(kind, t):
    m = re.match(r'^(?:Chapter (\d+)\.|(\d+)장) (.*)$', t)
    if m:
        return '<w:p><w:pPr><w:pStyle w:val="Head1"/><w:keepNext/></w:pPr>%s</w:p>' % run('%s\t%s' % (m.group(1) or m.group(2), m.group(3)))
    m = re.match(r'^부록 ([A-C])\. (.*)$', t)
    if m:
        return '<w:p><w:pPr><w:pStyle w:val="Head1"/><w:keepNext/>%s<w:ind w:left="0" w:firstLine="0"/></w:pPr>%s</w:p>' % ('<w:pageBreakBefore/>' if m.group(1) == 'A' else '', run('부록 %s. %s' % (m.group(1), m.group(2))))
    m = None
    if m:
        return '<w:p><w:pPr><w:pStyle w:val="Head1"/><w:keepNext/></w:pPr>%s</w:p>' % run('%s\t%s' % (m.group(1), m.group(2)))
    m = re.match(r'^Appendix ([A-C])\. (.*)$', t)
    if m:
        return '<w:p><w:pPr><w:pStyle w:val="Head1"/><w:keepNext/>%s<w:ind w:left="0" w:firstLine="0"/></w:pPr>%s</w:p>' % ('<w:pageBreakBefore/>' if m.group(1) == 'A' else '', run('Appendix %s. %s' % (m.group(1), m.group(2))))
    style = {'h2': 'Head2', 'h3': 'Head3', 'h4': 'Head4'}[kind]
    m = re.match(r'^([A-C]?\d*(?:\.\d+)+) (.*)$', t)
    text = ('%s\t%s' % (m.group(1), m.group(2))) if m else t
    ind = '' if m else '<w:ind w:left="0" w:firstLine="0"/>'
    return '<w:p><w:pPr><w:pStyle w:val="%s"/><w:keepNext/>%s</w:pPr>%s</w:p>' % (style, ind, inline(text))

while k < len(blocks):
    kind, pay = blocks[k]
    if kind != 'ol':
        cur_ol = None
    if kind.startswith('h'):
        out.append(heading(kind, pay))
    elif kind == 'p' and pay.startswith(L['table']) and k + 1 < len(blocks) and blocks[k + 1][0] == 'table':
        tx, span = table(blocks[k + 1][1])
        grp = [para(pay, 'TableCaption', '<w:keepNext/><w:spacing w:before="200" w:after="100"/>')]
        grp.append(tx)
        k += 2
        while k < len(blocks) and blocks[k][0] == 'p' and (blocks[k][1].startswith(FOOTSTART) or blocks[k][1].startswith(L['notes'])
                                                         or blocks[k][1].startswith(('CAGR,', 'CAGR:', 'Compute times', '계산 시간은 공유'))):
            grp.append(para(blocks[k][1], 'TableFootnote', '<w:jc w:val="both"/>'))
            k += 1
        if not grp[-1].startswith('<w:p>'):
            grp.append('<w:p><w:pPr><w:spacing w:before="0" w:after="60"/></w:pPr></w:p>')
        out.extend(place(grp, span))
        continue
    elif kind == 'table':
        tx, span = table(pay)
        out.extend(place([tx, '<w:p/>'], span))
    elif kind == 'img':
        path = FIG + os.path.basename(pay)
        grp = [image(path, 6.0)]
        if k + 1 < len(blocks) and blocks[k + 1][0] == 'p' and blocks[k + 1][1].startswith(L['figure']):
            grp.append(para(blocks[k + 1][1], 'FigureCaption', '<w:spacing w:before="120" w:after="200"/><w:jc w:val="both"/>', ))
            k += 1
        out.extend(place(grp, True))
    elif kind == 'eq':
        out.append('<w:p><w:pPr><w:pStyle w:val="DisplayFormulaUnnum"/><w:spacing w:before="80" w:after="80"/><w:jc w:val="center"/></w:pPr>%s</w:p>'
                   % ''.join(run(sg, vert=v, sz=18) for sg, v in latex(pay)))
    elif kind == 'li':
        out.append('<w:p><w:pPr><w:pStyle w:val="Para"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="%d"/></w:numPr>'
                   '<w:spacing w:before="20" w:after="20"/><w:ind w:left="300" w:hanging="200"/><w:jc w:val="both"/></w:pPr>%s</w:p>' % (BUL_NUM, inline(pay)))
    elif kind == 'ol':
        if cur_ol is None:
            cur_ol = new_num(ABS_DEC, restart=True)
        out.append('<w:p><w:pPr><w:pStyle w:val="Para"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="%d"/></w:numPr>'
                   '<w:spacing w:before="20" w:after="20"/><w:ind w:left="300" w:hanging="300"/><w:jc w:val="both"/></w:pPr>%s</w:p>' % (cur_ol, inline(pay)))
    elif kind == 'p':
        if pay.startswith(FOOTSTART):
            out.append(para(pay, 'af9', '<w:spacing w:before="60" w:after="60"/><w:jc w:val="both"/>'))
        else:
            out.append(para(pay, 'Para', '<w:jc w:val="both"/>'))
    k += 1

# ---------------------------------------------------------------- references
def ref_entry(line):
    t = line[2:].strip()
    m = re.match(r'^(.*?)\s(\d{4})\.\s(.*)$', t)
    if not m:
        return t
    key, year, rest = m.groups()
    keyname = key.replace(' et al.', ' et al.')
    seg, _, after = rest.partition('. ')
    parts = [p.strip() for p in seg.split(',')]
    is_auth = (seg.strip() == key) or (',' in seg and all(p and p[0].isupper() and len(p.split()) <= 4 for p in parts)) \
        or (seg.strip() == keyname)
    if is_auth and after:
        return '%s. %s. %s' % (seg.strip(), year, after)
    return '%s. %s. %s' % (key, year, rest)
refs = [ref_entry(l) for l in open(REFS, encoding='utf-8').read().split('\n') if l.startswith('- ')]
ref_xml = [para(r, 'Bibentry') for r in refs]

# ---------------------------------------------------------------- front matter
abs_xml_paras = [para(p.strip(), 'Abstract') for p in abstract_md.split('\n\n') if p.strip()]
front = [
    '<w:p><w:pPr><w:pStyle w:val="AbsHead"/></w:pPr>%s</w:p>' % run(L['abs_head']),
] + abs_xml_paras + [
    '<w:p><w:pPr><w:pStyle w:val="CCSHead"/></w:pPr>%s</w:p>' % run(L['ccs_head']),
    para(L['ccs'], 'CCSDescription'),
    '<w:p><w:pPr><w:pStyle w:val="KeyWordHead"/></w:pPr>%s</w:p>' % run(L['kw_head']),
    para(L['kw'], 'KeyWords'),
    '<w:p><w:pPr><w:pStyle w:val="RefFormatHead"/></w:pPr>%s</w:p>' % run(L['reffmt_head']),
    para(L['reffmt'], 'RefFormatPara'),
]

# ---------------------------------------------------------------- reassemble document
body_start = doc.index('<w:body>') + len('<w:body>')
title_p = doc.rfind('<w:p ', 0, doc.index('w:val="Titledocument"'))
cover = doc[body_start:title_p]

# fill cover tables
def fill_cell(xml, label, value, justify=False):
    rows = re.findall(r'<w:tr[ >].*?</w:tr>', xml, re.S)
    for r in rows:
        tcs = re.findall(r'<w:tc>.*?</w:tc>', r, re.S)
        if len(tcs) >= 2 and ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', tcs[0])).startswith(label):
            tc = tcs[1]
            pos = tc.rfind('</w:p>')
            new = tc[:pos] + run(value, sz=20) + tc[pos:]
            if justify:
                new = new.replace('<w:jc w:val="center"/>', '<w:jc w:val="both"/>')
            nr = r.replace(tc, new)
            return xml.replace(r, nr)
    raise SystemExit('cover cell not found: ' + label)
cover = fill_cell(cover, 'Title', TITLE)
cover = fill_cell(cover, 'Summary', SUMMARY, justify=True)
def set_cell(tc, value):
    """replace the runs of the cell's paragraph (e.g. a red placeholder) by one run of value"""
    i = tc.index('<w:p')
    j = tc.rfind('</w:p>')
    head = re.match(r'<w:p\b[^>]*>(?:<w:pPr>.*?</w:pPr>)?', tc[i:], re.S).group(0)
    return tc[:i] + head + run(value, sz=20) + tc[j:]
def fill_row(xml, label, value):
    for r in re.findall(r'<w:tr[ >].*?</w:tr>', xml, re.S):
        tcs = re.findall(r'<w:tc>.*?</w:tc>', r, re.S)
        if len(tcs) >= 2 and ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', tcs[0])).startswith(label):
            return xml.replace(r, r.replace(tcs[1], set_cell(tcs[1], value), 1), 1)
    raise SystemExit('cover cell not found: ' + label)
if INFO.get('advisor'):
    cover = fill_row(cover, 'Advisor', INFO['advisor'])
if INFO.get('period'):
    cover = fill_row(cover, 'Period', INFO['period'])
# members: one row of the second table per member (name, department, student ID, e-mail, phone)
members = INFO.get('members') or [{'name': AUTHOR}]
t2 = re.findall(r'<w:tbl>.*?</w:tbl>', cover, re.S)[1]
rows = re.findall(r'<w:tr[ >].*?</w:tr>', t2, re.S)[1:]
assert len(rows) >= len(members), 'cover table has fewer rows than members'
new_t2 = t2
for r, m in zip(rows, members):
    tcs = re.findall(r'<w:tc>.*?</w:tc>', r, re.S)
    nr = r
    for tc, key in zip(tcs, ['name', 'department', 'student_id', 'email', 'phone']):
        if m.get(key):
            nr = nr.replace(tc, set_cell(tc, m[key]), 1)
    new_t2 = new_t2.replace(r, nr, 1)
cover = cover.replace(t2, new_t2, 1)

title_xml = '<w:p><w:pPr><w:pStyle w:val="Titledocument"/></w:pPr>%s</w:p>' % run(TITLE)
author_xml = ('<w:p><w:pPr><w:pStyle w:val="Authors"/><w:jc w:val="center"/></w:pPr>%s<w:r><w:br/></w:r>%s<w:r><w:br/></w:r>%s</w:p>'
              % (run(AUTHOR_LINE), run('College of Data Science, Hanyang University', sz=20), run('Seoul, Republic of Korea', sz=20)))
end_title = '<w:p><w:pPr><w:pStyle w:val="Authors"/><w:spacing w:before="0" w:after="0"/>%s</w:pPr></w:p>' % SECT_TITLE

# acknowledgments: copy the template's paragraphs verbatim
ack_head = re.search(r'<w:p [^>]*>(?:(?!</w:p>).)*w:val="AckHead".*?</w:p>', doc, re.S).group(0)
ack_para = [p for p in re.findall(r'<w:p [^>]*>.*?</w:p>', doc, re.S) if 'supported by the MSIT' in p][0]
# the ack paragraph may contain the AckHead paragraph inside the lazy match; take the last <w:p from it
ack_para = ack_para[ack_para.rfind('<w:p '):]
ack_head = ack_head[ack_head.rfind('<w:p ', 0, ack_head.index('AckHead')):]
ACK = ('This research was supported by the MSIT(Ministry of Science,ICT), Korea, under the National Program for '
       'Excellence in AI, supervised by the IITP(Institute of Information & communications Technology Planning & '
       'Evaluation) in 2026(2026-0-00093)')
ack_para = re.sub(r'(</w:pPr>).*(</w:p>)$', lambda m: m.group(1) + run(ACK) + m.group(2), ack_para, flags=re.S)
ref_head = '<w:p><w:pPr><w:pStyle w:val="ReferenceHead"/></w:pPr>%s</w:p>' % run(L['ref_head'])

def _keep_together(tbl):
    """Keep a table on one page: every paragraph except those in the last row keeps with the next."""
    rows = re.findall(r'<w:tr\b.*?</w:tr>', tbl, re.S)
    for tr in rows[:-1]:
        new = re.sub(r'<w:pPr>', '<w:pPr><w:keepNext/>', tr)
        new = re.sub(r'<w:p>(?!<w:pPr>)', '<w:p><w:pPr><w:keepNext/></w:pPr>', new)
        tbl = tbl.replace(tr, new, 1)
    return tbl
# Place the wide tables and figures. Each one is set full width between two continuous section breaks. Text keeps
# flowing in two columns above and below it, so a wide block in the middle of a page splits the text above it into
# two short columns. To avoid that, each block is moved to the start of a page: layout_wide.py renders the document,
# finds the paragraph that begins the page on which the block was first mentioned, and records it in
# wide_place_<lang>.json (block -> index of the paragraph it goes before). Without that file a block stays where
# it is written.
base, src, KEYS = [], {}, {}
for x in out:
    if x in FLOATS:
        src[x] = len(base)
        continue
    base.append(x)
for i, m in enumerate(FLOATS):
    KEYS[m] = re.sub(r'<[^>]+>', '', FLOATS[m][0][0])[:60] or 'figure %d' % (i + 1)
PLACE_FILE = os.environ.get('PLACE') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wide_place_%s.json' % LANG)
FLOAT_MODE = os.environ.get('SECTION_SPAN') is None   # default: wide blocks are floats at the page top
if FLOAT_MODE and not os.environ.get('PLACE'):
    PLACE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'float_place_%s.json' % LANG)
PLACE = json.load(open(PLACE_FILE)) if os.path.exists(PLACE_FILE) else {}
ONLY = os.environ.get('ONLY_FIRST')            # used by layout_wide.py: include only the first n wide blocks
at = {}
for i, m in enumerate(FLOATS):
    if ONLY is not None and i >= int(ONLY):
        break
    at.setdefault(PLACE.get(KEYS[m], src[m]), []).append(m)
spaced = []
for i, x in enumerate(base + ['']):
    lead = []
    if at.get(i) and spaced and 'w:pStyle w:val="Head' in spaced[-1]:
        lead = [spaced.pop()]       # a heading right above a block goes full width with it, not split over two columns
    for n, m in enumerate(at.get(i, [])):
        grp = list(FLOATS[m][0])
        if os.environ.get('BOOKMARKS'):
            j = list(FLOATS).index(m)
            grp[0] = re.sub(r'^(<w:p\b[^>]*>(?:<w:pPr>.*?</w:pPr>)?)', r'\1<w:bookmarkStart w:id="%d" w:name="W%d"/><w:bookmarkEnd w:id="%d"/>' % (95000 + j, j, 95000 + j), grp[0], count=1, flags=re.S)
        grp = [_keep_together(g) if g.startswith('<w:tbl>') else g for g in grp]
        if FLOAT_MODE:
            # Floating box pinned to the top of the page, text wraps above/below only: the column text is never
            # split by the block, it runs down the left column and continues at the top of the right column.
            # Blocks anchored at the same paragraph are stacked in one box so they never overlap.
            if lead:
                spaced.append(lead.pop())
            if n == 0:
                stack = []
            stack += ([] if n == 0 else ['<w:p><w:pPr><w:spacing w:before="0" w:after="200"/></w:pPr></w:p>']) + grp
            if n == len(at[i]) - 1:
                spaced.append(float_table(stack, 'top'))
        else:
            spaced += [SPAN_ON] + (lead if n == 0 else []) + grp + [SPAN_OFF]
    if os.environ.get('BOOKMARKS') and x.startswith('<w:p>') or os.environ.get('BOOKMARKS') and x.startswith('<w:p '):
        x = re.sub(r'^(<w:p\b[^>]*>(?:<w:pPr>.*?</w:pPr>)?)', r'\1<w:bookmarkStart w:id="%d" w:name="P%d"/><w:bookmarkEnd w:id="%d"/>' % (90000 + i, i, 90000 + i), x, count=1, flags=re.S)
    spaced.append(x)
if os.environ.get('META'):
    json.dump({'src': {KEYS[m]: src[m] for m in FLOATS}, 'order': [KEYS[m] for m in FLOATS],
               'head1': [i for i, x in enumerate(base) if 'w:val="Head1"' in x],
               'is_par': [x.startswith('<w:p') for x in base]}, open(os.environ['META'], 'w'), ensure_ascii=False)
out = spaced
body = ''.join([cover, title_xml, author_xml, end_title] + front + out + [ack_head, ack_para, ref_head] + ref_xml + [SECT_TWO])
if MEASURE:
    pb = '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'
    keys = [re.sub(r'<[^>]+>', '', g[0])[:60] or 'figure %d' % (i + 1) for i, g in enumerate(WIDE)]
    body = pb.join(''.join(g) for g in WIDE) + SECT_ONE
    json.dump(keys, open(MEASURE, 'w'))
doc = doc[:body_start] + body + '</w:body></w:document>'
open(W + 'document.xml', 'w', encoding='utf-8').write(doc)

num = num.replace('<w:num ', abs_xml + '<w:num ', 1) if False else num
first_num = num.index('<w:num ')
num = num[:first_num] + abs_xml + num[first_num:]
ln = num.rindex('</w:num>') + len('</w:num>')
num = num[:ln] + ''.join(num_defs) + num[ln:]
open(W + 'numbering.xml', 'w', encoding='utf-8').write(num)

rels = rels.replace('</Relationships>', ''.join(img_rels) + '</Relationships>')
open(W + '_rels/document.xml.rels', 'w', encoding='utf-8').write(rels)
ct = open(WORK + '/[Content_Types].xml', encoding='utf-8').read()
if 'Extension="png"' not in ct:
    ct = ct.replace('<Default Extension="rels"', '<Default Extension="png" ContentType="image/png"/><Default Extension="rels"')
open(WORK + '/[Content_Types].xml', 'w', encoding='utf-8').write(ct)

for h in ['header1.xml', 'header2.xml']:
    x = open(W + h, encoding='utf-8').read()
    x = x.replace('WOODSTOCK’18, June, 2018, El Paso, Texas USA', L['venue']).replace('F. Surname et al.', 'S. Kwon et al.').replace('Insert Your Title Here', L['short'])
    open(W + h, 'w', encoding='utf-8').write(x)

if KO:
    st = open(W + 'styles.xml', encoding='utf-8').read()
    st = re.sub(r'(<w:rFonts\b[^>]*?)w:eastAsia="[^"]*"', r'\1w:eastAsia="Batang"', st)
    st = re.sub(r'<w:rFonts\b(?![^>]*w:eastAsia)', '<w:rFonts w:eastAsia="Batang"', st)
    st = st.replace('w:eastAsia="it-IT"', 'w:eastAsia="ko-KR"')
    open(W + 'styles.xml', 'w', encoding='utf-8').write(st)

# core properties title
cp = open(WORK + '/docProps/core.xml', encoding='utf-8').read()
cp = re.sub(r'<dc:title>.*?</dc:title>', '<dc:title>%s</dc:title>' % escape(TITLE), cp)
open(WORK + '/docProps/core.xml', 'w', encoding='utf-8').write(cp)

if os.path.exists(OUT):
    os.remove(OUT)
z = zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED)
for dp, dn, fn in os.walk(WORK):
    for f in fn:
        full = os.path.join(dp, f)
        arc = os.path.relpath(full, WORK)
        z.write(full, arc)
z.close()
print('blocks', len(blocks), 'figures', len(img_rels), 'refs', len(refs), 'summary words', len(SUMMARY.split()))
