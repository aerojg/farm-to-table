"""병해충의 '확인 중'이던 모양 설명·첫 대처를 data/*.json 에 넣는다. apply_info.py 다음에 실행한다."""
import json

RDA = "https://www.rda.go.kr/middlePopOpenPopNongsaroDBView.do?no="
HAND = ["손으로 잡기, 해충 공통 안내 (인천시 농업기술센터)", "https://www.incheon.go.kr/agro/AGRO021211"]
CUT = ["거세미나방류 생태, 배추 (농촌진흥청 연구 논문)", "https://koreascience.kr/article/JAKO198025720614025.do"]

# id: ({해충: {칸: 새 문구}}, 더할 출처)
T = {
    "green-onion": ({"파밤나방": {"first": "잎에 털로 덮인 알 덩어리가 있는지 살피고, 발생 초기에 손으로 없앱니다."}},
        [HAND]),  # 파밤나방 생태 출처(no=2345)는 data/sources.json 에 있다
    "pepper": ({"담배나방": {"first": "애벌레가 열매 속으로 들어가기 전에 자주 살피고, 발생 초기에 손으로 잡습니다."}}, [HAND]),
    "potato": ({"큰28점박이무당벌레": {"first": "발생 초기에 손으로 잡아 없앱니다."}}, [HAND]),
    "pea": ({"완두바구미": {"first": "꽃 필 때가 방제 시기입니다. (제주특별자치도 자료)"}}, []),
    "chicory": ({
        "거세미나방류": {"look": "자란 애벌레가 줄기 밑동을 자르고 흙 속으로 끌고 들어갑니다. (배추 자료)",
                    "first": "잘린 포기 주변 흙을 살펴 애벌레를 손으로 잡습니다. (배추 자료)"},
        "뿌리응애": {"look": "땅속에서 뿌리를 끊어 먹어, 아래 잎부터 노랗게 됩니다. (마늘 자료)",
                  "first": "덜 썩은 퇴비를 쓰지 않고, 돌려짓기를 합니다. (마늘 자료)"}},
        [CUT, HAND, ["뿌리응애, 마늘 (농촌진흥청)", RDA + "2202"]]),
    "chard": ({"균핵병": {"look": "잎과 밑동이 옅은 갈색으로 썩고 흰 곰팡이가 핍니다. 나중에 쥐똥 같은 검은 덩어리가 생깁니다. (상추 자료)"}},
        [["균핵병 증상, 상추 (연구 자료)", "https://koreascience.kr/article/JAKO200856450899185.pdf"]]),
}

for cid, (pests, sources) in T.items():
    path = f"data/{cid}.json"
    raw = open(path, encoding="utf-8").read()
    d = json.loads(raw)
    for name, cells in pests.items():
        hit = [p for p in d["pests"] if p["name"] == name]
        assert len(hit) == 1, (cid, name)
        for key, new in cells.items():
            old = hit[0][key]
            assert old == new or "확인 중" in old, (cid, name, key, old)
            hit[0][key] = new
    d["checked"] = "2026-12-30"
    have = {u for _, u in d["sources"]}
    d["sources"] += [s for s in sources if s[1] not in have]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(d, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))

# 치커리 출처 정리: 제주 자료는 결구상추 부분이 근거다. 검은 덩어리 설명의 상추 연구 자료를 더한다.
path = "data/chicory.json"
raw = open(path, encoding="utf-8").read()
d = json.loads(raw)
for s in d["sources"]:
    if s[0] == "병해충 증상 (제주특별자치도 자료)":
        s[0] = "병해충 증상, 결구상추 (제주특별자치도 자료)"
SCL = ["균핵병 증상, 상추 (연구 자료)", "https://koreascience.kr/article/JAKO200856450899185.pdf"]
if SCL[1] not in [u for _, u in d["sources"]]:
    d["sources"].append(SCL)
with open(path, "w", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps(d, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
