# -*- coding: utf-8 -*-
"""Fill the school B1 poster template with poster_content_KR_v4.
Keeps: background panel (#4), title (#2), subtitle (#3), logo (#33), acknowledgments (#15),
and the template's blue tab header shape (Freeform from group #73), colours, NanumSquare fonts,
table style. Removes sample content. Layout is flowed with a text-height estimator."""
import re, sys, html

SRC = 'unpacked/ppt/slides/slide1.xml'
s = open(SRC, encoding='utf-8').read()
CM = 360000
def E(cm): return int(round(cm * CM))

# ---------------------------------------------------------------- pieces of the template
def element(idn):
    i = s.index('<p:cNvPr id="%s"' % idn)
    cands = [(s.rfind('<p:%s>' % t, 0, i), t) for t in ('sp', 'grpSp', 'graphicFrame', 'pic')]
    st, t = max(cands)
    depth = 0
    for m in re.finditer(r'<(/?)p:%s[ >]' % t, s[st:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            end = st + m.end() - 1
            end = s.index('>', end) + 1
            return s[st:end]
keep_panel, keep_title, keep_sub, keep_logo, keep_ack = (element(i) for i in ('4', '2', '3', '33', '15'))
grp73 = element('73')
freeform = re.search(r'<p:sp>.*?name="Freeform 5".*?</p:sp>', grp73, re.S).group(0)

head_end = s.index('</p:grpSpPr>', s.index('<p:spTree>')) + len('</p:grpSpPr>')
tree_start = s[:head_end]
tail = s[s.index('</p:spTree>'):]

NID = [300]
def nid():
    NID[0] += 1
    return NID[0]

TXT = '262626'; BLUE = '588FD2'; TEAL = '4DA19C'; MUTED = '595959'
FONT = 'NanumSquare'; FONTB = 'NanumSquare Bold'; FONTXB = 'NanumSquare ExtraBold'

def esc(t): return html.escape(t, quote=False)

def run(t, sz, b=False, color=TXT, font=None):
    f = font or (FONTB if b else FONT)
    return ('<a:r><a:rPr lang="ko-KR" altLang="en-US" sz="%d"%s dirty="0"><a:solidFill><a:srgbClr val="%s"/></a:solidFill>'
            '<a:latin typeface="%s"/><a:ea typeface="%s"/><a:cs typeface="Helvetica"/></a:rPr><a:t>%s</a:t></a:r>'
            % (sz * 100, ' b="1"' if b else '', color, f, f, esc(t)))

def para(runs, sz, bullet=None, align='l', before=0, lnspc=None):
    """runs: list of (text, bold, color) or str."""
    def one(r):
        if isinstance(r, str): return run(r, sz)
        return run(r[0], sz, r[1] if len(r) > 1 else False, r[2] if len(r) > 2 else TXT, r[3] if len(r) > 3 else None)
    rr = ''.join(one(r) for r in runs)
    ppr = '<a:pPr algn="%s"' % align
    ind = E(0.9 * sz / 22)
    if bullet: ppr += ' marL="%d" indent="-%d"' % (ind, ind)
    else: ppr += ' marL="0" indent="0"'
    ppr += '>'
    if lnspc: ppr += '<a:lnSpc><a:spcPct val="%d"/></a:lnSpc>' % (lnspc * 1000)
    ppr += '<a:spcBef><a:spcPts val="%d"/></a:spcBef>' % (before * 100)
    if bullet == 'tri':
        ppr += '<a:buClr><a:srgbClr val="%s"/></a:buClr><a:buSzPct val="80000"/><a:buFont typeface="Arial"/><a:buChar char="&#9658;"/>' % TEAL
    elif bullet == 'num':
        ppr += '<a:buClr><a:srgbClr val="FFFFFF"/></a:buClr><a:buFont typeface="+mj-lt"/><a:buAutoNum type="arabicPeriod"/>'
    else:
        ppr += '<a:buNone/>'
    ppr += '</a:pPr>'
    return '<a:p>%s%s<a:endParaRPr lang="ko-KR" altLang="en-US" sz="%d" dirty="0"/></a:p>' % (ppr, rr, sz * 100)

def textbox(x, y, w, h, paras_xml, anchor='t', fill=None, geom='rect', line=None, inset=0.0, name='TextBox'):
    i = nid()
    fillx = '<a:noFill/>' if not fill else ('<a:solidFill><a:srgbClr val="%s"/></a:solidFill>' % fill if isinstance(fill, str) else
                                          '<a:solidFill><a:srgbClr val="%s"><a:alpha val="%d"/></a:srgbClr></a:solidFill>' % fill)
    lnx = '<a:ln><a:noFill/></a:ln>' if not line else '<a:ln w="%d"><a:solidFill><a:srgbClr val="%s"/></a:solidFill></a:ln>' % (E(line[1]), line[0])
    av = '<a:avLst><a:gd name="adj" fmla="val 6000"/></a:avLst>' if geom == 'roundRect' else '<a:avLst/>'
    ins = E(inset)
    return ('<p:sp><p:nvSpPr><p:cNvPr id="%d" name="%s %d"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
            '<p:spPr><a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm><a:prstGeom prst="%s">%s</a:prstGeom>%s%s</p:spPr>'
            '<p:txBody><a:bodyPr wrap="square" lIns="%d" tIns="%d" rIns="%d" bIns="%d" rtlCol="0" anchor="%s"><a:noAutofit/></a:bodyPr><a:lstStyle/>%s</p:txBody></p:sp>'
            % (i, name, i, E(x), E(y), E(w), E(h), geom, av, fillx, lnx, ins, ins, ins, ins, anchor, paras_xml))

def shape(x, y, w, h, fill, geom='rect', alpha=None, name='Shape'):
    i = nid()
    f = '<a:srgbClr val="%s">%s</a:srgbClr>' % (fill, '<a:alpha val="%d"/>' % alpha if alpha else '')
    return ('<p:sp><p:nvSpPr><p:cNvPr id="%d" name="%s %d"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
            '<a:prstGeom prst="%s"><a:avLst/></a:prstGeom><a:solidFill>%s</a:solidFill><a:ln><a:noFill/></a:ln></p:spPr></p:sp>'
            % (i, name, i, E(x), E(y), E(w), E(h), geom, f))

# ---------------------------------------------------------------- height estimator
def char_w(c):
    o = ord(c)
    if 0xAC00 <= o <= 0xD7A3 or 0x3000 <= o <= 0x9FFF or o in (0x2460, 0x24EA) or 0x2460 <= o <= 0x24FF: return 1.0
    if c in ' .,:;·()[]\'"/|-–−→': return 0.33
    if c.isdigit(): return 0.56
    if c.isupper(): return 0.66
    return 0.52
def lines_of(text, sz, width_cm):
    em = sz * 0.03528  # cm per em
    cap = width_cm * 0.93 / em
    n, cur = 1, 0.0
    for word in re.split(r'(\s+)', text):
        ww = sum(char_w(c) for c in word)
        if cur + ww > cap and cur > 0:
            n += 1; cur = ww if word.strip() else 0
            while cur > cap: n += 1; cur -= cap
        else:
            cur += ww
    return n
def lh(sz, sp=1.2): return sz * 0.03528 * sp
def est(items, sz, width_cm, bullet=False, before=0):
    """items: list of plain texts (one per paragraph). returns height cm"""
    wid = width_cm - (0.9 * sz / 22 if bullet else 0)
    h = 0
    for k, t in enumerate(items):
        h += lines_of(t, sz, wid) * lh(sz) + (before * 0.03528 if k else 0)
    return h + 0.15

out = []
def add(x): out.append(x)
def plain(r): return ''.join(x if isinstance(x, str) else x[0] for x in r)

def bullets(x, y, w, items, sz, bullet='tri', before=4, color=TXT):
    """items: list of run-lists. returns new y."""
    h = est([plain(r) for r in items], sz, w, bullet=bool(bullet), before=before)
    px = ''.join(para([(t, False, color) if isinstance(t, str) else t for t in r], sz, bullet=bullet, before=before if k else 0) for k, r in enumerate(items))
    add(textbox(x, y, w, h, px))
    return y + h

def header(x, y, text, w=25.3, tag=None):
    ff = re.sub(r'<a:off x="\d+" y="\d+"/><a:ext cx="\d+" cy="\d+"/>',
                '<a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/>' % (E(x), E(y), E(w), E(2.65)), freeform, count=1)
    ff = re.sub(r'<p:cNvPr id="\d+" name="Freeform 5"', '<p:cNvPr id="%d" name="Freeform %d"' % (nid(), NID[0]), ff, count=1)
    ff = re.sub(r'<a16:creationId[^>]*/>', '', ff); ff = ff.replace('<a:extLst><a:ext uri="{FF2B5EF4-FFF2-40B4-BE49-F238E27FC236}"></a:ext></a:extLst>', '')
    add(ff)
    add(textbox(x + 0.55, y + 0.1, w - 1.2, 2.45, para([(text, True, 'FFFFFF')], 36), anchor='ctr', name='Header'))
    if tag:
        add(textbox(x + w + 0.3, y + 0.9, 6.5, 1.0, para([(tag, False, MUTED)], 18), anchor='ctr', name='Tag'))
    return y + 2.65 + 0.3

def subhead(x, y, text, w, sz=24):
    add(shape(x, y + 0.08, 0.3, lh(sz) - 0.1, '588FD3', name='Bar'))
    add(textbox(x + 0.55, y, w - 0.55, lh(sz) + 0.1, para([(text, True)], sz), name='Sub'))
    return y + lh(sz) + 0.35

def table(x, y, colw, rows, sz=18, header_row=True, fills=None):
    """rows: list of rows; each cell = list of paragraphs; each paragraph = run-list. returns new y"""
    i = nid()
    pad = 0.14
    hs = []
    for r in rows:
        hh = 0
        for c, cw in zip(r, colw):
            hh = max(hh, est([plain(p) for p in c], sz, cw - 2 * pad - 0.1) + 2 * pad)
        hs.append(hh)
    grid = ''.join('<a:gridCol w="%d"/>' % E(c) for c in colw)
    trs = ''
    for ri, (r, hh) in enumerate(zip(rows, hs)):
        tcs = ''
        for ci, c in enumerate(r):
            fill = None
            if header_row and ri == 0: fill = 'B3D6D5'
            if fills and (ri, ci) in fills: fill = fills[(ri, ci)]
            ps = ''.join(para([(t, ri == 0 and header_row, TXT) if isinstance(t, str) else t for t in p], sz) for p in c)
            ln = lambda tag, on: ('<a:%s w="12700"><a:solidFill><a:srgbClr val="BFBFBF"/></a:solidFill></a:%s>' % (tag, tag)) if on else ('<a:%s w="0"><a:noFill/></a:%s>' % (tag, tag))
            fx = '<a:solidFill><a:srgbClr val="%s"/></a:solidFill>' % fill if fill else '<a:noFill/>'
            tcs += ('<a:tc><a:txBody><a:bodyPr/><a:lstStyle/>%s</a:txBody><a:tcPr marL="%d" marR="%d" marT="%d" marB="%d" anchor="ctr">%s%s%s%s%s</a:tcPr></a:tc>'
                    % (ps, E(pad), E(pad), E(pad), E(pad), ln('lnL', False), ln('lnR', False), ln('lnT', ri == 0), ln('lnB', True), fx))
        trs += '<a:tr h="%d">%s</a:tr>' % (E(hh), tcs)
    add('<p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id="%d" name="Table %d"/><p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
        '<p:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></p:xfrm><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
        '<a:tbl><a:tblPr firstRow="1" bandRow="1"><a:tableStyleId>{5940675A-B579-460E-94D1-54222C63F5DA}</a:tableStyleId></a:tblPr><a:tblGrid>%s</a:tblGrid>%s</a:tbl></a:graphicData></a:graphic></p:graphicFrame>'
        % (i, i, E(x), E(y), E(sum(colw)), E(sum(hs)), grid, trs))
    return y + sum(hs)

# ---------------------------------------------------------------- title, subtitle
title = keep_title.replace('<a:t>[PROJECT TITLE]</a:t>', '<a:t>강화학습 포트폴리오 논문은 공식 코드로 재현되는가?</a:t>').replace('sz="6000"', 'sz="5400"')
sub_runs = ('<a:p><a:pPr algn="r"/>' + run('권승빈 · 지도교수 [이름]', 30, True, TXT, FONTXB) + '</a:p>'
            '<a:p><a:pPr algn="r"/>' + run('School of Data Science, Hanyang University', 30, True, TXT, FONTB) + '</a:p>')
sub = re.sub(r'(<a:lstStyle/>).*(</p:txBody>)', lambda m: m.group(1) + sub_runs + m.group(2), keep_sub, flags=re.S)

L, R, CW = 3.5, 32.2, 25.3          # columns
FX, FW = 3.5, 54.0                  # full width
add(keep_panel); add(title); add(sub); add(keep_logo)
# subtitle line under the title (left)
add(textbox(4.95, 5.35, 30, 1.5, para([('12편 재현 판정과 우위 출처 점검', True, BLUE)], 32), name='Subline'))

# ---------------------------------------------------------------- summary band
y = 11.3
band = [[('공식 코드로 다시 돌린 논문 12편 중 2편만 미리 정한 수치·주장 기준을 모두 통과했다. ', True), '그런데 이 2편도 방법 자체의 실력으로 보기 어려웠다. 우리 실행에서 한 편은 학습 없이 코드에 박힌 매도 규칙만 켜도 비슷했고, 다른 한 편은 날짜가 어긋난 데이터에 기댔다 (탐색적).'],
        [('다시 비교한 3개 방법은 수수료·시험 기간을 맞추고 기간마다 5번씩 학습하면, 모든 종목에 똑같이 나눠 담는 1/N보다 낫다고 확인된 것이 없었다.', True)]]
hb = est([plain(r) for r in band], 22, FW - 1.6, before=5) + 0.9
add(textbox(FX, y, FW, hb, ''.join(para(r, 22, before=5 if k else 0) for k, r in enumerate(band)), anchor='ctr', fill=(TEAL, 30000), geom='roundRect', inset=0.8, name='Summary'))
y0 = y + hb + 0.9

# ---------------------------------------------------------------- LEFT A: ⓪ 동기, ① 질문
y = header(L, y0, '⓪ 동기 — 우리 모델도 그랬다', tag=None)
y = bullets(L, y, CW, [[('직접 만든 RL 모델(암호화폐 44종)의 시험 기간 샤프', False, MUTED), (' (위험 한 단위당 수익 · 학습 16번 중 시험 2등인 모델 · 탐색적)', False, MUTED)]], 18, bullet=None)
y += 0.2
bars = [('우리 모델', 2.60, '262626'), ('현금 비중만 따라 한 균등 투자', 2.00, BLUE), ('1/N (항상 전액 균등 투자)', 0.26, 'A6A6A6')]
for lab, v, col in bars:
    add(textbox(L, y, 9.4, 1.5, para([(lab, True)], 18), anchor='ctr', name='BarLabel'))
    add(shape(L + 9.6, y + 0.4, 12.6 * v / 2.60, 0.7, col, name='Bar'))
    add(textbox(L + 9.6 + 12.6 * v / 2.60 + 0.2, y, 2.4, 1.5, para([('%.2f' % v, True)], 20), anchor='ctr', name='BarVal'))
    y += 1.3
y += 0.2
y = bullets(L, y, CW, [
    [('발견: ', True), '수익의 약 2/3는 "첫날 모든 코인에 똑같이 다 투자한 상태로 시작"하는 평가 설정에서 나왔다. 현금 비중만 따라 하고 코인은 44종에 똑같이 나눠도 샤프 2.00이었다 (겹치는 효과, 탐색적).'],
    [('확인: ', True), '처음 보는 약 3개월에서는 현금 비중만 따라 한 균등 투자보다 나은 성과가 유지되지 않았다 (수익률 −0.32% 대 +2.03%, 사전 등록).'],
    [('의문: ', True), '다른 논문은 이런 점을 확인했을까? 원문을 읽은 RL 포트폴리오 논문 54편 중 평가 첫날 상태(현금·균등 투자 등)를 바꿔 결과를 비교한 논문은 없었고, 35편은 첫날 상태를 본문에 밝히지 않았다 (1인 조사).'],
    [('질문: ', True), '시작 설정은 점검할 것 중 하나일 뿐이다. 그래서 ', ('출판된 성과가 다시 나오는지, 조건을 맞춰도 남는지, 어디서 오는지', True), '로 질문을 넓혔다.']], 17)
y += 0.3
y = header(L, y, '① 연구 질문')
y = bullets(L, y, CW, [
    [('Q1  ', True, BLUE), '저자가 공개한 코드를 돌리면 논문의 수치와 주장이 다시 나오는가?'],
    [('Q2  ', True, BLUE), '수수료·시험 기간을 맞추고 여러 번 학습해 비교하면 1/N보다 나은가?'],
    [('Q3  ', True, BLUE), '낫다면 그 성과는 어디서 오는가? 요약 숫자만 보면 무엇을 놓치는가?']], 20, bullet=None, before=6)
yLA = y

# ---------------------------------------------------------------- RIGHT A: ② 방법
y = header(R, y0, '② 방법')
y = subhead(R, y, '판정 기준 (결과를 보기 전에 정함)', CW, 22)
y = bullets(R, y, CW, [
    [('수치: ', True), '우리 값이 미리 정한 비교 값보다 논문 값에 더 가까운가(가운데가 경계). 예: 논문 샤프 1.77, 지수 1.27 → 경계 1.52, 위로도 같은 폭(2.02)까지만 ○. AlphaMix+만 논문 표준편차로 정했다.'],
    [('주장: ', True), '미리 정한 비교 대상(대개 논문 속 지수·기준 방법)보다 나은가'],
    [('둘 다 ○ → 재현 · 하나 → 부분 재현 · 없음 → 미재현', True, BLUE)]], 18)
y += 0.4
y = subhead(R, y, '논문 52편이 어디서 멈췄나', CW, 22)
segs = [(31, BLUE), (4, 'C9C9C9'), (4, 'A6A6A6'), (3, 'C9C9C9'), (2, 'A6A6A6'), (1, 'C9C9C9'), (7, '262626')]
xx = R
for n, col in segs:
    add(shape(xx, y, CW * n / 52, 0.9, col, name='Funnel')); xx += CW * n / 52
y += 1.2
y = bullets(R, y, CW, [
    [('공식 코드를 못 구함 31', True, BLUE), ' (원문을 못 구한 2 포함, 이 단계에서 저자 문의는 안 함)'],
    [('연구 대상 아님 4', True), ' (라이브러리·플랫폼·기존 방법 복제 등, 새 방법이 아님) · ', ('논문 데이터를 구할 수 없음 4', True)],
    [('계산 시간 초과 3', True), ' (한 번 학습에 10시간 넘음) · ', ('실행 불가 2', True), ' · ', ('시험 기간이 논문에 없음 1', True)],
    [('끝까지 가서 판정 7', True), ' + 검색으로 찾은 1편, 미리 고른 4편 → 총 12편 판정']], 17, bullet='tri', before=2)
y += 0.4
y = subhead(R, y, '추가 점검', CW, 22)
y = bullets(R, y, CW, [
    ['설정에 적힌 수수료가 실제로 빠지는가, 학습 점수도 수수료에 반응하는가 (사전 등록)'],
    ['종목별 데이터 파일을 합칠 때 같은 날짜끼리 맞춰 합쳤는가 (탐색적)'],
    ['학습을 전혀 안 한 모델도 같은 성과를 내는가 (3편 사전 등록)'],
    [('사전 등록', True, BLUE), ' = 결과를 보기 전에 규칙을 고정 · ', ('탐색적', True, BLUE), ' = 결과를 본 뒤 따져 본 참고용 분석']], 18)
yRA = y

# ---------------------------------------------------------------- B row
yB = max(yLA, yRA) + 0.5
# LEFT B: ③
y = header(L, yB, '③ 결과 1 — 수치·주장이 다시 나왔나', tag=None)
G, Y_, Rr = 'D5EBD6', 'F8E6B0', 'F3D0CC'
rows3 = [
    [[[('논문', True)]], [[('논문 값 → 우리 값', True)]], [[('수치', True)]], [[('주장', True)]], [[('판정', True)]]],
    [[[('WaveCorr ⚠', True)]], [['샤프 1.73 → 1.75']], [['○']], [['○']], [[('재현', True, '1B5E20')]]],
    [[[('Adaptive DDPG ⚠', True)]], [['샤프 1.63 → 1.49']], [['○']], [['○']], [[('재현', True, '1B5E20')]]],
    [[[('FinRL', True), ' (알고리즘 4개)']], [['연수익 4개 중 2개만 범위 안 (예: A2C 42.6% → 35.4%)']], [['2/4']], [['○']], [[('부분', True, '7A5200')]]],
    [[[('Ensemble', True)]], [['샤프 1.30 → 1.01']], [['○']], [['×']], [[('부분', True, '7A5200')]]],
    [[[('RAT', True)]], [['최종 자산(처음 돈의 배수) 157배 → 378배']], [['×']], [['○']], [[('부분', True, '7A5200')]]],
    [[[('Markowitz Meets Bellman', True)]], [['샤프 2.03 → 1.81 (주장은 같은 5종목 1/N 기준)']], [['○']], [['×']], [[('부분', True, '7A5200')]]],
    [[[('Practical DRL', True)]], [['샤프 1.77 → 1.49']], [['×']], [['○']], [[('부분', True, '7A5200')]]],
    [[[('HARLF', True)]], [['샤프 0.80 → 0.60']], [['×']], [['○']], [[('부분', True, '7A5200')]]],
    [[[('DeepAries', True)]], [['연수익 7.9% → 5.0%']], [['×']], [['×']], [[('미재현', True, '8E1B12')]]],
    [[[('AlphaMix+', True), ' (연도 3개)']], [['수익 3개 연도 중 1개만 범위 안 (예: 2020년 12.7% → 9.4%)']], [['1/3']], [['×']], [[('미재현', True, '8E1B12')]]],
    [[[('MARS', True)]], [['누적수익 29.5% → 15.3%']], [['×']], [['×']], [[('미재현', True, '8E1B12')]]],
    [[[('Margin Trader', True)]], [['샤프 0.79 → 0.26']], [['×']], [['×']], [[('미재현', True, '8E1B12')]]],
]
fills = {}
for ri in range(1, 13):
    fills[(ri, 4)] = G if ri <= 2 else (Y_ if ri <= 8 else Rr)
y = table(L, y, [6.6, 10.3, 2.4, 2.4, 3.6], rows3, sz=15, fills=fills)
y += 0.3
y = bullets(L, y, CW, [['우리 값 = 미리 정한 평균·중앙값 등. FinRL은 알고리즘 4개 중 3개 이상이 재현이어야 재현(1~2개면 부분), AlphaMix+는 수치·주장 각각 3년 중 2년 이상. Adaptive DDPG의 주장 ○는 지수 대비이고, 핵심 주장(일반 DDPG보다 낫다)은 시험하지 않았다. ⚠는 ⑤ 참고.']], 15, bullet=None, color=MUTED)
yLB = y

# RIGHT B: ④
y = header(R, yB, '④ 결과 2 — 조건을 맞추면 1/N보다 나은가')
y = bullets(R, y, CW, [['③에서 재현·부분 재현된 8편 중 3편을(FinRL은 처음 계획대로, 2편은 그 뒤 따로 등록), 모델과 1/N에 같은 수수료(0.1%, WaveCorr 0.05%)를 물리고 ', ('시험 기간', True), '(학습에 쓰지 않고 성적만 매기는 기간)을 3개로 늘려 다시 학습·평가했다. 기간마다 5번 학습했다 (사전 등록).'],
                       ['나머지 5편은 실행 전에 정한 사유로 뺐다: 계산량(RAT·Ensemble), 매도 구간이 코드에 박힘(Adaptive DDPG), 시험 기간까지 학습에 씀·데이터 없음(HARLF), 시간 부족(Markowitz Meets Bellman). 미재현 4편은 대상이 아니다.'],
                       ['판정: 기간마다 5번 중 4번 이상 1/N을 이기면 "나음", 4번 이상 지면 "못함". 논문이 쓴 기간이 "못함"이거나 세 기간 중 둘 이상 "못함"이면 "우위 사라짐", 논문 기간 포함 둘 이상 "나음"이면 "유지", 그 밖은 "판단 불가". 차이는 연 로그 성장률, 5번의 중앙값.']], 16, bullet=None, color=MUTED, before=3)
y += 0.3
y = table(R, y, [5.0, 4.4, CW - 9.4], [
    [[[('방법', True)]], [[('판정', True)]], [[('무슨 일이 있었나', True)]]],
    [[[('FinRL', True)], ['(알고리즘 4개)']], [['우위 사라짐 2'], ['판단 불가 2']], [['A2C·PPO는 1/N보다 매년 약 10~14%p 덜 벌었다. 매매를 너무 자주 해 수수료로 잃은 몫이 대부분이다 (탐색적). DDPG·TD3는 1/N과 차이를 가리지 못했다.']]],
    [[[('Practical DRL', True)]], [['판단 불가']], [['세 기간 모두 1/N과 차이가 연 2%p 안쪽이었다 (중앙값).']]],
    [[[('WaveCorr', True)], [('날짜 고친 데이터', False, MUTED)]], [['우위 사라짐']], [['논문 기간(2014–19)에만 연 2.4%p 앞섰다(샤프는 1/N과 비슷). 2010–11은 8.8, 2012–13은 6.8%p 뒤졌다. 앞 기간은 학습 데이터가 짧아 원인은 못 가린다.']]],
], sz=16)
y += 0.5
cb = [[('조건을 맞췄을 때 1/N보다 낫다고 확인된 방법은 없었다.', True)],
      ['"판단 불가"는 "1/N보다 못하다"가 아니라 차이를 가릴 증거가 부족하다는 뜻이다.']]
hcb = est([plain(r) for r in cb], 20, CW - 1.2, before=4) + 0.9
add(textbox(R, y, CW, hcb, ''.join(para(r, 20, before=4 if k else 0) for k, r in enumerate(cb)), fill=(TEAL, 30000), geom='roundRect', inset=0.6, name='Callout'))
yRB = y + hcb

# ---------------------------------------------------------------- C row: ⑤ full width
yC = max(yLB, yRB) + 0.5
y = header(FX, yC, '⑤ 결과 3 — 요약 숫자만 봐서는 안 보였던 것', w=32.0)
c3w = (FW - 2 * 1.0) / 3
x1, x2, x3 = FX, FX + c3w + 1.0, FX + 2 * (c3w + 1.0)
wc = [[('WaveCorr — 데이터 날짜가 어긋남', True, '7A3A08'), ('  탐색적', False, MUTED)]]
wcb = [['데이터는 종목마다 파일이 따로 있다. 공개 코드는 날짜를 맞추지 않고 ', ('"첫째 줄끼리, 둘째 줄끼리"', True), ' 붙였다.'],
       ['두 종목 파일은 같은 줄에 3거래일 뒤 값이 있다(오른쪽 표). 그래서 모델이 보는 입력에 ', ('성적을 매기는 날의 두 종목 수익', True), '이 섞였다 (나머지 48종목 평균 수익과 상관 약 0.5).'],
       ['날짜만 맞춰 넣자 1/N보다 나았던 성과가 사라졌다 (샤프 1.4–2.0 → 0.1–0.2). 고친 데이터로 다시 학습해도 샤프 0.24로 1/N(0.23) 수준이었다 (논문 1.73).'],
       ['저자 실험에도 이 두 종목이 들어갔는지는 모른다. 논문 수치가 틀렸다는 주장은 아니다.']]
h1 = est([plain(wc[0])], 20, c3w - 1.0) + est([plain(r) for r in wcb], 16, c3w - 1.0, bullet=True, before=3) + 1.0
add(textbox(x1, y, c3w, h1, para(wc[0], 20) + ''.join(para([(t, False, TXT) if isinstance(t, str) else t for t in r], 16, bullet='tri', before=3) for r in wcb),
            fill='FBEFE3', geom='roundRect', line=('C9671A', 0.08), inset=0.5, name='WaveCorr'))
yc1 = y + h1
# col 2: evidence table + fees
y2 = subhead(x2, y, '실제 데이터 파일: 같은 줄, 다른 날짜', c3w, 20)
tw = (c3w - 4.5) / 3
y2 = table(x2, y2, [4.5, tw, tw, tw], [
    [[[('파일의 줄', True)]], [[('ABX (정상)', True)]], [[('MRU', True)]], [[('SJR.B', True)]]],
    [[['857']], [['2006-05-24']], [['2006-05-24']], [['2006-05-24']]],
    [[['858']], [['2006-05-25']], [[('2006-05-30', True, 'B3261E')]], [[('2006-05-30', True, 'B3261E')]]],
    [[['2768 (시험 첫날)']], [['2014-01-03']], [[('2014-01-08', True, 'B3261E')]], [[('2014-01-08', True, 'B3261E')]]],
], sz=15)
y2 += 0.4
y2 = subhead(x2, y2, '수수료', c3w, 20)
y2 = bullets(x2, y2, c3w, [['코드 환경 3개 중 2개는 설정에 적힌 수수료를 ', ('실제로 떼지 않았다.', True)],
                           ['구현 13개(12편 밖 4개 포함) 중 4개는 학습 점수가 수수료에 반응하지 않았다. 그중 3개는 평가 때도 안 뗐다 (사전 등록).']], 16)
# col 3: Adaptive DDPG code + untrained
y3 = subhead(x3, y, 'Adaptive DDPG: 코드에 박힌 매도 구간', c3w, 20)
code = ['141 normalized_market_diff[3268 + 300:3268 + 520] = 1 / scar', '142 normalized_market_diff[3268 + 980:3268 + 1080] = 1 / scar',
        '225 if normalized_market_diff[self.day+3267] == 1/scar:', '226     actions = -2*np.abs(actions)']
hk = 4 * lh(12) + 0.6
cx_ = ''.join(para([(l, i == 3, TXT, 'Courier New')], 12) for i, l in enumerate(code))
add(textbox(x3, y3, c3w, hk, cx_, fill='F2F2F2', inset=0.25, name='Code'))
y3 += hk + 0.2
y3 = bullets(x3, y3, c3w, [['2015-03-16~2016-01-27과 2017-11-22~2018-04-18은 모델이 무엇을 내든 사지 못하고 팔기만 한다. 저자가 남긴 결과 경로는 이 구간 내내 멈춰 있지 않아, 논문 값이 이 규칙에서 나왔는지는 모른다.'],
                           ['이 규칙을 끄면 샤프 1.49 → 0.82 (1/N 1.02), ', ('학습 안 한 모델도', True), ' 이 규칙만 켜면 1.50이었다(논문 1.63) (탐색적).']], 15)
y3 += 0.4
y3 = subhead(x3, y3, '학습 안 한 모델과 비교 (사전 등록)', c3w, 20)
y3 = bullets(x3, y3, c3w, [[('RAT·WaveCorr: ', True), '우위는 학습 뒤에만 나왔지만, 학습 전 모델은 원래 1/N과 같아 알려 주는 것이 적다. ', ('Practical DRL: ', True), '학습이 기여했는지 가리지 못했다.']], 15)
yC_end = max(yc1, y2, y3)

# ---------------------------------------------------------------- D row: ⑥ 결론, ⑦ 한계
yD = yC_end + 0.5
CLW = 33.0; LMX = FX + CLW + 1.2; LMW = FW - CLW - 1.2
y = header(FX, yD, '⑥ 결론', w=18.0)
yl = header(LMX, yD, '⑦ 한계', w=14.0)
concl = [[('재현된 2편도 실력의 증거로 보기 어려웠다. ', True), '12편 중 재현 2(부분 6, 미재현 4). 우리 실행에서는 그 2편도 박힌 매도를 끄거나 날짜를 맞추면 샤프가 1/N 수준이거나 아래였다 (탐색적).'],
         [('조건을 맞추면 우위가 유지된 방법은 없었다. ', True), '다시 비교한 3개 방법 중 "유지" 판정은 0개다 (일부 기간만 "나음").'],
         [('샤프만 보면 안 보이는 문제가 있었다. ', True), '코드와 데이터 날짜를 직접 읽고, 수수료 부과를 시험하고, 학습 안 한 모델과 비교해 드러났다.'],
         [('우리 모델도 마찬가지였다. ', True), '시험 샤프 2.60이었지만, 처음 보는 약 3개월에는 같은 현금 비중의 균등 투자보다 낮았다 (사전 등록).']]
hc = est([plain(r) for r in concl], 16, CLW - 1.0 - 0.8, before=3) + 0.9
add(textbox(FX, y, CLW, hc, ''.join(para([(t, False, 'FFFFFF') if isinstance(t, str) else (t[0], t[1], 'FFFFFF') for t in r], 16, bullet='num', before=3) for r in concl),
            fill='262626', geom='roundRect', inset=0.5, name='Conclusion'))
lim = [['점검한 코드에 대한 결과이지 분야 전체가 아니다.'],
       ['논문을 무작위로 뽑지 않았고 FinRL 기반 코드가 많다.'],
       ['"미재현" ≠ "논문이 틀렸다", "판단 불가" ≠ "우위 없음".'],
       ['허용 폭이 논문마다 다르다(논문 값의 ±4~44%). ±10%로 통일하면 재현 3·부분 3·미재현 6. 수치 기준 4가지에서 7편은 판정이 같고, FinRL·AlphaMix+·Ensemble·Markowitz·DeepAries는 바뀐다 (탐색적).'],
       ['원인 분석은 대부분 탐색적이다. MARS·HARLF 판정도 다른 세부 선택에 따라 바뀔 수 있다. AlphaMix+는 종목 1개가 빠진 채 돌려 판정이 바뀔 수 있다.']]
yl = bullets(LMX, yl, LMW, lim, 15)
yD_end = max(y + hc, yl)

add(keep_ack)
xml = tree_start + ''.join(out) + tail
open(SRC, 'w', encoding='utf-8').write(xml)
print('columns A L/R end: %.1f %.1f | B L/R end: %.1f %.1f | C end %.1f | D end %.1f (panel bottom 88.1, ack 88.7)' % (yLA, yRA, yLB, yRB, yC_end, yD_end))
