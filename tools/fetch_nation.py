# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""충주시를 뺀 전국 시·군 1주일 예보를 받아 w/<고유번호>.json으로 만든다.
충주시는 fetch_weather.py가 따로 받는다. 인증키는 환경 변수 KMA_SERVICE_KEY에서만 읽는다.
사용법: python fetch_nation.py <지난 자료 폴더> <새로 쓸 폴더>"""
import json, os, sys, time, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

from fetch_weather import merge, mid_days, short_days
from test_kma import KST, call, mid_time, short_base

WORKERS = 5          # 동시에 받는 수
PAUSE = 60           # 실패한 것을 한 번 더 받기 전에 쉬는 시간(초)
LIMIT = 30 * 60      # 이 시간이 지나면 더 받지 않고 지금까지 받은 것을 올린다(초)
SKIP = "충주시"
SHORT = "VilageFcstInfoService_2.0/getVilageFcst"
MID = {"temp": "MidFcstInfoService/getMidTa", "land": "MidFcstInfoService/getMidLandFcst"}


def read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))


def lost(reason):
    """연결 문제인가(기상청이 답한 오류는 다시 받아도 같다)."""
    return not (reason[:2].isdigit() or reason.startswith(("HTTP 4", "JSON")))


def fetch_all(jobs, key, deadline):
    """jobs: {이름표: (주소, 값)}. 결과는 {이름표: (성공, 내용)}."""
    def one(job):
        if time.time() > deadline:
            return False, "시간 초과"
        ok, data, _, _ = call(job[0], job[1], key)
        return ok, data

    def run(todo):
        with ThreadPoolExecutor(WORKERS) as pool:
            return dict(zip(todo, pool.map(one, todo.values())))

    out = run(jobs)
    again = {k: jobs[k] for k, (ok, data) in out.items() if not ok and lost(data)}
    if again and time.time() + PAUSE < deadline:
        print(f"[다시] {len(again)}건을 {PAUSE}초 뒤 한 번 더 받습니다.", flush=True)
        time.sleep(PAUSE)
        out.update(run(again))
    return out


def main(old_dir, new_dir):
    key = os.environ.get("KMA_SERVICE_KEY", "").strip()
    if not key:
        print("KMA_SERVICE_KEY가 비어 있습니다.")
        return 1
    if "%" in key:
        key = urllib.parse.unquote(key)
    here = os.path.dirname(os.path.abspath(__file__))
    regions = [r for r in read_json(os.path.join(here, "regions.json"))["regions"] if r["name"] != SKIP]
    now = datetime.now(KST)
    date, btime = short_base(now)
    tmfc = mid_time(now)
    start = time.time()

    # 중기예보는 하루 한 번만 발표되므로, 같은 발표분은 받아 둔 것을 다시 쓴다.
    cache = read_json(os.path.join(old_dir, "mid.json"))
    if cache.get("tmfc") != tmfc:
        cache = {"tmfc": tmfc, "temp": {}, "land": {}}
    jobs = {}
    for r in regions:
        jobs[("short", (r["nx"], r["ny"]))] = (SHORT, {"base_date": date, "base_time": btime,
                                                       "nx": r["nx"], "ny": r["ny"], "numOfRows": 1500})
        for kind, path in MID.items():
            if r[kind] not in cache[kind]:
                jobs[(kind, r[kind])] = (path, {"regId": r[kind], "tmFc": tmfc, "numOfRows": 10})
    print(f"시·군 {len(regions)}곳, 받을 요청 {len(jobs)}건", flush=True)
    got = fetch_all(jobs, key, start + LIMIT)
    for (kind, code), (ok, data) in got.items():
        if ok and kind != "short":
            cache[kind][code] = data[0]

    os.makedirs(os.path.join(new_dir, "w"), exist_ok=True)
    short_fail, mid_fail = [], []
    for r in regions:
        file = os.path.join("w", r["code"] + ".json")
        old = read_json(os.path.join(old_dir, file))
        ok, data = got[("short", (r["nx"], r["ny"]))]
        if not ok:
            # 못 받은 곳은 지난 파일을 그대로 둔다(36시간이 지나면 앱이 숨긴다).
            short_fail.append(f"{r['name']}: {data}")
            if old:
                write_json(os.path.join(new_dir, file), old)
            continue
        ta, land = cache["temp"].get(r["temp"]), cache["land"].get(r["land"])
        mid = mid_days(tmfc, ta, land) if ta and land else {}
        if not mid:
            mid_fail.append(r["name"])
        write_json(os.path.join(new_dir, file), {
            "region": r["code"], "name": r["name"], "updated": now.strftime("%Y-%m-%d %H:%M"),
            "shortBase": f"{date[:4]}-{date[4:6]}-{date[6:]} {btime[:2]}:{btime[2:]}",
            "midBase": f"{tmfc[:4]}-{tmfc[4:6]}-{tmfc[6:8]} 18:00" if mid else old.get("midBase", ""),
            "days": merge(now, short_days(data), mid, old)})
    write_json(os.path.join(new_dir, "mid.json"), cache)

    total = len(regions)
    print(f"시·군 {total}곳 / 단기 실패 {len(short_fail)}곳 / 중기 실패 {len(mid_fail)}곳 / "
          f"{time.time() - start:.0f}초")
    for line in short_fail[:10] + [f"{n}: 중기" for n in mid_fail[:10]]:
        print("  실패:", line)
    if len(short_fail) == total:
        print("[실패] 한 곳도 받지 못해 올리지 않습니다. 지난 자료를 그대로 둡니다.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
