# Shared CI

This folder will hold reusable GitHub Actions workflows for the rules that should be the same in every Kitguide repo:

- Land only when CI is green on that exact commit.
- Cancel superseded runs.
- Read-only permissions.
- Lane-ownership checks.

Each repo adds its own test and build steps (Windows for the app, Python on Linux for the data layer, Workers and Node for the hub).

Published so far:

- `.github/workflows/design-check.yml`: reusable design check (pinned tokens, no new raw hex colors). See [design/README.md](../design/README.md).

The other shared rules above are not published as workflows yet.
