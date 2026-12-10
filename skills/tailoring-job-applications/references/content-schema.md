# content.json 스키마

```json
{
  "applicant": {"name": "홍길동", "email": "…", "phone": "…", "links": ["github.com/…", "blog…"]},
  "target": {"company": "예시테크", "role": "백엔드 엔지니어", "jd_url": "https://…"},
  "headline": "결제 장애 복구 시간을 6시간에서 20분으로 줄인 백엔드 엔지니어",
  "summary": "첫 문장(규칙 1) + 2~3문장 경력 요약 — 키워드 자연 포함",
  "keywords": ["MSA", "대용량 트래픽", "관측성"],
  "competencies": [{"name": "분산 시스템 설계", "desc": "Kafka 이벤트 처리로 … (숫자 포함)"}],
  "experience": [
    {"company": "A사", "role": "백엔드 리드", "period": "2022.03 – 현재", "summary": "한 줄 책임 범위",
     "achievements": ["성과 문장(숫자 포함)", "…"]}
  ],
  "projects": [
    {"company": "A사", "name": "정산 배치 재설계", "period": "2023.01 – 2023.06", "role": "설계·구현 리드(팀 4명)",
     "stack": ["Java", "Spring Batch"], "problem": "과제/문제", "actions": ["수행 1", "수행 2"], "results": ["배치 4시간 → 35분"]}
  ],
  "education": [{"school": "…", "degree": "…", "period": "…"}],
  "certifications": ["정보처리기사 (2016)"],
  "skills": {"Backend": ["Java", "Spring"], "Infra": ["Kubernetes", "AWS"]},
  "cover_letter": [{"heading": "공고 문항 또는 지원 동기", "body": "문단1\n\n문단2"}]
}
```

- `projects[].company` 가 `experience[].company` 와 같으면 경력기술서에서 그 회사 아래에, 아니면 '주요 프로젝트'에 배치된다.
- `results` 는 문자열 또는 배열. 숫자 없는 성과는 빌드 출력 `sentences_without_numbers` 에 잡힌다.
- `[예시]`·`[확인 필요: …]` 표시는 그대로 문서에 찍힌다 — 사용자 확인 후 지우고 다시 빌드한다.
