---
name: writing-analysis-reports
description: "첨부 이미지(인포그래픽·개념 도식)·파일(md 등)·사이트 URL 을 받아 패키지/개념마다 정의·소스 저장소·설치·사용법·동작 방식·성능·활용·확장 방안을 조사하고, 저장소·논문 실존 검증과 참조 구현 실행을 거친 40쪽+ 상세 분석 보고서(docx/pdf)를 만든다 — 스크립트 품질 게이트로 어느 에이전트에서나 같은 깊이. Use for '첨부 이미지 상세 분석 보고서', '이 도식의 기술들을 조사해 보고서로', 'deep research report from this infographic'."
---

# writing-analysis-reports — 첨부 자료 상세 분석 보고서

Arguments: $ARGUMENTS
> 호스트가 `$ARGUMENTS` 를 치환하지 않으면 요청문에서 입력·옵션을 읽는다. 첨부 이미지는 대화의 이미지·경로·URL 모두 허용.

**산출물**: `<OUT>/<제목>.docx/.pdf` + `<제목>_assets/` (OUT = 작업 디렉토리 또는 `--out-dir`)
**사전 단계(선택)**: `brief-analysis` 가 만든 `*-brief.md` 가 작업 디렉토리에 있으면 그 항목 인벤토리·권장 옵션을 출발점으로 쓴다.
**절차**: 시작할 때 `references/deep.md` 를 읽고 그대로 따른다. 결과(보고서 + `_assets/research`)는 `writing-prd-documents` 의 입력으로 그대로 쓴다.

```text
/writing-analysis-reports --title "OCR+PDF Extractors"            (도식 첨부)
/writing-analysis-reports notes.md https://example.com/tools --out-dir ./reports
```

## 인수
| 인수 | 기본값 | 의미 |
|---|---|---|
| `--out-dir <dir>` | 작업 디렉토리 | 출력 폴더(`python3 $KIT/out_dir.py deep [--out-dir D]`). 요청문 속 특정 폴더(예: `Miscellaneous-Data`)는 예시 — 사용자가 명시하면 이 옵션으로 |
| `--template <docx>` | 작업 디렉토리의 최근 같은 유형 문서 | 형식 참고(출처에 넣지 않음) |
| `--no-pdf` · `--plan-only` · `--keep-assets` | false | PDF 생략 · 전사·조사 사양까지만 · 완료 후 자산 정리 생략 |
| 이 스킬 전용 | — | `--title` · `--axes` · `--experiment`(실측 장) · `--no-sample` — `references/deep.md` 인수 표 |

`{ }` 는 첨부에서 **자동 추출**하는 값(제목·프로젝트명·문서명·범주), `[ ]` 는 첨부·요청문에서 **자동 도출**하는 세부 요구다. 사용자가 값을 주면 그 값이 우선. 추출 결과(제목·범주 수·항목 수·출력 경로)를 시작 시 한 줄로 알린다.

## 경로와 도구
- `KIT` = `SKILL_DIR/scripts`(docx 엔진·PDF 변환·GitHub/레지스트리/arXiv 검증·clone·트리·와이어프레임·pptx·산출물 검사, `references/kit.md`). 템플릿 `SKILL_DIR/templates/deep/` 를 자산 폴더로 복사해 채운 뒤 빌드한다.
- 준비: `bash $KIT/setup_env.sh <assets>`(venv: python-docx·python-pptx·matplotlib·pymupdf), `gh auth status`, LibreOffice(`soffice`).

## 품질 게이트 (반드시)
- 시작 시 `호스트 능력: 서브에이전트 O/X · 웹 검색 O/X · 셸 O/X → 병렬|순차 모드` 한 줄 보고(규약 `references/host-compat.md`). 서브에이전트가 없으면 조사 단위를 하나씩 쓰고 단위마다 게이트.
- 템플릿(`_SPEC.md`)은 **복사해 채운다 — 요약·압축 금지**. 조사 전 **사전 웹 확인**(1차 출처 URL 3건+). 웹 도구가 없으면 `curl`·`gh api`.
- `scripts/check_research.py --assets <A> --stage spec` → 단위마다 `--unit rN_x.md` → `--stage research` → `--stage final` → `check_report.py … --min-pages 40 --min-tables 50`. **PASS 전에는 다음 단계로 가지 않는다.** 근거가 없어 못 채운 FAIL 은 지어내지 말고 사유와 함께 보고.

## 공통 규칙
- **출처·라이선스·참고 이미지 항상 명시** — 첨부 이미지 캡션 "원저작자 · 사용자 첨부 이미지, 분석 목적 인용", 저장소는 ★·SPDX 병기, 부록에 출처 총람.
- 형식 참고용 이전 문서는 출처에서 제외(`check_report.py --forbid "<이전 문서명>"`). 확인 못 한 사실 `[미확인]`, 실존 확인 안 된 저장소·논문은 쓰지 않는다(`verify_sources.py`·`gh_probe.py`).
- 완료 전 `check_report.py <docx> --pdf <pdf> --render <dir>` PASS + 렌더 쪽 육안 확인. 최종 보고: 경로·장/쪽 수·검증 수·핵심 판정 5줄.
- **완료 후 자산 정리**(게이트 전부 PASS 뒤, `--keep-assets` 면 생략): `python3 $KIT/prune_assets.py <assets>` — 재작업 최소 세트(코드·조사 원문·실측 JSON·원본 입력·requirements.txt·ASSETS.md)만 남긴다.
