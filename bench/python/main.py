from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse

app = FastAPI()


@app.get("/", response_class=PlainTextResponse)
async def hello():
    return "Hello, World!"


@app.get("/users/{user_id}")
async def user(user_id: int):
    if user_id != 42:
        raise HTTPException(404)
    return {"id": user_id, "name": "Ada"}
