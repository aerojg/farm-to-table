# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""data/kale.json(케일)과 data/chard.json(근대)을 만든다. 저장소 맨 위에서: python tools/build_kale_chard.py
글은 작물화면_케일_근대_v6, 약제와 레시피는 tools/out 의 받은 원자료를 고치지 않고 골라 담는다.
진딧물은 설계 문서에 없으나 농약 등록이 많아 더했다(2026-12-25 마초 확인)."""
import json, re

def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)

def p(text, only=None):
    return dict({"type": "p", "text": text}, **({"only": only} if only else {}))

def items(*rows, only=None):
    return dict({"type": "list", "items": list(rows)}, **({"only": only} if only else {}))

def img(src, alt, caption):
    return {"type": "img", "src": src, "alt": alt, "caption": caption}

psis = load("tools/out/psis_등록정보.json")
rcp = load("tools/out/recipes_raw.json")
UNKNOWN = "확인 중"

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
    return {"name": name, "look": look, "first": first, "drugs": drugs(crop, pattern)}

def aphid(crop):
    return pest(crop, "진딧물", "진딧물", "잎이 오그라들고 검게 더러워집니다. (상추 자료 기준)", "자주 살펴 일찍 잡습니다.")

def photo(r):
    return (r.get("ATT_FILE_NO_MK") or r.get("ATT_FILE_NO_MAIN") or "").replace("http://", "https://", 1)

def recipes(crop):
    # 요리 이름에 작물 이름이 든 것 먼저, 그다음 재료에 든 것. 최대 5건.
    named = sorted((r for r in rcp["rows"] if crop in r["RCP_NM"]), key=lambda r: r["RCP_NM"])
    used = sorted((r for r in rcp["rows"] if r not in named and crop in r.get("RCP_PARTS_DTLS", "")), key=lambda r: r["RCP_NM"])
    return [{"name": r["RCP_NM"], "photo": photo(r), "parts": r.get("RCP_PARTS_DTLS", ""),
             "steps": [r[f"MANUAL{i:02d}"].strip() for i in range(1, 21) if r.get(f"MANUAL{i:02d}", "").strip()]}
            for r in (named + used)[:5]]

def timing(sow, plant):
    return [{"region": "중부", "method": "모종", "task": "plant", "start": plant[0], "end": plant[1]},
            {"region": "중부", "method": "씨", "task": "plant", "start": sow[0], "end": sow[1]}]

def bed():
    return {"title": "② 밭 준비: 심기 2~3주 전", "blocks": [
        img("assets/drawings/bed-leaf.svg", "두둑과 고랑의 크기 그림", "설명 그림 (AI 작성)"),
        items("10㎡(약 3평)에 퇴비 10~20kg, 석회 1~2kg, 붕사 10~20g",
              "두둑 폭 90~120cm, 높이 20~30cm, 고랑 폭 30cm 안팎",
              "작물별 비료량: 확인 중")]}

def eat(name, how, main, more):
    return {"title": "⑦ 먹기", "blocks": [
        p("흔히 먹는 법: " + how),
        {"type": "table", "caption": "주요 영양소 (먹는 부분 100g, 생것 기준)", "head": ["성분", name], "rows": main},
        {"type": "fold", "title": "다른 영양소", "blocks": [{"type": "table", "head": ["성분", name], "rows": more}]},
        p("출처: 농촌진흥청 「국가표준식품성분 DB 10.4」"),
        p("손질·보관: 씻은 뒤 물기를 빼고 밀폐해 냉장합니다."),
        {"type": "recipes"}]}

def crop(cid, name, tm, pic, sections, pests, sources):
    data = {"id": cid, "name": name, "checked": "2026-12-25", "timing": tm,
            "careItems": ["물 주기", "거름 주기", "풀 뽑기", "솎아내기", "바닥 덮기", "날씨 피해", "자란 모습", "그 밖"],
            "methods": [{"key": "모종", "label": "모종으로 시작"}, {"key": "씨", "label": "씨앗으로 시작"}],
            "photo": pic, "sections": sections, "pests": pests,
            "drugSource": {"name": psis["출처"], "date": psis["받은날"]},
            "recipes": recipes(name), "recipeSource": rcp["source"], "sources": sources}
    with open(f"data/{cid}.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(name, ", ".join(f'{x["name"]} {len(x["drugs"])}' for x in pests), "/ 레시피", [r["name"] for r in data["recipes"]])

CREDIT = "사진: 한국농수산식품유통공사(2018), 공공누리 제1유형"
NET = "벌레가 생기기 전에 방충망을 씌웁니다. 아주 작은 벌레는 막지 못합니다."

# 케일
K = img("assets/photos/kale.jpg", "수확한 케일", CREDIT)
crop("kale", "케일", timing(("03-01", "04-30"), ("04-11", "05-10")), K, [
    {"title": "① 언제 심나요 (중부지방)", "blocks": [
        p("중부지방: 4월 중순~5월 초에 모종을 심습니다.", "모종"),
        p("중부지방: 3~4월에 씨를 뿌려 모를 기릅니다.", "씨")]},
    bed(),
    {"title": "③ 심기", "blocks": [p("씨앗은 먼저 모를 기릅니다.", "씨"), p("본잎 4~5장 모종을 40×40cm 간격으로 심습니다.")]},
    {"title": "④ 돌보기 (생육 관리)", "blocks": [p("수분이 충분하면 더 잘 자랍니다."), p("물 주는 간격: 확인 중")]},
    {"title": "⑤ 수확", "blocks": [items("5월에 심으면 7월 초부터 땁니다.", "아래 잎부터 따고 6~7장 이상 남깁니다."), K]},
    {"title": "⑥ 병해충", "blocks": [p(NET), {"type": "pests"}]},
    eat("케일", "쌈, 쌈밥, 주스",
        [["열량", "28kcal"], ["식이섬유", "3.3g"], ["칼슘", "371mg"], ["칼륨", "627mg"], ["비타민 K", "471μg"]],
        [["철", "0.77mg"], ["베타카로틴", "3,443μg"], ["엽산", "105μg"]])],
    [pest("케일", "배추흰나비 애벌레", "^배추흰나비", "초록색 잔털 벌레가 잎맥만 남기고 먹습니다. 봄·가을에 심합니다.", "잎 앞뒷면을 살펴 알과 애벌레를 손으로 잡습니다."),
     pest("케일", "배추좀나방 애벌레", "^배추좀나방", "작은 벌레가 잎 뒷면을 먹어 흰 껍질만 남깁니다.", "애벌레를 손으로 잡고, 물을 위에서 뿌려 떨어뜨립니다. 다른 작물을 섞어 심습니다."),
     aphid("케일")],
    [["재배 (용인시 농업기술센터)", "https://www.yongin.go.kr/home/atc/cityConsum/cityConsum05/cityConsum05_02/cityConsum05_02_19.jsp"],
     ["물 주기와 해충 (제주특별자치도 자료)", "https://agri.jeju.go.kr/files/board/%EC%97%BD%EC%B1%84%EB%A5%9801.pdf"],
     ["방충망 (농촌진흥청 주말농장 해충 안내)", "https://www.korea.kr/news/policyNewsView.do?newsId=148812184"]])

# 근대
C = img("assets/photos/chard.jpg", "수확한 근대", CREDIT)
crop("chard", "근대", timing(("03-01", "04-30"), ("04-11", "04-20")), C, [
    {"title": "① 언제 심나요", "blocks": [
        p("중부지방: 4월 중순에 모종을 심습니다.", "모종"),
        p("씨 뿌리기(전국 공통 자료): 봄 3~4월, 여름 5~6월, 가을 9~10월", "씨")]},
    bed(),
    {"title": "③ 심기", "blocks": [p("씨앗은 먼저 모를 기릅니다.", "씨"), p("본잎 3~4장 모종을 30×30cm 간격으로 심습니다.")]},
    {"title": "④ 돌보기 (생육 관리)", "blocks": [p("흙이 약간 촉촉하게 유지합니다."), p("물은 줄 때 한 번에 충분히 줍니다.")]},
    {"title": "⑤ 수확", "blocks": [items("잎이 25~30cm일 때 땁니다.", "여름에는 5~7일마다 땁니다."), C]},
    {"title": "⑥ 병해충", "blocks": [{"type": "pests"}]},
    eat("근대", "된장국, 쌈, 나물",
        [["열량", "18kcal"], ["식이섬유", "2.7g"], ["칼슘", "49mg"], ["칼륨", "562mg"], ["비타민 K", "350μg"]],
        [["철", "0.53mg"], ["베타카로틴", "3,046μg"], ["엽산", "73μg"]])],
    [pest("근대", "균핵병", "^균핵병$", UNKNOWN, "너무 습하지 않게 합니다."),
     pest("근대", "반점병", "^반점병$", UNKNOWN, "병든 포기를 뽑아냅니다."),
     aphid("근대")],
    [["재배 (농촌진흥청)", "https://www.rda.go.kr/webzine/2020/12/sub4-2.html"]])
