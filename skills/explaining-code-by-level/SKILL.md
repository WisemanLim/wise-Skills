---
name: explaining-code-by-level
description: "코드 전체를 읽는 사람 수준(R0 비전공자 ~ R4 아키텍트)에 맞춰 파일·블록·라인 단위로 해설하는 교육·인수인계용 코드 리뷰 문서를 만든다(CODE-REVIEW-LvN/). 범위 지정(--include·--exclude·--entry-only·--max-files). Use for '코드 해설', '라인 단위 리뷰', '비전공자도 이해하게 설명', 'explain this codebase'. PR 결함 리뷰는 /code-review 등 공식 기능을 쓴다."
---

# explaining-code-by-level — 독자 수준별 코드 해설

Arguments: $ARGUMENTS
> 호스트가 `$ARGUMENTS` 를 치환하지 않으면 요청문에서 대상 경로·옵션을 읽는다.

**산출물**: `CODE-REVIEW-Lv<n>/` — INDEX.md · 디렉토리 Abstract · 파일별 라인/블록 해설 (기본 위치: 작업 디렉토리의 `.review/`).
**절차**: 시작할 때 `references/code.md` 를 읽고 그 절차·보고서 구조를 그대로 따른다. 대상·출력 경로를 한 줄로 알리고, 파일을 하나 끝낼 때마다 저장한다.

```text
/explaining-code-by-level ./src --reader 0
/explaining-code-by-level ./app --reader 3 --entry-only
```

## 공통 인수
| 인수 | 기본값 | 의미 |
|---|---|---|
| 위치 인수 | 작업 디렉토리 | 대상 경로(여러 개 가능) |
| `--out-dir <dir>` | `./.review` | 출력 폴더. 기본은 **작업 디렉토리의 `.review/`**, 대상이 작업 디렉토리가 아니면 `.review/<대상 폴더명>/` |
| `-O`, `--overall` | false | 여러 대상을 모아 종합 비교 문서를 추가 |
| `--pdf` | false | 산출 MD → PDF (`converting-to-pdf` 스킬의 `wise pdf`, 없으면 pandoc) |
| `--name <base>` | 스킬 기본 파일명 | 출력 파일·폴더 이름 |
| `--reader <0-4>` | `2` | 독자 수준 R0(비전공)~R4(아키텍트) |
| `--include` · `--exclude` · `--max-files` · `--max-lines-per-file` · `--entry-only` | references 참조 | 범위 |

## 공통 규칙
- 모든 주장은 실제로 읽은 파일 근거. 없으면 "확인 불가 — 파일 부재 / Not found". 추측·과장·마케팅 문구 금지.
- 결과는 한국어 우선, 가능하면 영어 병기. 기존 `.review/` 의 다른 결과는 보존하고 같은 이름 파일만 덮어쓴다.
- 같은 대상에 `.review/REVIEW.md`(analyzing-repositories 결과)가 있으면 그 인벤토리(트리·매니페스트·LICENSE·README)를 재사용하고 다시 탐색하지 않는다.
- reference 문서의 `<target>/.review/…` 경로·구 옵션(`--level`·`--only`·`--review-result`)은 위 인수 규칙으로 읽는다.
