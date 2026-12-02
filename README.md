# api_fastapi_simple_template

A starter template for building REST APIs with [FastAPI](https://fastapi.tiangolo.com/) and MongoDB (via [ODMantic](https://art049.github.io/odmantic/)), with a VS Code dev container, a pytest suite, and GitHub Actions deployment to Azure App Service.

It is meant to be cloned and extended: the `servers` resource shows the full layered pattern end to end (filtering, sorting, paging, field selection), and the `compositions` resource shows a lightweight mock endpoint you can stub out before a backend exists.

## Design

### Layered architecture

The code is split into an **API layer** that deals with HTTP and a **services layer** that deals with data. Each layer has its own models, and a mapper converts between them.

```
HTTP request
   │
   ▼
src/main.py                    FastAPI app; creates the MongoDB engine at startup (lifespan)
src/api/routes.py              Aggregates every controller's router
src/api/controllers/*.py       Route handlers (one APIRouter per resource)
   │   Depends(...)
   ├──► src/api/factories/     Build repositories and mappers from the app's engine
   ├──► src/api/query.py       Parse and validate q / sort_by / fields
   ▼
src/services/repositories/*.py Data access (ODMantic AIOEngine → MongoDB)
src/services/models/*.py       Persistence models (odmantic.Model)
   │
   ▼
src/api/mappers/*.py           Persistence model → API response model
src/api/models/*.py            Response/request schemas (pydantic.BaseModel)
   │
   ▼
HTTP response (validated against response_model; errors use the Error model)
```

| Path | Responsibility |
| --- | --- |
| [src/main.py](src/main.py) | Creates the app, opens one MongoDB client for the app's lifetime, and registers routers and error handlers. |
| [src/config.py](src/config.py) | Settings read from environment variables (`MONGODB_URI`, `MONGODB_DATABASE`). |
| [src/api/controllers/](src/api/controllers/) | Route definitions. Each module owns an `APIRouter` with its own prefix, tags and documented error responses. |
| [src/api/factories/](src/api/factories/) | Provider functions for FastAPI's `Depends()`. `get_engine` is the single seam tests override to swap the database. |
| [src/api/query.py](src/api/query.py) | Parses the collection query parameters defined in `api.yaml`, including an allow-list of MongoDB operators. |
| [src/api/errors.py](src/api/errors.py) | Returns every error, including validation errors and 404/405, in the `Error` shape from `api.yaml`. |
| [src/api/mappers/](src/api/mappers/) | Translate database records into the public API shape. |
| [src/api/models/](src/api/models/) | Pydantic schemas that define the public contract. |
| [src/services/repositories/](src/services/repositories/) | Database queries. The only code that talks to MongoDB. |
| [src/services/models/](src/services/models/) | ODMantic document models that mirror what's stored in MongoDB. |
| [src/utils/dataprep/](src/utils/dataprep/) | A script that seeds the configured database with sample data. |
| [tests/](tests/) | Unit and API tests that run against an in-memory MongoDB mock. |
| [api.yaml](api.yaml) | OpenAPI 3.0 spec written up front (design-first) that describes the contract. |

### Polymorphic models

The API models use an inheritance chain, `BaseVacRecord → Asset → Server → PhysicalServer | VirtualServer`, and each concrete model fixes its `type` as a `Literal`. `GET /servers` returns a list of `ServerResponse`, a union discriminated on `type`, so the OpenAPI docs show each item as `oneOf` with a discriminator, matching `api.yaml`.

In MongoDB, every server lives in one `servers` collection as a single `ServerRecord`, with `type` telling them apart. ODMantic doesn't support model inheritance, and one collection means sorting and paging work across both kinds of server in one query. The mapper enforces each type's required fields. It logs and skips records it can't map, so one bad document doesn't break the whole list.

### Querying collections

`GET /servers` implements the parameters defined in [api.yaml](api.yaml):

| Parameter | Example | Notes |
| --- | --- | --- |
| `q` | `{"vCPUs": {"$gte": 4}}` | URL-encoded JSON in MongoDB query syntax. Only comparison, logical, `$regex`, `$exists`, `$elemMatch`, `$all` and `$size` operators are allowed. Server-side code such as `$where` or `$function` is rejected, as is querying `_id`. `"Date('2020-01-01')"` becomes a UTC datetime. |
| `sort_by` | `+fgid,-fqdn` | Every field needs a `+` (ascending) or `-` (descending) prefix. Results always end with an `_id` sort, so paging is stable. |
| `fields` | `id,fqdn` | Returns only the listed fields. |
| `offset`, `limit` | `0`, `50` | `limit` must be between 1 and 500. |

Invalid parameters return `400` with an `Error` body.

## Benefits

- **Separation of concerns.** Controllers don't know about MongoDB and repositories don't know about HTTP. You can change the storage engine or the API's shape without touching the other side.
- **A stable public contract.** Because API models are separate from database models, internal fields never leak into responses by accident, and the database schema can change without breaking clients.
- **Testable by design.** The database engine is injected through `Depends(get_engine)`, so tests run the real app against an in-memory mock with one `app.dependency_overrides` line. No database server is needed.
- **Consistent errors.** Every failure, from a bad query string to an unknown route, returns the same documented `Error` shape.
- **Safe by default.** Client-supplied queries pass through an operator allow-list, so the flexible `q` parameter can't run server-side JavaScript.
- **Easy to grow.** Every resource is its own `APIRouter` module, so a new resource means adding files, not editing a large `main.py`.
- **Async from end to end.** FastAPI, ODMantic and Motor are all async, so I/O-bound requests don't block the worker.
- **Free, accurate documentation.** FastAPI generates Swagger UI (`/docs`) and ReDoc (`/redoc`) from the type hints and `response_model` declarations.
- **Reproducible environments.** The dev container pins Python 3.13 and runs MongoDB alongside the app, and `pip-compile` locks every transitive dependency.
- **Deployment gated on tests.** GitHub Actions runs the test suite on every pull request and push, and deploys to Azure App Service only when the tests pass on `main`.

## Getting Started

Complete these steps to set up the development environment.

- Open the VS Code command palette (`Ctrl+Shift+P` / `Cmd+Shift+P`)
- Select `Dev Containers: Reopen in Container`. This builds the app container, starts a MongoDB container next to it, and installs `requirements-dev.txt`.
- Close the terminal when prompted
- Seed the database with sample data: `python -m src.utils.dataprep.dbprep`
- Start the dev server: `uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload`. You can also press **F5** to use the `Python: FastAPI` debug configuration.

Browse to `http://localhost:8000/docs` to view the Swagger documentation.

### Configuration

| Variable | Default | Dev container value |
| --- | --- | --- |
| `MONGODB_URI` | `mongodb://localhost:27017` | `mongodb://mongo:27017` |
| `MONGODB_DATABASE` | `fastapi-template` | `fastapi-template` |

In Azure, set these as App Service application settings.

## Testing

```sh
pytest
```

The tests don't need MongoDB. [tests/conftest.py](tests/conftest.py) overrides `get_engine` with an ODMantic engine backed by [mongomock-motor](https://github.com/michaelkryukov/mongomock_motor), seeds it with sample servers, and gives each test a `TestClient`.

| File | Covers |
| --- | --- |
| [tests/test_servers_api.py](tests/test_servers_api.py) | `GET /servers` end to end: filtering, sorting, paging, field selection and error responses |
| [tests/test_server_repository.py](tests/test_server_repository.py) | Repository queries (async tests) |
| [tests/test_server_mapper.py](tests/test_server_mapper.py) | Record → API model mapping, including bad records |
| [tests/test_query.py](tests/test_query.py) | Parsing `q`, `sort_by` and `fields`, including rejected operators |
| [tests/test_compositions_api.py](tests/test_compositions_api.py) | The mock composition endpoints |
| [tests/test_config.py](tests/test_config.py) | Settings defaults and environment overrides |

mongomock doesn't support sessions, which `engine.save` uses. Seed test data with `tests.helpers.insert` instead.

## Adding a new resource

1. **Persistence model**: add an `odmantic.Model` in `src/services/models/`.
2. **Repository**: add a class that takes an `AIOEngine` in `src/services/repositories/`.
3. **API model**: add the pydantic request/response schemas in `src/api/models/`.
4. **Mapper**: convert records to API models in `src/api/mappers/`.
5. **Factory**: add `get_<thing>_repository(engine = Depends(get_engine))` and `get_<thing>_mapper` in `src/api/factories/`.
6. **Controller**: create an `APIRouter` in `src/api/controllers/` and inject the factories with `Depends()`.
7. **Register**: add `router.include_router(<module>.router)` in [src/api/routes.py](src/api/routes.py).
8. **Contract**: update [api.yaml](api.yaml) so the design-first spec stays in step.
9. **Tests**: add API tests that use the `client` fixture, plus unit tests for the mapper and repository.

## Dependency management

| File | Contents |
| --- | --- |
| [requirements.in](requirements.in) → `requirements.txt` | What the app needs at runtime. This is what Azure installs. |
| [requirements-dev.in](requirements-dev.in) → `requirements-dev.txt` | Everything in `requirements.txt` plus test tools. Used by the dev container and CI. |

```sh
pip-compile requirements.in --resolver=backtracking
pip-compile requirements-dev.in --resolver=backtracking --strip-extras
pip-sync requirements-dev.txt
```

See [pip_compile.md](pip_compile.md) for details.

## Deployment

[.github/workflows/main_jagerlab-test-api.yml](.github/workflows/main_jagerlab-test-api.yml) runs `pytest` on every pull request and push to `main`. On `main`, when the tests pass, it packages the app and deploys it to the Azure Web App using OpenID Connect (no publish profile secret). Use `gunicorn` with the uvicorn worker class as the App Service startup command, for example:

```sh
gunicorn -w 2 -k uvicorn.workers.UvicornWorker src.main:app
```

The workflow's `python-version` only affects the GitHub runner. The Web App's own runtime must also be Python 3.13:

```sh
az webapp config set --resource-group <resource-group> --name jagerlab-test-api --linux-fx-version "PYTHON|3.13"
```

## Known gaps

- **Authentication isn't implemented.** `api.yaml` declares an `Authorization` API-key header and documents 401/403 responses, but no endpoint checks it yet.
- **`compositions` returns mock data**, and it isn't described in `api.yaml`.
- **The `/template/api/v1` base path** from `api.yaml` isn't applied. The commented-out `servers=` option in `main.py` only changes the docs, not the routes. To serve under that path, set `root_path` behind a proxy or add a `prefix` to the root router.
- **Dates:** `build_date` is stored as a string, so `q` filters that use `Date(...)` only work on fields stored as real dates.
- **Motor is deprecated.** MongoDB now recommends PyMongo's built-in async API instead of Motor, but ODMantic 1.1 still uses Motor. Watch ODMantic's releases, or replace it if it doesn't move off Motor.
