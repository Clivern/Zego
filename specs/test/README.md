# API Specs

Each `.feature` file describes how one area of the Zego app must behave. An agent runs them against a live server with real HTTP requests and reports what passed.

| File | Area |
| --- | --- |
| `public.feature` | Health, readiness and metrics |
| `options.feature` | `GET /api/v1/options`: rows of the options table, sorted, and the error shape |
| `frontend.feature` | The built frontend at `/`: the blank page, client routes, assets, and path safety |
| `security.feature` | Headers every response carries, and how unknown API routes answer |

## Running

Start the server with `make run` (it builds nothing; run `make web-build` first for the frontend specs). Then give the agent the server URL and the files to run:

> Run specs/test/options.feature against http://localhost:8000.

No API key is needed. Every route here is public.

## Steps

- `the user GETs <path>`: a request with no credentials.
- `the response is <code>`: the HTTP status.
- `the body is <json>`: the JSON body equals this value.
- `the body has <key>`: the JSON body has this key.
- `the header <name> is <value>`: a response header has this value.
- `the body contains "<text>"`: the response text contains this text.

## Errors

Errors answer with `{"errorMessage": "..."}`. Unknown `/api/v1/` routes answer `{"errorMessage": "Not Found"}`. Invalid requests answer 400 with `{"errorMessage": <the first problem's message>}`.
