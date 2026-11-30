# MEx drop

Data upload and download service for the MEx project.

[![cookiecutter](https://github.com/robert-koch-institut/mex-drop/actions/workflows/cookiecutter.yml/badge.svg)](https://github.com/robert-koch-institut/mex-template)
[![cve-scan](https://github.com/robert-koch-institut/mex-drop/actions/workflows/cve-scan.yml/badge.svg)](https://github.com/robert-koch-institut/mex-drop/actions/workflows/cve-scan.yml)
[![documentation](https://github.com/robert-koch-institut/mex-drop/actions/workflows/documentation.yml/badge.svg)](https://robert-koch-institut.github.io/mex-drop)
[![linting](https://github.com/robert-koch-institut/mex-drop/actions/workflows/linting.yml/badge.svg)](https://github.com/robert-koch-institut/mex-drop/actions/workflows/linting.yml)
[![opencode](https://github.com/robert-koch-institut/mex-drop/actions/workflows/opencode.yml/badge.svg)](https://gitlab.opencode.de/robert-koch-institut/mex/mex-drop)
[![testing](https://github.com/robert-koch-institut/mex-drop/actions/workflows/testing.yml/badge.svg)](https://github.com/robert-koch-institut/mex-drop/actions/workflows/testing.yml)

## Project

The Metadata Exchange (MEx) project is committed to improve the retrieval of RKI
research data and projects. How? By focusing on metadata: instead of providing the
actual research data directly, the MEx metadata catalog captures descriptive information
about research data and activities. On this basis, we want to make the data FAIR[^1] so
that it can be shared with others.

Via MEx, metadata will be made findable, accessible and shareable, as well as available
for further research. The goal is to get an overview of what research data is available,
understand its context, and know what needs to be considered for subsequent use.

RKI cooperated with D4L data4life gGmbH for a pilot phase where the vision of a
FAIR metadata catalog was explored and concepts and prototypes were developed.
The partnership has ended with the successful conclusion of the pilot phase.

After an internal launch, the metadata will also be made publicly available and thus be
available to external researchers as well as the interested (professional) public to
find research data from the RKI.

For further details, please consult our
[project page](https://www.rki.de/DE/Aktuelles/Publikationen/Forschungsdaten/MEx/metadata-exchange-plattform-mex-node.html).

[^1]: FAIR is referencing the so-called
[FAIR data principles](https://www.go-fair.org/fair-principles/) – guidelines to make
data Findable, Accessible, Interoperable and Reusable.

**Contact** \
For more information, please feel free to email us at [mex@rki.de](mailto:mex@rki.de).

### Publisher

**Robert Koch-Institut** \
Nordufer 20 \
13353 Berlin \
Germany

## Package

The `mex-drop` package provides an API for uploading data to and downloading data from
the MEx project. Request payloads need to be JSON-formatted but can have arbitrary
structures. Accepted data will be ingested and processed asynchronously.

### Client

The client is built with angular and lives in `/mex/drop/client`. The directory is an
isolated Node environment managed by `nodeenv`. To install node packages you can use
`uv run exec-npm install <packagename>`. To exec angular specific commands you can use
`uv run exec-npx ng add <schematic>`.

### API

The API is built with FastAPI and lives in `mex/drop/api`. It serves the upload and
download endpoints under `/v0` and the system endpoints under `/_system`. The built
angular client is served by the same process under `/`.

## License

This package is licensed under the [MIT license](/LICENSE). All other software
components of the MEx project are open-sourced under the same license as well.

## Development

### Installation

- install python on your system
- on unix, run `make install`
- on windows, run `.\mex.bat install`

### Linting and testing

- run all linters with `make lint` or `.\mex.bat lint`
- run unit and integration tests with `make test` or `.\mex.bat test`
  - for integration tests you need to start `mex-drop` locally beforehand, e.g. with
    `make start`
- run just the unit tests with `make unit` or `.\mex.bat unit`

### Updating dependencies

- update boilerplate files with `cruft update`
- update global requirements in `requirements.txt` manually
- update git hooks with `pre-commit autoupdate`
- update package dependencies using `uv sync --upgrade`
- update github actions in `.github/workflows/*.yml` manually

### Creating release

- run `mex release RULE` to release a new version where RULE determines which part of
  the version to update and is one of `major`, `minor`, `patch`.

### Container workflow

- build image with `make image`
- run directly using docker `make run`
- start with docker compose `make start`
- the image contains pre-built frontends for serving on `/` and on `/drop/`,
  select one via `MEX_DROP_BASE_HREF` at runtime

### Container verification

Images released to GHCR are signed using [cosign](https://github.com/sigstore/cosign).

To verify an image manually:
`cosign verify --certificate-identity-regexp "https://github.com/robert-koch-institut/mex-drop/.github/workflows/release.yml@refs/heads/main" --certificate-oidc-issuer "https://token.actions.githubusercontent.com" ghcr.io/robert-koch-institut/mex-drop:<tag>`

### Python release verification

Python release artifacts (source distributions and wheels) published to GitHub Releases are signed keyless using [sigstore](https://github.com/sigstore/sigstore-python).

To verify a release artifact manually, download the artifact (e.g. `mex_drop-<tag>-py3-none-any.whl`) and its Sigstore bundle (`mex_drop-<tag>-py3-none-any.whl.sigstore.json`), then run either:

**Using `sigstore`**:
```bash
sigstore verify identity \
  --bundle <path-to-bundle> \
  --cert-identity "https://github.com/robert-koch-institut/mex-drop/.github/workflows/release.yml@refs/heads/main" \
  --cert-oidc-issuer "https://token.actions.githubusercontent.com" \
  <path-to-artifact>
```

**Using `cosign`**:
```bash
cosign verify-blob \
  --bundle <path-to-bundle> \
  --certificate-identity "https://github.com/robert-koch-institut/mex-drop/.github/workflows/release.yml@refs/heads/main" \
  --certificate-oidc-issuer "https://token.actions.githubusercontent.com" \
  <path-to-artifact>
```

## Commands

- run `uv run {command} --help` to print instructions
- run `uv run {command} --debug` for interactive debugging

### drop

- `uv run install-frontend` install Node.js dependencies
- `uv run build-frontend` build the Angular frontend for production
- `uv run install-and-build-frontend` install dependencies and build
- `uv run drop` start the drop api and frontend simultaneously
- `uv run drop --dev` starts the drop api and frontend with hot reload
- `uv run drop --startup frontend` start only the frontend
- `uv run drop --startup api` start only the api
- `uv run test-frontend` run frontend tests and start api automatically
- `uv run pytest` run python api tests with pytest

### Node

- `uv run exec-npm audit fix` audit node dependencies
- `uv run exec-npm run ng lint` run ESLint on the Angular frontend
- `uv run exec-npm run ng lint -- --fix` run ESLint with auto-fix
- `uv run exec-npx prettier --check src` check formatting
- `uv run exec-npx prettier --write src` auto-format frontend code
- `uv run exec-npm run test` run frontend unit tests
- `uv run exec-npm run start` start Angular dev server with live reload
- `uv run exec-npm run watch` build frontend in watch mode
- `uv run exec-npm install --package-lock-only` to update the lock file
