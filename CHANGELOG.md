# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[Semantic Versioning](https://semver.org/).

## [2.0.0] - 2027-01-01

### Added

- Bearer API key authentication and immutable `with_api_key()` and `with_version()` helpers.
- Dedicated exceptions for the API error codes recognized by the PHP client.

### Changed

- Changed the default API base URL to `https://api.nestapi.ir` and versioned routes to `/v{version}/`.
- Dynamic service calls and `call()` now use `POST`; parameters remain in the query string.
- Aligned response item lookup and membership behavior with the PHP client's `ArrayAccess`.

### Breaking changes

- Applications relying on the previous default base URL or `GET` service calls must update their configuration or use `request()` with an explicit method.
- Missing response items now return `None` instead of raising `KeyError`.

## [1.0.1] - 2026-11-03

### Changed

- Simplified the PyPI and Python version badges in the README.

## [1.0.0] - 2026-11-03

### Added

- `NestApi` sync client with dynamic routing from method names.
- `AsyncNestApi` async client with the same routing, parameters and errors.
- Read-only `Response` with dot-path `get()` and item access.
- Typed exceptions mapped from the API's `error.code`.
- `py.typed` marker for type checkers.

[2.0.0]: https://github.com/devh3n/nestapi-py/compare/v1.0.1...v2.0.0
[1.0.1]: https://github.com/devh3n/nestapi-py/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/devh3n/nestapi-py/releases/tag/v1.0.0
