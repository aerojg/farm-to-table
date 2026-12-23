# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""기상청 자료 수신 시험. 인증키는 환경 변수 KMA_SERVICE_KEY에서만 읽고 출력하지 않는다."""
import json, math, os, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

KST = timezone(timedelta(hours=9))
BASE = "https://apis.data.go.kr/1360000/"
# 이름, 위도, 경도, 중기육상 구역, 중기기온 지점
PLACES = [("충주시", 36.991, 127.926, "11C10000", "11C10101"),
          ("서울", 37.5665, 126.978, "11B00000", "11B10101"),
          ("제주시", 33.4996, 126.5312, "11G00000", "11G00201")]


def to_grid(lat, lon):
    """위도·경도를 기상청 5km 격자(nx, ny)로 바꾼다."""
    d = math.pi / 180
    re = 6371.00877 / 5.0
    s1, s2, olon, olat = 30 * d, 60 * d, 126 * d, 38 * d
    t = lambda a: math.tan(math.pi / 4 + a / 2)
    sn = math.log(math.cos(s1) / math.cos(s2)) / math.log(t(s2) / t(s1))
    sf = t(s1) ** sn * math.cos(s1) / sn
    ro = re * sf / t(olat) ** sn
    ra = re * sf / t(lat * d) ** sn
    th = (lon * d - olon) * sn
    return int(ra * math.sin(th) + 43 + 0.5), int(ro - ra * math.cos(th) + 136 + 0.5)


def short_base(now):
    """단기예보의 가장 최근 발표 시각(발표 15분 뒤부터 사용)."""
    t = now - timedelta(minutes=15)
    hours = [h for h in (2, 5, 8, 11, 14, 17, 20, 23) if h <= t.hour]
    if hours:
        return t.strftime("%Y%m%d"), f"{hours[-1]:02d}00"
    return (t - timedelta(days=1)).strftime("%Y%m%d"), "2300"


def mid_time(now):
    """중기예보의 가장 최근 발표 시각. 2026-11-27부터 하루 한 번(18시)만 발표한다."""
    t = now - timedelta(hours=18, minutes=40)
    return t.strftime("%Y%m%d1800")


def fetch(path, params, key):
    """성공하면 (True, 항목 목록, 초), 실패하면 (False, 이유, 초). 주소와 키는 남기지 않는다."""
    q = dict(params, serviceKey=key, dataType="JSON", pageNo=1)
    url = BASE + path + "?" + urllib.parse.urlencode(q)
    start = time.time()
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            body = r.read().decode("utf-8", "replace")
        try:
            res = json.loads(body)["response"]
        except (ValueError, KeyError):
            code = body.split("<returnReasonCode>")[-1].split("<")[0] if "<returnReasonCode>" in body else "?"
            return False, f"JSON이 아닌 응답 (오류 코드 {code[:10]})", time.time() - start
        head = res["header"]
        if head["resultCode"] != "00":
            return False, f"{head['resultCode']} {head['resultMsg']}", time.time() - start
        return True, res["body"]["items"]["item"], time.time() - start
    except urllib.error.HTTPError as e:
        return False, f"HTTP {e.code}", time.time() - start
    except Exception as e:
        return False, type(e).__name__, time.time() - start


def call(path, params, key):
    """연결이 끊기면 5초 쉬고 다시 받는다(모두 4번까지). (성공, 내용, 초, 시도 횟수)"""
    start = time.time()
    for n in range(1, 5):
        ok, data, _ = fetch(path, params, key)
        # 기상청이 답한 오류(자료 없음, 키 오류 등)는 다시 해도 같으므로 그대로 둔다.
        if ok or data[:2].isdigit() or data.startswith(("HTTP 4", "JSON")):
            break
        if n < 4:
            time.sleep(5)
    return ok, data, time.time() - start, n


def main():
    key = os.environ.get("KMA_SERVICE_KEY", "").strip()
    if not key:
        print("KMA_SERVICE_KEY가 비어 있습니다.")
        return 1
    if "%" in key:
        key = urllib.parse.unquote(key)
    now = datetime.now(KST)
    date, btime = short_base(now)
    tmfc = mid_time(now)
    print(f"시험 시각 {now:%Y-%m-%d %H:%M} / 단기 {date} {btime} / 중기 {tmfc}")
    total = good = again = 0

    def run(label, path, params, show):
        nonlocal total, good, again
        ok, data, sec, tries = call(path, params, key)
        total += 1
        good += ok
        again += tries > 1
        print(f"[{'성공' if ok else '실패'}] {label} {sec:.1f}초 {show(data) if ok else data}"
              + (f" ({tries}번 시도)" if tries > 1 else ""))
        time.sleep(2)

    for name, lat, lon, land, temp in PLACES:
        nx, ny = to_grid(lat, lon)
        run(f"{name} 단기예보({nx},{ny})", "VilageFcstInfoService_2.0/getVilageFcst",
            {"base_date": date, "base_time": btime, "nx": nx, "ny": ny, "numOfRows": 1000},
            lambda d: f"{len(d)}건, {min(x['fcstDate'] for x in d)}~{max(x['fcstDate'] for x in d)}")
        run(f"{name} 중기기온", "MidFcstInfoService/getMidTa",
            {"regId": temp, "tmFc": tmfc, "numOfRows": 10},
            lambda d: "날짜 " + ",".join(k[5:] for k in d[0] if k.startswith("taMin") and k[5:].isdigit()))
        run(f"{name} 중기육상", "MidFcstInfoService/getMidLandFcst",
            {"regId": land, "tmFc": tmfc, "numOfRows": 10},
            lambda d: f"{len(d[0])}개 값")

    print("--- 연속 10번 받기")
    nx, ny = to_grid(*PLACES[0][1:3])
    for i in range(10):
        run(f"{i + 1}번째", "VilageFcstInfoService_2.0/getVilageFcst",
            {"base_date": date, "base_time": btime, "nx": nx, "ny": ny, "numOfRows": 10},
            lambda d: "")
    print(f"결과: {good}/{total} 성공, 다시 받은 요청 {again}건")
    return 0 if good == total else 1


if __name__ == "__main__":
    sys.exit(main())
