# Changelog
  
This project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) and [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) format.

## [0.7.0] - 2026-12-22
This is the last release. `pephubclient` is now part of [peppy](https://github.com/pepkit/peppy) 0.50, as `peppy.pephubclient` and `peppy phc`.

### Added
- Retry a call when PEPhub's rate limit asks for a wait of a minute or less; raise `RateLimitError` for a longer wait
- Pace calls to stay under PEPhub's per-minute limits: about 50 a minute, or 250 when signed in
- Renew an expired sign-in with a PEPhub refresh token; `phc logout` revokes it
- Send `User-Agent: pephubclient/<version>`
- Warn on import and in the command line that the package has moved
- `phc` options `--verbosity`, `--logdev` and `--silent`

### Changed
- Send the token as `Authorization: Bearer <token>`
- Verify TLS certificates
- Use one base URL for every call: `PEPHUB_BASE_URL`, else the URL stored at login
- Raise `ResponseError` with the server's message for any unexpected status (`load_raw_pep` and `find_project` no longer return `None`)
- `phc login` checks for the browser sign-in every 2 seconds for up to 5 minutes
- Allow 120 seconds to read an answer, for big projects
- Send the token only to the server it was stored for
- Importing `pephubclient` no longer sets up logging; only `phc` does
- `phc` commands exit with code 1 when they fail; they exited with 0

### Removed
- URL constants such as `constants.PEPHUB_BASE_URL` and `schemas.constants.*_URL`; the client builds them from its base URL
- `RequestManager.parse_header`

### Fixed
- `push` no longer prints the whole project
- Names with special characters work in every call
- `phc schema get` saves the schema; it wrote `null`
- Updating a schema version accepts the schema as a dict
- A damaged sign-in file means signed out, not a crash
- The "does not exist" message names the project

## [0.5.1] - 2026-03-18
### Fixed
- Fixed saving project to pephub [#55](https://github.com/pepkit/pephubclient/issues/55)

## [0.5.0] - 2026-01-26
### Added
- Added schemas CLI and Python methods for fetching schemas from PEPhub
- Added searching projects by tag

## [0.4.5] - 2024-11-21
### Added
- Function for unwrapping PEPhub registry path
- Timeout for requests

## [0.4.4] - 2024-08-21
### Fixed
- Project annotation model


## [0.4.3] - 2024-07-19
### Updated
- Updated models for new PEPhub API


## [0.4.2] - 2024-04-16
### Updated
- View creation, by adding description and no_fail flag


## [0.4.1] - 2024-03-07
### Fixed
- Expired token error handling  ([#17](https://github.com/pepkit/pephubclient/issues/17))

## [0.4.0] - 2024-02-12
### Added
- a parameter that points to where peps should be saved ([#32](https://github.com/pepkit/pephubclient/issues/32))
- pep zipping option to `save_pep` function ([#34](https://github.com/pepkit/pephubclient/issues/34))
- API for samples ([#29](https://github.com/pepkit/pephubclient/issues/29))
- API for projects ([#28](https://github.com/pepkit/pephubclient/issues/28))

### Updated
- Transferred `save_pep` function to helpers

## [0.3.0] - 2024-01-17
### Added
- customization of the base PEPhub URL ([#22](https://github.com/pepkit/pephubclient/issues/22))

### Updated
- Updated PEPhub API URL
- Increased the required pydantic version to >2.5.0

## [0.2.2] - 2024-01-17
### Added
- customization of the base pephub URL. [#22](https://github.com/pepkit/pephubclient/issues/22)

### Updated 
- PEPhub API URL
- Increased the required pydantic version to >2.5.0

## [0.2.1] - 2023-11-01
### Added
- is_registry_path checker function

## [0.2.0] - 2023-10-02
### Added
- Project search functionality

## [0.1.1] - 2023-07-29
### Fixed
- Incorrect base url

## [0.1.1] - 2023-07-29
### Fixed
- New raw PEP structure was broken. ([#20](https://github.com/pepkit/pephubclient/issues/20))

## [0.1.0] - 2023-04-16
### Added
- First release
