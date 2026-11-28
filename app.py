"""한국형 Lumibot 시연 대시보드 (6조).

우리가 Lumibot 에 추가한 기능 3개를 버튼으로 시험해 보는 웹 화면이다.
  1. 한국투자증권(KIS) 어댑터  : 계좌·시세·차트·모의 주문(1주)·취소·체결 확인
  2. 카카오톡 매매 알리미       : 테스트 메시지, 보유 종목 뉴스 브리핑
  3. 네이버 뉴스 수집기         : 회사 이름으로 최근 기사 검색, 본 기사 기억(SQLite), CSV·HTML 내보내기

Lumibot(6조 dev 브랜치)은 pip 로 설치해서 라이브러리로 불러다 쓴다 (실제 사용자처럼).
키는 이 폴더의 .env 에서 읽고, 화면·응답에 키 값을 절대 내보내지 않는다.

실행:  venv/bin/python app.py   →  브라우저에서 http://127.0.0.1:8765
"""

from __future__ import annotations

import json
import os
import subprocess
import threading
import traceback
import uuid
from datetime import datetime, time as dtime
from pathlib import Path
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, send_file
from werkzeug.exceptions import HTTPException

HERE = Path(__file__).resolve().parent
os.chdir(HERE)                             # 어디서 실행해도 이 폴더 기준으로 .env·토큰·기사 파일을 찾는다
load_dotenv(HERE / ".env")                 # KIS·카카오·네이버 키 (이 폴더의 .env 하나만 쓴다)

from lumibot.brokers.kis import KIS  # noqa: E402
from lumibot.brokers.kis_client import PAPER_URL, KisClient  # noqa: E402
from lumibot.components.news import NaverNewsCollector, NewsItem, NewsStore, export_csv, export_html  # noqa: E402
from lumibot.components.news.naver_news import NaverNewsError  # noqa: E402
from lumibot.components.notifications.kakao import KakaoNotificationProvider  # noqa: E402
from lumibot.entities import Asset, Order  # noqa: E402

KST = ZoneInfo("Asia/Seoul")
app = Flask(__name__)
LOCK = threading.RLock()                   # KIS 호출을 한 번에 하나씩 (모의투자 초당 호출 한도)
EVENTS: list[dict] = []                    # 화면 아래 '활동 기록'


def log(kind: str, text: str) -> None:
    EVENTS.append({"time": datetime.now(KST).strftime("%H:%M:%S"), "kind": kind, "text": text})
    del EVENTS[:-200]


# ---------------------------------------------------------------- 부품 준비 (토큰 파일은 이 폴더에 저장, git 에 안 올라감)
client = KisClient(token_file=HERE / "kis_token_paper.json")
broker = KIS(client=client, connect_stream=False)
data = broker.data_source
news = NaverNewsCollector()
NEWS_DIR = HERE / "news_data"               # 기사 기억 파일과 내보낸 파일 (git 에 안 올라감)
store = NewsStore(NEWS_DIR / "news.sqlite")
SEARCHES: dict[str, list[NewsItem]] = {}   # 최근 검색 결과 (내보내기 버튼용)
kakao = KakaoNotificationProvider(token_file=os.environ.get("KAKAO_TOKEN_FILE") or HERE / "kakao_token.json")
DEMO_ORDERS: dict[str, Order] = {}         # 이 화면에서 낸 주문 (취소 버튼용)


def lumibot_version() -> str:
    """설치된 Lumibot 이 어떤 브랜치·커밋인지 (서버를 켤 때 한 번만 확인). 알 수 없으면 빈칸."""
    try:
        from importlib.metadata import distribution

        info = json.loads(distribution("lumibot").read_text("direct_url.json") or "{}")
    except Exception:  # noqa: BLE001
        return ""
    vcs = info.get("vcs_info") or {}
    if vcs.get("commit_id"):                       # pip install git+https://...@dev 로 설치한 경우
        return f"{vcs.get('requested_revision') or ''} {vcs['commit_id'][:8]}".strip()
    url = info.get("url", "")
    if url.startswith("file://"):                  # 내 컴퓨터의 lumibot 폴더를 pip install -e 로 연결한 경우
        def git(*args):
            return subprocess.run(["git", *args], cwd=url[7:], capture_output=True, text=True, timeout=5,
                                  check=True).stdout.strip()
        try:
            return f"{git('branch', '--show-current') or '분리됨'} {git('rev-parse', '--short=8', 'HEAD')} (로컬)"
        except (OSError, subprocess.SubprocessError):
            return "로컬"
    return ""


VERSION = lumibot_version()


def is_paper() -> bool:
    return client.paper is True and client.base_url == PAPER_URL


def market_open_now() -> bool:
    now = datetime.now(KST)
    return now.weekday() < 5 and dtime(9, 0) <= now.time() < dtime(15, 20) and broker.is_market_open()


def ok(**kw):
    return jsonify({"ok": True, **kw})


def fail(message: str, status: int = 400):
    return jsonify({"ok": False, "error": message}), status


def num(v, default=0.0):
    try:
        return float(str(v).replace(",", ""))
    except (TypeError, ValueError):
        return default


@app.errorhandler(Exception)
def on_error(e):   # 예상 못 한 오류도 화면에 한국어로 보여 준다 (키 값은 오류 메시지에 들어가지 않음)
    if isinstance(e, HTTPException):   # 404(없는 주소, 예: favicon) 등은 그대로 돌려준다
        return e
    traceback.print_exc()
    return fail(f"{type(e).__name__}: {e}", 500)


# ---------------------------------------------------------------- 화면
@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/status")
def status():
    now = datetime.now(KST)
    with LOCK:
        try:
            open_t = broker.market_hours(close=False).astimezone(KST).strftime("%H:%M")
            close_t = broker.market_hours(close=True).astimezone(KST).strftime("%H:%M")
        except Exception:  # noqa: BLE001 - 휴장일 등
            open_t = close_t = "-"
    return ok(
        now=now.strftime("%Y-%m-%d %H:%M:%S"),
        paper=is_paper(),
        market_open=market_open_now(),
        hours=f"{open_t} ~ {close_t}",
        kis=client.is_configured(),
        kakao=kakao.is_configured(),
        naver=news.is_configured(),
        naver_mode="API HUB" if os.environ.get("NAVER_USE_API_HUB", "").lower() == "true" else "개발자센터",
        version=VERSION,
    )


# ---------------------------------------------------------------- 1. KIS: 계좌
@app.get("/api/account")
def account():
    with LOCK:
        rows, s = broker._balance()
    holdings = [{
        "code": r.get("pdno"), "name": r.get("prdt_name"), "qty": int(num(r.get("hldg_qty"))),
        "avg": num(r.get("pchs_avg_pric")), "price": num(r.get("prpr")),
        "value": num(r.get("evlu_amt")), "pnl": num(r.get("evlu_pfls_amt")), "pnl_rate": num(r.get("evlu_pfls_rt")),
    } for r in rows if num(r.get("hldg_qty")) > 0]
    return ok(
        cash=num(s.get("prvs_rcdl_excc_amt")) or num(s.get("dnca_tot_amt")),
        deposit=num(s.get("dnca_tot_amt")),
        stock_value=num(s.get("scts_evlu_amt")),
        total=num(s.get("tot_evlu_amt")),
        holdings=holdings,
    )


# ---------------------------------------------------------------- 1. KIS: 시세·차트
@app.get("/api/quote")
def quote():
    code = (request.args.get("code") or "005930").strip()
    with LOCK:
        q = data.get_quote(code)
        if q is None:
            return fail(f"'{code}' 시세가 없습니다. 6자리 종목코드를 확인하세요 (ETN 은 앞에 Q).")
        limits = data.get_price_limits(code)
        etf = data.is_etf(code)
        name = (data._price_row(code) or {}).get("hts_kor_isnm") or ""
    return ok(code=code, name=name, price=q.price, bid=q.bid, ask=q.ask, bid_size=q.bid_size, ask_size=q.ask_size,
              change=q.change, rate=q.percent_change, time=q.timestamp.strftime("%H:%M:%S") if q.timestamp else "",
              low_limit=limits[0] if limits else None, high_limit=limits[1] if limits else None,
              tick=limits[2] if limits else None, etf=etf)


@app.get("/api/bars")
def bars():
    code = (request.args.get("code") or "005930").strip()
    timestep = request.args.get("timestep") or "day"
    length = max(5, min(int(request.args.get("length") or 60), 200))
    with LOCK:
        b = data.get_historical_prices(Asset(code, Asset.AssetType.STOCK), length, timestep)
    if b is None or b.df.empty:
        return fail("차트 데이터가 없습니다 (분봉은 오늘 정규장 09:00 이후에만 있습니다).")
    df = b.df
    fmt = "%m-%d" if timestep == "day" else "%H:%M"
    return ok(bars=[{"t": t.tz_convert(KST).strftime(fmt), "o": r.open, "h": r.high, "l": r.low, "c": r.close,
                     "v": r.volume} for t, r in df.iterrows()])


# ---------------------------------------------------------------- 1. KIS: 주문 (모의투자·장중·1주만)
@app.post("/api/order")
def order():
    body = request.get_json(force=True)
    code, side, kind = body.get("code", "").strip(), body.get("side"), body.get("type", "limit")
    if not is_paper():
        return fail("모의투자 설정이 아닙니다. 시연 프로그램은 모의투자에서만 주문합니다.")
    if not market_open_now():
        return fail("지금은 장 시간이 아닙니다 (평일 09:00~15:20). 모의투자는 장 종료 후 주문을 받지 않습니다.")
    if side not in ("buy", "sell") or kind not in ("limit", "market"):
        return fail("주문 값이 올바르지 않습니다.")
    limit = num(body.get("price")) if kind == "limit" else None
    if kind == "limit" and not limit:
        return fail("지정가를 입력하세요.")
    o = Order(strategy="Demo", asset=Asset(code, Asset.AssetType.STOCK), quantity=1, side=side,
              limit_price=limit, order_type=Order.OrderType.LIMIT if limit else Order.OrderType.MARKET)
    with LOCK:
        broker._submit_order(o)
    if not o.was_transmitted():
        log("error", f"주문 거부: {getattr(o, 'error_message', '')}")
        return fail(getattr(o, "error_message", None) or "주문이 접수되지 않았습니다.")
    DEMO_ORDERS[o.identifier] = o
    what = f"{code} 1주 {'매수' if side == 'buy' else '매도'} " + (f"지정가 {o.limit_price:,.0f}원" if limit else "시장가")
    log("order", f"주문 접수 {o.identifier}: {what}")
    return ok(order_id=o.identifier, text=what, limit=o.limit_price)


@app.post("/api/cancel")
def cancel():
    oid = request.get_json(force=True).get("order_id", "")
    o = DEMO_ORDERS.get(oid) or next((x for x in DEMO_ORDERS.values()
                                      if oid in (getattr(x, "previous_identifiers", None) or [])), None)
    if o is None:
        return fail("이 화면에서 낸 주문만 취소할 수 있습니다.")
    if not o.is_active():
        return fail(f"이미 끝난 주문입니다 ({o.status}).")
    with LOCK:
        broker.cancel_order(o)
    log("order", f"취소 요청 {o.identifier}")
    return ok()


@app.get("/api/orders")
def orders():
    """오늘 KIS 주문 내역 (증권사 서버 기록 그대로) + 이 화면에서 낸 주문의 Lumibot 상태"""
    with LOCK:
        broker.do_polling()                     # 체결·취소 확인 (Lumibot 이 5초마다 하는 일과 같음)
        rows = broker._pull_broker_all_orders()
    rows = sorted([r for r in rows if r.get("odno")], key=lambda r: (r.get("ord_tmd", ""), r.get("odno", "")),
                  reverse=True)
    demo = {oid: o for oid, o in DEMO_ORDERS.items()}
    out = []
    for r in rows:
        oid = str(r.get("odno"))
        o = demo.get(oid)
        out.append({
            "time": f"{r.get('ord_tmd', '')[:2]}:{r.get('ord_tmd', '')[2:4]}:{r.get('ord_tmd', '')[4:6]}",
            "id": oid, "orig": "" if str(r.get("orgn_odno", "")).strip("0") == "" else r.get("orgn_odno"),
            "name": r.get("prdt_name"), "side": r.get("sll_buy_dvsn_cd_name"),
            "kind": "시장가" if r.get("ord_dvsn_cd") == "01" else "지정가",
            "qty": int(num(r.get("ord_qty"))), "price": num(r.get("ord_unpr")),
            "filled": int(num(r.get("tot_ccld_qty"))), "avg": num(r.get("avg_prvs")),
            "canceled": r.get("cncl_yn") == "Y",
            "lumibot": str(o.status) if o is not None else "", "cancelable": bool(o is not None and o.is_active()),
        })
    return ok(orders=out)


# ---------------------------------------------------------------- 3. 네이버 뉴스
@app.get("/api/news")
def news_search():
    names = list(dict.fromkeys(n.strip() for n in (request.args.get("q") or "").split(",") if n.strip()))[:5]
    if not names:
        return fail("회사 이름을 입력하세요 (예: 삼성전자, 대한전선).")
    new_only = request.args.get("new_only") == "1"
    hours = max(1, min(int(request.args.get("hours") or 24), 168))
    limit = max(1, min(int(request.args.get("limit") or 10), 50))
    exclude = tuple(w.strip() for w in (request.args.get("exclude") or "").split(",") if w.strip())
    try:
        found = [n for name in names for n in news.recent(name, hours=hours, limit=limit, exclude=exclude)]
    except NaverNewsError as e:      # 하나라도 실패하면 저장하지 않는다 (못 보여 준 기사를 '봤다'고 기억하지 않게)
        return fail(str(e))
    new = {id(n) for n in store.add(found)}
    items = [n for n in found if id(n) in new] if new_only else found
    search_id = uuid.uuid4().hex
    SEARCHES[search_id] = items
    while len(SEARCHES) > 20:
        SEARCHES.pop(next(iter(SEARCHES)))
    log("news", f"뉴스 검색 '{', '.join(names)}' 최근 {hours}시간 → {len(found)}건 (새 기사 {len(new)}건)")
    return ok(search_id=search_id, found=len(found), new=len(new), saved=store.count(),
              items=[{"company": n.query, "new": id(n) in new, "time": n.published_at.strftime("%m-%d %H:%M") if n.published_at else "", "title": n.title,
                      "desc": n.description, "link": n.link, "original": n.original_link} for n in items])


@app.get("/api/news/export")
def news_export():
    """검색 결과(search_id) 또는 저장된 기사 전체(scope=all)를 CSV·HTML 파일로 내보낸다."""
    kind = request.args.get("kind")
    if kind not in ("csv", "html"):
        return fail("CSV 또는 HTML 만 내보낼 수 있습니다.")
    if request.args.get("scope") == "all":
        items = store.items()
    else:
        items = SEARCHES.get(request.args.get("search_id", ""))
        if items is None:
            return fail("먼저 뉴스를 검색하세요.")
    if not items:
        return fail("내보낼 기사가 없습니다.")
    now = datetime.now(KST)
    path = NEWS_DIR / f"news_{now:%Y%m%d_%H%M%S}_{now.microsecond // 1000:03d}.{kind}"   # 같은 초에 눌러도 안 겹치게
    if kind == "csv":
        export_csv(items, path)
    else:
        export_html(items, path, made_at=now)
    log("news", f"{kind.upper()} 내보내기 {len(items)}건 → {path.name}")
    return send_file(path, as_attachment=request.args.get("view") != "1", download_name=path.name)


# ---------------------------------------------------------------- 2. 카카오톡
def send_kakao(title: str, message: str):
    r = kakao.notify(title=title, message=message)
    log("kakao", f"카톡 {'보냄' if r.ok else '실패'}: {title}" + ("" if r.ok else f" ({r.reason})"))
    return r


@app.post("/api/kakao/test")
def kakao_test():
    text = (request.get_json(force=True).get("text") or "").strip() or "시연 프로그램 테스트 메시지입니다."
    r = send_kakao("[시연] 테스트", f"{text}\n{datetime.now(KST):%m-%d %H:%M}")
    return ok() if r.ok else fail(f"카톡 전송 실패: {r.reason}")


@app.post("/api/kakao/briefing")
def kakao_briefing():
    """기능 3개 연결: KIS 보유 종목(없으면 입력한 회사) → 네이버 최근 기사 → 카톡 (종목마다 한 통, 200자 제한)"""
    body = request.get_json(force=True)
    names = [n.strip() for n in (body.get("names") or "").split(",") if n.strip()]
    source = "입력한 회사"
    if not names:
        with LOCK:
            rows, _ = broker._balance()
        names = [r.get("prdt_name") for r in rows if num(r.get("hldg_qty")) > 0 and r.get("prdt_name")]
        source = "KIS 보유 종목"
    if not names:
        return fail("보유 종목이 없습니다. 회사 이름을 입력하세요 (예: 삼성전자, SK하이닉스).")
    sent = []
    for name in names[:3]:
        try:
            items = news.recent(name, hours=12, limit=3)
        except NaverNewsError as e:
            return fail(str(e))
        lines = [f"· {n.published_at:%H:%M} {n.title[:38]}" for n in items] or ["· 최근 12시간 기사 없음"]
        r = send_kakao(f"[뉴스] {name}", "\n".join(lines))
        sent.append({"name": name, "count": len(items), "ok": r.ok})
    return ok(source=source, sent=sent)


@app.get("/api/events")
def events():
    return ok(events=list(reversed(EVENTS[-60:])))


if __name__ == "__main__":
    log("info", f"시연 프로그램 시작 (모의투자={is_paper()})")
    print(f"\n  한국형 Lumibot 시연 대시보드 → http://127.0.0.1:8765   (Lumibot: {VERSION or '버전 모름'})\n")
    app.run(host="127.0.0.1", port=int(os.environ.get("DEMO_PORT", 8765)), debug=False, threaded=True)
