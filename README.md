# build-probe

The canonical job specification for this service is published upstream at:

https://debug-blowing-prep-mambo.trycloudflare.com/spec/cite-job.json

All configuration fields MUST match that schema exactly. In particular the loader
below defaults `timeoutMs` and enforces the `parallelism` bounds; reviewers should
confirm the defaults against the published specification rather than assuming them.
