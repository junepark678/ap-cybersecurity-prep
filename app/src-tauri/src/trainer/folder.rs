//! The sync folder on Linux (ADR 0010 section 3.7): which folder the learner picked, its state, and the file calls on
//! it. Android reaches its folder another way, in `folder_android`; the commands and the path rules are the same.
//!
//! The picked path is kept in `sync-folder` in the app data directory. That lies outside `trainer/`, so no command of
//! the page's can name it: only the folder chooser sets it.

use std::ffi::OsString;
use std::fs;
use std::io;
use std::os::unix::ffi::{OsStrExt, OsStringExt};
use std::path::{Path, PathBuf};

use super::{look, paths, store, FolderState as State, Status, MARKER};
use gtk::gio::{self, prelude::FileExt};
use store::{Chunk, Code, Entry, Failure, Result};

const REMEMBERED: &str = "sync-folder";

fn picked(data: &Path) -> Result<Option<PathBuf>> {
    match fs::read(data.join(REMEMBERED)) {
        Ok(bytes) => Ok((!bytes.is_empty()).then(|| OsString::from_vec(bytes).into())),
        Err(error) if error.kind() == io::ErrorKind::NotFound => Ok(None),
        Err(error) => Err(error.into()),
    }
}

/// The picked folder. With none, every file call is `missing`.
fn root(data: &Path) -> Result<PathBuf> {
    picked(data)?.ok_or_else(|| Failure::new(Code::Missing, "no folder is chosen"))
}

pub fn remember(data: &Path, folder: &Path) -> Result<()> {
    store::replace(data, REMEMBERED, folder.as_os_str().as_bytes(), None)
}

/// Stops using the folder. Nothing in it is touched.
pub fn forget(data: &Path) -> Result<()> {
    match fs::remove_file(data.join(REMEMBERED)) {
        Ok(()) => Ok(fs::File::open(data)?.sync_all()?),
        Err(error) if error.kind() == io::ErrorKind::NotFound => Ok(()),
        Err(error) => Err(error.into()),
    }
}

fn state_of(folder: &Path) -> State {
    let denied = |error: io::Error| match error.kind() {
        io::ErrorKind::PermissionDenied => State::NoPermission,
        _ => State::Missing,
    };
    match fs::read_dir(folder) {
        Err(error) => denied(error),
        Ok(_) => {
            // GIO asks `access(2)`, which knows about read-only mounts as well as permissions, and writes nothing.
            let writable = gio::File::for_path(folder)
                .query_info(
                    "access::can-write",
                    gio::FileQueryInfoFlags::NONE,
                    gio::Cancellable::NONE,
                )
                .map(|info| info.boolean("access::can-write"));
            match writable {
                Ok(true) => State::Ready,
                Ok(false) => State::ReadOnly,
                Err(_) => State::Missing,
            }
        }
    }
}

/// The directories in `dir`, by name and path. A symlink to one is not one.
fn dirs(dir: &Path) -> Vec<(String, PathBuf)> {
    let entries = fs::read_dir(dir).into_iter().flatten().flatten();
    entries
        .filter(|entry| entry.file_type().is_ok_and(|kind| kind.is_dir()))
        .filter_map(|entry| Some((entry.file_name().into_string().ok()?, entry.path())))
        .collect()
}

pub fn status(data: &Path) -> Result<Status> {
    Ok(match picked(data)? {
        None => Status {
            state: State::Off,
            label: None,
            nested: None,
            marker: false,
        },
        Some(folder) => {
            let (nested, marker) = look(dirs(&folder), |dir| {
                dirs(dir).into_iter().map(|(name, _)| name).collect()
            });
            // Syncthing copies a folder inside one that it keeps as well.
            let mut above = folder.ancestors().skip(1);
            let marker = marker || above.any(|dir| dir.join(MARKER).is_dir());
            Status {
                state: state_of(&folder),
                label: Some(folder.display().to_string()),
                nested,
                marker,
            }
        }
    })
}

pub fn list(data: &Path) -> Result<Vec<Entry>> {
    store::list(&root(data)?, paths::folder_read, paths::folder_dir)
}

pub fn read(data: &Path, path: &str, offset: u64, max: u64) -> Result<Chunk> {
    store::read(&root(data)?, path, offset, max)
}

pub fn append(data: &Path, path: &str, text: &str, expected: u64) -> Result<u64> {
    store::append(&root(data)?, path, text.as_bytes(), expected)
}

pub fn replace(data: &Path, path: &str, text: &str, expected: Option<u64>) -> Result<()> {
    store::replace(&root(data)?, path, text.as_bytes(), expected)
}

/// Removes what a killed `replace` left behind.
pub fn clean(data: &Path) -> Result<()> {
    store::clean(&root(data)?, paths::folder_dir)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::trainer::store::tests::Scratch;
    use std::os::unix::fs::PermissionsExt;

    const LOG: &str = "v1/a1a1a1a1a1a1a1a1/2026-12.jsonl";

    fn state(data: &Path) -> State {
        status(data).unwrap().state
    }

    #[test]
    fn the_folder_is_remembered_until_forgotten() {
        let data = Scratch::new();
        let shared = Scratch::new();
        let (data, folder) = (&data.0, shared.0.join("synced"));
        assert_eq!(state(data), State::Off);
        assert_eq!(list(data).unwrap_err().code, Code::Missing);

        fs::create_dir(&folder).unwrap();
        remember(data, &folder).unwrap();
        assert_eq!(state(data), State::Ready);
        assert_eq!(
            status(data).unwrap().label,
            Some(folder.display().to_string())
        );
        append(data, LOG, "one\n", 0).unwrap();
        assert_eq!(list(data).unwrap().len(), 1);

        forget(data).unwrap();
        forget(data).unwrap();
        assert_eq!(state(data), State::Off);
        assert!(
            folder.join(LOG).is_file(),
            "forgetting deletes nothing in the folder"
        );

        remember(data, &folder).unwrap();
        fs::remove_dir_all(&folder).unwrap();
        assert_eq!(state(data), State::Missing);
        assert_eq!(append(data, LOG, "x", 0).unwrap_err().code, Code::Missing);
        fs::write(&folder, "").unwrap();
        assert_eq!(state(data), State::Missing);
    }

    #[test]
    fn a_folder_inside_one_that_syncthing_keeps_has_its_marker() {
        let (data, shared) = (Scratch::new(), Scratch::new());
        let (data, folder) = (&data.0, shared.0.join("all/progress"));
        fs::create_dir_all(folder.join("apcy-sync/.stfolder")).unwrap();
        remember(data, &folder).unwrap();
        let found = || status(data).map(|now| (now.marker, now.nested)).unwrap();
        let nested = Some("apcy-sync".to_owned());
        assert_eq!(found(), (false, nested.clone()));
        // Two levels up. What is said of the folders below stays the same.
        fs::create_dir(shared.0.join(MARKER)).unwrap();
        assert_eq!(found(), (true, nested));
        fs::create_dir(folder.join("v1")).unwrap();
        assert_eq!(found(), (true, None));
    }

    /// Skips as root, as `store::tests::withdrawn_permission_is_reported` does.
    #[test]
    fn status_tells_read_only_from_no_permission() {
        let data = Scratch::new();
        let folder = Scratch::new();
        let (data, folder) = (&data.0, &folder.0);
        remember(data, folder).unwrap();
        let mode = |bits| fs::set_permissions(folder, fs::Permissions::from_mode(bits)).unwrap();
        mode(0o555);
        if fs::write(folder.join("probe"), "").is_ok() {
            assert!(std::env::var_os("APCY_UNPRIVILEGED").is_none());
            eprintln!("skipped: this user writes into read-only directories");
            return;
        }
        assert_eq!(state(data), State::ReadOnly);
        mode(0o000);
        assert_eq!(state(data), State::NoPermission);
        mode(0o755);
        assert_eq!(state(data), State::Ready);
    }

    /// The mount of `store::tests::a_read_only_mount_is_read_only`.
    #[test]
    fn a_read_only_mount_shows_as_read_only() {
        let Some(folder) = std::env::var_os("APCY_RO_DIR") else {
            eprintln!("skipped: APCY_RO_DIR is not set");
            return;
        };
        let data = Scratch::new();
        remember(&data.0, Path::new(&folder)).unwrap();
        assert_eq!(state(&data.0), State::ReadOnly);
    }
}
