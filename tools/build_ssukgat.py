# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""data/crown-daisy.json(쑥갓)을 만든다. 저장소 맨 위에서: python tools/build_ssukgat.py
글은 작물화면_쑥갓_치커리_v7, 약제와 레시피는 tools/out 의 받은 원자료를 고치지 않고 골라 담는다."""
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
rows = psis["작물"]["쑥갓"]["쑥갓"]["항목"]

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
named = sorted((r for r in rcp["rows"] if "쑥갓" in r["RCP_NM"]), key=lambda r: r["RCP_NM"])
used = sorted((r for r in rcp["rows"] if r not in named and "쑥갓" in r.get("RCP_PARTS_DTLS", "")), key=lambda r: r["RCP_NM"])
def photo(r):
    return (r.get("ATT_FILE_NO_MK") or r.get("ATT_FILE_NO_MAIN") or "").replace("http://", "https://", 1)
# 요리 이름에 쑥갓이 든 것 먼저, 그다음 재료에 쑥갓이 든 것. 문서의 "4건"에 맞춘다.
recipes = [{"name": r["RCP_NM"], "photo": photo(r), "parts": r.get("RCP_PARTS_DTLS", ""),
            "steps": [r[f"MANUAL{i:02d}"].strip() for i in range(1, 21) if r.get(f"MANUAL{i:02d}", "").strip()]}
           for r in (named + used)[:4]]

PHOTO = img("assets/photos/crown-daisy.jpg", "수확한 쑥갓", "사진: 한국농수산식품유통공사(2018), 공공누리 제1유형")

data = {
    "id": "crown-daisy", "name": "쑥갓", "checked": "2026-12-25",
    "timing": [
        {"region": "중부", "method": "씨", "task": "plant", "start": "03-01", "end": "04-30"},
        {"region": "중부", "method": "씨", "task": "plant", "start": "09-01", "end": "10-31"},
        {"region": "중부", "method": "모종", "task": "plant", "start": "04-11", "end": "04-20"}],
    "careItems": ["물 주기", "거름 주기", "풀 뽑기", "솎아내기", "바닥 덮기", "날씨 피해", "자란 모습", "그 밖"],
    "methods": [{"key": "씨", "label": "씨앗으로 시작"}, {"key": "모종", "label": "모종으로 시작"}],
    "photo": PHOTO,
    "sections": [
        {"title": "① 언제 심나요 (중부지방)", "blocks": [
            p("씨 뿌리기: 봄 3~4월, 가을 9~10월 (여름 5~8월도 가능)", "씨"), p("모종 심기: 4월 중순", "모종")]},
        {"title": "② 밭 준비: 심기 2~3주 전", "blocks": [
            img("assets/drawings/bed-leaf.svg", "두둑과 고랑의 크기 그림", "설명 그림 (AI 작성)"),
            items("10㎡(약 3평)에 퇴비 10~20kg, 석회 1~2kg, 붕사 10~20g",
                  "두둑 폭 90~120cm, 높이 20~30cm, 고랑 폭 30cm 안팎",
                  "작물별 비료량: 확인 중")]},
        {"title": "③ 심기", "blocks": [
            items("골을 내어 씨를 뿌리고 흙을 살짝 덮은 뒤 물을 줍니다. 3~5일이면 싹이 틉니다.",
                  "2~3번 솎아 포기 사이를 20~25cm로 맞춥니다.", only="씨"),
            p("모종 심는 간격: 확인 중", "모종")]},
        {"title": "④ 돌보기 (생육 관리)", "blocks": [
            p("물 주기: 지나치게 젖거나 마른 상태가 오래가지 않게 합니다."),
            p("거름 주기, 풀 뽑기: 확인 중")]},
        {"title": "⑤ 수확", "blocks": [
            items("본잎 5~10장, 키 10~15cm일 때 땁니다.", "봄·여름에는 저녁에 땁니다."),
            PHOTO]},
        {"title": "⑥ 병해충", "blocks": [{"type": "pests"}]},
        {"title": "⑦ 먹기", "blocks": [
            p("흔히 먹는 법: 쌈, 나물, 찌개"),
            {"type": "table", "caption": "주요 영양소 (먹는 부분 100g, 생것 기준)", "head": ["성분", "쑥갓"], "rows": [
                ["열량", "15kcal"], ["식이섬유", "2.4g"], ["칼슘", "91mg"], ["칼륨", "239mg"], ["비타민 K", "191μg"]]},
            {"type": "fold", "title": "다른 영양소", "blocks": [
                {"type": "table", "head": ["성분", "쑥갓"], "rows": [
                    ["철", "0.79mg"], ["베타카로틴", "2,472μg"], ["엽산", "115μg"]]}]},
            p("출처: 농촌진흥청 「국가표준식품성분 DB 10.4」"),
            p("손질·보관: 씻은 뒤 물기를 빼고 밀폐해 냉장합니다."),
            {"type": "recipes"}]}],
    "pests": [
        pest("탄저병", "^탄저병$", "잎의 누르스름한 작은 점이 커지며 암갈색으로 변합니다. 비 많은 8~9월에 잦습니다.", "씨앗을 55℃ 물에 10분 담가 소독합니다."),
        pest("모잘록병", "모?잘록병", "어린 모에 잘 생깁니다. 병든 곳이 회색으로 변하고 곰팡이가 생기며, 심하면 말라 죽습니다.", "이어짓기를 피하고, 병든 포기는 뽑습니다."),
        pest("잎마름병", "^잎마름병$", "확인 중", "확인 중")],
    "drugSource": {"name": psis["출처"], "date": psis["받은날"]},
    "recipes": recipes,
    "recipeSource": rcp["source"],
    "sources": [
        ["심는 때 (농사로)", "https://www.nongsaro.go.kr/portal/ps/psb/psbl/workScheduleDtl.ps?menuId=PS00087&cntntsNo=30630&sKidofcomdtySeCode=VC"],
        ["밭 준비 (농사로)", "https://www.rda.go.kr/middlePopOpenPopNongsaroDBView.do?no=1511"],
        ["병해충 (제주특별자치도 자료)", "https://agri.jeju.go.kr/files/board/%EC%97%BD%EC%B1%84%EB%A5%98%28%EC%91%A5%EA%B0%93%29.pdf"]],
}
with open("data/crown-daisy.json", "w", encoding="utf-8", newline="\n") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
for x in data["pests"]:
    print(x["name"], "약제", len(x["drugs"]))
print("레시피", [r["name"] for r in recipes])
