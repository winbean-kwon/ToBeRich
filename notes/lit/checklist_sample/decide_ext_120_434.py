# Screening decisions for ranks 120-434 (repro_extension_prereg §1-2). Writes rows for screening.csv.
import json, re, csv, sys, os, glob
D = os.path.dirname(os.path.abspath(__file__))
e = json.load(open(f'{D}/cs/ext.json')); c = {o['rank']: o for o in json.load(open(f'{D}/comb.json'))}
b = json.load(open(f'{D}/bc/res_ext.json'))
CHK = '2026-12-06'

# --- S1 exclusions (judged from abstract; full text where marked) ---
S1X = {
 128: '조사 논문(초록)', 286: '문헌 검토(초록)', 298: '문헌 검토(초록)', 314: '문헌 검토(초록)',
 308: '문헌 검토(전문: 2020–2025 동향 정리)', 267: '검토 성격(초록: 기존 연구 정리)',
 133: '금융 시장 자산 배분이 아님(제목·전문: 자원·프로젝트 배분 모의)', 146: '금융 자산 배분이 아님(제목: 정비 의사결정)',
 162: '금융 시장 자산 배분이 아님(초록: 외식 시장 예측 방식 배분)', 223: '금융 자산 배분이 아님(초록: 프로젝트 포트폴리오)',
 230: '금융 자산 배분이 아님(초록: 통신 상품 포트폴리오)', 278: '금융 자산 배분이 아님(초록: 소매 고객 텍스트)',
 305: '금융 시장 자산 배분이 아님(초록: 개인 신용 대출 포트폴리오)', 322: '금융 자산 배분이 아님(초록: 제품 포트폴리오)',
 324: '금융 시장 자산 배분이 아님(초록: 보험 위험 점수)', 327: '금융 자산 배분이 아님(제목: 탐색 휴리스틱 포트폴리오)',
 354: '금융 자산 배분이 아님(초록: 최적화 연산자 포트폴리오)', 391: '금융 시장 자산 배분이 아님(초록: 보험 가격 제시)',
 397: '금융 자산 배분이 아님(제목·전문: 전략 프로젝트 우선순위)', 402: 'RL 배분 방법이 아님(초록: 사람 대상 학습 실험)',
 415: '실제 시장 자료의 표본 외 결과 없음(초록: 확산 모형의 보험 포트폴리오)', 212: '논문이 아님(자료 기록 "Data for:")',
 142: '배분이 아니라 파생상품 헤지(전문)', 297: '배분이 아니라 파생상품 헤지(초록)', 243: '배분이 아니라 단일 옵션 전략의 청산 시점(초록)',
 326: 'RL이 배분이 아니라 선형 해법의 전처리 크기 선택(초록)', 336: '배분이 아니라 주문 집행(전문; 저자 코드 링크는 있음)',
 377: '위험 자산 1개(제목·전문: AAPL 단일 종목)',
 400: '실제 시장 자료 없음(초록: 모의 자료만)', 200: '실제 시장 자료 없음(전문: 모의 실험만, 실제 자료는 향후 과제)',
 428: '실제 시장 자료 없음(전문: 모의 실험만; 200위와 같은 연구)', 211: '실제 시장 자료 없음(전문: 이론·모의)',
 340: '실제 시장 자료 없음(전문: 이론·모의)', 373: '실제 시장 자료 없음(전문: 이론·모의)',
 347: '실제 시장 자료로 RL 배분을 평가하지 않음(전문: 이론적 비교)',
 197: '표본 외 결과 없음(전문: 학습된 정책의 사후 설명)',
}
S1X_BORDER = {347, 293}  # borderline marks
S1X_BORDER = {347}
# S1 borderline passes (noted in reason)
S1P_BORDER = {258: '자산이 자동매매 시스템(실제 브라질 주식 자료)', 416: 'RL이 유전 알고리즘의 매개변수를 조정해 배분을 찾음',
              420: '모형 기반 분석틀, 실제 자료 평가 범위 불명확', 160: '환경 소프트웨어 논문이나 실제 자료의 시험 구간 결과를 보고',
              390: '시험 구간이 짧음(1번 레코드와 같은 arXiv)', 270: '이론·실험 규약 위주(초록)'}

# --- S2 outcomes for records not found automatically ---
ACCESS_FAIL = {244:'공개 사본이 SSRN(185위와 같은 기록)뿐이고 다운로드 링크 없음(사용자 크롬)', 152: 'ACM PDF 요청이 봇 확인에서 막힘(사용자 크롬, 2회)', 270: '출판사 PDF 다운로드 실패(curl·사용자 크롬)', 426: '출판사 페이지·PDF 열리지 않음(사용자 크롬)', 138: 'SSRN 다운로드가 PDF 대신 HTML을 반환(사용자 크롬)', 171: 'SSRN 봇 확인에서 막힘(사용자 크롬, 2회)', 199: 'SSRN 봇 확인에서 막힘(사용자 크롬, 2회)', 279: 'SSRN 봇 확인에서 막힘(사용자 크롬, 2회)', 408: '공개 사본이 SSRN(279위와 같은 기록)뿐이고 봇 확인에서 막힘', 185: 'SSRN에 다운로드 링크 없음(사용자 크롬)', 129: 'SSRN 다운로드가 PDF 대신 HTML을 반환(사용자 크롬)', 153: '기관 저장소 PDF가 열리지 않음(curl·사용자 크롬)', 225: '출판사 사이트 봇 확인에서 막힘(사용자 크롬)', 294: 'DOI 연결 실패와 출판사 PDF 다운로드 실패', 303: 'DOI 연결 실패와 출판사 PDF 다운로드 실패', 328: 'DOI 연결 실패(사용자 크롬)', 366: '출판사 페이지가 비어 있음(사용자 크롬)', 380: 'DOI가 학술지 첫 화면으로만 연결됨(사용자 크롬)', 406: '학회 PDF 다운로드 404(사용자 크롬)', 413: 'DOI가 다른 논문 페이지로 연결되고 PDF 다운로드 실패', 344: 'arXiv 판이 철회됨(v1도 받지 못함)', 371: '공개 사본이 철회된 arXiv 판뿐(받지 못함), 출판사 페이지는 초록만 보임', 367: '출판사 페이지가 초록 일부만 보임(사용자 크롬)', 386: '출판사 페이지가 초록 일부만 보임(사용자 크롬), PDF는 다른 도메인으로 넘어가 받지 못함', 377: '(S1 제외)'}
FT_OK_EXTRA = {169:'EconStor 사본(사용자 크롬)', 130: 'ACM PDF(사용자 크롬)', 131: 'ACM PDF(사용자 크롬)', 181: 'ACM PDF(사용자 크롬)', 248: 'ACM PDF(사용자 크롬)', 268: 'ACM PDF(사용자 크롬)', 421: 'ACM PDF(사용자 크롬)', 143: 'HAL 사본', 434: 'HKU 저장소 사본', 191: 'UEF 저장소 사본', 420: '출판사 PDF', 139: 'SSRN 사본(사용자 크롬)', 208: 'SSRN PDF(사용자 크롬)', 218: 'SSRN 사본(사용자 크롬)', 292: 'SSRN 사본(사용자 크롬)', 361: 'SSRN PDF(사용자 크롬)', 409: 'SSRN PDF(사용자 크롬)', 167: 'SSRN 사본(409위와 같은 SSRN 기록, 사용자 크롬)', 418: 'SSRN PDF(사용자 크롬)', 195: 'Springer PDF(사용자 크롬)', 427: 'SSRN PDF(사용자 크롬)'}

# --- S3 decisions for full-text records with code links or code statements ---
S3 = {
 122: ('제외', '전문의 저장소(github.com/CaioSBC/noise_portfolio)가 열리지 않음(404)', 'github.com/CaioSBC/noise_portfolio'),
 145: ('제외', '전문의 저장소(github.com/CaioSBC/norm)가 열리지 않음(404)', 'github.com/CaioSBC/norm'),
 215: ('제외', '전문의 저장소(github.com/YanYang/VD-MEAC)가 열리지 않음(404)', 'github.com/YanYang/VD-MEAC'),
 431: ('제외', '전문의 저장소(github.com/rpishehvar/PublicFinance-RL)가 열리지 않음(404)', 'github.com/rpishehvar/PublicFinance-RL'),
 126: ('제외', '본문이 연결한 저장소(Larry-Liu02/Non-stationary-Transformer-with-DDPG-for-Portfolio-Management)에 자료 CSV와 README만 있고 학습·평가 코드 없음', 'github.com/Larry-Liu02/Non-stationary-Transformer-with-DDPG-for-Portfolio-Management'),
 161: ('제외', '전문의 GitHub 링크(wassname/rl-portfolio-management)는 제3자 저장소 인용', ''),
 205: ('제외', '전문의 GitHub 링크(wassname/rl-portfolio-management)는 제3자 저장소 인용', ''),
 177: ('제외', '링크는 거래소 API 문서뿐, 저자 저장소 없음', ''), 184: ('제외', '링크는 참고문헌(이더리움 백서)뿐, 저자 저장소 없음', ''),
 206: ('제외', '링크는 yfinance 라이브러리뿐, 저자 저장소 없음', ''), 245: ('제외', '링크는 openai/gym뿐, 저자 저장소 없음', ''),
 238: ('제외', '링크는 참고문헌의 Zenodo DOI뿐, 저자 저장소 없음', ''), 407: ('제외', '링크는 ray·HuggingFace 문서뿐, 저자 저장소 없음', ''),
 282: ('제외', '링크는 FinRL 튜토리얼·openai/baselines(제3자)뿐, 저자 저장소 없음', ''),
 362: ('제외', '링크는 공개 뉴스 자료셋뿐, 저자 코드 없음', ''),
 203: ('제외(경계)', '자료 가용성 문구가 연구실 GitHub 계정(github.com/CMACH508)에 "올릴 것"이라 적었으나, 이 논문의 저장소는 계정에서 찾을 수 없음(2026-12-06 저장소 목록 확인)', 'github.com/CMACH508'),
 209: ('제외', '링크는 자료(figshare: OHLC·기술지표 자료셋)와 Gymnasium 사본(Zenodo)뿐, 학습·평가 코드 없음', ''),
 220: ('제외', '링크된 Zenodo 기록(16929891)에 파일이 없음', 'zenodo.org/records/16929891'),
 395: ('제외(경계)', '본문에 "코드는 공개 GitHub 저장소 두 곳에 있다"고 적었으나 출판사 HTML의 링크에 주소가 없고(사용자 크롬으로 확인), PDF는 받지 못함. 저자 계정 검색은 S3 경로 밖이라 하지 않음', ''),
 389: ('제외', '코드는 교신저자에게 요청 시 제공(전문)', ''), 416: ('제외', '코드는 교신저자에게 연락하면 제공(전문)', ''),
 260: ('제외', '코드는 요청 시 제공(전문)', ''), 306: ('제외', '게재 뒤 GitHub에 공개하겠다는 문구만 있고 주소 없음(전문)', ''),
 309: ('제외', '"our codebase" 언급뿐 링크 없음(전문)', ''),
}
INCLUDE = {
 160: ('github.com/franespiga/gymfolio', '38f974e', 'S1 경계(환경 소프트웨어 논문); 전문(SoftwareX, CC BY-NC)의 코드 메타데이터가 저자(F. Espiga-Fernández) 저장소와 SoftwareX 사본을 연결; examples/ex_SB3.py(SB3 학습·시험)와 src/envs 있음; finrl import 없음'),
 254: ('github.com/JunTingLin/VisionTrader', 'fc7109e', '전문(IEEE Access, CC BY)의 "Code and Data Availability"가 저자(Jun-Ting Lin) 저장소를 연결; src/run.py·src/test.py·environment/portfolio_env.py 있음; finrl·elegantrl import 없음'),
 273: ('github.com/pavithraB2024/Memory-Agumented-SAC-DRL-Portfolio-Optimization', '7ec4922', '전문(Array, CC BY-NC)이 저자(B. Pavithra) 저장소를 연결; scripts/train_sac.py·evaluate_for_paper.py 있음; finrl·elegantrl import 없음; 97위와 같은 저자'),
 364: ('github.com/saeedmarzban/waveCorr', '20ff832', '전문(Operations Research Letters, CC BY)이 "All codes are available at" 저자(S. Marzban) 저장소를 연결; src/wavecorr_run.py 등; finrl import 없음; 주 연구 12편의 WaveCorr(arXiv판)와 같은 방법의 학술지판'),
 365: ('github.com/772435284/QF-portfolio-investment-system', 'b98c627', '전문(J. Phys. Conf. Ser., CC BY)이 저장소를 연결; 학습·시험 노트북(DDPG.ipynb, QFPIS-1/2.ipynb, backtest.ipynb)과 환경 코드 있음; finrl import 없음'),
}

def fulltext(r):
    o = c[r]
    if o['auto']: return '자동(' + o['auto'].split(' ')[0] + ')'
    if r in FT_OK_EXTRA: return FT_OK_EXTRA[r]
    if o['bc']:
        v = b[str(r)]
        if (v.get('len') or 0) >= 20000 and (o['bcsim'] or 0) >= 0.75: return '출판사 HTML(사용자 크롬)'
    return None

rows = []
for i, x in enumerate(e):
    r = 120 + i; o = c[r]; has_abs = bool(x.get('abstract')); ft = fulltext(r)
    def row(stage, dec, reason, repo=''):
        rows.append([r, x['paperId'], x['title'], stage, dec, reason, repo, CHK])
    if r in S1X:
        row('S1', '제외(경계)' if r in S1X_BORDER else '제외', S1X[r]); continue
    s1 = ('S1 경계 통과(' + S1P_BORDER[r] + ')') if r in S1P_BORDER else ('S1 통과(초록)' if has_abs else ('S1 통과(전문)' if ft else None))
    if s1 is None:
        why = ACCESS_FAIL.get(r)
        if why: row('S2', '판단 불가(접근 실패)', '초록 없음; ' + why)
        else: row('S2', '제외', '초록·무료 전문 없음(S2 공개 PDF 없음, arXiv 제목 검색 0건, 공개 접근 표시 없음); S1 판단 불가')
        continue
    if not ft:
        if r in ACCESS_FAIL: row('S2', '판단 불가(접근 실패)', s1 + '; ' + ACCESS_FAIL[r])
        else: row('S2', '제외', s1 + '; 무료 전문 없음(S2 공개 PDF 없음, arXiv 제목 검색 0건, 공개 접근 표시 없음)')
        continue
    if r in INCLUDE:
        repo, commit, why = INCLUDE[r]
        row('S4', '포함(경계)' if r in S1P_BORDER else '포함', f'{s1}; 무료 전문: {ft}; S3 통과: {why}; 확인 커밋 {commit}; lineage=none', repo); continue
    if r in S3:
        d, why, repo = S3[r]; row('S3', d, f'{s1}; 무료 전문: {ft}; {why}', repo); continue
    row('S3', '제외', f'{s1}; 무료 전문: {ft}; 전문에 저자 코드 저장소 링크 없음(본문·하이퍼링크에서 github/gitlab/zenodo 등과 코드 공개 문구 검색)')

if __name__ == '__main__':
    import collections
    print(collections.Counter((x[3], x[4]) for x in rows))
    if len(sys.argv) > 1:
        w = csv.writer(open(sys.argv[1], 'w', newline='')); [w.writerow(x) for x in rows]
