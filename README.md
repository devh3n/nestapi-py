# NestAPI Python Client

[![PyPI](https://img.shields.io/pypi/v/nestapi-py)](https://pypi.org/project/nestapi-py/)
[![Python Version](https://img.shields.io/pypi/pyversions/nestapi-py)](https://pypi.org/project/nestapi-py/)
[![CI](https://github.com/devh3n/nestapi-py/actions/workflows/ci.yml/badge.svg)](https://github.com/devh3n/nestapi-py/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/devh3n/nestapi-py/blob/main/LICENSE)

A small, fully dynamic sync and async Python client for the [NestAPI](https://nestapi.ir/api-usage) web services.

The library contains no service names: any method you call becomes a route. New services work the moment they go live, and removed ones need no code change.

## Features

- **Dynamic routing:** `api.ip_info()` calls `ip-info` with no per-service classes or models
- **Sync and async:** `NestApi` and `AsyncNestApi` share the same routing, parameters and errors
- **Keyword or dict parameters**, with validation left to the server
- **Bearer authentication** with immutable API-key switching
- **Immutable version switching** through `version()` or `with_version()`
- **Read-only responses** with dot-path access and `res["key"]` lookups
- **Typed exceptions** mapped from the API's `error.code`
- **Fully typed**, and built on `httpx` with your own client as an option

## Requirements

- Python 3.10 or higher
- [httpx](https://www.python-httpx.org/), installed automatically

## Installation

```bash
pip install nestapi-py
```

The package is published as `nestapi-py` and imported as `nestapi`.

## Quick start

```python
from nestapi import NestApi

with NestApi(apikey="YOUR_API_KEY") as api:
    result = api.bmi(age=30, weight=70, height=175)

    print(result["bmi"])             # 22.86
    print(result.get("input.age"))   # 30
```

The API key is optional; when set, it is sent as `Authorization: Bearer ...`. An empty key sends no authorization header. `with_api_key()` returns an authenticated copy and rejects a blank key without changing the original client. `apikey=` is the preferred constructor argument; the previous `ApiKey=` spelling remains accepted.

## Async

`AsyncNestApi` works exactly like `NestApi`: routing, parameters, versions, responses and errors are the same. Await every service call, as well as `call()`, `request()` and `close()`. `version()` is a plain method.

```python
import asyncio

from nestapi import AsyncNestApi


async def main() -> None:
    async with AsyncNestApi() as api:
        result = await api.bmi(age=30, weight=70, height=175)
        print(result["bmi"])  # 22.86

        # Run several calls at the same time
        first, second = await asyncio.gather(
            api.bmi(age=30, weight=70, height=175),
            api.version(2).call("ip-info", {"ip": "8.8.8.8"}),
        )


asyncio.run(main())
```

Use one `AsyncNestApi` instance inside one event loop, because its connections are tied to that loop. To inject a client, pass an `httpx.AsyncClient`.

The examples below use `NestApi`. With `AsyncNestApi`, add `await` to each call.

## Routing

The route is built from the method name. Every `_` becomes `-`, every uppercase letter except the first starts a new `-` segment, and the result is lowercase.
Dynamic service calls use `POST`; parameters are sent in the URL query string.

| Method | Route |
|---|---|
| `ip_info` | `ip-info` |
| `search_shazam` | `search-shazam` |
| `chatAi`, `ChatAi` | `chat-ai` |
| `chatAI` | `chat-a-i` |

Names starting with `_` are not services and raise `AttributeError`.

Pass parameters as keyword arguments or as a single dict. The dict form is needed for names that are Python keywords, such as `from` or `in`.

```python
api.bmi(age=30, weight=70, height=175)
api.bmi({"age": 30, "weight": 70, "height": 175})

api.convert({"from": "USD", "in": "EUR"})

api.bmi(30, 70)                  # TypeError: arguments must be named
api.bmi({"age": 30}, weight=70)  # TypeError: use one form, not both
api.bmi({1: "a"})                # TypeError: names must be strings
```

### Explicit calls

```python
# POST with the exact route name, no conversion
api.call("ip-info", {"ip": "8.8.8.8"})

# Any other HTTP method; parameters still go in the query string
api.request("POST", "some-service", {"a": 1})
```

> [!NOTE]
> Services named `call`, `request`, `version` or `close` collide with the client's own methods. Reach them through `call()`, for example `api.call("version")`.

### Parameter values

| Python value | Sent as | Notes |
|---|---|---|
| `True` / `False` | `x=true` / `x=false` | The server rejects `1`, `0`, `True` and `TRUE` |
| `None` | Not sent | Also skipped inside lists and dicts |
| `list` / `tuple` | `x=1&x=2` | Repeated keys. Not yet verified against the live API, as no documented service takes an array input |
| `dict` | `x[key]=1` | Same format as the PHP client |

Spaces are encoded as `%20`, and non-ASCII text is sent as UTF-8.

## Versions

The default base URL is `https://api.nestapi.ir`, and the path uses `/v{version}/` (default `/v1/`). `version()` and `with_version()` return a copy and leave the original instance unchanged. A version below `1` raises `ValueError`, and anything other than an `int`, including `bool`, raises `TypeError`.

```python
api = NestApi(version=2)

v3 = api.version(3)
```

There is no automatic "latest version" mode. The `source.version` field in responses is unrelated to the version in the URL.

## Responses

A successful call returns a read-only `nestapi.Response`.

```python
result = api.bmi(age=30, weight=70, height=175)

result.data                  # Dict, list, string or None
result.meta                  # Optional, service-defined
result.source                # {"name": "NestAPI", ...}

result.get("input.age")      # 30
result.get("input.nope", 0)  # 0
result.get("items.0.title")  # Paths can index into lists

result["bmi"]                # 22.86
"bmi" in result              # True
result["nope"]               # None

result.data = {}             # AttributeError
result["bmi"] = 1            # TypeError
del result["bmi"]            # TypeError
```

A key that exists with a null value gives `None`, not the default. Direct item access returns `None` for a missing key, and `key in result` is false for missing or null values, matching PHP's `ArrayAccess` behavior. If `data` is not a dict or list, `get()` returns the default value.

## Error handling

Branch on `error_code`, not on the message, because message text can change.

| Exception | Raised for |
|---|---|
| `BadRequestError` | `BAD_REQUEST` |
| `ServiceOrResultNotFoundError` (`ServiceNotFoundError` alias) | `NOT_FOUND`: unknown service, API version, or result |
| `UnauthorizedError` | `UNAUTHORIZED` |
| `ForbiddenError` | `FORBIDDEN` |
| `ValidationError` | `PARAM_NOT_FOUND`, `INVALID_PARAM_VALUE` |
| `UpstreamUnavailableError` | `UPSTREAM_UNAVAILABLE` |
| `EmptyAnswerError` | `EMPTY_ANSWER` |
| `ServerError` | `INTERNAL_ERROR`, or any other code with HTTP status 500 or above |
| `ApiError` | Base class of the above, and any other code such as `INVALID_IP` |
| `TransportError` | Network failure, non-JSON body, or a body outside the API format |

`TransportError` is separate from `ApiError`, so catch it as well if you want to handle every failure.

```python
from nestapi import ApiError, NestApi, TransportError, ValidationError

try:
    api.bmi(age=500, weight=70, height=175)
except ValidationError as e:
    e.error_code  # "INVALID_PARAM_VALUE"
    e.status      # 422
    e.details     # {"query.age": "Must be less than or equal to 120"}
except ApiError as e:
    ...           # Any other error reported by the API
except TransportError as e:
    ...           # No usable response arrived; the cause is in e.__cause__
```

`details` is service-defined; for example, it may be a list for `PARAM_NOT_FOUND` or an object for `INVALID_PARAM_VALUE`.

## Configuration

`NestApi()` works without any setup. Every option can be set through the constructor:

```python
import httpx

api = NestApi(
    version=1,
    base_url="https://api.nestapi.ir",
    timeout=30,                  # Positive seconds, default client only
    client=httpx.Client(),       # Optional; httpx.AsyncClient for AsyncNestApi
)
```

SSL verification is always on in the default client, and there is no option to turn it off.

### Closing connections

Call `close()` or use `with NestApi() as api:` to release the connection. With the async client, use `await api.close()` or `async with AsyncNestApi() as api:`.

- A client you inject stays yours: `close()` leaves it open.
- Copies from `version()` share the client of the original. Closing a copy does nothing, so the original keeps working.
- Closing the original closes the shared client, and its copies then raise `TransportError`.

## Testing

```bash
pip install -e ".[dev]"
```

```bash
pytest
```

## Releasing

1. Set `__version__` in `src/nestapi/__init__.py` and add the matching release entry and comparison link to `CHANGELOG.md`.
2. Commit and push those changes to `main`.
3. Create a GitHub release with a matching tag such as `v2.0.0`, pointing to the commit that contains the version bump. The tag must build the intended package version; rerunning a release for an old tag will rebuild the old version.
4. The `Publish to PyPI` workflow builds the package from the release tag and uploads it through PyPI trusted publishing.

## License

Released under the [MIT License](https://github.com/devh3n/nestapi-py/blob/main/LICENSE).
