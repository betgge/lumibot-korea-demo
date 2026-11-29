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

### 카카오톡 설정 (처음 한 번, 순서대로)

1. https://developers.kakao.com/console/app 에 카카오 계정으로 로그인하고 **[앱 추가]** 로 앱을 만듭니다 (이름은 아무거나).
2. 만든 앱에서 **[카카오 로그인] → [사용 설정]** 으로 들어가 상태를 **ON** 으로 바꿉니다.
3. **[앱] → [플랫폼 키] → [REST API 키]** 로 들어가서, **"카카오 로그인 리다이렉트 URI"** 에 아래 주소를 추가하고 저장합니다.
   (같은 화면의 "비즈니스 인증 리다이렉트 URI" 가 아니라 **"카카오 로그인"** 쪽에 넣습니다)
   ```
   http://localhost:18765/kakao/callback
   ```
4. **[카카오 로그인] → [동의항목]** 에서 **"카카오톡 메시지 전송(talk_message)"** 의 **[설정]** 을 눌러 **"이용 중 동의"** 로 바꾸고 저장합니다.
5. 다시 **[앱] → [플랫폼 키] → [REST API 키]** 화면에서 **REST API 키** 를 복사해 `.env` 의 `KAKAO_REST_API_KEY=` 뒤에 붙여넣습니다 (따옴표·띄어쓰기 없이).
   같은 화면의 **"카카오 로그인" 클라이언트 시크릿** 이 "활성화 ON" 이면 그 코드도 복사해 `KAKAO_CLIENT_SECRET=` 뒤에 넣습니다. OFF 면 비워 둡니다.
   ("비즈니스 인증" 용 시크릿은 넣지 않습니다)
6. `.env` 를 **저장**합니다.
7. 키를 넣고 저장한 **다음에**, 1번에서 설치할 때 쓴 터미널에 그대로 아래 명령을 입력해 카카오 로그인을 합니다.
   브라우저가 열리면 카카오 로그인 → "동의하고 계속하기" 를 누릅니다. 본인 카톡 "나와의 채팅" 에 테스트 메시지가 오면 끝입니다.
   ```bash
   venv/bin/lumibot kakao login
   ```
   (윈도우: `venv\Scripts\lumibot kakao login`)

7번에서 오류가 나면:

| 화면에 나온 코드 | 해결 |
|---|---|
| KOE004 | 2번: 카카오 로그인 상태를 ON 으로 |
| KOE006 | 3번: 리다이렉트 URI 를 "카카오 로그인" 칸에 글자 하나까지 똑같이 |
| KOE010 | 5번: REST API 키나 시크릿을 다시 복사 (비즈니스 인증용 시크릿을 넣지 않았는지) |
| 권한(talk_message) 없음 | 4번을 한 뒤 7번 다시 |
| 성공인데 알림이 안 울림 | "나에게 보내기" 는 카카오톡 **"나와의 채팅"** 에 조용히 쌓입니다 |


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
