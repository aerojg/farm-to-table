"""작물별 비료량(10㎡)을 data/*.json 의 ② 밭 준비에 넣는다. build_*.py 를 다시 돌린 뒤에 실행한다.
성분량(kg/10a)을 요소(N/0.46), 용성인비(P/0.2), 염화가리(K/0.6) 무게로 바꿔 반올림한 값이다."""
import json
CJ="충주시 농업기술센터"
def head(n,p,k,src,unit="한 철"): return f"작물별 비료량(10㎡, {unit}): 요소 {n}g, 용성인비 {p}g, 염화가리 {k}g ({src} 자료)"
HALF="용성인비는 모두 밑거름으로, 요소·염화가리는 절반만 밑거름으로 주고 나머지는 2~3번 나눠 웃거름으로 줍니다."
CARE="흙에 따라 다르니 적게 주고 상태를 보며 늘립니다."
NS="https://www.nongsaro.go.kr/portal/ps/psb/psbl/workScheduleDtl.ps?menuId=PS00087&cntntsNo="
CU=["비료량 (충주시 농업기술센터)","https://www.chungju.go.kr/cja/contents.do?key=986"]
T={
"lettuce":([head(435,300,215,CJ),HALF],CU),
"crown-daisy":([head(300,400,120,"농사로"),"밑거름: 요소 200g, 용성인비 400g, 염화가리 70g","웃거름 2번: 한 번에 요소 50g, 두 번째에는 염화가리 50g도 함께"],["비료량 (농사로)",NS+"30630"]),
"chicory":([head(320,150,200,CJ),HALF],CU),
"kale":([head(280,150,90,CJ+" 시설재배"),HALF],CU),
"chard":([head(330,550,180,"농사로"),"밑거름: 요소 150g, 용성인비 550g, 염화가리 80g","웃거름 2번: 한 번에 요소 90g, 염화가리 50g"],["비료량 (농사로)",NS+"30603"]),
"pea":([head(90,500,170,"농촌진흥청"),"모두 밑거름으로 줍니다."],None),
"carrot":([head(435,480,205,"농사로"),"밑거름: 요소 130g, 용성인비 480g, 염화가리 130g","웃거름 3번 (씨 뿌리고 20일부터 20일마다): 한 번에 요소 100g, 염화가리 25g"],["비료량 (농사로)",NS+"30605"]),
"green-onion":([head(540,330,230,CJ),HALF],CU),
"chive":([head(830,540,350,CJ,"한 해"),HALF],CU),
}
OLD="작물별 비료량: 확인 중"
for i,(lines,src) in T.items():
    f=f"data/{i}.json"; raw=open(f,encoding="utf-8").read(); d=json.loads(raw); hit=0
    for s in d["sections"]:
        for b in s["blocks"]:
            if b.get("type")=="list" and OLD in b["items"]:
                j=b["items"].index(OLD); b["items"][j:j+1]=lines+[CARE]; hit+=1
    assert hit==1 or lines[0] in json.dumps(d,ensure_ascii=False),i
    if src and src not in d["sources"]: d["sources"].append(src)
    open(f,"w",encoding="utf-8",newline="\n").write(json.dumps(d,ensure_ascii=False,indent=1)+("\n" if raw.endswith("\n") else ""))
