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

Python 3.10 이상과 Git이 필요합니다. 설치에는 Lumibot과 필요한 패키지가 함께 깔려 몇 분 걸립니다.

- 윈도우는 바로 아래 **[윈도우 설치 자세히](#윈도우-설치-자세히)** 를 따라 하세요.
- 맥은 터미널에서:

```bash
git clone https://github.com/betgge/lumibot-korea-demo.git
cd lumibot-korea-demo
python3 -m venv venv
venv/bin/pip install -r requirements.txt
cp .env.example .env
```

### 윈도우 설치 자세히

**① 미리 설치할 프로그램 (이미 있으면 건너뛰기)**

| 프로그램 | 받는 곳 | 주의 |
|---|---|---|
| Python 3.10 이상 | https://www.python.org/downloads/ | 설치 첫 화면 아래의 **"Add python.exe to PATH"** 를 꼭 체크 |
| Git | https://git-scm.com/download/win | 설치 중 나오는 선택지는 전부 기본값(Next)으로 |

설치가 끝나면 **열려 있던 터미널은 닫고 새로 엽니다** (새로 설치한 프로그램을 인식하게).
제대로 깔렸는지는 터미널에서 확인할 수 있습니다. 버전 번호가 나오면 성공입니다.

```bat
python --version
git --version
```

`python` 을 입력했는데 Microsoft Store가 열리면 Python이 PATH에 안 들어간 것입니다. Python을 다시 설치하면서 "Add python.exe to PATH" 를 체크하세요.

**② 터미널 열기**

- 윈도우 11: 바탕화면 빈 곳을 **우클릭 → "터미널에서 열기"**. 바탕화면 폴더에서 터미널이 열립니다.
- 윈도우 10: 시작 메뉴에서 **"명령 프롬프트"** 를 열고, 바탕화면으로 이동합니다.

```bat
cd %USERPROFILE%\Desktop
```

바탕화면이 OneDrive와 동기화되어 있으면 설치 파일 수천 개가 업로드되어 느려질 수 있습니다. 그럴 때는 `C:\` 아래에 폴더를 만들어 그곳에서 진행하세요 (예: `mkdir C:\work` → `cd C:\work`).

**③ 내려받기와 설치 (한 줄씩 입력하고 Enter)**

```bat
git clone https://github.com/betgge/lumibot-korea-demo.git
cd lumibot-korea-demo
python -m venv venv
venv\Scripts\pip install -r requirements.txt
copy .env.example .env
```

| 줄 | 하는 일 |
|---|---|
| `git clone ...` | 이 저장소를 지금 폴더 안에 `lumibot-korea-demo` 폴더로 내려받습니다 |
| `cd lumibot-korea-demo` | 내려받은 폴더로 들어갑니다. 아래 명령은 모두 이 폴더 안에서 실행합니다 |
| `python -m venv venv` | 이 프로그램 전용 파이썬 공간(`venv` 폴더)을 만듭니다. 다른 프로그램과 섞이지 않습니다 |
| `venv\Scripts\pip install ...` | 전용 공간에 6조 Lumibot(dev 브랜치)과 필요한 패키지를 설치합니다. 몇 분 걸립니다 |
| `copy .env.example .env` | 키 견본 파일을 복사해 설정 파일 `.env` 를 만듭니다 |

설치 마지막에 `Successfully installed ...` 가 나오면 끝입니다. 중간의 노란 WARNING 줄은 무시해도 됩니다.

**④ 키 넣기**

메모장으로 `.env` 를 엽니다. 키 넣는 방법은 아래 [2. 키 넣기](#2-키-넣기) 를 보세요. 다 넣었으면 저장(Ctrl + S)하고 닫습니다.

```bat
notepad .env
```

**⑤ 카카오 로그인 (카톡을 쓸 때만, 처음 한 번)**

```bat
venv\Scripts\lumibot kakao login
```

**⑥ 실행**

```bat
venv\Scripts\python app.py
```

브라우저에서 **http://127.0.0.1:8765** 를 엽니다. 끝낼 때는 터미널에서 `Ctrl + C`.

**다음부터 실행할 때는**

`lumibot-korea-demo` 폴더를 열고, 폴더 안 빈 곳을 **우클릭 → "터미널에서 열기"** 한 뒤 실행 명령만 입력합니다.

```bat
venv\Scripts\python app.py
```

**자주 나오는 문제**

| 화면에 나온 것 | 해결 |
|---|---|
| `'git'은(는) ... 아닙니다` / `git : 용어가 ... 인식되지 않습니다` | Git 설치 후 터미널을 새로 여세요 |
| `python` 입력 시 Microsoft Store가 열림 | Python 재설치, "Add python.exe to PATH" 체크 |
| `지정된 경로를 찾을 수 없습니다` (venv\Scripts\...) | `lumibot-korea-demo` 폴더 안에서 실행했는지 확인. `cd lumibot-korea-demo` |
| 화면 위 KIS·카카오톡·네이버 표시의 점이 초록색이 아님 | `.env` 에 그 기능의 키를 넣고, 프로그램을 껐다(Ctrl + C) 다시 실행 |
| 주소창에 열었는데 접속이 안 됨 | 터미널에서 프로그램이 켜져 있는지 확인 (창을 닫으면 프로그램도 꺼집니다) |

## 2. 키 넣기

`.env` 파일을 열어 **본인 키**를 넣습니다. 받는 곳은 파일 안에 적혀 있습니다.

| 기능 | 넣을 값 |
|---|---|
| 한국투자증권 | `KIS_APP_KEY`, `KIS_APP_SECRET`, `KIS_ACCOUNT_NO` (모의투자용) |
| 카카오톡 | `KAKAO_REST_API_KEY` (+ 시크릿을 켰으면 `KAKAO_CLIENT_SECRET`) |
| 네이버 뉴스 | `NAVER_CLIENT_ID`, `NAVER_CLIENT_SECRET` (API HUB 키면 `NAVER_USE_API_HUB=true`) |

키가 없는 기능은 그 카드만 안 되고 나머지는 됩니다.

카카오톡을 쓰려면 이 폴더에서 로그인을 한 번 합니다. 브라우저가 열리고, 끝나면 본인 카톡으로 테스트 메시지가 옵니다.

```bash
venv/bin/lumibot kakao login
```
(윈도우: `venv\Scripts\lumibot kakao login`)

## 3. 실행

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
