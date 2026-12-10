---
name: writing-prd-documents
description: "분석 보고서·요구사항/개발방향 문서(md)·첨부 이미지(도식·UI 시안)·참고 사이트/GitHub 링크·요청문을 함께 받아, 요구 항목(RQ)을 FR·NFR 로 100% 추적하고 마이크로 에이전트 단위·UI/UX·스택·유사 시스템·패키징/릴리스까지 담은 PRD(docx/pdf)와 화면설계서(pptx/pdf)를 만든다. Use for '보고서·요구사항 기반 PRD', 'PRD 문서와 화면설계서', 'write a PRD document from these inputs'. 개발 착수용 PRD.md 는 drafting-dev-prd."
---

# writing-prd-documents — PRD 문서 + 화면설계서

Arguments: $ARGUMENTS
> 호스트가 `$ARGUMENTS` 를 치환하지 않으면 요청문에서 입력·옵션을 읽는다. 첨부 이미지는 대화의 이미지·경로·URL 모두 허용.

**산출물**: `<OUT>/<Brand>_<Phrase>_PRD.docx/.pdf` + `<Brand>_UI_Design.pptx/.pdf` (OUT = 작업 디렉토리 또는 `--out-dir`)
**절차**: 시작할 때 `references/prd.md` 를 읽고 그대로 따른다. 입력은 먼저 `scripts/prd_intake.py` 로 분류·보존하고 요구사항 문서에서 RQ 를 뽑는다 — 분석 보고서 없이 요구사항 md·이미지·링크만으로도 동작한다. 분석 보고서는 `writing-analysis-reports` 결과를 쓰면 조사 원문·검증 저장소를 재사용한다.

```text
/writing-prd-documents "9AI-Concepts-That-Put-You-Ahead-of-99%-in-2026" --github-user WisemanLim
/writing-prd-documents docs/requirements.md ui-mock.png https://github.com/langgenius/dify
/writing-prd-documents direction.md --links refs.txt --name GovScout
```

## 인수
| 인수 | 기본값 | 의미 |
|---|---|---|
| `--out-dir <dir>` | 작업 디렉토리 | 출력 폴더(`python3 $KIT/out_dir.py prd [--out-dir D]`). 요청문 속 특정 폴더(예: `Miscellaneous-Data`)는 예시 — 사용자가 명시하면 이 옵션으로 |
| `--template <docx>` | 작업 디렉토리의 최근 같은 유형 문서 | 형식 참고(출처에 넣지 않음) |
| `--no-pdf` · `--plan-only` · `--keep-assets` | false | PDF 생략 · 전사·조사 사양까지만 · 완료 후 자산 정리 생략 |
| 이 스킬 전용 | — | `--req` · `--report` · `--image` · `--url` · `--links urls.txt` · `--name` · `--github-user` · `--similar` · `--extra` · `--ui-pptx false` — `references/prd.md` 인수 표 |

`{ }` 는 첨부에서 **자동 추출**하는 값(제목·프로젝트명·문서명·범주), `[ ]` 는 첨부·요청문에서 **자동 도출**하는 세부 요구다. 사용자가 값을 주면 그 값이 우선. 추출 결과(제목·범주 수·항목 수·출력 경로)를 시작 시 한 줄로 알린다.

## 경로와 도구
- `KIT` = `SKILL_DIR/scripts`(docx 엔진·PDF 변환·GitHub/레지스트리/arXiv 검증·clone·트리·와이어프레임·pptx·산출물 검사, `references/kit.md`). 템플릿 `SKILL_DIR/templates/prd/` 를 자산 폴더로 복사해 채운 뒤 빌드한다.
- 준비: `bash $KIT/setup_env.sh <assets>`(venv: python-docx·python-pptx·matplotlib·pymupdf), `gh auth status`, LibreOffice(`soffice`).
- 화면설계서는 `templates/prd/ui/` → `<Brand>_UI_assets/`(빌더 `build_ui.py` 수정·재작성 금지), 완료 전 `check_ui_design.py <pptx> --pdf --render <dir>` PASS.

## 공통 규칙
- **출처·라이선스·참고 이미지 항상 명시** — 첨부 이미지 캡션 "원저작자 · 사용자 첨부 이미지, 분석 목적 인용", 저장소는 ★·SPDX 병기, 부록에 출처 총람.
- 형식 참고용 이전 문서는 출처에서 제외(`check_report.py --forbid "<이전 문서명>"`). 확인 못 한 사실 `[미확인]`, 실존 확인 안 된 저장소·논문은 쓰지 않는다(`verify_sources.py`·`gh_probe.py`).
- 완료 전 `check_report.py <docx> --pdf <pdf> --render <dir>` PASS + 렌더 쪽 육안 확인. 최종 보고: 경로·장/쪽 수·검증 수·핵심 판정 5줄.
- **완료 후 자산 정리**(게이트 전부 PASS 뒤, `--keep-assets` 면 생략): `python3 $KIT/prune_assets.py <assets>` — 재작업 최소 세트(코드·조사 원문·실측 JSON·원본 입력·requirements.txt·ASSETS.md)만 남긴다.
