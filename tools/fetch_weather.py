# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""전국 시·군의 1주일 예보를 받는다. 인증키는 환경 변수 KMA_SERVICE_KEY에서만 읽는다.
사용법: python fetch_weather.py <지난 자료 폴더> <새로 쓸 폴더>
결과: w/<시·군 번호>.json (시·군마다 하나), weather.json (충주, 먼저 배포한 앱용)"""
import json, os, re, sys, urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta

from test_kma import KST, call, mid_time, short_base, to_grid

DEFAULT = "4313000000"  # 충주시
WORKERS = 5  # 동시에 받는 수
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


def read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))


def fetch_all(path, wanted, key):
    """{이름표: 요청 값}을 동시에 받아 {이름표: (성공, 내용)}으로 돌려준다."""
    with ThreadPoolExecutor(WORKERS) as pool:
        jobs = {pool.submit(call, path, params, key): tag for tag, params in wanted.items()}
        out, bad, again, start = {}, 0, 0, datetime.now(KST)
        label = path.split("/")[-1]
        for job in as_completed(jobs):
            ok, data, _, tries = job.result()
            out[jobs[job]] = (ok, data)
            bad += not ok
            again += tries > 1
            if not ok and bad <= 3:
                print(f"  실패 예: {label} {data}", flush=True)
            if len(out) % 20 == 0 or len(out) == len(wanted):
                print(f"{label} {len(out)}/{len(wanted)}건, 실패 {bad}, 다시 받음 {again}, "
                      f"{(datetime.now(KST) - start).total_seconds():.0f}초", flush=True)
        return out


def main(old_dir, new_dir):
    key = os.environ.get("KMA_SERVICE_KEY", "").strip()
    if not key:
        print("KMA_SERVICE_KEY가 비어 있습니다.")
        return 1
    if "%" in key:
        key = urllib.parse.unquote(key)
    regions = read_json(os.path.join(os.path.dirname(os.path.abspath(__file__)), "regions.json"))["regions"]
    now = datetime.now(KST)
    date, btime = short_base(now)
    tmfc = mid_time(now)
    start = datetime.now(KST)

    short = fetch_all("VilageFcstInfoService_2.0/getVilageFcst",
                      {(r["nx"], r["ny"]): {"base_date": date, "base_time": btime, "nx": r["nx"], "ny": r["ny"],
                                            "numOfRows": 1500} for r in regions}, key)
    ta = fetch_all("MidFcstInfoService/getMidTa",
                   {r["temp"]: {"regId": r["temp"], "tmFc": tmfc, "numOfRows": 10} for r in regions}, key)
    land = fetch_all("MidFcstInfoService/getMidLandFcst",
                     {r["land"]: {"regId": r["land"], "tmFc": tmfc, "numOfRows": 10} for r in regions}, key)

    os.makedirs(os.path.join(new_dir, "w"), exist_ok=True)
    short_fail, mid_fail = [], []
    for r in regions:
        code = r["code"]
        old = read_json(os.path.join(old_dir, "w", code + ".json"))
        ok, data = short[(r["nx"], r["ny"])]
        if not ok:
            # 단기예보를 못 받은 곳은 지난 파일을 그대로 둔다(36시간이 지나면 앱이 숨긴다).
            short_fail.append(f"{r['name']}: {data}")
            if old:
                write_json(os.path.join(new_dir, "w", code + ".json"), old)
            continue
        (ok1, t), (ok2, l) = ta[r["temp"]], land[r["land"]]
        mid = mid_days(tmfc, t[0], l[0]) if ok1 and ok2 else {}
        if not (ok1 and ok2):
            mid_fail.append(f"{r['name']}: {t if not ok1 else l}")
        write_json(os.path.join(new_dir, "w", code + ".json"), {
            "region": code, "name": r["name"], "updated": now.strftime("%Y-%m-%d %H:%M"),
            "shortBase": f"{date[:4]}-{date[4:6]}-{date[6:]} {btime[:2]}:{btime[2:]}",
            "midBase": f"{tmfc[:4]}-{tmfc[4:6]}-{tmfc[6:8]} 18:00" if mid else old.get("midBase", ""),
            "days": merge(now, short_days(data), mid, old)})

    base = read_json(os.path.join(new_dir, "w", DEFAULT + ".json"))
    if base:
        write_json(os.path.join(new_dir, "weather.json"), base)

    total = len(regions)
    print(f"시·군 {total}곳 / 단기 실패 {len(short_fail)}곳 / 중기 실패 {len(mid_fail)}곳 / "
          f"{(datetime.now(KST) - start).total_seconds():.0f}초")
    for line in (short_fail + mid_fail)[:10]:
        print("  실패:", line)
    # 다섯 곳 중 한 곳 넘게 못 받으면 올리지 않고 지난 자료를 그대로 둔다.
    if len(short_fail) > total // 5 or not base:
        print("[실패] 올리지 않습니다. 지난 자료를 그대로 둡니다.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
