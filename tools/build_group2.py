# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""data/pumpkin.json, ginger.json을 만든다. 저장소 맨 위에서: python tools/build_group2.py
약제와 레시피는 tools/out 의 받은 원자료를 고치지 않고 골라 담는다. 영양 수치와 수확 사진은 확인 뒤에 넣는다."""
import json, re

def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def p(text):
    return {"type": "p", "text": text}

def items(*rows):
    return {"type": "list", "items": list(rows)}

psis = load("tools/out/psis_등록정보_2차.json")
rcp = load("tools/out/recipes_raw.json")

def drugs(crop, pattern):
    """품목명 가나다순. 값은 받은 그대로, 같은 값은 한 번만 담는다. 상표명은 담지 않는다."""
    out = {}
    for x in psis["작물"][crop][crop]["항목"]:
        if re.search(pattern, x["diseaseWeedName"]):
            v = [x.get(k) or "" for k in ("dilutUnit", "useSuittime", "useNum", "pestiUse")]
            uses = out.setdefault(x["pestiKorName"], [])
            hit = next((u for u in uses if u["values"] == v), None)
            if not hit:
                hit = {"values": v, "targets": []}
                uses.append(hit)
            if x["diseaseWeedName"] not in hit["targets"]:
                hit["targets"].append(x["diseaseWeedName"])
    return [{"name": n, "uses": out[n]} for n in sorted(out)]

def pest(crop, name, pattern, look, first):
    d = drugs(crop, pattern)
    assert d, (crop, name)
    return {"name": name, "look": look, "first": first, "drugs": d}

def photo(r):
    return (r.get("ATT_FILE_NO_MK") or r.get("ATT_FILE_NO_MAIN") or "").replace("http://", "https://", 1)

def recipes(pick):
    rows = {r["RCP_NM"]: r for r in rcp["rows"] if r["RCP_NM"] in pick}
    return [{"name": n, "photo": photo(rows[n]), "parts": rows[n].get("RCP_PARTS_DTLS", ""),
             "steps": [rows[n][f"MANUAL{i:02d}"].strip() for i in range(1, 21) if rows[n].get(f"MANUAL{i:02d}", "").strip()]}
            for n in pick]

def sections(when, soil, plant, image, care, harvest, eat, pest_note=()):
    return [
        {"title": "① 언제 심나요 (중부지방)", "blocks": [p(t) for t in when]},
        {"title": "② 밭 준비: 심기 전", "blocks": [items(*soil)]},
        {"title": "③ 심기", "blocks": [items(*plant), {"type": "img", "src": image[0], "alt": image[1], "caption": "설명 그림 (AI 작성)"}]},
        {"title": "④ 돌보기 (생육 관리)", "blocks": [p(t) for t in care]},
        {"title": "⑤ 수확", "blocks": [items(*harvest)]},
        {"title": "⑥ 병해충", "blocks": [p(t) for t in pest_note] + [{"type": "pests"}]},
        {"title": "⑦ 먹기", "blocks": [p(t) for t in eat] + [{"type": "recipes"}]}]

JEJU = "https://agri.jeju.go.kr/files/board/"
RDA = "https://www.rda.go.kr/middlePopOpenPopNongsaroDBView.do?no="

CROPS = {
"pumpkin": dict(
    name="호박", method=("모종", "모종으로 시작"), date=("05-01", "05-10"),
    care=["물 주기", "거름 주기", "풀 뽑기", "덩굴 정리", "지주·그물 올리기", "바닥 덮기", "날씨 피해", "자란 모습", "그 밖"],
    sections=sections(
        ["중부지방: 5월 상순에 모종을 심습니다. 늦서리가 지난 뒤에 심습니다.", "애호박·단호박 모두 모종을 사서 심는 것을 권합니다."],
        ["10㎡(약 3평)에 퇴비 20kg, 고토석회 1kg을 넣고 갑니다.", "덩굴이 넓게 뻗으니 자리를 넉넉히 잡습니다."],
        ["애호박: 촘촘히 심을 때 포기 사이 40~50cm, 덩굴을 바닥에 넓게 뻗게 할 때는 150cm쯤", "단호박: 포기 사이 50~90cm",
         "심을 때 물을 충분히 줍니다."],
        ("assets/drawings/planting-pumpkin.svg", "호박 덩굴 올리기와 포기 간격 그림"),
        ["덩굴(애호박): 어미덩굴 한 줄기를 올려 키우고, 아들덩굴은 아래쪽 2~5마디의 열매를 딴 뒤 없앱니다.",
         "덩굴(단호박): 밭에서 키울 때는 아들덩굴 3줄기를 키웁니다.",
         "물: 뿌리를 내린 뒤에는 자주 주지 않습니다. 너무 많으면 웃자랍니다.",
         "웃거름: 심고 2주 뒤, 첫 암꽃이 필 때, 그 15일 뒤에 조금씩 세 번 줍니다."],
        ["애호박: 꽃 핀 뒤 7~10일에 땁니다.", "단호박: 꽃 핀 뒤 35~40일 지나 땁니다. 꽃 핀 날을 기록해 두면 편합니다.",
         "늙은 호박: 꽃 핀 뒤 50일쯤, 완전히 누렇게 되면 땁니다."],
        ["흔히 먹는 법: 볶음, 전, 찌개, 죽, 쪄 먹기", "주요 영양소: 확인 중",
         "보관: 애호박은 비닐에 싸서 5~10℃에 두고 1~2주 안에 먹습니다. 단호박·늙은 호박은 겉을 말린 뒤 10~13℃ 서늘하고 마른 곳에 둡니다."],
        ["약제는 '호박' 등록 기준입니다. 단호박은 등록 약제가 다를 수 있으니 병·벌레 이름과 작물 이름을 확인하고 씁니다."]),
    pests=[
        ("흰가루병", "^흰가루병$", "잎과 줄기에 밀가루 같은 흰 곰팡이가 생기고, 잎이 누렇게 말라 죽습니다.", "병든 잎을 바로 따고, 배게 심지 않습니다."),
        ("노균병", "^노균병$", "잎에 옅은 누런 점이 생겨 각진 무늬로 커지고, 뒷면에 짙은 잿빛 곰팡이가 핍니다.", "바람이 잘 통하게 하고, 병든 잎은 따 냅니다."),
        ("잿빛곰팡이병", "^잿빛곰팡이병$", "암꽃의 꽃잎에서 시작해 열매가 누런 갈색으로 물러지고 잿빛 곰팡이가 핍니다.", "시든 꽃잎과 병든 열매를 떼어 냅니다."),
        ("진딧물", "진딧물", "잎 뒷면에 떼 지어 붙어 즙을 빱니다. 바이러스병을 옮깁니다.", "자주 살펴 일찍 찾습니다."),
        ("점박이응애", "점박이응애", "아주 작아 잘 안 보입니다. 잎 뒷면에 붙어 즙을 빨아 잎 색이 바랩니다.", "잎 앞뒤를 자주 살펴 일찍 찾습니다.")],
    pick=["애호박들깨볶음", "호박죽", "단호박생채", "단호박전", "단호박 스프"],
    sources=[["심기·덩굴·수확·보관·병해 (제주 농업기술원, 호박)", JEJU + "%EA%B3%BC%EC%B1%84%EB%A5%98(%ED%98%B8%EB%B0%95).pdf"],
             ["단호박 간격·덩굴 (농촌진흥청)", RDA + "2042"]]),
"ginger": dict(
    name="생강", method=("씨생강", "씨생강으로 시작"), date=("05-01", "05-10"),
    care=["물 주기", "거름 주기", "풀 뽑기", "바닥 덮기", "날씨 피해", "자란 모습", "그 밖"],
    sections=sections(
        ["중부지방: 5월 상순에 씨생강을 심습니다. 너무 일찍 심으면 싹이 늦게 나고 추위 피해를 봅니다.",
         "씨생강: 싱싱하고 터진 곳이 없으며 흰 눈이 보이는 것을 고릅니다. 물러지거나 색이 변한 것은 버립니다."],
        ["심기 3주 전: 10㎡(약 3평)에 볏짚 퇴비 20~25kg을 넣고 갑니다. 흙에 유기물이 아주 많으면 넣지 않습니다.",
         "석회는 10㎡에 2kg쯤 넣습니다.", "밑거름 성분량(10㎡): 질소 35g, 인산 35g, 칼리 21g (비료 무게가 아니라 성분 무게)"],
        ["눈 2~3개씩 붙게 20~35g 크기로 자릅니다.", "20~25℃에서 마르지 않게 덮어 1~2주 두고, 싹이 2~3mm 나오면 심습니다.",
         "싹이 위로 가게 놓고 흙을 3~4cm 덮습니다.", "포기 사이 30cm (줄 사이 30cm)"],
        ("assets/drawings/planting-ginger.svg", "씨생강을 싹이 위로 가게 심는 깊이와 간격 그림"),
        ["물: 뿌리가 얕아 마름에 약합니다. 흙이 마르면 저녁에 줍니다.", "7~8월 마를 때는 볏짚이나 풀을 깔아 줍니다.",
         "웃거름: 6월 하순~7월 상순에 한 번, 9월 상순에 한 번 줍니다.",
         "뿌리가 썩는 병이 난 밭은 고랑에 물을 대지 않고, 검은 비닐로 덮지 않습니다."],
        ["10월 하순~11월 상순에 캡니다.", "씨로 남길 것은 서리가 내리기 전에 캡니다."],
        ["흔히 먹는 법: 양념, 생강차, 생강청, 초절임, 생강 가루", "주요 영양소: 확인 중",
         "보관: 12~14℃, 마르지 않는 곳. 10℃보다 차면 썩고 18℃보다 따뜻하면 싹이 납니다. 냉장고에 통째로 오래 두지 않습니다."]),
    pests=[
        ("뿌리썩음병·무름병", "^(뿌리썩음병|무름병)$", "6월쯤 시작해 8월에 심해집니다. 땅속 덩이에서 시작해 잎과 줄기가 누렇게 시들어 죽습니다.",
         "병 없는 씨생강을 쓰고, 병든 포기는 바로 뽑아 냅니다. 3~4년은 다른 자리에 심습니다."),
        ("잎집무늬마름병", "^잎집무늬마름병$", "땅 가까운 줄기에 모양이 고르지 않은 얼룩이 생기고, 심하면 줄기가 썩습니다. 덥고 습할 때 많습니다.", "물 빠짐을 좋게 합니다."),
        ("흰별무늬병", "^흰별무늬병$", "잎에 회백색 얼룩이 생겨 커지고 작은 검은 점이 빽빽해집니다. 가을에 심합니다.", "퇴비를 충분히 주고 병든 잎은 없앱니다."),
        ("파밤나방", "파밤나방", "애벌레가 잎을 갉아 먹습니다. 크게 자라면 약이 잘 듣지 않습니다.", "어린 애벌레일 때 자주 살펴 잡습니다.")],
    pick=["우유 생강차", "생강향의 고구마 크로켓", "바나나 생강 크림이 들어간 미숫가루 쿠키슈"],
    sources=[["심는 때·씨생강·거름 (농촌진흥청)", RDA + "2250"],
             ["물·덮기·병해충 (제주 농업기술원)", JEJU + "%EA%B7%BC%EC%B1%84%EB%A5%98(%EC%83%9D%EA%B0%95).pdf"],
             ["수확·보관 (농촌진흥청)", RDA + "1060"]])}

for cid, c in CROPS.items():
    crop = c["name"]
    key, label = c["method"]
    data = {"id": cid, "name": crop, "checked": "2026-12-30",
            "timing": [{"region": "중부", "method": key, "task": "plant", "start": c["date"][0], "end": c["date"][1]}],
            "careItems": c["care"], "methods": [{"key": key, "label": label}],
            "sections": c["sections"], "pests": [pest(crop, *x) for x in c["pests"]],
            "drugSource": {"name": psis["출처"], "date": psis["받은날"]},
            "recipes": recipes(c["pick"]), "recipeSource": rcp["source"], "sources": c["sources"]}
    with open(f"data/{cid}.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(crop, ", ".join(f'{x["name"]} {len(x["drugs"])}' for x in data["pests"]), "/ 레시피", len(data["recipes"]))
