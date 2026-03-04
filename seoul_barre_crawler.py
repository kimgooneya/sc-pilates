import requests
import pandas as pd
import time
import os
from dotenv import load_dotenv

# .env 파일에서 환경 변수 불러오기
load_dotenv()

# 환경 변수에서 카카오 REST API 키 가져오기
# 터미널에서 실행 전에 아래 명령어 입력 (예: export KAKAO_REST_API_KEY="자신의_API_키")
# 또는 .env 파일을 사용하거나 Jupyter Notebook 내에서 os.environ["KAKAO_REST_API_KEY"] = "자신의_API_키" 형태로 미리 정의하세요.
REST_API_KEY = os.environ.get("KAKAO_REST_API_KEY", "본인의_카카오_REST_API_키를_여기에_입력하세요")

# 서울시 25개 구 리스트
seoul_gu_list = [
    "강남구", "강동구", "강북구", "강서구", "관악구", "광진구", "구로구", "금천구", 
    "노원구", "도봉구", "동대문구", "동작구", "마포구", "서대문구", "서초구", "성동구", 
    "성북구", "송파구", "양천구", "영등포구", "용산구", "은평구", "종로구", "중구", "중랑구"
]

keywords = ["바레", "바레스튜디오"] # 누락 방지를 위한 키워드 교차 검색
all_results = []

headers = {
    "Authorization": f"KakaoAK {REST_API_KEY}"
}

print("데이터 수집을 시작합니다...")

for gu in seoul_gu_list:
    for keyword in keywords:
        query = f"서울 {gu} {keyword}"
        page = 1
        is_end = False
        
        # 카카오 API는 최대 45페이지까지만 허용합니다
        while not is_end and page <= 45:
            url = f"https://dapi.kakao.com/v2/local/search/keyword.json?query={query}&page={page}&size=15"
            response = requests.get(url, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                documents = data.get("documents", [])
                
                for doc in documents:
                    # 핵심 데이터만 추출
                    place_info = {
                        "상호명": doc.get("place_name"),
                        "카테고리": doc.get("category_name"),
                        "도로명주소": doc.get("road_address_name"),
                        "지번주소": doc.get("address_name"),
                        "연락처": doc.get("phone"),
                        "카카오맵URL": doc.get("place_url"),
                        "검색구": gu,
                        "검색키워드": keyword
                    }
                    all_results.append(place_info)
                
                # 마지막 페이지인지 확인
                is_end = data.get("meta", {}).get("is_end", True)
                page += 1
                time.sleep(0.2) # API 호출 제한(Rate Limit) 방지
            else:
                print(f"API 호출 에러 발생: {response.status_code} - 쿼리: {query}, 페이지: {page}")
                break

# 중복 데이터 제거 (상호명과 지번주소 기준 - 도로명주소가 없는 경우 대비)
df = pd.DataFrame(all_results)
if not df.empty:
    # 도로명 주소가 없는 경우가 있을 수 있으니 지번주소도 함께 고려하여 중복 제거
    df_unique = df.drop_duplicates(subset=["상호명", "지번주소"], keep="first")

    # CSV 파일로 저장 (한글 깨짐 방지 utf-8-sig)
    df_unique.to_csv("seoul_barre_list.csv", index=False, encoding="utf-8-sig")
    print(f"수집 완료! 총 {len(df_unique)}개의 업체 데이터가 seoul_barre_list.csv로 저장되었습니다.")
else:
    print("수집된 데이터가 없습니다. API 키와 네트워크 상태를 확인해주세요.")
