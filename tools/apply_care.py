"""물 주기·거름 주기·풀 뽑기를 data/*.json 의 ④ 돌보기에 넣는다. build_*.py 를 다시 돌리면 apply_fertilizer.py 다음에 실행한다.
작물별 공식 자료가 없는 문구는 인천시 농업기술센터의 텃밭 공통 안내를 쓰고 '텃밭 공통'이라고 밝힌다."""
import json

TAG = " (텃밭 공통, 인천시 자료)"
W = "물 주기: 뿌리가 내릴 때까지는 2~3일에 한 번, 그 뒤에는 일주일에 한 번쯤 흠뻑 줍니다." + TAG
G = "풀 뽑기: 어릴 때 손이나 호미로 뿌리째 뽑습니다. 짚이나 부직포로 덮으면 덜 납니다." + TAG
IC = "https://www.incheon.go.kr/agro/AGRO0212"
NS = "https://www.nongsaro.go.kr/portal/ps/psb/psbl/workScheduleDtl.ps?menuId=PS00087&cntntsNo="
SW = ["물 주기 (인천시 농업기술센터)", IC + "08"]
SG = ["풀 뽑기 (인천시 농업기술센터)", IC + "10"]
SF = ["웃거름 (인천시 농업기술센터)", IC + "04"]

# id: (바꿀 문구, 새 문구들, 더할 출처)
T = {
    "lettuce": ("거름 주기, 풀 뽑기: 확인 중",
        ["거름 주기: 웃거름을 10일 간격으로 줍니다. (농사로 자료)", G],
        [["웃거름 (농사로)", NS + "30624"], SG]),
    "crown-daisy": ("거름 주기, 풀 뽑기: 확인 중",
        ["가물 때는 잊지 말고 물을 줍니다. (농사로 자료)", W[len("물 주기: "):],
         "거름 주기: 심고 한 달쯤 뒤부터 웃거름을 2번 줍니다." + TAG, G],
        [SW, SF, SG]),
    "chicory": ("물 주기, 풀 뽑기: 확인 중", [W, G], [SW, SG]),
    "kale": ("물 주는 간격: 확인 중",
        [W, "거름 주기: 잎을 따면서 웃거름을 조금씩 줍니다. (용인시 자료)", G], [SW, SG]),
    "pea": ("물 주는 간격: 확인 중",
        ["물 주기: 가물면 고랑에 물을 댑니다. (농사로 자료)",
         "거름 주기: 웃거름 없이 밑거름만 줍니다.",
         "풀 뽑기: 김매기를 하면서 흙을 북돋웁니다. (농사로 자료)", G[len("풀 뽑기: "):]],
        [["물 주기와 김매기 (농사로)", NS + "30710"], SG]),
}

for cid, (old, new, sources) in T.items():
    path = f"data/{cid}.json"
    raw = open(path, encoding="utf-8").read()
    d = json.loads(raw)
    for s in d["sections"]:
        if not s["title"].startswith("④"):
            continue
        texts = [b.get("text") for b in s["blocks"]]
        if old in texts:
            i = texts.index(old)
            s["blocks"][i:i + 1] = [{"type": "p", "text": t} for t in new]
        else:
            assert new[0] in texts, cid
    for src in sources:
        if src not in d["sources"]:
            d["sources"].append(src)
    if cid == "crown-daisy":  # 같은 쪽을 가리키는 링크 두 개를 하나로 합친다
        d["sources"] = [x for x in d["sources"] if x[0] != "비료량 (농사로)"]
        for x in d["sources"]:
            if x[0] == "심는 때 (농사로)":
                x[0] = "심는 때와 비료량 (농사로)"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(d, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
