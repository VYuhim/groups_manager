import uvicorn


def dev() -> None:
    uvicorn.run("app.main:app", reload=True)


def start() -> None:
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000)

