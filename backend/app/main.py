from fastapi import FastAPI

app = FastAPI(title="ShopAssist 消费者自助客服")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ready"}
