---
name: analyzing-repositories
description: "저장소·소스 코드를 구조 분석해 사람이 읽는 리뷰 보고서(REVIEW.md)를 쓴다 — 목적·디렉토리 구조·기술 스택·아키텍처·테스트·보안·문서·성숙도 8단계, 여러 저장소 비교(-O), PDF. Use for '소스 분석', '저장소 구조 분석', 'analyze this repo', 'compare these projects'."
---

# analyzing-repositories — 저장소 구조 분석

Arguments: $ARGUMENTS
> 호스트가 `$ARGUMENTS` 를 치환하지 않으면 요청문에서 대상 경로·옵션을 읽는다.

**산출물**: `REVIEW.md` — 목적·구조·기술 스택·아키텍처·테스트·보안·문서·성숙도 8단계 분석 (기본 위치: 작업 디렉토리의 `.review/`).
**절차**: 시작할 때 `references/structure.md` 를 읽고 그 절차·보고서 구조를 그대로 따른다. 대상·출력 경로를 한 줄로 알리고, 파일을 하나 끝낼 때마다 저장한다.

```text
/analyzing-repositories
/analyzing-repositories ./a ./b -O --pdf
```

## 공통 인수
| 인수 | 기본값 | 의미 |
|---|---|---|
| 위치 인수 | 작업 디렉토리 | 대상 경로(여러 개 가능) |
| `--out-dir <dir>` | `./.review` | 출력 폴더. 기본은 **작업 디렉토리의 `.review/`**, 대상이 작업 디렉토리가 아니면 `.review/<대상 폴더명>/` |
| `-O`, `--overall` | false | 여러 대상을 모아 종합 비교 문서를 추가 |
| `--pdf` | false | 산출 MD → PDF (`converting-to-pdf` 스킬의 `wise pdf`, 없으면 pandoc) |
| `--name <base>` | 스킬 기본 파일명 | 출력 파일·폴더 이름 |

## 공통 규칙
- 모든 주장은 실제로 읽은 파일 근거. 없으면 "확인 불가 — 파일 부재 / Not found". 추측·과장·마케팅 문구 금지.
- 결과는 한국어 우선, 가능하면 영어 병기. 기존 `.review/` 의 다른 결과는 보존하고 같은 이름 파일만 덮어쓴다.
- 같은 대상에 `.review/REVIEW.md`(analyzing-repositories 결과)가 있으면 그 인벤토리(트리·매니페스트·LICENSE·README)를 재사용하고 다시 탐색하지 않는다.
- reference 문서의 `<target>/.review/…` 경로·구 옵션(`--level`·`--only`·`--review-result`)은 위 인수 규칙으로 읽는다.
