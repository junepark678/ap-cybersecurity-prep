# Native inventory and notices

The [Alpine AppImage build](desktop-alpine/README.md) derives the package
inventory from the APK database. It checks each shipped package against
`desktop-alpine/licence-policy.json` and bundles SPDX texts and package
notices under `usr/share/doc/practice-exam/`.

The locked Rust gate classifies the Alpine target's Cargo graph, checks the
runtime crate licences and exact notice texts, and records its Cargo.lock
hash. Its output is appended to the web notices before Cargo embeds the
assets. The crate policy and reviewed upstream notice files are
`native-inventory.policy.json` and `native-inventory-notices/`.
