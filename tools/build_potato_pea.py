# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""data/potato.json(감자)과 data/pea.json(완두콩)을 만든다. 저장소 맨 위에서: python tools/build_potato_pea.py
글은 작물화면_감자_완두콩_v7, 약제와 레시피는 tools/out 의 받은 원자료를 고치지 않고 골라 담는다.
감자 보관 온도는 문서의 4~8℃ 대신 농촌진흥청 웹진(2026년 10월)의 3~4℃를 쓴다(2026-12-25 마초 확인)."""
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
    for x in next(iter(psis["작물"][crop].values()))["항목"]:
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

def photo(r):
    return (r.get("ATT_FILE_NO_MK") or r.get("ATT_FILE_NO_MAIN") or "").replace("http://", "https://", 1)

def recipes(crop, first):
    # 문서에 적힌 요리, 요리 이름에 작물 이름이 든 것, 재료에 든 것 순서. 최대 5건.
    named = sorted((r for r in rcp["rows"] if crop in r["RCP_NM"]), key=lambda r: r["RCP_NM"])
    used = sorted((r for r in rcp["rows"] if r not in named and crop in r.get("RCP_PARTS_DTLS", "")), key=lambda r: r["RCP_NM"])
    return [{"name": r["RCP_NM"], "photo": photo(r), "parts": r.get("RCP_PARTS_DTLS", ""),
             "steps": [r[f"MANUAL{i:02d}"].strip() for i in range(1, 21) if r.get(f"MANUAL{i:02d}", "").strip()]}
            for r in sorted(named + used, key=lambda r: first.index(r["RCP_NM"]) if r["RCP_NM"] in first else len(first))[:5]]

def eat(name, how, basis, main, more, after):
    return {"title": "⑦ 먹기", "blocks": [
        p("흔히 먹는 법: " + how),
        {"type": "table", "caption": f"주요 영양소 (먹는 부분 100g, {basis} 기준)", "head": ["성분", name], "rows": main},
        {"type": "fold", "title": "다른 영양소", "blocks": [{"type": "table", "head": ["성분", name], "rows": more}]},
        p("출처: 농촌진흥청 「국가표준식품성분 DB 10.4」")] + after + [{"type": "recipes"}]}

def crop(cid, name, key, method, start, end, pic, sections, pests, recipe_name, first, sources):
    data = {"id": cid, "name": name, "checked": "2026-12-25",
            "timing": [{"region": "중부", "method": method, "task": "plant", "start": start, "end": end}],
            "careItems": ["물 주기", "거름 주기", "풀 뽑기", "솎아내기", "바닥 덮기", "날씨 피해", "자란 모습", "그 밖"],
            "methods": [{"key": method, "label": key}]}
    if pic:
        data["photo"] = pic
    data.update({"sections": sections, "pests": pests,
                 "drugSource": {"name": psis["출처"], "date": psis["받은날"]},
                 "recipes": recipes(recipe_name, first), "recipeSource": rcp["source"], "sources": sources})
    with open(f"data/{cid}.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(name, ", ".join(f'{x["name"]} {len(x["drugs"])}' for x in pests), "/ 레시피", [r["name"] for r in data["recipes"]])

# 감자
G = img("assets/photos/potato.jpg", "수확한 감자", "사진: 한국농수산식품유통공사(2018), 공공누리 제1유형")
crop("potato", "감자", "씨감자로 시작", "씨감자", "03-11", "04-10", G, [
    {"title": "① 언제 심나요 (중부지방)", "blocks": [
        p("중부지방: 3월 중순~4월 상순에 심습니다."),
        p("남부지방: 3월 상순~중순에 심습니다."),
        p("심기 20~35일 전부터 그늘에서 싹을 틔웁니다.")]},
    {"title": "② 밭 준비", "blocks": [
        items("밭 갈기 전 10㎡(약 3평)에 퇴비 15~20kg",
              "석회는 필요한지 확인 중",
              "작물별 비료량(10㎡): 요소 220g, 용성인비 440g, 염화칼리 220g (농촌진흥청 자료)"),
        p("두둑 모양은 상추와 다릅니다. ③ 심기의 그림을 보세요.")]},
    {"title": "③ 심기", "blocks": [
        items("눈이 2개 이상 들어가게 30~50g으로 자릅니다.", "자르는 칼은 끓는 물에 소독합니다.",
              "이랑 간격 70~80cm, 감자 사이 20~25cm", "흙을 8~12cm 덮습니다."),
        img("assets/drawings/planting-potato.svg", "감자 자르기와 심기 그림", "설명 그림 (AI 작성)")]},
    {"title": "④ 돌보기 (생육 관리)", "blocks": [
        p("싹이 올라올 때와 꽃 필 때 물을 충분히 줍니다."),
        p("비닐을 덮지 않았다면 싹이 10cm일 때와 그 10~15일 뒤에 흙을 북돋웁니다.")]},
    {"title": "⑤ 수확", "blocks": [items("심고 90~100일, 잎줄기가 누렇게 마를 때 캡니다.", "장마 전 맑은 날에 캐서 잘 말립니다."), G]},
    {"title": "⑥ 병해충", "blocks": [
        {"type": "pests"},
        img("assets/photos/potato-ladybird.jpg", "큰28점박이무당벌레와 갉아 먹은 잎",
            "큰28점박이무당벌레와 갉아 먹은 잎. 사진: 국립생태원(2025), 공공누리 제1유형")]},
    eat("감자 (수미)", "쪄먹기, 조림, 볶음, 국, 감자전", "찐 것",
        [["열량", "75kcal"], ["식이섬유", "1.4g"], ["칼슘", "6mg"], ["칼륨", "318mg"], ["비타민 K", "0μg"]],
        [["철", "0.42mg"], ["베타카로틴", "0μg"], ["엽산", "23μg"]],
        [p("보관: 햇빛이 들지 않고 바람이 잘 통하는 그늘에 둡니다. 적정 온도 3~4℃ (농촌진흥청)"),
         p("주의: 싹은 눈까지 말끔히 도려내고, 초록색으로 변한 부분도 도려냅니다.")])],
    [pest("감자", "역병", "^역병$", "아래 잎에 누렇거나 짙은 초록 점이 생겨 갈색·검은색으로 변합니다. 서늘하고 습한 날이 이어질 때 생깁니다.", "넓게 심어 바람이 통하게 하고, 흙을 북돋우고, 병든 포기는 빨리 뽑습니다."),
     pest("감자", "풋마름병", "^풋마름병$", "낮에 시들고 밤에 살아나기를 며칠 되풀이하다 말라 죽습니다.", "병 없는 씨감자를 쓰고, 물이 잘 빠지게 하고, 4~5년 돌려짓기를 합니다."),
     pest("감자", "큰28점박이무당벌레", "이십팔점박이", "잎살을 먹어 잎맥만 남고 구멍이 생깁니다.", UNKNOWN),
     pest("감자", "진딧물", "진딧물", "잎이 오그라들거나 말립니다. 바이러스를 옮깁니다.", "싹이 틀 때 망을 씌우고, 주변 잡초를 뽑습니다.")],
    "감자", ["감자미역국", "곤약 감자조림"],
    [["심는 때와 비료 (농촌진흥청)", "https://www.rda.go.kr/middlePopOpenPopNongsaroDBView.do?no=1153"],
     ["물 주기와 북주기 (농촌진흥청)", "https://www.rda.go.kr/webzine/2021/03/sub4-2.html"],
     ["보관 (농촌진흥청)", "https://www.rda.go.kr/webzine/2026/10/3_4.html"],
     ["싹과 초록 부분 주의 (식품의약품안전처)", "https://www.mfds.go.kr/brd/m_511/view.do?seq=2912"],
     ["병해충 (농사로)", "https://www.nongsaro.go.kr/portal/ps/psb/psby/vodPlay.ps?mvpNo=1570"]])

# 완두콩 (수확 사진은 직접 촬영해 넣는다)
crop("pea", "완두콩", "씨앗으로 시작", "씨", "03-11", "03-31", None, [
    {"title": "① 언제 심나요 (중부지방)", "blocks": [p("중부지방: 3월 중순~말에 밭에 바로 씨를 뿌립니다.")]},
    {"title": "② 밭 준비: 씨뿌리기 15일 전", "blocks": [
        items("10㎡(약 3평)에 퇴비 15kg, 석회 1.5kg (석회는 꼭 넣기)", "작물별 비료량: 확인 중")]},
    {"title": "③ 심기", "blocks": [items("이랑 80~90cm에 두 줄, 포기 사이 15~20cm", "한곳에 2~4알, 흙 3~4cm 덮기", "싹이 나면 2포기만 남깁니다.")]},
    {"title": "④ 돌보기 (생육 관리)", "blocks": [p("물이 잘 빠지게 합니다."), p("2m 지주와 그물망을 세웁니다."), p("물 주는 간격: 확인 중")]},
    {"title": "⑤ 수확", "blocks": [items("꽃 핀 뒤 25~30일에 땁니다.", "푸른 알로 먹을 때는 꼬투리 색이 변하기 전에 땁니다.")]},
    {"title": "⑥ 병해충", "blocks": [{"type": "pests"}]},
    eat("완두콩", "완두콩밥, 삶아 먹기", "생것",
        [["열량", "115kcal"], ["식이섬유", "8.4g"], ["칼슘", "36mg"], ["칼륨", "356mg"], ["비타민 K", "3μg"]],
        [["철", "2.08mg"], ["베타카로틴", "383μg"], ["엽산", "79μg"]],
        [p("손질·보관: 확인 중")])],
    [pest("완두콩", "흰가루병", "흰가루병", "잎에 흰 곰팡이가 작게 생기다가 밀가루를 뿌린 듯 퍼집니다. (같은 병균의 황기 자료 기준)", "빽빽하지 않게 심어 바람이 통하게 하고, 병든 잎을 치웁니다."),
     pest("완두콩", "완두바구미", "완두바구미", "꽃 필 때 생깁니다. 모양 설명은 확인 중", UNKNOWN)],
    "완두", ["완두콩 스프", "고기완두조림"],
    [["재배 (농촌진흥청)", "https://www.rda.go.kr/webzine/2021/04/sub4-2.html"],
     ["흰가루병 (농사로, 황기 자료)", "https://www.nongsaro.go.kr/portal/ps/pss/pssa/sicknsSearchDtl.ps?menuId=PS00202&sicknsCode=D00002429"],
     ["완두바구미 시기 (제주특별자치도 자료)", "https://agri.jeju.go.kr/files/board/%EC%8B%9D%EB%9F%89%EC%9E%91%EB%AC%BC%28%EC%99%84%EB%91%90%EC%BD%A9%29.pdf"]])
