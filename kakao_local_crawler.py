import requests
import pandas as pd
import time
import os
from dotenv import load_dotenv

def main():
    # .env 파일에서 환경 변수를 최신 상태로 불러옵니다.
    load_dotenv(override=True)
    REST_API_KEY = os.environ.get("KAKAO_REST_API_KEY")

    if not REST_API_KEY or "여기에_본인의_API_키" in REST_API_KEY:
        print("❌ 에러: 카카오 REST API 키가 올바르게 설정되지 않았습니다. .env 파일을 확인해주세요.")
        return

    headers = {
        "Authorization": f"KakaoAK {REST_API_KEY}"
    }

    print("=" * 60)
    print("📍 카카오 로컬 API 장소 크롤러")
    print("=" * 60)
    
    # 사용자로부터 검색할 키워드들을 입력으로 받습니다.
    user_input = input("검색할 키워드를 띄어쓰기로 구분하여 입력해 주세요 (예: 바레 요가 필라테스) : ")
    
    # 띄어쓰기 기준으로 쪼개어 리스트로 만듭니다.
    keywords = [kw.strip() for kw in user_input.split() if kw.strip()]
    
    if not keywords:
        print("⚠️ 키워드가 입력되지 않아 프로그램을 종료합니다.")
        return

    print(f"\n입력하신 키워드 '{keywords}' 를 바탕으로 서울시 25개 구 데이터 수집을 시작합니다...\n")

    # 서울시 25개 구 이름 리스트
    seoul_gu_list = [
        "강남구", "강동구", "강북구", "강서구", "관악구", "광진구", "구로구", "금천구", 
        "노원구", "도봉구", "동대문구", "동작구", "마포구", "서대문구", "서초구", "성동구", 
        "성북구", "송파구", "양천구", "영등포구", "용산구", "은평구", "종로구", "중구", "중랑구"
    ]

    all_results = []

    for gu in seoul_gu_list:
        for keyword in keywords:
            query = f"서울 {gu} {keyword}"
            page = 1
            is_end = False
            
            # 카카오 API는 최대 45페이지까지만 검색을 허용합니다
            while not is_end and page <= 45:
                url = f"https://dapi.kakao.com/v2/local/search/keyword.json?query={query}&page={page}&size=15"
                response = requests.get(url, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    documents = data.get("documents", [])
                    
                    for doc in documents:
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
                    
                    # 실시간으로 어느 구, 어떤 키워드에서 몇 개의 데이터가 모였는지 표시합니다
                    # \r 문자는 줄바꿈 없이 같은 줄 맨 앞으로 돌아가게 해서 화면을 덮어쓰도록 합니다
                    print(f"\r⏳ 진행 중... [ {gu} | {keyword} ] - 현재까지 수집된 총 결과: {len(all_results)}개", end="")
                    
                    is_end = data.get("meta", {}).get("is_end", True)
                    page += 1
                    time.sleep(0.2) # API Rate Limit 회피용
                else:
                    print(f"❌ API 호출 에러 발생: {response.status_code} - 쿼리: {query}, 페이지: {page}")
                    # 혹시 인증 에러(401)라면 안내 문구를 출력하고 바로 멈춥니다!
                    if response.status_code == 401:
                        print("⚠️ 인증 에러가 발생했습니다. .env 파일의 API 키가 정확한지 확인해 주세요.")
                        return
                    break

    print(f"\n✅ 수집된 원본 데이터 수: {len(all_results)}개")

    # 수집한 데이터를 pandas 데이터프레임으로 변환
    df = pd.DataFrame(all_results)

    if not df.empty:
        # 상호명과 지번주소 기준으로 중복 데이터를 제거
        df_unique = df.drop_duplicates(subset=["상호명", "지번주소"], keep="first")
        
        # 키워드 이름들을 묶어서 결과 저장 파일 이름을 동적으로 생성합니다.
        # 여러 키워드를 입력한 경우 (예: '바레_요가_필라테스')
        filename_keywords = "_".join(keywords)
        output_file = f"seoul_{filename_keywords}_list.csv"
        
        # CSV 파일로 저장
        df_unique.to_csv(output_file, index=False, encoding="utf-8-sig")
        
        print(f"🎉 중복 제거를 마쳤습니다! 총 {len(df_unique)}개의 데이터가 '{output_file}' 파일에 저장되었습니다.")
    else:
        print("데이터가 검색되지 않았습니다. 다른 키워드로 다시 시도해 보세요.")

if __name__ == "__main__":
    main()
