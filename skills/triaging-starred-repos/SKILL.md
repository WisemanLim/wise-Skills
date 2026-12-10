---
name: triaging-starred-repos
description: "GitHub 스타 목록(pub-star-classifier MD) 전체를 카테고리·랭크 버킷으로 나눠 저장소마다 구조·상용화·가이드 문서를 일괄 생성한다 — 이전 목록과 비교한 신규분만 증분 분석, mass/deep/hybrid 깊이, 병렬 clone. Use for '스타 목록 일괄 분석', 'analyze all my starred repos'."
---

# triaging-starred-repos — 스타 목록 일괄 분석

Arguments: $ARGUMENTS
> 호스트가 `$ARGUMENTS` 를 치환하지 않으면 요청문에서 대상 경로·옵션을 읽는다.

**산출물**: `<out>/<카테고리>/<랭크 버킷>/<slug>_REVIEW.md` (+ `_REVIEW-InDepth.md` · `_Guide4Junior.md` · `_IMP-Guide.md`) + 종합 요약 (기본 위치: 작업 디렉토리의 `.review/`).
**절차**: 시작할 때 `references/bulk-stars.md` 를 읽고 그 절차·보고서 구조를 그대로 따른다. 대상·출력 경로를 한 줄로 알리고, 파일을 하나 끝낼 때마다 저장한다.

```text
/triaging-starred-repos stars-20261014.md
/triaging-starred-repos stars-new.md --previous stars-old.md --depth hybrid
```

## 공통 인수
| 인수 | 기본값 | 의미 |
|---|---|---|
| 위치 인수 | 작업 디렉토리 | 대상 경로(여러 개 가능) |
| `--out-dir <dir>` | `./.review` | 출력 폴더. 기본은 **작업 디렉토리의 `.review/`**, 대상이 작업 디렉토리가 아니면 `.review/<대상 폴더명>/` |
| `-O`, `--overall` | false | 여러 대상을 모아 종합 비교 문서를 추가 |
| `--pdf` | false | 산출 MD → PDF (`converting-to-pdf` 스킬의 `wise pdf`, 없으면 pandoc) |
| `--name <base>` | 스킬 기본 파일명 | 출력 파일·폴더 이름 |
| `--previous` · `--level 1-3` · `--depth mass\|deep\|hybrid` · `--deep-top-per-cat` · `--bucket-thresholds` · `--workers` · `--force` · `--no-summary` · `--dry-run` | references/bulk-stars.md | 일괄 실행 |

## 공통 규칙
- 모든 주장은 실제로 읽은 파일 근거. 없으면 "확인 불가 — 파일 부재 / Not found". 추측·과장·마케팅 문구 금지.
- 결과는 한국어 우선, 가능하면 영어 병기. 기존 `.review/` 의 다른 결과는 보존하고 같은 이름 파일만 덮어쓴다.
- 같은 대상에 `.review/REVIEW.md`(analyzing-repositories 결과)가 있으면 그 인벤토리(트리·매니페스트·LICENSE·README)를 재사용하고 다시 탐색하지 않는다.
- reference 문서의 `<target>/.review/…` 경로·구 옵션(`--level`·`--only`·`--review-result`)은 위 인수 규칙으로 읽는다.
