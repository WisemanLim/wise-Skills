---
name: converting-to-pdf
description: "Markdown(Mermaid 다이어그램 포함)·docx·pptx 를 PDF 로 변환한다 — md 는 Mermaid → PNG 렌더 후 pandoc + xelatex(한글 Noto Sans CJK KR), docx/pptx 는 LibreOffice. 툴체인 점검·설치 안내 포함. Use when the user asks to convert a document to PDF, 'PDF 변환', 'md to pdf', 'docx to pdf'."
---

# converting-to-pdf — 문서 → PDF 변환

Arguments: $ARGUMENTS
> 호스트가 `$ARGUMENTS` 를 치환하지 않으면 요청문에서 대상 경로·옵션을 읽는다.

실행: `SKILL_DIR/scripts/wise <작업> …` (`SKILL_DIR` = 이 SKILL.md 폴더). 터미널에 `wise` 가 링크돼 있으면 그대로 `wise …`.
원본 스크립트: `scripts/convert2pdf.sh`, `scripts/docx2pdf.sh` — 옵션 전체는 `wise help pdf` 또는 `references/pdf.md`.

```bash
wise pdf REPORT.md -C                                                  # Markdown → REPORT.pdf (중간 산출물 삭제)
wise pdf "A+B.docx"                                                    # docx/pptx → 같은 이름 PDF
```

## 규칙
- 처음이면 `wise doctor` 로 pandoc·xelatex·mmdc·soffice 를 점검하고, 없으면 `references/pdf.md` 의 설치 안내를 따른다(설치는 사용자 확인 후).
- 결과 PDF 는 입력 파일 옆에 같은 이름으로 생긴다. 종료 코드: 0 성공 · 1 인수 오류 · 2 의존성 누락 · 3 변환 실패.
- 일반 PDF 편집(병합·분할·양식)은 Anthropic `pdf` 스킬이 더 적합하다.
- 출력·결과물은 지정이 없으면 작업 디렉토리(또는 입력 옆)에 만든다. 출력·오류는 그대로 인용하고 종료 코드를 보고한다.
