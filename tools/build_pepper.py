# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""data/pepper.json(고추)을 만든다. 저장소 맨 위에서: python tools/build_pepper.py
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

def drugs(pattern):
    """품목명 가나다순. 값은 받은 그대로, 같은 값은 한 번만 담는다. 상표명은 담지 않는다."""
    out = {}
    for x in psis["작물"]["고추"]["고추"]["항목"]:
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
    return {"name": name, "look": look, "first": first, "drugs": drugs(pattern) if pattern else []}

def photo(r):
    return (r.get("ATT_FILE_NO_MK") or r.get("ATT_FILE_NO_MAIN") or "").replace("http://", "https://", 1)

PICK = ["고추 장떡", "고추김치", "겨자 오이고추소박이", "고추잡채", "꽈리고추 닭강정"]

def recipes():
    rows = {r["RCP_NM"]: r for r in rcp["rows"] if r["RCP_NM"] in PICK}
    return [{"name": n, "photo": photo(rows[n]), "parts": rows[n].get("RCP_PARTS_DTLS", ""),
             "steps": [rows[n][f"MANUAL{i:02d}"].strip() for i in range(1, 21) if rows[n].get(f"MANUAL{i:02d}", "").strip()]}
            for n in PICK]

SECTIONS = [
    {"title": "① 언제 심나요 (중부지방)", "blocks": [
        p("중부지방: 5월 상순에 모종을 심습니다. 마지막 서리가 지난 뒤 맑은 날에 심습니다."),
        p("모종은 사서 심는 것을 권합니다. 직접 기르려면 2월부터 따뜻한 시설이 필요합니다.")]},
    {"title": "② 밭 준비: 심기 2~3주 전", "blocks": [
        items("2~3주 전: 10㎡(약 3평)에 퇴비 30kg, 석회 2kg, 붕사 20g을 넣고 갑니다.",
              "두둑 만들기 7일 전: 화학비료를 넣습니다.",
              "작물별 밑거름 성분량(10㎡): 질소 115g, 인산 113g, 칼리 90g (비료 무게가 아니라 성분 무게)")]},
    {"title": "③ 심기", "blocks": [
        items("심기 전날 모종에 물을 충분히 줍니다.",
              "한 줄 심기: 줄 사이 100~120cm, 포기 사이 30cm",
              "두 줄 심기: 두둑 간격 150cm, 포기 사이 40cm",
              "두둑 높이는 20cm쯤으로 합니다.",
              "모종이 자라던 흙 높이만큼 심습니다."),
        {"type": "img", "src": "assets/drawings/planting-pepper.svg", "alt": "고추 모종 심기와 지주 그림", "caption": "설명 그림 (AI 작성)"}]},
    {"title": "④ 돌보기 (생육 관리)", "blocks": [
        p("지주: 120~150cm 지주를 세우고, 가지가 두세 번 갈라진 높이에서 끈으로 묶습니다."),
        p("물: 비가 없으면 3일에 한 번, 1㎡에 30ℓ쯤 줍니다. (75cm 두둑 한 줄 기준)"),
        p("장마철에는 물이 고이지 않게 고랑을 터 줍니다."),
        p("웃거름: 심고 25~30일 뒤에 한 번, 그 뒤 30일 간격으로 두 번 더 줍니다.")]},
    {"title": "⑤ 수확", "blocks": [
        items("풋고추: 꽃 핀 뒤 25일쯤 땁니다. ('녹광' 품종 기준)",
              "붉은 고추: 꽃 핀 뒤 45일쯤, 7월 하순부터 7~10일마다 땁니다.",
              "진한 붉은색이 되고 겉에 주름이 생기면 딸 때입니다.",
              "80% 넘게 붉어진 것은 바로 땁니다."),
        {"type": "fold", "title": "수확 후 말리기", "blocks": [
            items("덜 붉은 고추는 그늘에 2~3일 둔 뒤 말립니다.",
                  "건조기: 65℃에서 6시간 이상, 이어서 55℃에서 36시간",
                  "이렇게 말리면 세균이 99% 넘게 줄고 색이 잘 남습니다.",
                  "햇볕에 말리는 기준: 확인 중")]}]},
    {"title": "⑥ 병해충", "blocks": [{"type": "pests"}]},
    {"title": "⑦ 먹기", "blocks": [
        p("흔히 먹는 법: 날로 장에 찍어 먹기, 조림, 장아찌, 전, 잡채, 튀김"),
        p("주요 영양소: 확인 중"),
        p("손질: 맨손으로 썰면 손이 따가울 수 있습니다. 씨와 흰 부분을 긁어내면 덜 맵습니다."),
        p("보관: 마른 고추는 0℃, 고춧가루는 10℃, 습도 69% 미만"),
        {"type": "recipes"}]}]

PESTS = [
    pest("역병", "^역병$", "어린 모는 땅 닿는 줄기가 검게 잘록해집니다. 자란 뒤에는 줄기가 썩으며 포기째 말라 죽습니다. 장마철에 많습니다.",
         "물이 잘 빠지게 두둑을 높이고, 흙이 튀지 않게 덮고, 병든 포기는 바로 뽑습니다."),
    pest("탄저병", "^탄저병$", "열매에 둥근 무늬가 생겨 움푹 들어가고, 검은 알갱이나 주황색 가루 덩어리가 보입니다. 6월부터 생기고 8~9월에 급히 늘어납니다.",
         "병든 열매는 바로 따서 치우고, 두둑을 높이고 골을 덮어 흙이 튀지 않게 합니다. 비가림 재배도 좋습니다."),
    pest("풋마름병", "^풋마름병$", "낮에 시들고 밤에 살아나기를 되풀이하다 잎이 푸른 채 말라 죽습니다. 덥고 습한 장마철에 많습니다.",
         "가지과가 아닌 작물과 3~4년 돌려짓고, 아픈 포기는 바로 뽑고, 덜 썩은 퇴비를 쓰지 않습니다."),
    pest("바이러스병", None, "잎과 열매가 쭈글쭈글해지고 잎이 누렇게 변합니다. 총채벌레와 진딧물이 옮깁니다.",
         "병에 강한 품종을 심고, 아픈 포기는 바로 뽑고, 총채벌레와 진딧물을 살핍니다."),
    pest("담배나방", "^담배나방$", "애벌레가 고추 속으로 들어가 파먹어, 고추가 썩거나 떨어집니다. 6월 중하순, 8월, 9월 상순에 많습니다.", "확인 중"),
    pest("총채벌레", "총채벌레", "아주 작은 벌레가 꽃과 새순의 즙을 빱니다. 열매가 비틀리거나 겉에 갈색·회색 자국이 남습니다.",
         "꽃과 잎 뒷면을 자주 살피고, 끈끈이 리본을 답니다."),
    pest("진딧물", "진딧물", "새순과 잎 뒷면에 떼 지어 붙어 잎이 오그라듭니다. 검은 그을음이 생기기도 합니다.",
         "자주 살펴 일찍 찾습니다. 천적(진디벌, 진디혹파리, 무당벌레)을 이용할 수 있습니다.")]

data = {"id": "pepper", "name": "고추", "checked": "2026-12-30",
        "timing": [{"region": "중부", "method": "모종", "task": "plant", "start": "05-01", "end": "05-10"}],
        "careItems": ["물 주기", "거름 주기", "풀 뽑기", "지주 세우기·묶기", "바닥 덮기", "날씨 피해", "자란 모습", "그 밖"],
        "methods": [{"key": "모종", "label": "모종으로 시작"}],
        "sections": SECTIONS, "pests": PESTS,
        "drugSource": {"name": psis["출처"], "date": psis["받은날"]},
        "recipes": recipes(), "recipeSource": rcp["source"],
        "sources": [
            ["심는 때 (농촌진흥청)", "https://www.rda.go.kr/middlePopOpenPopNongsaroDBView.do?no=1266"],
            ["심기·거름·붉은 고추 수확 (농사로)", "https://www.nongsaro.go.kr/portal/ps/psb/psby/vodPlay.ps?mvpNo=1720"],
            ["물 주기 (농사로)", "https://nongsaro.go.kr/portal/oneclick/htmlfile/A0108010101/A010801010103.html"],
            ["풋고추 수확 때 (농촌진흥청)", "https://m.korea.kr/briefing/pressReleaseView.do?newsId=156581219"],
            ["병해충 (농촌진흥청)", "https://www.rda.go.kr/middlePopOpenPopNongsaroDBView.do?no=1185"],
            ["말리기 (농사로)", "https://www.nongsaro.go.kr/portal/ps/psb/psby/vodPlay.ps?mvpNo=1750"],
            ["말린 고추 보관 (농촌진흥청)", "https://www.rda.go.kr/middlePopOpenPopNongsaroDBView.do?no=1587"],
            ["손질 (농촌진흥청)", "https://www.rda.go.kr/webzine/2026/08/3_4.html"],
            ["먹는 법 (농식품올바로)", "https://koreanfood.rda.go.kr/kfi/foodMonth/view?fd_se=286&menu_tab=0&fd_snn=92"]]}
with open("data/pepper.json", "w", encoding="utf-8", newline="\n") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
print(", ".join(f'{x["name"]} {len(x["drugs"])}' for x in PESTS), "/ 레시피", len(data["recipes"]))
