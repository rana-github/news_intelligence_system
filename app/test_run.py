import asyncio
import json

from app.main import analyze_news


def pretty_print(label, result):
    print(f"\n=== {label} ===")
    print(json.dumps({
        "signal": result["signal"].dict(),
        "prediction": result["prediction"].dict(),
        "decision": result["decision"]
    }, indent=2))


async def run_low_confidence_test():
    """
    LOW:
    - cold start
    - no analogs
    - expected: ~0.7–0.8
    """
    print("\n🧪 LOW CONFIDENCE TEST (cold start)")

    text = "Company announces minor UI update with no major impact"

    result = await analyze_news(text)
    pretty_print("LOW CONFIDENCE", result)

    return result


async def run_normal_confidence_test():
    """
    NORMAL:
    - moderate signal
    - no strong historical pattern
    - expected: ~0.75–0.85
    """
    print("\n🧪 NORMAL CONFIDENCE TEST")

    text = "Apple reports slightly better than expected quarterly earnings"

    result = await analyze_news(text)
    pretty_print("NORMAL CONFIDENCE", result)

    return result


async def run_high_confidence_test():
    """
    HIGH:
    - run twice to build memory
    - strong agreement
    - expected: ~0.9–0.95
    """
    print("\n🧪 HIGH CONFIDENCE TEST (memory-driven)")

    text = "Meta reports first-ever decline in daily active users"

    print("\n🔹 First run (build memory)")
    result1 = await analyze_news(text)

    print("\n🔹 Second run (memory + calibration)")
    result2 = await analyze_news(text)

    pretty_print("HIGH CONFIDENCE", result2)

    print("\nConfidence progression:",
          result1["prediction"].confidence,
          "→",
          result2["prediction"].confidence)

    return result2


async def main():
    print("\n🚀 STARTING FULL SYSTEM TEST")

    low = await run_low_confidence_test()
    normal = await run_normal_confidence_test()
    high = await run_high_confidence_test()

    print("\n📊 SUMMARY")
    print(f"LOW:    {low['prediction'].confidence}")
    print(f"NORMAL: {normal['prediction'].confidence}")
    print(f"HIGH:   {high['prediction'].confidence}")

    print("\n✅ Test completed")


if __name__ == "__main__":
    asyncio.run(main())