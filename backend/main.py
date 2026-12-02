from fastapi import FastAPI

app = FastAPI(title="BudgetAI")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}