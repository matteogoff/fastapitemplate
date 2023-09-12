# api_fastapi_simple_template
Repository for FastApi 


## Getting Started

Complete these steps to setup the development environment.

- Open the VS Code command Palette (`cmd + shift + p`)
- Select `Dev Containers: Reopen in Container` (this will download all necessary tools needed to run server)
- Close the Terminal when prompted
- In the integrated VS Code `Terminal` tab, run `uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload` to start the dev server.

To review endpoint implementation you can submit a `GET` request to `localhost:8000/docs` to view swagger documentation.