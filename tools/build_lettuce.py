# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""data/lettuce.json 을 만든다. 저장소 맨 위에서: python tools/build_lettuce.py
글은 작물화면_견본_상추_v6, 약제와 레시피는 tools/out 의 받은 원자료를 고치지 않고 골라 담는다."""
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

DRAW = "설명 그림 (AI 작성)"
BASKET = img("assets/photos/lettuce-basket.jpg", "수확한 상추", "사진: 한국농수산식품유통공사(2019), 공공누리 제1유형")

psis = load("tools/out/psis_등록정보.json")
rows = psis["작물"]["상추"]["상추"]["항목"]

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
word = re.compile(r"(?<!양)상추")  # 양상추는 다른 채소
named = [r for r in rcp["rows"] if word.search(r["RCP_NM"])]
used = [r for r in rcp["rows"] if r not in named and word.search(r.get("RCP_PARTS_DTLS", ""))]
named.sort(key=lambda r: (r["RCP_NM"] != "상추 겉절이", r["RCP_NM"]))
used.sort(key=lambda r: r["RCP_NM"])
def photo(r):
    """큰 사진(MK)을 먼저, 없으면 작은 사진. 주소의 http 만 https 로 바꾼다."""
    return (r.get("ATT_FILE_NO_MK") or r.get("ATT_FILE_NO_MAIN") or "").replace("http://", "https://", 1)

recipes = [{"name": r["RCP_NM"], "photo": photo(r), "parts": r.get("RCP_PARTS_DTLS", ""),
            "steps": [r[f"MANUAL{i:02d}"].strip() for i in range(1, 21) if r.get(f"MANUAL{i:02d}", "").strip()]}
           for r in (named + used)[:5]]

data = {
    "id": "lettuce", "name": "상추", "checked": "2026-12-23",
    "timing": [
        {"region": "중부", "method": "씨", "task": "plant", "start": "04-01", "end": "04-20"},
        {"region": "중부", "method": "모종", "task": "plant", "start": "04-11", "end": "04-20"}],
    "careItems": ["물 주기", "거름 주기", "풀 뽑기", "솎아내기", "바닥 덮기", "날씨 피해", "자란 모습", "그 밖"],
    "harvestDays": {"모종": {"from": 25, "to": 30}},
    "methods": [{"key": "모종", "label": "모종으로 시작"}, {"key": "씨", "label": "씨앗으로 시작"}],
    "photo": img("assets/photos/lettuce-red.jpg", "수확한 상추", "사진: 한국농수산식품유통공사(2018), 공공누리 제1유형"),
    "sections": [
        {"title": "① 언제 심나요 (중부지방)", "blocks": [
            p("씨 뿌리기: 4월 상·중순, 벚꽃 필 무렵", "씨"), p("모종 심기: 4월 중순", "모종")]},
        {"title": "② 밭 준비: 심기 2~3주 전", "blocks": [
            img("assets/drawings/bed-leaf.svg", "두둑과 고랑의 크기 그림", DRAW),
            items("10㎡(약 3평)에 퇴비 10~20kg, 석회 1~2kg, 붕사 10~20g",
                  "두둑 폭 90~120cm, 높이 20~30cm, 고랑 폭 30cm 안팎",
                  "작물별 비료량: 확인 중")]},
        {"title": "③ 심기", "blocks": [
            img("assets/drawings/planting-lettuce.svg", "상추 심는 간격 그림", DRAW),
            p("본잎 5~6장짜리를 15×15cm 또는 15×20cm 간격으로, 되도록 얕게 심습니다.", "모종"),
            p("7~10일쯤 싹이 트면 튼튼한 것만 남기고 솎습니다.", "씨"),
            {"type": "fold", "only": "씨", "title": "텃밭 선배들의 경험", "blocks": [
                p("경험담 · 확인 필요"),
                items("줄 간격 20cm 안팎으로 얕게 골을 내어 뿌리고, 흙은 살짝만 덮기",
                      "솎아서 포기 사이를 15~20cm로 남기기",
                      "씨 뿌리고 30~40일쯤부터 잎 따기 (날씨와 품종에 따라 더 걸릴 수 있음)"),
                {"type": "links", "links": [
                    ["경험담 글 1", "https://brunch.co.kr/@sadpp/127"],
                    ["경험담 글 2", "https://goodinfo.leedolife.com/ga-eul-sangchu-simneun-sigi-pajong-sigi-mojong-jeongsik-biry/"],
                    ["경험담 글 3", "https://forpet.co.kr/121"],
                    ["경험담 글 4", "https://lifeinsight.kr/entry/%EC%83%81%EC%B6%94-%ED%8C%8C%EC%A2%85%EC%8B%9C%EA%B8%B0-%ED%82%A4%EC%9A%B0%EB%8A%94%EB%B2%95"]]}]}]},
        {"title": "④ 돌보기 (생육 관리)", "blocks": [
            p("물 주기: 흙이 마르지 않게 줍니다. 봄·가을은 3~5일, 여름은 2~3일마다."),
            p("거름 주기, 풀 뽑기: 확인 중")]},
        {"title": "⑤ 수확", "blocks": [
            img("assets/drawings/harvest-lettuce.svg", "상추 잎 따는 그림", DRAW),
            items("모종을 심고 25~30일쯤부터, 겉잎부터 땁니다.", "폭 5~6cm, 길이 15~18cm 정도가 알맞습니다."),
            BASKET]},
        {"title": "⑥ 병해충", "blocks": [{"type": "pests"}]},
        {"title": "⑦ 먹기", "blocks": [
            BASKET,
            p("흔히 먹는 법: 쌈, 겉절이, 비빔밥"),
            {"type": "table", "caption": "주요 영양소 (먹는 부분 100g 기준)", "head": ["성분", "청치마", "적치마"], "rows": [
                ["열량", "20kcal", "23kcal"], ["식이섬유", "2.4g", "3.8g"], ["칼슘", "95mg", "111mg"],
                ["칼륨", "591mg", "678mg"], ["비타민 K", "237μg", "170μg"]]},
            {"type": "fold", "title": "다른 영양소", "blocks": [
                {"type": "table", "head": ["성분", "청치마", "적치마"], "rows": [
                    ["철", "3.41mg", "2.22mg"], ["베타카로틴", "2,872μg", "2,463μg"], ["엽산", "64μg", "49μg"]]}]},
            p("출처: 농촌진흥청 「국가표준식품성분 DB 10.4」"),
            p("손질·보관: 씻은 뒤 물기를 빼고 밀폐해 냉장(0℃ 안팎)합니다. 사과와 따로 둡니다."),
            {"type": "recipes"}]}],
    "pests": [
        pest("노균병", "^노균병$", "잎 윗면에 노란 반점, 뒷면에 흰 곰팡이", "물이 잘 빠지고 바람이 통하게 합니다. 병든 포기는 바로 뽑아 없앱니다."),
        pest("균핵병", "^균핵병$", "잎 가장자리가 시들고 흰 곰팡이, 심하면 포기째 쓰러짐", "바닥을 덮고(멀칭), 병났던 밭은 돌려짓기를 합니다."),
        pest("진딧물", "진딧물", "잎이 오그라들고 검게 더러워짐", "자주 살펴 일찍 잡습니다."),
        pest("달팽이·민달팽이", "달팽이", "잎을 갉아먹은 구멍, 반짝이는 점액 자국", "너무 습하지 않게 하고, 그늘진 습한 곳을 살펴 손으로 잡습니다.")],
    "drugSource": {"name": psis["출처"], "date": psis["받은날"]},
    "recipes": recipes,
    "recipeSource": rcp["source"],
    "sources": [
        ["재배 (농촌진흥청)", "https://www.rda.go.kr/webzine/2020/06/sub4-3.html"],
        ["모종 심는 때 (농촌진흥청)", "http://www.rda.go.kr/board/board.do?boardId=farmprmninfo&prgId=day_farmprmninfoEntry&currPage=2&dataNo=100000733086&mode=updateCnt"],
        ["밭 준비 (농사로)", "https://www.rda.go.kr/middlePopOpenPopNongsaroDBView.do?no=1511"],
        ["병해충 (농사로)", "http://www.nongsaro.go.kr/portal/ps/psb/psby/vodPlay.ps?mvpNo=572&mvpClipNo=&menuId=PS65512"],
        ["병해충 (제주특별자치도 자료)", "https://www.agri.jeju.go.kr/files/board/%EC%97%BD%EC%B1%84%EB%A5%9801.pdf"]],
}
with open("data/lettuce.json", "w", encoding="utf-8", newline="\n") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
for x in data["pests"]:
    print(x["name"], "약제", len(x["drugs"]))
print("레시피", [r["name"] for r in recipes])
