import asyncio

from app.main import analyze_news


async def main():
    result = await analyze_news(
        "Meta reports first-ever decline in daily active users"
    )

    print("\n=== RESULT ===")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())