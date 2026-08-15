from fastapi import FastAPI, Query
import httpx
from datetime import datetime

app = FastAPI(
    title="The Old Time Machine API",
    description="Wayback Machine과 연동되는 시간여행 타임머신 JSON API",
    version="1.0.0"
)

@app.get("/api/time-travel")
async def get_time_travel_metadata(
    url: str = Query(..., description="조회할 대상 웹사이트 주소 (예: http://example.com)"),
    timestamp: str = Query("20000714150608", description="타임스탬프 (YYYYMMDDHHMMSS)")
):
    # 1. Wayback Machine 공식 가용성 JSON API URL 구성
    wayback_api_url = f"https://archive.org/wayback/available?url={url}&timestamp={timestamp}"
    
    wayback_json = {}
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(wayback_api_url, headers={"User-Agent": "TheOldTimeMachine-API/1.0"})
            if response.status_code == 200:
                wayback_json = response.json()
        except Exception as e:
            wayback_json = {"error": f"Wayback API 통신 실패: {str(e)}"}

    # 2. 사용자 정의 시간여행 타임머신 메타데이터 및 링크 구조 생성
    response_data = {
        "success": True,
        "gateway": "timetravel.theoldtimemachine.co.kr",
        "query": {
            "target_url": url,
            "timestamp": timestamp
        },
        "generated_links": {
            "viewer_url": f"https://timetravel.theoldtimemachine.co.kr/web/{timestamp}/{url}",
            "save_api_url": f"https://timetravel.theoldtimemachine.co.kr/web/save/timesdates/{url}"
        },
        "wayback_metadata": wayback_json,
        "server_time": datetime.utcnow().isoformat() + "Z"
    }

    return response_data

@app.get("/")
def root():
    return {
        "service": "The Old Time Machine Python API Gateway",
        "usage_example": "/api/time-travel?url=http://example.com&timestamp=20000714150608"
    }