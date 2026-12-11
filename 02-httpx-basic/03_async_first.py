import asyncio
import httpx


async def main():
    async with httpx.AsyncClient(timeout=10.0) as client: #with 로 사용된 리소스는 이 영역 안에서만 유효하다는 문법. 영역을 벗어나면 잡고있던 리소스를 풀어준다.
        response = await client.get(
            "https://api.open-meteo.com/v1/forecast",
            params={"latitude": 37.5665, "longitude": 126.9780,
                    "current": "temperature_2m"},
        )
    print("상태 코드:", response.status_code)
    print("현재 기온:", response.json()["current"]["temperature_2m"])


asyncio.run(main())
# 비동기로 진행하려면 함수를 먼저 만들고 해당 함수를 비동기 영역으로 만들어 주어야 합니다.
# 그 안에서 실제로 호출이 일어나는 영역에 await를 써준다.
# 연결되어 있던 상태에서 프로그램이 죽으면 with 가 없으면 그대로 잡은채 남아있는다. 