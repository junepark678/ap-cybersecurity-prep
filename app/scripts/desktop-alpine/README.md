# Alpine-built AppImage (spike for #132)

One command builds the Linux AppImage on Alpine and launches it on clean distributions, everything under rootless Podman:

```sh
tools/desktop-linux.sh          # fetch if needed, then web, image, build, licences, matrix
tools/desktop-linux.sh matrix   # one step; see the script header for the rest
```

Only `fetch` and `relock` use the network. Work files, logs and results go to `~/.cache/apcy-desktop-linux` (`APCY_DESKTOP_CACHE`).

## How the app starts on a glibc host

The app and WebKitGTK are Alpine's own musl builds, unmodified. Nothing in the AppImage is patched; three small files of ours make it relocatable.

- `AppRun` (`launcher.c`) is a static program with no interpreter. It sets the data paths (GTK, GIO, GSettings, pixbuf, fontconfig, ICU, Mesa) to the AppDir and starts the app as `lib/ld-musl-x86_64.so.1 --library-path <AppDir>/usr/lib --preload libapcy-relocate.so <AppDir>/usr/bin/practice-exam`.
- `libapcy-relocate.so` (`relocate.c`) sends WebKit's helper programs and the image loaders through the same loader, and maps module paths compiled into Alpine's libraries (`/usr/lib/...`) into the AppDir. A module path outside the AppDir is refused.
- `etc/ld-musl-x86_64.path` names a folder that does not exist, so the bundled loader never falls back to the host's `/lib` or `/usr/lib`.

`PRACTICE_EXAM_RENDERER=gl` turns WebKit's compositor on (still the bundled software Mesa). The default, `cpu`, paints without it.

## Files

| File | Purpose |
|---|---|
| `Containerfile`, `apk-world.txt`, `apk.lock` | Alpine build image: the roots we ask for and the exact package set that resolved, with checksums |
| `Containerfile.web`, `web.sh` | Pinned Node and pnpm stage that builds `dist/` and the icons |
| `build.sh` | Compiles the shell, assembles the AppDir by hand, checks it and seals it with `mksquashfs` and the pinned runtime |
| `licenses.sh`, `licence-policy.mjs`, `licence-policy.json` | Package inventory from the apk database, licence texts, and the allowlist gate |
| `matrix/` | Launch hosts, the probe and the Plasma session |

`build.sh` fails unless every ELF file resolves inside the AppDir, a library that is only on the build host fails to load, and every shipped package file still has the checksum the apk database records.
