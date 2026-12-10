---
name: writing-onboarding-guides
description: "저장소를 처음 맡는 주니어 개발자용 온보딩 가이드와 구현·확장 방법 가이드를 한·영 병기로 쓴다(GUIDE4Junior.md · GUIDE4ImpMethod.md) — 환경 준비·실행·구조 투어·주요 흐름·기능 추가 절차·주의점. Use for '주니어 가이드', '온보딩 문서', '인수인계 가이드', 'onboarding guide for this repo'."
---

# writing-onboarding-guides — 온보딩·구현 가이드

Arguments: $ARGUMENTS
> 호스트가 `$ARGUMENTS` 를 치환하지 않으면 요청문에서 대상 경로·옵션을 읽는다.

**산출물**: `GUIDE4Junior.md` · `GUIDE4ImpMethod.md` — 한·영 병기 주니어 온보딩 가이드 · 구현(확장) 가이드 (기본 위치: 작업 디렉토리의 `.review/`).
**절차**: 시작할 때 `references/guide.md` 를 읽고 그 절차·보고서 구조를 그대로 따른다. 대상·출력 경로를 한 줄로 알리고, 파일을 하나 끝낼 때마다 저장한다.

```text
/writing-onboarding-guides
/writing-onboarding-guides ./proj --pdf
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
