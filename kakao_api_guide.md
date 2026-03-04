# 카카오 API 가이드: 로컬 REST API vs 카카오맵 JS SDK

본 문서는 파이썬을 이용한 장소 데이터 검색 및 수집(크롤링) 작업 시, 어떤 카카오 API를 사용해야 하는지에 대한 가이드를 제공하기 위해 작성되었습니다.

## 1. 개요: 현재 코드에 적용된 API

현재 작성되어 있는 `kakao_local_crawler.ipynb` 코드는 시각적인 지도를 화면에 그리는 것이 아니라, 특정 키워드("서울 강남구 바레" 등)로 검색된 장소들의 텍스트 데이터(상호명, 주소, 연락처 등)만 순수하게 추출하여 엑셀(CSV) 형식으로 저장하는 용도입니다. 

따라서 프론트엔드용 SDK(JavaScript API)가 아닌 **백엔드/스크립트용 로컬 REST API**를 사용하는 것이 올바른 구조입니다.

---

## 2. API 종류 비교

수집 목적에 따라 카카오에서 제공하는 두 가지 서비스의 용도가 완전히 다릅니다.

### A. 카카오 로컬 API (REST API)
*   **주요 목적:** 데이터(텍스트 정보) 추출 및 수집
*   **사용 환경:** Python, Node.js, Java 등 백엔드 및 스크립트 환경
*   **필요 키 (Key):** **REST API 키**
*   **동작 방식:** HTTP 요청(Request)을 보내고, 화면 시각화 없이 순수한 데이터(JSON 형식)만 반환받습니다.
*   **가이드 문서:** [로컬 API - 키워드로 장소 검색하기](https://developers.kakao.com/docs/latest/ko/local/dev-guide#search-by-keyword)

### B. 카카오맵 API (JavaScript SDK / Android / iOS)
*   **주요 목적:** 웹페이지나 앱 화면에 시각적인 '지도 그림'을 띄우고 조작(마커 표시, 클릭 이벤트 등)
*   **사용 환경:** HTML, JavaScript 등 프론트엔드 환경
*   **필요 키 (Key):** **JavaScript 키**
*   **동작 방식:** 브라우저 환경에서 동작하며, 화면 상에 시각적인 지도를 렌더링합니다. (파이썬 스크립트에서는 지도를 그릴 수 없어 사용할 수 없습니다.)
*   **가이드 문서:** [카카오맵 API 웹 가이드](https://apis.map.kakao.com/web/guide/)

---

## 3. 에러 발생 원인 및 해결 방법

`.env` 파일 설정 누락으로 인해 발생했던 에러 및 해결 방법입니다.

*   **에러 메시지:** `UnicodeEncodeError: 'latin-1' codec can't encode characters in position ...`
*   **발생 원인:** 파이썬 `requests` 라이브러리가 API로 통신할 때, 헤더(`Authorization`)에 한글이 포함되면 인코딩 규칙(`latin-1`)을 위반하여 에러가 발생합니다. 즉, `.env` 파일 내에 `KAKAO_REST_API_KEY="여기에_본인의_API_키를_입력하세요"` 와 같이 테스트용 한글 문구가 그대로 남아있어 발생했습니다.
*   **해결 순서:**
    1.  [카카오 디벨로퍼스(Kakao Developers)](https://developers.kakao.com/)에 접속 및 로그인합니다.
    2.  '내 애플리케이션 > 앱 설정 > 요약 정보' 메뉴로 이동합니다.
    3.  앱 키 항목 중 **REST API 키** (영문/숫자 조합)를 복사합니다.
    4.  프로젝트의 `.env` 파일을 열고, 복사한 키 값을 `KAKAO_REST_API_KEY` 변수에 큰따옴표 형식 없이 (또는 큰따옴표 안에 영문만) 정확히 입력하고 저장합니다.
        *   올바른 예시: `KAKAO_REST_API_KEY="abcde12345fghij67890"`
    5.  주피터 노트북 코드를 다시 실행합니다.
