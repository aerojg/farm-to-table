# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""충주시 1주일 예보를 받아 weather.json을 만든다. 인증키는 환경 변수 KMA_SERVICE_KEY에서만 읽는다.
사용법: python fetch_weather.py <지난 weather.json 또는 없는 경로> <새로 쓸 weather.json>"""
import json, os, re, sys, time, urllib.parse
from datetime import datetime, timedelta

from test_kma import KST, call, mid_time, short_base, to_grid

# 고유번호, 이름, 위도, 경도, 중기육상 구역, 중기기온 지점
REGION = ("chungju", "충주시", 36.991, 127.926, "11C10000", "11C10101")
SKY = {"1": "맑음", "3": "구름많음", "4": "흐림"}
PTY = {"1": "비", "2": "비 또는 눈", "3": "눈", "4": "소나기"}


def rain_mm(text):
    """강수량 글자를 숫자로. 범위는 낮은 값, '1mm 미만'은 0.5로 본다."""
    if "없음" in text or text in ("-", "0"):
        return 0.0
    if "미만" in text:
        return 0.5
    m = re.search(r"\d+(\.\d+)?", text)
    return float(m.group()) if m else 0.0


def short_days(items):
    """단기예보 항목을 날짜별 값으로 묶는다."""
    hours = {}  # 시각 -> {항목: 값}
    for x in items:
        t = datetime.strptime(x["fcstDate"] + x["fcstTime"], "%Y%m%d%H%M")
        hours.setdefault(t, {})[x["category"]] = x["fcstValue"]
    rain = {t: rain_mm(v["PCP"]) for t, v in hours.items() if "PCP" in v}

    def most_rain(day, width):
        ends = [t for t in rain if t.date() == day]
        return round(max((sum(mm for u, mm in rain.items() if t - timedelta(hours=width) < u <= t)
                          for t in ends), default=0.0), 1)

    out = {}
    for day in sorted({t.date() for t in hours}):
        vals = [v for t, v in sorted(hours.items()) if t.date() == day]
        noon = [v for t, v in sorted(hours.items()) if t.date() == day and 9 <= t.hour <= 18] or vals
        d = {}
        for key, cat in (("min", "TMN"), ("max", "TMX")):
            found = [float(v[cat]) for v in vals if cat in v]
            if found:
                d[key] = round(found[0])
        pops = [int(v["POP"]) for v in vals if "POP" in v]
        if pops:
            d["pop"] = max(pops)
        winds = [float(v["WSD"]) for v in vals if "WSD" in v]
        if winds:
            d["wind"] = max(winds)
        pty = [PTY[v["PTY"]] for v in noon if v.get("PTY") in PTY]
        sky = [SKY[v["SKY"]] for v in noon if v.get("SKY") in SKY]
        if pty or sky:
            d["sky"] = max(set(pty or sky), key=(pty or sky).count)
        if rain:
            d["rain3"], d["rain12"] = most_rain(day, 3), most_rain(day, 12)
        out[day.isoformat()] = d
    return out


def mid_days(tmfc, ta, land):
    """중기 기온·육상 예보를 날짜별 값으로 묶는다."""
    base = datetime.strptime(tmfc[:8], "%Y%m%d").date()
    out = {}
    for n in range(3, 11):
        d = {}
        for key, name in (("min", f"taMin{n}"), ("max", f"taMax{n}")):
            if ta.get(name) not in (None, ""):
                d[key] = round(float(ta[name]))
        pops = [land[k] for k in (f"rnSt{n}Am", f"rnSt{n}Pm", f"rnSt{n}") if land.get(k) not in (None, "")]
        if pops:
            d["pop"] = int(max(pops))
        sky = land.get(f"wf{n}Pm") or land.get(f"wf{n}")
        if sky:
            d["sky"] = sky
        if d:
            out[(base + timedelta(days=n)).isoformat()] = d
    return out


def merge(now, short, mid, old):
    """오늘부터 7일. 단기를 먼저 쓰고, 최저·최고가 없는 날은 중기, 그래도 없으면 지난 값을 쓴다."""
    old_days = {d["date"]: d for d in old.get("days", [])}
    days = []
    for i in range(7):
        date = (now.date() + timedelta(days=i)).isoformat()
        s, m = short.get(date, {}), mid.get(date, {})
        full = "min" in s and "max" in s
        d = dict(m, **s) if full or not m else dict(s, **m)
        for k, v in old_days.get(date, {}).items():
            d.setdefault(k, v)
        d["date"] = date
        if "min" in d or "max" in d:
            days.append(d)
    return days


def main(old_path, new_path):
    key = os.environ.get("KMA_SERVICE_KEY", "").strip()
    if not key:
        print("KMA_SERVICE_KEY가 비어 있습니다.")
        return 1
    if "%" in key:
        key = urllib.parse.unquote(key)
    try:
        with open(old_path, encoding="utf-8") as f:
            old = json.load(f)
    except (OSError, ValueError):
        old = {}
    now = datetime.now(KST)
    rid, name, lat, lon, land_id, temp_id = REGION
    nx, ny = to_grid(lat, lon)
    date, btime = short_base(now)
    tmfc = mid_time(now)

    path, params = "VilageFcstInfoService_2.0/getVilageFcst", {"base_date": date, "base_time": btime,
                                                              "nx": nx, "ny": ny, "numOfRows": 1500}
    ok, data, _, _ = call(path, params, key)
    # 연결이 안 된 경우만 3분 뒤 한 번 더 받는다. 작업 제한 10분 안에 끝나야 한다.
    if not ok and not (data[:2].isdigit() or data.startswith(("HTTP 4", "JSON"))):
        print(f"[다시] 단기예보: {data}. 3분 쉬고 한 번 더 받습니다.", flush=True)
        time.sleep(180)
        ok, data, _, _ = call(path, params, key)
    if not ok:
        print(f"[실패] 단기예보: {data}. 지난 자료를 그대로 둡니다.")
        return 1
    short = short_days(data)
    ok1, ta, _, _ = call("MidFcstInfoService/getMidTa", {"regId": temp_id, "tmFc": tmfc, "numOfRows": 10}, key)
    ok2, land, _, _ = call("MidFcstInfoService/getMidLandFcst",
                           {"regId": land_id, "tmFc": tmfc, "numOfRows": 10}, key)
    if ok1 and ok2:
        mid = mid_days(tmfc, ta[0], land[0])
    else:
        print(f"[실패] 중기예보: {ta if not ok1 else land}. 뒷날짜는 지난 값을 씁니다.")
        mid = {}
    days = merge(now, short, mid, old)
    result = {"region": rid, "name": name, "updated": now.strftime("%Y-%m-%d %H:%M"),
              "shortBase": f"{date[:4]}-{date[4:6]}-{date[6:]} {btime[:2]}:{btime[2:]}",
              "midBase": f"{tmfc[:4]}-{tmfc[4:6]}-{tmfc[6:8]} 18:00" if mid else old.get("midBase", ""),
              "days": days}
    with open(new_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    for d in days:
        print(d["date"], d.get("min"), "~", d.get("max"), "도", d.get("sky", ""), "비", d.get("pop"), "%")
    print(f"{len(days)}일치를 저장했습니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
