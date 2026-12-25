# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""전국 시·군 예보를 한 번 받아 시간과 실패 수를 잰다(시험용, 아무것도 저장하지 않는다).
인증키는 실행할 때 입력하며 화면에도 파일에도 남기지 않는다.
사용법: python tools\\test_nation.py"""
import getpass, json, os, sys, time, urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

from test_kma import KST, call, mid_time, short_base

WORKERS = 5  # 동시에 받는 수


def jobs(regions, now):
    date, btime = short_base(now)
    tmfc = mid_time(now)
    for nx, ny in sorted({(r["nx"], r["ny"]) for r in regions}):
        yield "단기", f"{nx},{ny}", "VilageFcstInfoService_2.0/getVilageFcst", {
            "base_date": date, "base_time": btime, "nx": nx, "ny": ny, "numOfRows": 1500}
    for kind, field, path in (("중기기온", "temp", "MidFcstInfoService/getMidTa"),
                              ("중기육상", "land", "MidFcstInfoService/getMidLandFcst")):
        for code in sorted({r[field] for r in regions}):
            yield kind, code, path, {"regId": code, "tmFc": tmfc, "numOfRows": 10}


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "regions.json"), encoding="utf-8") as f:
        regions = json.load(f)["regions"]
    key = os.environ.get("KMA_SERVICE_KEY", "").strip() or getpass.getpass("인증키 붙여넣고 Enter (화면에 안 보입니다): ").strip()
    if not key:
        print("인증키가 비어 있습니다.")
        return 1
    if "%" in key:
        key = urllib.parse.unquote(key)
    todo = list(jobs(regions, datetime.now(KST)))
    names = {}
    for r in regions:
        for k in (f"{r['nx']},{r['ny']}", r["temp"], r["land"]):
            names.setdefault(k, r["name"])
    print(f"시·군 {len(regions)}곳, 받을 요청 {len(todo)}건")
    start, done, again, bad = time.time(), 0, 0, []
    with ThreadPoolExecutor(WORKERS) as pool:
        waiting = {pool.submit(call, path, params, key): (kind, code) for kind, code, path, params in todo}
        for job in as_completed(waiting):
            kind, code = waiting[job]
            ok, data, _, tries = job.result()
            done += 1
            again += tries > 1
            if not ok:
                bad.append(f"{kind} {code}({names[code]}): {data}")
            if done % 50 == 0:
                print(f"  {done}건 받음, {time.time() - start:.0f}초")
    print(f"걸린 시간 {time.time() - start:.0f}초 / 성공 {done - len(bad)}/{done} / 다시 받은 요청 {again}건")
    for line in bad[:10]:
        print("  실패:", line)
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
