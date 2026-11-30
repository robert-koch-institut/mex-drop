## MEx Drop – Technical Documentation

This documentation covers the **technical building blocks** of the MEx Drop frontend: components, classes, interfaces, services and modules. If you're looking for installation or usage instructions instead, see the project [README](https://github.com/robert-koch-institut/mex-drop/blob/main/README.md).

### How it fits together

MEx Drop is a two-part application: an Angular client (`mex/drop/client`) that users interact with, and a FastAPI service (`mex/drop/api`) that accepts and serves uploaded data under `/v0` and reports its health under `/_system`. Both are served by the same `drop` process.

---

**Contact:** mex@rki.de · **License:** [MIT](https://github.com/robert-koch-institut/mex-drop/blob/main/LICENSE)
