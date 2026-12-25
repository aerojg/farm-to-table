# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""data/chicory.json(치커리)을 만든다. 저장소 맨 위에서: python tools/build_chicory.py
글은 작물화면_쑥갓_치커리_v7(치커리), 약제와 레시피는 tools/out 의 받은 원자료를 고치지 않고 골라 담는다."""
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
rows = psis["작물"]["치커리"]["치커리"]["항목"]

def drugs(pattern):
    """품목명 가나다순. 값은 받은 그대로, 같은 값은 한 번만 담는다. 상표명은 담지 않는다."""
    out = {}
    for x in rows:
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

def pest(name, pattern, look, first):
    return {"name": name, "look": look, "first": first, "drugs": drugs(pattern)}

rcp = load("tools/out/recipes_raw.json")
named = sorted((r for r in rcp["rows"] if "치커리" in r["RCP_NM"]), key=lambda r: r["RCP_NM"])
used = sorted((r for r in rcp["rows"] if r not in named and "치커리" in r.get("RCP_PARTS_DTLS", "")), key=lambda r: r["RCP_NM"])
def photo(r):
    return (r.get("ATT_FILE_NO_MK") or r.get("ATT_FILE_NO_MAIN") or "").replace("http://", "https://", 1)
# 요리 이름에 치커리이 든 것 먼저, 그다음 재료에 치커리이 든 것. 문서의 "4건"에 맞춘다.
recipes = [{"name": r["RCP_NM"], "photo": photo(r), "parts": r.get("RCP_PARTS_DTLS", ""),
            "steps": [r[f"MANUAL{i:02d}"].strip() for i in range(1, 21) if r.get(f"MANUAL{i:02d}", "").strip()]}
           for r in (named + used)[:4]]

PHOTO = img("assets/photos/chicory.jpg", "수확한 잎치커리", "사진: 한국농수산식품유통공사(2018), 공공누리 제1유형")
UNKNOWN = "확인 중"

data = {
    "id": "chicory", "name": "치커리", "checked": "2026-12-25",
    # 중부 노지: 농사로 「텃밭작물 재배 캘린더(모종)」 cntntsNo=200890 의 4월 아주심기.
    # 4월 '중순'은 검색에 나온 표의 칸 위치로 읽은 것이라 공개 전에 원본과 다시 대조한다.
    "timing": [{"region": "중부", "method": "모종", "task": "plant", "start": "04-11", "end": "04-20"}],
    "careItems": ["물 주기", "거름 주기", "풀 뽑기", "솎아내기", "바닥 덮기", "날씨 피해", "자란 모습", "그 밖"],
    "methods": [{"key": "모종", "label": "모종으로 시작"}, {"key": "씨", "label": "씨앗으로 시작"}],
    "photo": PHOTO,
    "sections": [
        {"title": "① 언제 심나요 (중부지방)", "blocks": [
            p("중부지방 실외 텃밭: 4월에 모종을 심습니다.", "모종"),
            p("일반적인 재배 시기(지역에 따라 다름): 모종 심기 봄 3~4월, 여름 6~7월, 가을 8~9월", "모종"),
            p("일반적인 재배 시기(지역에 따라 다름): 씨 뿌리기(모 기르기) 봄 2~3월, 여름 5~6월, 가을 7~8월", "씨"),
            p("중부지방 텃밭의 씨 뿌리는 때: 확인 중", "씨")]},
        {"title": "② 밭 준비: 심기 2~3주 전", "blocks": [
            img("assets/drawings/bed-leaf.svg", "두둑과 고랑의 크기 그림", "설명 그림 (AI 작성)"),
            items("10㎡(약 3평)에 퇴비 10~20kg, 석회 1~2kg, 붕사 10~20g",
                  "두둑 폭 90~120cm, 높이 20~30cm, 고랑 폭 30cm 안팎",
                  "작물별 비료량: 확인 중")]},
        {"title": "③ 심기", "blocks": [
            p("씨앗은 먼저 모를 기릅니다.", "씨"),
            p("본잎 3~5장 모종을 20×20cm 간격으로 심습니다.")]},
        {"title": "④ 돌보기 (생육 관리)", "blocks": [p("물 주기, 풀 뽑기: 확인 중"), p("웃거름: 10일 간격으로 줍니다.")]},
        {"title": "⑤ 수확", "blocks": [
            items("아주심고 20~30일부터 땁니다.", "5~7일마다 아래쪽 큰 잎부터 땁니다."), PHOTO]},
        {"title": "⑥ 병해충", "blocks": [{"type": "pests"}]},
        {"title": "⑦ 먹기", "blocks": [
            p("흔히 먹는 법: 쌈, 샐러드, 겉절이"),
            {"type": "table", "caption": "주요 영양소 (먹는 부분 100g, 생것 기준)", "head": ["성분", "잎치커리"], "rows": [
                ["열량", "19kcal"], ["식이섬유", "2.3g"], ["칼슘", "86mg"], ["칼륨", "457mg"], ["비타민 K", "226μg"]]},
            {"type": "fold", "title": "다른 영양소", "blocks": [
                {"type": "table", "head": ["성분", "잎치커리"], "rows": [
                    ["철", "1.02mg"], ["베타카로틴", "2,147μg"], ["엽산", "63μg"]]}]},
            p("출처: 농촌진흥청 「국가표준식품성분 DB 10.4」"),
            p("손질·보관: 씻은 뒤 물기를 빼고 밀폐해 냉장합니다."),
            {"type": "recipes"}]}],
    "pests": [
        pest("균핵병", "^균핵병$", "물에 데친 듯한 얼룩이 생겨 물러 썩고 눈처럼 흰 곰팡이가 핍니다. 쥐똥 같은 검은 덩어리가 생깁니다. (상추 자료 기준)", "돌려짓기를 합니다."),
        pest("잿빛곰팡이병", "^잿빛곰팡이병$", "땅에 닿는 곳이 물에 데친 듯 썩고 잿빛 곰팡이가 핍니다. 서늘하고 습할 때 생깁니다. (상추 자료 기준)", "돌려짓기를 합니다."),
        pest("무름병", "^무름병$", "뿌리부터 물러 썩고, 나중에 잎이 말라 죽습니다.", "돌려짓기를 합니다."),
        pest("세균성부패병", "^세균성부패병$", UNKNOWN, "돌려짓기를 합니다."),
        pest("탄저병", "^탄저병$", UNKNOWN, "돌려짓기를 합니다."),
        pest("진딧물", "진딧물", "잎이 오그라들고 검게 더러워집니다. (상추 자료 기준)", "자주 살펴 일찍 잡습니다."),
        pest("잎굴파리", "잎굴파리", "잎에 구불구불한 흰 선과 작은 점이 생깁니다.", "벌레 없는 건강한 모종을 심고, 방충망을 씁니다."),
        pest("거세미나방류", "^거세미나방", UNKNOWN, UNKNOWN),
        pest("뿌리응애", "^뿌리응애", UNKNOWN, UNKNOWN)],
    "drugSource": {"name": psis["출처"], "date": psis["받은날"]},
    "recipes": recipes,
    "recipeSource": rcp["source"],
    "sources": [
        ["재배 시기와 심기 (농사로)", "https://www.nongsaro.go.kr/portal/ps/psb/psbl/workScheduleDtl.ps?menuId=PS00087&cntntsNo=258609&sKidofcomdtySeCode=210001"],
        ["밭 준비 (농사로)", "https://www.rda.go.kr/middlePopOpenPopNongsaroDBView.do?no=1511"],
        ["병해충 증상 (제주특별자치도 자료)", "https://www.agri.jeju.go.kr/files/board/%EC%96%91%EC%B1%84%EB%A5%98%EB%B6%84%EC%95%BC01.pdf"],
        ["무름병 (논문)", "https://koreascience.kr/article/JAKO199511920121514.page"]],
}
with open("data/chicory.json", "w", encoding="utf-8", newline="\n") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
for x in data["pests"]:
    print(x["name"], len(x["drugs"]), end=", ")
print("\n레시피", [r["name"] for r in recipes])
