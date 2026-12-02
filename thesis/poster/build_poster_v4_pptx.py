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
        return run(r[0], sz, r[1] if len(r) > 1 else False, r[2] if len(r) > 2 else TXT)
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
    return y + 2.65 + 0.45

def subhead(x, y, text, w, sz=24):
    add(shape(x, y + 0.08, 0.3, lh(sz) - 0.1, '588FD3', name='Bar'))
    add(textbox(x + 0.55, y, w - 0.55, lh(sz) + 0.1, para([(text, True)], sz), name='Sub'))
    return y + lh(sz) + 0.35

def table(x, y, colw, rows, sz=18, header_row=True, fills=None):
    """rows: list of rows; each cell = list of paragraphs; each paragraph = run-list. returns new y"""
    i = nid()
    pad = 0.18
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
band = [[('공식 코드로 다시 돌린 논문 12편 중 2편만 논문의 수치와 "비교 대상보다 낫다"는 주장이 모두 다시 나왔다. ', True), '그런데 이 2편도 방법 자체의 실력으로 보기 어려웠다. 한 편은 코드에 날짜로 박힌 강제 매도 규칙, 다른 한 편은 (우리 실행에서) 날짜가 어긋난 데이터에 기대고 있었다.'],
        [('다시 비교한 3개 방법은 수수료·시험 기간을 맞추고 기간마다 5번씩 학습하면, 모든 종목에 똑같이 나눠 담는 1/N보다 낫다고 확인된 것이 없었다.', True)]]
hb = est([plain(r) for r in band], 22, FW - 1.6, before=5) + 0.9
add(textbox(FX, y, FW, hb, ''.join(para(r, 22, before=5 if k else 0) for k, r in enumerate(band)), anchor='ctr', fill=(TEAL, 30000), geom='roundRect', inset=0.8, name='Summary'))
y0 = y + hb + 0.9

# ---------------------------------------------------------------- LEFT A: ⓪ 동기, ① 질문
y = header(L, y0, '⓪ 동기 — 우리 모델도 그랬다', tag=None)
y = bullets(L, y, CW, [[('직접 만든 RL 모델(암호화폐 44종, 계층형으로 설계했으나 최종은 단일 에이전트)의 시험 기간 샤프', False, MUTED), (' (위험 한 단위당 수익, 높을수록 좋음 · 탐색적)', False, MUTED)]], 20, bullet=None)
y += 0.2
bars = [('우리 모델', 2.60, '262626'), ('투자 비율만 따라 한 1/N', 2.00, BLUE), ('1/N', 0.26, 'A6A6A6')]
for lab, v, col in bars:
    add(textbox(L, y, 8.2, 1.2, para([(lab, True)], 20), anchor='ctr', name='BarLabel'))
    add(shape(L + 8.4, y + 0.25, 14.0 * v / 2.60, 0.7, col, name='Bar'))
    add(textbox(L + 8.4 + 14.0 * v / 2.60 + 0.2, y, 2.4, 1.2, para([('%.2f' % v, True)], 20), anchor='ctr', name='BarVal'))
    y += 1.15
y += 0.2
y = bullets(L, y, CW, [
    ['30분마다 "얼마나 투자할지"만 따라 하고 코인은 똑같이 나눠 담아도 샤프 2.00이 나왔다.'],
    ['수익의 약 2/3는 "평가 첫날 모든 코인에 똑같이 다 투자한 상태로 시작"하는 평가 설정에서 나왔다 (2.00 결과와 겹치는 효과).'],
    ['처음 보는 약 3개월에서는 같은 투자 비율을 따라 한 1/N보다 나은 성과가 유지되지 않았다 (−0.32% 대 +2.03%, 사전 등록). ', ('→ 같은 질문을 출판된 논문들에 던졌다.', True)]], 20)
y += 0.7
y = header(L, y, '① 연구 질문')
y = bullets(L, y, CW, [
    [('Q1  ', True, BLUE), '저자가 공개한 코드를 돌리면 논문의 수치와 주장이 다시 나오는가?'],
    [('Q2  ', True, BLUE), '수수료·시험 기간을 맞추고 여러 번 학습해 비교하면 1/N보다 나은가?'],
    [('Q3  ', True, BLUE), '낫다면 그 성과는 어디서 오는가? 요약 숫자만 보면 무엇을 놓치는가?']], 20, bullet=None, before=6)
yLA = y

# ---------------------------------------------------------------- RIGHT A: ② 방법 + 용어
y = header(R, y0, '② 방법')
y = subhead(R, y, '판정 기준 (결과를 보기 전에 정함)', CW, 22)
y = bullets(R, y, CW, [
    [('기준 1 수치: ', True), '우리 수치가 논문 수치와 미리 정한 범위 안에서 가까운가'],
    [('기준 2 주장: ', True), '논문의 "비교 대상보다 낫다"가 우리 실행에서도 성립하는가'],
    [('둘 다 → 재현 · 하나 → 부분 재현 · 없음 → 미재현', True, BLUE)]], 20)
y += 0.5
y = subhead(R, y, '논문 52편이 어디서 멈췄나', CW, 22)
segs = [(4, 'C9C9C9'), (31, BLUE), (1, 'A6A6A6'), (4, 'C9C9C9'), (2, 'A6A6A6'), (3, 'C9C9C9'), (7, '262626')]
xx = R
for n, col in segs:
    add(shape(xx, y, CW * n / 52, 0.9, col, name='Funnel')); xx += CW * n / 52
y += 1.2
y = bullets(R, y, CW, [[('공식 코드 확보 실패 31', True, BLUE), ('(본문 미확보 2 포함, 저자 미문의)', False, MUTED), ' ·', ' 대상 아님 4 · 데이터 4 · 계산량 초과 3 · 실행 불가 2 · 비교값 없음 1 · ', ('판정 7', True),
                        ('  (+ 검색 표본 1, 미리 고른 4 → 총 12편 판정)', False, MUTED)]], 18, bullet=None)
y += 0.5
y = subhead(R, y, '추가 점검', CW, 22)
y = bullets(R, y, CW, [
    ['설정한 수수료가 실제로 빠지는가, 학습할 때 모델이 느끼는가'],
    ['종목별 데이터가 같은 날짜끼리 붙어 있는가'],
    ['학습을 전혀 안 한 모델도 같은 성과를 내는가 (사전 등록)']], 20)
yRA = y


# ---------------------------------------------------------------- B row
yB = max(yLA, yRA) + 0.7
# LEFT B: ③
y = header(L, yB, '③ 결과 1 — 수치·주장이 다시 나왔나', tag=None)
y = table(L, y, [5.6, CW - 5.6], [
    [[[('판정', True)]], [[('논문', True)]]],
    [[[('재현 2', True, '1B5E20')]], [[('WaveCorr', True), ' ⚠ 우리 실행에선 어긋난 데이터 날짜 덕분 (⑤)'], [('Adaptive DDPG', True), ' ⚠ 코드에 박힌 강제 매도 덕분 (⑤)']]],
    [[[('부분 재현 6', True, '7A5200')]], [['FinRL · Ensemble · RAT · Markowitz Meets Bellman · Practical DRL · HARLF']]],
    [[[('미재현 4', True, '8E1B12')]], [['DeepAries · AlphaMix+ · MARS · Margin Trader']]],
], sz=18, fills={(1, 0): 'D5EBD6', (2, 0): 'F8E6B0', (3, 0): 'F3D0CC'})
y += 0.5
y = subhead(L, y, '우리 수치는 논문 수치와 몇 % 차이 나나 (점 17개)', CW, 20)
# dot strip
LBW = 4.6; AX = L + LBW; AW = CW - LBW - 0.3
def px(v): return AX + AW * (max(-70, min(60, v)) + 70) / 130
rowsd = [('재현', '2E7D32', [1.4, -8.4]), ('부분 재현', 'B07D00', [-16.9, 0.7, 4.4, -3.5, -22.4, 142, -16.1, -11.0, -24.8]),
         ('미재현', 'C62828', [-36.2, -10.8, -25.8, 3.9, -48.3, -67.2])]
top = y
for lab, col, vals in rowsd:
    add(textbox(L, y, LBW, 1.2, para([(lab, True, col)], 18), anchor='ctr', name='RowLabel'))
    add(shape(px(-10), y, px(10) - px(-10), 1.2, 'EDEDED', name='Band'))
    add(shape(AX, y + 0.58, AW, 0.04, 'BFBFBF', name='Axis'))
    for v in vals:
        add(shape(px(v) - 0.3, y + 0.3, 0.6, 0.6, col, geom='ellipse', alpha=85000, name='Dot'))
    if lab == '부분 재현':
        add(textbox(px(60) - 6.0, y - 0.55, 5.6, 0.8, para([('RAT +142% →', False, '7A5200')], 16, align='r'), name='RAT'))
    y += 1.15
add(shape(px(0) - 0.03, top, 0.06, y - top - 0.1, '262626', name='Zero'))
for v in (-60, -40, -20, 0, 20, 40):
    add(textbox(px(v) - 1.5, y, 3.0, 0.8, para([('%+d%%' % v if v else '0', v == 0, MUTED)], 16, align='ctr'), name='Tick'))
y += 0.9
y = bullets(L, y, CW, [[('점 하나 = 논문 표의 숫자 하나', True, MUTED), ' (FinRL 4개, AlphaMix+ 3개 → 17개). 점 색은 논문 전체 판정, 회색 띠 ±10%는 눈금일 뿐.'],
                       [('예: ', True, MUTED), 'FinRL은 PPO·TD3가 맞았지만 A2C(−17%)와 DDPG(범위를 0.01%p 미만 차로 벗어남)가 범위 밖이라 "4개 중 3개" 규칙에 따라 부분 재현. AlphaMix+ 2019는 숫자는 맞았지만 시장 평균(26.2%, 매일 재조정으로 우리가 계산)을 0.1%p 차로 못 넘었다 (매수 후 보유로 계산하면 통과).']], 18, bullet=None, color=MUTED, before=3)
yLB = y

# RIGHT B: ④
y = header(R, yB, '④ 결과 2 — 조건을 맞추면 1/N보다 나은가')
y = bullets(R, y, CW, [['수수료 포함 · 시험 기간 3개 · 기간마다 5번 학습 · 1/N에도 같은 수수료. 5번 중 4번 이상 이기면 그 기간 "우위", 세 기간 중 둘 이상 지면 "우위 사라짐" (사전 등록).']], 18, bullet=None, color=MUTED)
y += 0.3
y = table(R, y, [5.2, 4.6, CW - 9.8], [
    [[[('방법', True)]], [[('판정', True)]], [[('내용', True)]]],
    [[[('FinRL', True), ' (4개)']], [['우위 사라짐 2'], ['판단 불가 2']], [['A2C·PPO는 세 기간 모두 1/N보다 연 약 10~14%p 낮음 (예측 때 행동을 무작위로 뽑는 설정 탓의 잦은 매매 수수료, 탐색적). DDPG·TD3는 구분 안 됨. 일별 수익의 오르내림은 1/N과 거의 같았다 (상관 ≥0.98)']]],
    [[[('Practical DRL', True)]], [['판단 불가'], ['차이 작음']], [['세 기간 모두 중앙값 차이가 연 2%p 안쪽']]],
    [[[('WaveCorr', True)], [('날짜 고친 데이터', False, MUTED)]], [['우위 사라짐']], [['논문 기간(2014–19)만 연 +2.4%p, 샤프는 1/N과 비슷. 앞 두 기간 −8.8, −6.8%p (앞 기간은 학습 데이터가 짧고 설정도 다시 맞추지 않아 원인은 못 가림)']]],
], sz=18)
y += 0.5
y += 0.4
cb = [[('조건을 맞췄을 때 1/N보다 낫다고 확인된 방법은 없었다.', True)],
      ['"판단 불가"는 "1/N보다 못하다"가 아니라 증거가 부족하다는 뜻이다. 세 방법은 수수료 방식·기간 길이가 달라 합쳐 비교하지 않는다.']]
hcb = est([plain(r) for r in cb], 20, CW - 1.2, before=4) + 0.9
add(textbox(R, y, CW, hcb, ''.join(para(r, 20, before=4 if k else 0) for k, r in enumerate(cb)), fill=(TEAL, 30000), geom='roundRect', inset=0.6, name='Callout'))
yRB = y + hcb

# ---------------------------------------------------------------- C row: ⑤ full width
yC = max(yLB, yRB) + 0.7
y = header(FX, yC, '⑤ 결과 3 — 요약 숫자만 봐서는 안 보였던 것', w=32.0)
c3w = (FW - 2 * 1.0) / 3
x1, x2, x3 = FX, FX + c3w + 1.0, FX + 2 * (c3w + 1.0)
# col 1 WaveCorr box
wc = [[('WaveCorr — 데이터 날짜가 어긋남', True, '7A3A08'), ('  탐색적 · 재현된 논문', False, MUTED)]]
wcb = [['공개 코드는 종목별 파일을 날짜가 아니라 ', ('줄 번호로 이어 붙였다.', True), ' 두 종목이 3거래일 밀려, 매일 입력에 그날 다른 종목 수익과 관련된 정보가 섞였다.'],
       ['학습한 모델에 두 종목 날짜만 맞춰 넣자 1/N보다 나았던 성과가 사라졌다 (샤프 1.4–2.0 → 0.1–0.2, 1/N 0.24).'],
       ['날짜를 고친 데이터로 ', ('다시 학습해도', True), ' 논문 수준에 못 미쳤다 (샤프 0.24, 논문 1.73, 1/N 0.23). 저자 실험에 두 종목이 들어갔는지는 몰라, 논문 수치가 틀렸다는 주장은 아니다.']]
h1 = est([plain(wc[0])], 20, c3w - 1.0) + est([plain(r) for r in wcb], 18, c3w - 1.0, bullet=True, before=3) + 1.0
add(textbox(x1, y, c3w, h1, para(wc[0], 20) + ''.join(para([(t, False, TXT) if isinstance(t, str) else t for t in r], 18, bullet='tri', before=4) for r in wcb),
            fill='FBEFE3', geom='roundRect', line=('C9671A', 0.08), inset=0.5, name='WaveCorr'))
yc1 = y + h1
# col 2
y2 = subhead(x2, y, '수수료', c3w, 20)
y2 = bullets(x2, y2, c3w, [['코드 환경 3개 중 2개는 설정에 적힌 수수료를 ', ('실제로 떼지 않았다.', True)],
                           ['구현 13개 중 4개는 수수료가 있어도 학습 점수가 그대로였다. 모델이 수수료를 모른 채 학습했다 (사전 등록).']], 18)
y2 += 0.4
y2 = subhead(x2, y2, 'Adaptive DDPG: 코드에 박힌 매도 규칙', c3w, 20)
y2 = bullets(x2, y2, c3w, [['시험 기간 중 두 구간은 무조건 팔도록 날짜가 박혀 있었다 (탐색적).'],
                           ['끄면 샤프 1.49 → 0.82, 1/N(1.02)보다 낮다. ', ('학습 안 한 모델도', True), ' 이 규칙만 켜면 논문 수준이었다.']], 18)
# col 3
y3 = subhead(x3, y, 'Ensemble: 흔들림 지수로 현금화', c3w, 20)
y3 = bullets(x3, y3, c3w, [['흔들림 지수가 문턱(같은 기간에서 정함)을 넘으면 전부 현금화하는 규칙. RL 없이 1/N에만 붙여도 RL의 모든 실행과 같거나 더 좋았다 (탐색적).']], 18)
y3 += 0.4
y3 = subhead(x3, y3, '학습 안 한 모델과 비교 (사전 등록)', c3w, 20)
y3 = bullets(x3, y3, c3w, [[('RAT·WaveCorr: ', True), '1/N보다 나은 성과는 학습한 뒤에만 나왔다. 단, 학습 전 모델은 원래 1/N과 똑같이 움직이는 구조라 이 점검이 알려 주는 것은 적다.'],
                           [('Practical DRL: ', True), '학습이 기여했는지 판별되지 않았다.'],
                           [('(별도, 탐색적) FinRL PPO: ', True), '학습한 모델의 행동이 학습 전 초기 상태와 구별되지 않았다.']], 18)
yC_end = max(yc1, y2, y3)

# ---------------------------------------------------------------- D row: ⑥ 결론, ⑦ 한계
yD = yC_end + 0.7
CLW = 33.0; LMX = FX + CLW + 1.2; LMW = FW - CLW - 1.2
y = header(FX, yD, '⑥ 결론', w=18.0)
yl = header(LMX, yD, '⑦ 한계', w=14.0)
concl = [[('12편 중 재현 2 · 부분 재현 6 · 미재현 4. ', True), '재현된 2편도 방법 자체의 실력으로 보기 어려웠다 (탐색적).'],
         ['공개 코드에는 요약 숫자로 안 보이는 문제가 있었다: 수수료 미부과, 수수료를 모르는 학습, 학습 안 한 모델과 구별되지 않는 결과, 박힌 규칙, 어긋난 날짜.'],
         ['다시 비교한 3개 방법(FinRL · Practical DRL · WaveCorr) 중 1/N보다 낫다고 확인된 것은 ', ('없었다', True), '.'],
         ['이런 문제는 간단한 점검으로 찾을 수 있었다: ', ('같은 수수료의 1/N, 학습 안 한 모델, 평균 비율 고정 포트폴리오와 비교 · 수수료가 학습과 평가에 들어가는지 · 데이터 날짜', True), ' 확인.']]
hc = est([plain(r) for r in concl], 18, CLW - 1.0 - 0.8, before=3) + 0.9
add(textbox(FX, y, CLW, hc, ''.join(para([(t, False, 'FFFFFF') if isinstance(t, str) else (t[0], t[1], 'FFFFFF') for t in r], 18, bullet='num', before=3) for r in concl),
            fill='262626', geom='roundRect', inset=0.5, name='Conclusion'))
lim = [['이 12편의 코드에 대한 결과다. 분야 전체가 이렇다는 뜻은 아니다.'],
       ['논문을 무작위로 뽑지 않았고 FinRL 기반 코드가 많다.'],
       ['"미재현" ≠ "논문이 틀렸다", "판단 불가" ≠ "우위 없음".'],
       ['원인 분석은 대부분 탐색적이다.']]
yl = bullets(LMX, yl, LMW, lim, 18)
yD_end = max(y + hc, yl)

add(keep_ack)
xml = tree_start + ''.join(out) + tail
open(SRC, 'w', encoding='utf-8').write(xml)
print('columns A L/R end: %.1f %.1f | B L/R end: %.1f %.1f | C end %.1f | D end %.1f (panel bottom 88.1, ack 88.7)' % (yLA, yRA, yLB, yRB, yC_end, yD_end))
