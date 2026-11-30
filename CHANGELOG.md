# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

### Changes

- BREAKING: replace the reflex frontend with an angular client served by fastapi
- BREAKING: serve api and frontend from a single process
- BREAKING: configure server via `MEX_DROP_HOST`, `MEX_DROP_PORT`, `MEX_DROP_BASE_HREF`,
  `MEX_DROP_CLIENT_DIR` and `MEX_DROP_CORS_ALLOWED_ORIGINS`

### Deprecated

### Removed

- remove reflex and the `drop-api` and `drop-frontend` entrypoints

### Fixed

### Security

- set a max upload size limit of 100mb

## [1.10.0] - 2026-11-10

### Changes

- new template https://github.com/robert-koch-institut/mex-template/releases/tag/2.1.0
- upgrade python to 3.15
- update reflex to `>=0.10.1,<0.11`

### Removed

- disable unused redoc api documentation, swagger ui at `/docs` stays

### Fixed

- allow the api in the frontend csp under the hostname the frontend is opened
  with, because reflex swaps `localhost` for it (e.g. `127.0.0.1`)

### Security

- set security headers (CSP, HSTS, nosniff, referrer policy, frame options,
  cache control) on all api and frontend responses

## [1.9.0] - 2026-10-07

### Added

- add `MEX_DROP_FRONTEND_HOST` to set the host for `drop-frontend`
- add `MEX_DROP_FRONTEND_DIRECTORY` to set the directory of the pre-built frontends

### Changes

- BREAKING: pre-build the frontend for `/` and `/drop` while building the docker image
  and serve it from python, so `drop-frontend` no longer installs bun or npm packages
  at runtime and `REFLEX_FRONTEND_PATH` must be one of `/` or `/drop`

### Removed

- remove curl and unzip from the docker image
- BREAKING: remove the combined `drop` entrypoint from the docker image, the image
  now starts `drop-frontend` by default (also used by `make run`)

### Fixed

- added missing greenlet dependency via `sqlalchemy[asyncio]`

## [1.8.1] - 2026-09-14

### Changes

- inline the MEx wordmark as an svg component, so it no longer depends on the assets path

## [1.8.0] - 2026-09-14

### Changes

- flatten the user menu dropdown into an inline x-system name and logout button
- render the nav bar as a solid accent surface with the MEx wordmark logo

## [1.7.0] - 2026-09-09

### Added

- german and english translations for all UI labels and language switcher like mex-admin

### Changes

- new template https://github.com/robert-koch-institut/mex-template/releases/tag/2.0.1
- new template https://github.com/robert-koch-institut/mex-template/releases/tag/2.0.0
- rename the file history page, module and route to `browse`

### Removed

- color mode toggle button from the nav bar and the login card

## [1.6.0] - 2026-08-07

### Changes

- new template https://github.com/robert-koch-institut/mex-template/releases/tag/1.5.0
- new template https://github.com/robert-koch-institut/mex-template/releases/tag/1.4.0
- use docker-compose for CI testing
- run the dev server on ports 8020/8021
- assert uploaded files via the drop api
- align `NavItem` with mex-admin: match on `router.route_id` via `route_ids`
  instead of comparing `router.page.path`, and track `active` instead of `underline`
- show a toast instead of a native browser alert on failed login
- add `data-testid` to the login inputs and nav bar links
- run the playwright test browser at 1600x900, like mex-admin

### Removed

- version hover card on the app logo
- `html_lang` from the reflex app config
- background color of the nav bar spacer, leaving the backdrop filter

### Fixed

- point reflex api and deploy urls at `localhost` instead of `0.0.0.0`
- fix frontend healthcheck port in `compose.yaml`
- create the drop directory in the image, so mounted volumes are owned by `mex`
- focus the x-system input on the login page (`autofocus` was not a reflex prop)
- register `custom_backend_handler`, so backend errors surface as toasts
- pass the sitemap plugin class to `disable_plugins`, silencing a reflex 0.9 deprecation
- set `width: 100%` on the page container, matching mex-admin

## [1.5.6] - 2026-07-01

### Changes

- new template https://github.com/robert-koch-institut/mex-template/releases/tag/1.3.0
- updated template to https://github.com/robert-koch-institut/mex-template/commit/0d8c47

## [1.5.5] - 2026-06-25

### Changes

- updated template to https://github.com/robert-koch-institut/mex-template/commit/11612b
- updated template to https://github.com/robert-koch-institut/mex-template/commit/1d816d
- updated template to https://github.com/robert-koch-institut/mex-template/commit/dd987e
- update mex-release to 1.3.3
- update mex-common to 2.0.0

### Fixed

- fix cookiecutter permissions

## [1.5.4] - 2026-04-02

### Changes

- upgrade to starlette 1.0
- updated template to https://github.com/robert-koch-institut/mex-template/commit/43f715
- updated template to https://github.com/robert-koch-institut/mex-template/commit/491e2d

## [1.5.3] - 2026-03-25

### Changes

- Update dependency uv to v0.10.11
- Update dependency mex-common to >=1.17,<1.18
- Update dependency uvicorn to >=0.42,<0.43
- Update github-action action to v46.1.4
- Update docker/login-action action to v4

## [1.5.2] - 2026-03-09

### Fixed

- fix reflex build

## [1.5.1] - 2026-03-09

### Changes

- update lock file

### Fixed

- fix env vars in docker file

## [1.5.0] - 2026-03-06

### Changes

- upgrade reflex to 0.8.27

### Removed

- disable reflex ssr

## [1.4.0] - 2026-03-05

### Changes

- upgrade python to 3.14
- upgrade reflex to 0.8.15
- updated template to https://github.com/robert-koch-institut/mex-template/commit/0c16a6

### Fixed

- don't scan npm/bun deps twice

## [1.3.0] - 2026-03-05

### Added

- add cve scanning of frontend dependencies

### Changes

- updated template to https://github.com/robert-koch-institut/mex-template/commit/81bc5b
- change the docker build to multi-stage build
- updated template to https://github.com/robert-koch-institut/mex-template/commit/ad26e4
- switch package manager from pdm to uv

### Fixed

- stop calling init for frontend-only entrypoint

## [1.2.1] - 2025-12-15

### Fixed

- include all api routes in reflex fastapi instance

## [1.2.0] - 2025-12-15

### Changes

- updated template to https://github.com/robert-koch-institut/mex-template/commit/7c3e75
- harmonize mex-drop with mex-editor project setup and boilerplate
- update reflex to 0.7.3 along with fastapi, starlette and uvicorn

## [1.1.1] - 2025-11-28

### Changes

- updated template to https://github.com/robert-koch-institut/mex-template/commit/a67c71

### Fixed

- fix syntax error in prometheus metrics endpoint

## [1.1.0] - 2025-11-18

### Added

- add an endpoint for system metrics for prometheus

### Changes

- updated template to https://github.com/robert-koch-institut/mex-template/commit/6009e2
- updated template to https://github.com/robert-koch-institut/mex-template/commit/3c389d
- updated template to https://github.com/robert-koch-institut/mex-template/commit/a287d7

## [1.0.0] - 2025-09-11

### Changes

- update cookiecutter template to e886ec4a4cddc865dedb40f9ead24530884110a8
- update mex-common to v1.3

### Fixed

- fix service readiness checks

## [0.12.2] - 2025-07-22

### Added

- add support for logging-in with ENTER key

### Changes

- use npm over bun
- update mex-common to 0.62.1

## [0.12.1] - 2025-05-19

### Changes

- apply mex-template 716a581e36bd544e0b34a7f92078435de557fa76
- update mex-common to 0.61.0

## [0.12.0] - 2025-04-15

### Changes

- BREAKING: allow other extensions than json for list_entity_types, download data
- bump mex-common dependency
- allow "." in regex path

## [0.11.2] - 2025-03-12

### Added

- added version pin for uvicorn because it is used in logging module
- show mex-drop version when hovering over logo

### Fixed

- fix exposed ports in compose.yaml

## [0.11.1] - 2025-03-05

### Fixed

- fix redirect bug on 404 pages, by side-stepping add_page

## [0.11.0] - 2025-03-04

### Added

- add `drop-frontend` entrypoint to start frontend in prod mode
- add `MEX_DROP_FRONTEND_PORT` to set the port for `drop-frontend`

### Changes

- update mex-common to 0.52.2
- use a model for file-history state
- show an empty file-history page even when x-system is not found
- clean up styling a bit
- wrap style args in `rx.Style` in prep for reflex 0.7, but pin to <0.6
- BREAKING: change drop api port default from `8081` to `8021`
- BREAKING: change drop frontend port default from `8080` to `8020`
- BREAKING: rename `MEX_DROP_ROOT_PATH` to `MEX_DROP_API_ROOT_PATH`
- BREAKING: rename `MEX_DROP_HOST` to `MEX_DROP_API_HOST`
- BREAKING: rename `MEX_DROP_API_PORT` to `MEX_DROP_API_PORT`
- BREAKING: rename `backend-only` entrypoint to `drop-api`
- BREAKING: `drop-api` starts reflex and fastapi backend in prod mode

## [0.10.0] - 2025-02-19

### Changes

- update mex-common to version 0.49.3
- BREAKING: you must start the local dev mode simply with `pdm run drop` (no 2nd run)
- move custom backend exception handler to its own module
- move custom api code to its own package `mex.drop.api`
- align general layout functions (page, logo, navbar, etc) with mex-editor
- align login component and navbar state handling with mex-editor
- update styling with more idiomatic variable syntax and responsive scaling

### Fixed

- decorate state handlers with `@rx.event` to satisfy new reflex versions

## [0.9.1] - 2025-01-09

### Added

- mex-drop UI shows file list with name and timestamps

## [0.9.0] - 2024-12-05

### Added

- add entrypoint for starting only the api: `backend-only`

## [0.8.0] - 2024-12-03

### Added

- mini UI for mex-drop users
- log in feature for mex-drop UI users

### Fixed

- fix docker image and run target in Makefile

## [0.7.0] - 2024-10-07

### Added

- support for structured file formats (xml, tsv, xls and xlsx)

### Fixed

- github action for containerization

## [0.6.0] - 2024-09-11

### Added

- created placeholder for the mex-drop UI with reflex stack
- configured Firefox integration tests with playwright

### Changes

- updated project files to work with the reflex tech stack
- **BREAKING** move endpoint implementations from `main` to `api`

### Removed

- removed uvicorn entrypoint and logging config
- helm chart

## [0.5.0] - 2024-08-07

### Added

- multipart file upload support

### Changes

- update mex-common to 0.33.0

## [0.4.1] - 2024-07-17

### Changes

- update mex-common to 0.30.0

### Removed

- helm chart: container registry authentication

## [0.4.0] - 2024-06-14

### Changes

- update mex-common, mex-template and pinned dependencies

## [0.3.0] - 2024-03-22

### Added

- pull request template
- sphinx documentation
- pre-commit yaml check
- CHANGELOG file
- cruft template link
- open-code workflow
- add helm charts for k8s deployments
- endpoint for listing available x-systems (requires authentication for x-system `admin`)
- endpoint for listing downloadable files for an x-system
- endpoint for downloading data
- switch from poetry to pdm

### Changes

- harmonized boilerplate
- updated dependencies
- **BREAKING** rename setting `MEX_DROP_USER_DATABASE` to `MEX_DROP_API_KEY_DATABASE`

### Removed

- **BREAKING** remove the upload html form at `/v0/{x_system}/{entity_type}`,
  because the endpoint conflicted with the most obvious route for downloading files
