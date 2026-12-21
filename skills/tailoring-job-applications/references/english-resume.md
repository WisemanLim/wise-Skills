# 영문 이력서·경력기술서·커버레터 가이드 (기준 버전)

**영문판이 기준(master)이다.** 영문 `content.en.json` 을 먼저 완성하고, 한글판은 같은 사실·수치·키워드를 옮겨 `content.ko.json` 으로 만든다(수치·날짜·회사명이 두 판에서 다르면 안 된다). 한글 문장을 직역하지 않는다 — 영문 구조를 한국어 관행에 맞게 풀어 쓴다.
출처: 로이스 김(@loiskim01) 영어 레주메 문장부호편 #1(brunch.co.kr/@loiskim01/681), #2(…/685) + 영문 레주메 관행.

## 1. 문장부호 (빌더 `--lang en` 이 `punctuation_issues` 로 자동 점검)
| # | 규칙 | ✗ | ✓ |
|---|---|---|---|
| 1 | 가운뎃점(·) 금지 — and·쉼표·슬래시 | Planning·Operations | Planning and Operations |
| 2 | 기간에 물결표(~) 금지 (영어 `~`는 "약") | 2022~2023 | 2022–2023 |
| 3 | 기간은 en dash(–). 하이픈(-)도 허용(감점 없음). 커뮤니케이션·편집·마케팅 직군이면 en dash 가 가점 | 2022 ~ 2023 | 2022–2023 · Mar 2020–Present |
| 4 | 하이픈(-)은 복합어에만 | | cross-functional team · data-driven |
| 5 | em dash(—)는 삽입·강조 문장에만, 기간에 쓰지 않음. 앞뒤 공백 없음 | found it — my bag | found it—my bag |
| 6 | 날짜에 한국식 마침표 금지 → 월 약어 또는 숫자/슬래시 | 2022.03. – 2023.12. | Mar 2022 – Dec 2023 · 03/2022–12/2023 |
| 7 | 괄호 앞 한 칸 띄움(한국어는 붙임) | Google(Seoul) | Google (Seoul) |
| 8 | 영문 입력 상태에서 작성 — 전각 `（）， ：「」` 와 스마트 따옴표 혼입 금지 | （APAC） | (APAC) |
| 9 | 한 문서 안에서 날짜 형식·대시 종류를 하나로 통일 | Mar 2022 / 04-2023 | Mar 2022 / Apr 2023 |

> 날짜 범위의 공백은 두 글에서 표기가 다르다(#1: 대시 앞뒤 무공백 `2022–2023`, #2: 월 이름이 있으면 `Mar 2022 – Dec 2023`). 규칙: **숫자만이면 붙이고, 월 이름이 있으면 띄운다.**

## 2. 구조·문체 (영문 레주메 관행)
- **분량**: 이력서 1쪽(경력 10년+ 2쪽 이내). 경력기술서는 별도 문서로 분리.
- **순서**: Headline → Summary → Core Competencies → Experience(역순) → Projects → Skills → Education → Certifications. 사진·생년월일·성별·가족·희망연봉은 넣지 않는다(미국·유럽 지원 시 차별 요소). 국가가 다르면 사용자에게 확인한다.
- **불릿**: 한 직무당 3~6개, 각 불릿 1~2줄. **과거 직무는 과거형 동사로, 현재 직무는 현재형**으로 시작한다(Led, Designed, Reduced). 주어(I)·관사 남용 생략, 마침표는 전 문서 통일(권장: 생략).
- **성과 공식**: `Accomplished [X], as measured by [Y], by doing [Z]` — 결과 → 수치 → 방법. 예: `Cut payment-incident recovery time from 6 hours to 20 minutes by redesigning retry and alerting`.
- **약한 표현 금지**: responsible for, worked on, helped with, various, passionate, hard-working → 책임 동사(Owned, Shipped, Migrated).
- **약어**: 첫 등장은 풀어 쓰고 괄호로 약어(`Service Level Objective (SLO)`); 공고에 쓰인 철자·약어를 그대로 쓴다(ATS 매칭).
- **ATS**: 표·다단·이미지 텍스트·머리글/바닥글에 핵심 정보 넣지 않기(빌더의 표는 경력 요약·학력 등 보조용). 섹션 제목은 표준어(Experience, Education, Skills).
- **철자**: 지원 국가에 맞춰 US/UK 철자 하나로 통일(`organize`/`organise`).
- **직함·회사명**: 공식 영문명 사용(한국 직급은 대응 직함으로: 대리→Associate/Engineer, 팀장→Team Lead; 근거 없으면 `[확인 필요]`).
- **한국 고유 항목**: 병역·고교·한국식 자격은 지원국에 의미가 있을 때만(`Korean Engineer Information Processing`처럼 설명을 붙임).
- **고유명사 표기**: 회사·학교는 영문 공식명, 한글 병기 불필요.

## 3. 영문판 작업 절차 (SKILL.md 2단계 보강)
1. 공고·기본 서류에서 사실을 추출 → **영문 content.en.json** 작성(규칙 1~7 + 위 §1·§2 적용).
2. `build_career_docs.py content.en.json --lang en --out <OUT>` → `punctuation_issues` 가 빌 때까지 수정 → `sentences_without_numbers` 확인.
3. 영문 최종본에서 사실·수치·키워드를 그대로 옮겨 **content.ko.json** 작성 → 기본 `--lang ko` 로 빌드(한글 관행: 경어체 `~합니다`·`~했습니다` 통일, 가운뎃점 허용).
4. 두 판의 수치·날짜·회사명 일치를 검토리포트에 표로 남긴다.
5. Word·PDF 로 변환한 뒤 줄바꿈·서식이 깨지지 않았는지 확인한다(PDF 에서 텍스트 복사해 대시·괄호가 그대로인지도 본다).

## 4. 제출 전 체크리스트
- [ ] 모든 날짜 형식 동일, 기간 구분은 en dash(또는 일관된 하이픈), `~`·`·` 없음
- [ ] 괄호 앞 공백, 전각 기호 없음(`punctuation_issues` = [])
- [ ] 불릿이 동사로 시작, 성과마다 수치 또는 `[예시]`
- [ ] 공고 키워드 3개가 공고와 같은 철자로 문장 속에 존재
- [ ] 이력서 1쪽(또는 2쪽 이내), 연락처·링크 정상, 파일명 `Name_Company_Resume.pdf` 형식
