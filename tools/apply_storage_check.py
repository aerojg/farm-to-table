"""보관 문장을 출처와 대조해 표시·출처를 넣는다 (2026-12-30). apply_water.py 다음에 실행한다."""
import json

GEN = " (일반 정보 · 확인 필요)"
RDA = ["잎채소·뿌리채소 보관 (농촌진흥청 자료 기사)", "https://www.etoday.co.kr/news/view/2512673"]
PER = ["들깨 저장 온도 (국립식량과학원 연구)", "https://koreascience.kr/article/CFKO201815061088494.pdf"]
ROOT = "흙을 털지 말고 바람이 통하는 서늘한 곳에 둡니다. (농촌진흥청 자료)"

SOURCE = {c: RDA for c in "lettuce chard chicory crown-daisy kale radish onion carrot".split()}
SOURCE["perilla"] = PER
MARK = "kimchi-cabbage chive scallion mustard sesame seoritae kidney-bean".split()

for cid in sorted(set(SOURCE) | set(MARK)):
    path = f"data/{cid}.json"
    raw = open(path, encoding="utf-8").read()
    d = json.loads(raw)
    hit = 0
    for s in d["sections"]:
        if not s["title"].startswith("⑦"):
            continue
        for i, b in enumerate(list(s["blocks"])):
            t = b.get("text") or ""
            if not t.startswith(("보관:", "손질·보관:")):
                continue
            hit += 1
            if cid in MARK and GEN not in t:
                b["text"] = t + GEN
            if cid == "carrot" and not any(x.get("text", "").endswith(ROOT) for x in s["blocks"]):
                if GEN not in t:
                    b["text"] = t + GEN
                s["blocks"].insert(i, dict(b, text="보관: " + ROOT))
    assert hit >= 1, cid
    d["checked"] = "2026-12-30"
    if cid in SOURCE and SOURCE[cid][1] not in {u for _, u in d["sources"]}:
        d["sources"].append(SOURCE[cid])
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(d, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
