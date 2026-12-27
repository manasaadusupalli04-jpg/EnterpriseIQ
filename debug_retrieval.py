import asyncio
from backend.services.retrieval_service import retrieval_service


async def main():
    results = await retrieval_service.retrieve(
        "What are the security requirements for employees working remotely?",
        top_k=8,
        max_per_source=3,
    )

    for index, item in enumerate(results, start=1):
        print(f"\n--- RESULT {index} ---")
        print("SOURCE:", item["metadata"].get("source"))
        print("DISTANCE:", item["distance"])
        print("CONTENT:")
        print(item["document"])


if __name__ == "__main__":
    asyncio.run(main())
