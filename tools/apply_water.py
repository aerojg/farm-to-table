"""물 주기 문장을 출처와 대조해 고친다 (2026-12-30). apply_pest.py 다음에 실행한다."""
import json

# id: (바꿀 문장, 새 문장들, 더할 출처)
T = {
    "chard": ("물은 줄 때 한 번에 충분히 줍니다.",
        ["물은 줄 때 한 번에 충분히 줍니다.", "너무 습하면 균핵병이 생기니 바람이 잘 통하게 합니다."], []),
    "carrot": ("겉흙이 마르면 한 번에 충분히 줍니다. (7~10일 간격)",
        ["씨 뿌린 뒤 싹이 날 때까지 흙이 마르지 않게 합니다. (제주 자료)",
         "그 뒤에는 일주일에 한 번쯤 흠뻑 줍니다. (텃밭 공통, 인천시 자료)"],
        [["당근 파종 뒤 물 주기 (제주 농업기술원)", "https://agri.jeju.go.kr/files/board/38ede900-2a25-43da-bd21-82987f33e990.pdf"],
         ["물 주기 (인천시 농업기술센터)", "https://www.incheon.go.kr/agro/AGRO021208"]]),
    "corn": ("물: 봄 가뭄 때는 이랑 사이가 흠뻑 젖게 줍니다. 장마 때는 물 빠짐을 살핍니다.",
        ["물: 봄 가뭄 때는 이랑 사이가 흠뻑 젖게 줍니다. 장마 때는 물 빠짐을 살핍니다. (일반 정보 · 확인 필요)"], []),
    "mustard": ("물: 가물 때 줍니다.", ["물: 씨 뿌린 직후와 가물 때 줍니다. (농사로 자료)"], []),
    "radish": ("물: 흙이 마르면 줍니다. 너무 젖으면 뿌리가 갈라집니다.", ["물: 씨 뿌린 직후와 가물 때 줍니다. (농사로 자료)"], []),
    "kimchi-cabbage": ("물: 흙이 속까지 젖도록 충분히 줍니다. 겉만 적시면 잎이 상할 수 있습니다.",
        ["모종을 심은 직후 물을 충분히 주고 마른 흙을 덮습니다. (농촌진흥청 자료)",
         "물: 흙이 속까지 젖도록 충분히 줍니다. 겉만 적시면 잎이 상할 수 있습니다. (일반 정보 · 확인 필요)"], []),
    "tomato": ("물: 2~3일마다 조금씩 줍니다. 많이 주었다 말렸다 하면 열매가 터질 수 있습니다.", ["물: 2~3일마다 조금씩 줍니다. 많이 주었다 말렸다 하면 열매가 터질 수 있습니다. (뒤 문장은 일반 정보 · 확인 필요)"], []),
}

for cid, (old, new, sources) in T.items():
    path = f"data/{cid}.json"
    raw = open(path, encoding="utf-8").read()
    d = json.loads(raw)
    hit = 0
    for s in d["sections"]:
        if not s["title"].startswith("④"):
            continue
        texts = [b.get("text") for b in s["blocks"]]
        if new[-1] in texts:
            hit += 1
        elif old in texts:
            i = texts.index(old)
            s["blocks"][i:i + 1] = [dict(s["blocks"][i], text=t) for t in new]
            hit += 1
    assert hit == 1, cid
    d["checked"] = "2026-12-30"
    have = {u for _, u in d["sources"]}
    d["sources"] += [x for x in sources if x[1] not in have]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(d, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))

# 부추: 물 주는 간격의 출처를 확인하지 못해 표시를 붙인다 (2026-12-30)
with open("data/chive.json", encoding="utf-8") as f:
    d = json.load(f)
for s in d["sections"]:
    for b in s["blocks"]:
        if b.get("text") == "일주일 간격으로 물을 줍니다.":
            b["text"] = "일주일 간격으로 물을 줍니다. (확인 중)"
with open("data/chive.json", "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=1)
