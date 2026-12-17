# Vendored fonts

The print booklets (`apcy render`, see `docs/pdf.md`) use only the fonts in this directory. They
are unmodified OpenType files of the IBM Plex family, licensed under the SIL Open Font License 1.1
(`OFL.txt`, which also carries the copyright notices embedded in the files). They were copied from
the TeX Live `plex` package.

| File | PostScript name | Version | SHA-256 |
|---|---|---|---|
| `IBMPlexSerif-Regular.otf` | `IBMPlexSerif-Regular` | 3.001 | `8f1586c3241e86b52f1107acad2a20a2f54a3e688b4a213307b764947f1ffb69` |
| `IBMPlexSerif-Italic.otf` | `IBMPlexSerif-Italic` | 3.001 | `20be65dbaf151616fa78f10fc85c00d1fcbb57da9fa2b41b5f36bd7281b29376` |
| `IBMPlexSerif-Bold.otf` | `IBMPlexSerif-Bold` | 3.001 | `d0dd97b9b902deeecdf73ad0f4211ce7e2b3160e5652aa92f900c79a38a2d426` |
| `IBMPlexSerif-BoldItalic.otf` | `IBMPlexSerif-BoldItalic` | 3.001 | `14d4a7a277ea05ff5fc1546997b4bf300c6f98ff39983856f26c35dce489f487` |
| `IBMPlexSans-Regular.otf` | `IBMPlexSans` | 3.005 | `6b17a35a31ded2e81b3ed19e5eb532d22b9a0b5a76833b0d757a5c71ab5e0f6c` |
| `IBMPlexSans-Italic.otf` | `IBMPlexSans-Italic` | 3.005 | `d3cf12b234deda906353d9cb67b27c9ae7243e3ecdc069c6b4114b063dccb1e7` |
| `IBMPlexSans-Bold.otf` | `IBMPlexSans-Bold` | 3.005 | `19de5aec74215119b3f8f7d1b1f0e0eba867bee2d2c65c5761b287d67581c316` |
| `IBMPlexSans-BoldItalic.otf` | `IBMPlexSans-BoldItalic` | 3.005 | `2e8c2072b45c1e9c95d8409472e848d911edf57f2c60cce361fd87691f5db903` |
| `IBMPlexMono-Regular.otf` | `IBMPlexMono` | 2.004 | `84d88458fd307636a2bd1a7a9a5432b394157a4766fc4eac7895a68b63d38e83` |
| `IBMPlexMono-Italic.otf` | `IBMPlexMono-Italic` | 2.004 | `f0cfc6c8be48e9d31cd9f3082f7d2bea7fd9d45bd89132a14223e4448a9f10b0` |
| `IBMPlexMono-Bold.otf` | `IBMPlexMono-Bold` | 2.004 | `44f6da8e1146b28809182fe2a7a91a987a792ac294836ae1eeece09eaf35a6c7` |
| `IBMPlexMono-BoldItalic.otf` | `IBMPlexMono-BoldItalic` | 2.004 | `7b0c3a801d46af5a4810302c46550230ba872cdb809db813452f28ef629af2d8` |

`apcy render` checks every font in every output PDF against the PostScript names above (after the
six-letter subset tag) and fails if a font is missing from this table, is not embedded, or if its
file or `OFL.txt` is absent. Adding a font means adding its file, its licence and a row here and in
`tools/apcy/render/fonts.py`.
