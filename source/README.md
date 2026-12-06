# FLYING JAPAN | 난바 짐보관 제휴 제안 편집 원본

- proposal/index.html · 한국어·일본어 13장 제안서 · 3쪽 4단계 개요, 4–7쪽 단계별 상세
- proposal/brief.html · 한국어·일본어 한 장 영업 소개
- proposal/custom.css · 화면 시안과 문서 스타일
- proposal/demo.js · 채널 추가와 트립 회차 선택·예약·특전 시연
- proposal/img · 고객정보 없는 기존 화면 발췌와 가상 제휴 이미지
- 표지·본문 삽화 제작 기준 · 공식 키트 v2.1 (2026-12-06), 헤이세이 대각선 표지 모듈과 야마야 8쪽 본문 인물 기준
- core · 공식 제안서 키트 v2.0의 CSS, JS, 글꼴, 로고
- tools · 공식 키트 검사, 렌더링, 빌드

ZIP을 푼 뒤 proposal/index.html이나 proposal/brief.html을 브라우저에서 엽니다. 상단에서 한국어와 일본어를 전환할 수 있습니다. 문안을 편집할 때는 같은 요소의 k와 j 내용을 함께 갱신하고 core 파일은 유지합니다.

    python3 tools/check.py proposal/index.html
    python3 tools/check.py proposal/brief.html
    python3 tools/render.py proposal/index.html out --langs=ko,ja --sheet
    python3 tools/render.py proposal/brief.html out-brief --langs=ko,ja --sheet

PDF는 공식 렌더러 또는 브라우저 인쇄로 출력합니다. 공식 엔진 출처와 운영 검수 조건은 함께 전달된 합격표를 참고하세요.
