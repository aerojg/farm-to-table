"""손질·보관 문구를 data/*.json 의 ⑦ 먹기에 넣는다. build_*.py 를 다시 돌리면 apply_care.py 다음에 실행한다.
공식 자료가 없는 문구는 '일반 정보 · 확인 필요'라고 밝히고 해당 글 링크를 출처에 둔다."""
import json

GEN = " (일반 정보 · 확인 필요)"
# id: (바꿀 문구의 첫머리, 새 문구들, 더할 출처, 이름 바꿀 출처)
T = {
    "oriental-melon": ("보관: 확인 중",
        ["보관: 깨끗이 씻어 신문지와 비닐봉지에 싸서 냉장하고, 7일 안에 먹습니다. (농사로 자료)"],
        [["보관 (농사로)", "https://www.nongsaro.go.kr/portal/ps/psr/psrb/monthFdmtDtl.ps?cntntsNo=208446"]], {}),
    "green-onion": ("손질·보관: 확인 중",
        ["손질·보관: 뿌리와 시든 잎을 다듬고 물기를 없앱니다. 키친타월에 싸서 냉장해 일주일 안에 씁니다. 오래 두려면 썰어 냉동하고 1개월 안에, 녹이지 않고 씁니다." + GEN],
        [["일반 정보: 대파 보관 (위키트리)", "https://www.wikitree.co.kr/articles/1175103"],
         ["일반 정보: 대파 보관 (레이디경향)", "https://lady.khan.co.kr/cooking/article/202603241539001"]], {"파밤나방 (농촌진흥청)": "대파 병해충 방제 (농촌진흥청)"}),
    "pea": ("손질·보관: 확인 중",
        ["풋콩 보관: 꼬투리째 봉지에 담아 냉장하고 3~5일 안에 먹습니다. 오래 두려면 알을 까서 냉동합니다." + GEN,
         "익은 콩 보관: 바짝 말려 서늘한 곳에 둡니다. (농촌진흥청 자료)"],
        [["일반 정보: 완두콩 보관 (만개의레시피)", "https://www.10000recipe.com/recipe/7055313"],
         ["일반 정보: 완두콩 보관 (다음 카페)", "https://m.cafe.daum.net/recpark/N7n4/1274"]],
        {"재배 (농촌진흥청)": "재배와 익은 콩 보관 (농촌진흥청)"}),
}

for cid, (old, new, sources, rename) in T.items():
    path = f"data/{cid}.json"
    raw = open(path, encoding="utf-8").read()
    d = json.loads(raw)
    for s in d["sections"]:
        if not s["title"].startswith("⑦"):
            continue
        texts = [b.get("text") or "" for b in s["blocks"]]
        hit = [i for i, t in enumerate(texts) if t.startswith(old)]
        if hit:
            i = hit[0]
            s["blocks"][i:i + 1] = [{"type": "p", "text": t} for t in new]
        else:
            assert new[0] in texts, cid
    for x in d["sources"]:
        x[0] = rename.get(x[0], x[0])
    if cid in ("pea", "green-onion"):  # 2026-12-30 에 자료를 더했다
        d["checked"] = "2026-12-30"
    for src in sources:
        if src not in d["sources"]:
            d["sources"].append(src)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(d, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
