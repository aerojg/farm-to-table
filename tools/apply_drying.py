"""고추 햇볕 말리기의 '확인 중' 문장을 공식 자료로 채운다 (2026-12-30). apply_storage_check.py 다음에 실행한다."""
import json

OLD = "햇볕에 말리는 기준: 확인 중"
NEW = "햇볕이나 비닐하우스에서 말리면 오래 걸리고 썩을 위험이 큽니다. 되도록 건조기를 씁니다. (농사로 자료)"
SRC = ["노지 건고추 말리기 (농사로 영상)", "https://www.nongsaro.go.kr/portal/ps/psb/psby/vodPlay.ps?mvpNo=1720"]

path = "data/pepper.json"
raw = open(path, encoding="utf-8").read()
if NEW not in raw:
    assert raw.count(json.dumps(OLD, ensure_ascii=False)) == 1
    raw = raw.replace(json.dumps(OLD, ensure_ascii=False), json.dumps(NEW, ensure_ascii=False))
d = json.loads(raw)
d["checked"] = "2026-12-30"
if SRC[1] not in {u for _, u in d["sources"]}:
    d["sources"].append(SRC)
with open(path, "w", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps(d, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
