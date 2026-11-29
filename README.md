# 한국형 Lumibot 시연 대시보드

명지대 공개SW실무 6조가 [Lumibot](https://github.com/Lumiwealth/lumibot)에 추가한 기능 3개를 버튼으로 시험하는 웹 화면입니다.
6조 Lumibot(`juneplus128/lumibot`의 `dev` 브랜치)을 pip로 설치해서 라이브러리처럼 불러다 씁니다.

| 화면 카드 | 기능 |
|---|---|
| ① 모의투자 계좌 | KIS 잔고, 주문 가능 현금(D+2), 보유 종목·손익 |
| ① 시세·호가·차트 | 현재가, 매수·매도 1호가, 상하한가, 호가 단위(ETF 5원), 일봉·오늘 분봉 차트 |
| ① 모의 주문 | 1주 시장가·지정가 매수/매도, 하한가 대기주문 → 취소, 오늘 주문 내역 |
| ② 카카오톡 | 테스트 메시지, 보유 종목 뉴스 브리핑 (①+②+③ 연결) |
| ③ 뉴스 수집기 | 회사 이름으로 최근 기사 검색 (쉼표로 최대 5개, 기간·개수·제외 단어) |
| ③ 본 기사 기억 | 처음 보는 기사에 '새 기사' 표시, '새 기사만' 보기 (SQLite, 껐다 켜도 기억) |
| ③ 내보내기 | 검색 결과 또는 저장된 기사 전체를 CSV(엑셀)·HTML(웹 페이지)로 |

## 1. 설치 (처음 한 번)

Python 3.10 이상이 필요합니다.

맥:
```bash
git clone https://github.com/betgge/lumibot-korea-demo.git
cd lumibot-korea-demo
python3 -m venv venv
venv/bin/pip install -r requirements.txt
cp .env.example .env
```

윈도우: 바탕화면 빈 곳을 **우클릭 → "터미널에서 열기"** 를 누른 뒤, 열린 터미널에 아래를 한 줄씩 입력합니다.
```bat
git clone https://github.com/betgge/lumibot-korea-demo.git
cd lumibot-korea-demo
python -m venv venv
venv\Scripts\pip install -r requirements.txt
copy .env.example .env
```

Lumibot과 필요한 패키지가 함께 설치되어 몇 분 걸립니다.

## 2. 키 넣기

`.env` 파일을 열어 **본인 키**를 넣습니다. 받는 곳은 파일 안에 적혀 있습니다.

| 기능 | 넣을 값 |
|---|---|
| 한국투자증권 | `KIS_APP_KEY`, `KIS_APP_SECRET`, `KIS_ACCOUNT_NO` (모의투자용) |
| 카카오톡 | `KAKAO_REST_API_KEY` (+ 시크릿을 켰으면 `KAKAO_CLIENT_SECRET`) |
| 네이버 뉴스 | `NAVER_CLIENT_ID`, `NAVER_CLIENT_SECRET` (API HUB 키면 `NAVER_USE_API_HUB=true`) |

키가 없는 기능은 그 카드만 안 되고 나머지는 됩니다.

카카오톡을 쓰려면 **1번에서 설치할 때 쓴 터미널에 그대로** 아래 명령을 입력해 로그인을 한 번 합니다. 브라우저가 열리고, 끝나면 본인 카톡으로 테스트 메시지가 옵니다.

```bash
venv/bin/lumibot kakao login
```
(윈도우: `venv\Scripts\lumibot kakao login`)

## 3. 실행

**1번에서 설치할 때 쓴 터미널에 그대로** 아래 명령을 입력합니다. (터미널을 닫았다면 `lumibot-korea-demo` 폴더 안 빈 곳을 우클릭 → "터미널에서 열기")

```bash
venv/bin/python app.py
```
(윈도우: `venv\Scripts\python app.py`)

브라우저에서 **http://127.0.0.1:8765** 를 엽니다. 끝낼 때는 터미널에서 `Ctrl + C`.
화면 위에 지금 쓰는 Lumibot 브랜치와 커밋이 표시됩니다.

## 업데이트

6조 Lumibot `dev`가 바뀌었으면 다시 설치하고 프로그램을 껐다 켭니다.
```bash
git pull
venv/bin/pip install --force-reinstall --no-deps -r requirements.txt
```

## 안전장치

- 주문은 **모의투자일 때만**, **항상 1주**, **평일 09:00~15:20**에만 버튼이 켜집니다.
- 주문 버튼은 두 번 눌러야 나갑니다.
- 화면과 응답에 키 값을 내보내지 않습니다. 내 컴퓨터(127.0.0.1)에서만 열립니다.
- `.env`, 토큰 파일(`kakao_token.json`, `kis_token_paper.json`), `news_data/`는 GitHub에 올라가지 않습니다.

## 알아둘 점

- 모의투자 서버는 장 종료 후 주문을 받지 않습니다 ("모의투자 장종료").
- 분봉은 오늘 정규장(09:00~15:30) 것만 있습니다.
- 카톡 버튼은 진짜 본인 카톡으로 메시지가 갑니다 (한 통 200자 제한).
