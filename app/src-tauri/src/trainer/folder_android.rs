//! The sync folder on Android (ADR 0010 section 3.7): a tree of documents the learner granted once through the system's
//! folder picker, reached through `FolderPlugin.kt`. The plugin only lists, opens and creates. What a path means, which
//! size a write may find and what happens after a failed write are here, as on Linux, so that tests run them over a
//! plain directory.
//!
//! The picked tree is kept in `sync-folder` in the app data directory, its URI and then its name for the learner.

use std::fs::File;
use std::io::Write;

use super::store::{self, Chunk, Code, Entry, Failure, Result};
use super::{nested, paths, FolderState, Status};

/// One document in a directory of the tree.
#[derive(Clone, Debug, serde::Deserialize)]
pub struct Node {
    pub id: String,
    pub name: String,
    pub dir: bool,
    #[serde(default)]
    pub size: u64,
    /// Epoch milliseconds.
    #[serde(default)]
    pub mtime: u64,
}

/// The granted tree, as its provider shows it. A directory of `None` is the tree's root.
pub trait Tree {
    fn children(&self, dir: Option<&str>) -> Result<Vec<Node>>;
    /// A descriptor of a file. `mode` is the provider's: `r`, `wa` or `rw`, none of which asks to truncate.
    fn open(&self, id: &str, mode: &str) -> Result<File>;
    /// The file that is at `path` now, for reading, when the provider's ids say where a document is. `None` when they do
    /// not: such an id may follow a file that was moved, so only `children` tells what is at a path.
    fn open_at(&self, path: &str) -> Result<Option<File>>;
    /// A new file or directory. The provider may give it another name than the one asked for.
    fn create(&self, parent: Option<&str>, name: &str, dir: bool) -> Result<Node>;
    /// Takes back what `create` just made.
    fn remove(&self, id: &str) -> Result<()>;
}

fn child(tree: &impl Tree, dir: Option<&str>, name: &str) -> Result<Option<Node>> {
    Ok(tree
        .children(dir)?
        .into_iter()
        .find(|node| node.name == name))
}

fn blocked() -> Failure {
    Failure::new(Code::Io, "a file or a directory stands in the path")
}

/// The file at `path`, or `None` when it or a directory above it is not there. The tree's root must be.
fn find(tree: &impl Tree, path: &str) -> Result<Option<Node>> {
    let mut found: Option<Node> = None;
    for part in path.split('/') {
        if found.as_ref().is_some_and(|node| !node.dir) {
            return Err(blocked());
        }
        let dir = found.as_ref().map(|node| node.id.as_str());
        match child(tree, dir, part)? {
            Some(node) => found = Some(node),
            None => return Ok(None),
        }
    }
    match found {
        Some(node) if node.dir => Err(blocked()),
        found => Ok(found),
    }
}

/// The file at `path`, made with the directories above it where there are none.
fn make(tree: &impl Tree, path: &str) -> Result<Node> {
    let mut parts = path.split('/').peekable();
    let mut above: Option<String> = None;
    while let Some(part) = parts.next() {
        let dir = parts.peek().is_some();
        let node = match child(tree, above.as_deref(), part)? {
            Some(node) if node.dir == dir => node,
            Some(_) => return Err(blocked()),
            None => {
                let made = tree.create(above.as_deref(), part, dir)?;
                // A provider renames rather than refuses a name that is taken, to `2026-12 (1).jsonl`.
                if made.name != part {
                    let _ = tree.remove(&made.id);
                    let message = format!("asked for {part}, was given {}", made.name);
                    return Err(Failure::new(Code::Io, message));
                }
                made
            }
        };
        if !dir {
            return Ok(node);
        }
        above = Some(node.id);
    }
    Err(Failure::new(Code::BadPath, "an empty path"))
}

fn walk(tree: &impl Tree, dir: Option<&str>, prefix: &str, found: &mut Vec<Entry>) -> Result<()> {
    for node in tree.children(dir)? {
        let path = format!("{prefix}{}", node.name);
        if !node.dir {
            if paths::folder_read(&path) {
                found.push(Entry {
                    path,
                    size: node.size,
                    mtime: node.mtime,
                });
            }
        } else if paths::folder_dir(&path) {
            match walk(tree, Some(&node.id), &format!("{path}/"), found) {
                Err(failure) if failure.code != Code::Missing => return Err(failure),
                _ => {}
            }
        }
    }
    Ok(())
}

/// Every log, pack and report, with one query for each directory that can hold one.
pub fn list_in(tree: &impl Tree) -> Result<Vec<Entry>> {
    let mut found = Vec::new();
    walk(tree, None, "", &mut found)?;
    Ok(found)
}

/// Opens the file by its path where the provider can, which saves a query for each directory above it. After anything
/// else than a file, the queries say what is there. Nothing is remembered between calls, so a file that was replaced,
/// moved or deleted since it was listed is read as it is now, or missing.
pub fn read_in(tree: &impl Tree, path: &str, offset: u64, max: u64) -> Result<Chunk> {
    if let Ok(Some(file)) = tree.open_at(path) {
        return store::read_file(file, offset, max);
    }
    let node =
        find(tree, path)?.ok_or_else(|| Failure::new(Code::Missing, "there is no such file"))?;
    store::read_file(tree.open(&node.id, "r")?, offset, max)
}

/// `store::append` through the provider. A provider that does not honour `wa` still gets the text at the end, one that
/// empties the file is noticed, and the next sync pass writes the file anew from the private log.
pub fn append_in(tree: &impl Tree, path: &str, text: &[u8], expected: u64) -> Result<u64> {
    let found = find(tree, path)?;
    if found.as_ref().map_or(0, |node| node.size) != expected {
        return Err(store::mismatch());
    }
    let (node, mode) = match found {
        // Nothing to add to a file that is there: it is opened for reading, which syncs it and cannot change it.
        Some(node) if text.is_empty() => (node, "r"),
        Some(node) => (node, "wa"),
        None => (make(tree, path)?, "wa"),
    };
    let mut file = tree.open(&node.id, mode)?;
    if file.metadata()?.len() < expected {
        return Err(Failure::new(Code::Io, "the file shrank as it was opened"));
    }
    let size = store::append_file(&mut file, text, expected, File::sync_all)?;
    if file.metadata()?.len() != size {
        return Err(Failure::new(Code::Io, "the text did not go to the end"));
    }
    Ok(size)
}

/// Truncates and writes. A kill in between leaves part of `text`, which the next sync pass completes.
pub fn replace_in(tree: &impl Tree, path: &str, text: &[u8], expected: Option<u64>) -> Result<()> {
    let found = find(tree, path)?;
    let size = found.as_ref().map_or(0, |node| node.size);
    if expected.is_some_and(|expected| expected != size) {
        return Err(store::mismatch());
    }
    let node = match found {
        Some(node) => node,
        None => make(tree, path)?,
    };
    // Opened without truncating, so that a file that has another size by now is still left alone.
    let mut file = tree.open(&node.id, "rw")?;
    let size = file.metadata()?.len();
    if expected.is_some_and(|expected| expected != size) {
        return Err(store::mismatch());
    }
    file.set_len(0)?;
    file.write_all(text)?;
    file.sync_all()?;
    Ok(())
}

/// The directories directly in `dir`, by name and id. One that cannot be listed holds none.
fn dirs(tree: &impl Tree, dir: Option<&str>) -> Vec<(String, String)> {
    let nodes = tree.children(dir).unwrap_or_default().into_iter();
    nodes
        .filter(|node| node.dir)
        .map(|node| (node.name, node.id))
        .collect()
}

/// The status of a chosen folder, whose `state` the plugin has found.
pub fn status_in(tree: &impl Tree, state: FolderState, label: String) -> Status {
    let readable = matches!(state, FolderState::Ready | FolderState::ReadOnly);
    Status {
        state,
        label: Some(label),
        nested: readable
            .then(|| {
                nested(dirs(tree, None), |id| {
                    dirs(tree, Some(id))
                        .into_iter()
                        .map(|(name, _)| name)
                        .collect()
                })
            })
            .flatten(),
    }
}

/// The calls on `FolderPlugin.kt`, and the commands' side of them.
#[cfg(target_os = "android")]
mod android {
    use std::fs::{self, File};
    use std::io;
    use std::os::fd::{FromRawFd, RawFd};
    use std::path::PathBuf;

    use serde::de::{DeserializeOwned, IgnoredAny};
    use serde::{Deserialize, Serialize};
    use tauri::plugin::mobile::PluginInvokeError;
    use tauri::plugin::{PluginHandle, TauriPlugin};
    use tauri::{AppHandle, Manager, Wry};

    use super::super::store::{self, Chunk, Code, Entry, Failure, Result};
    use super::super::{FolderState, Status};
    use super::{append_in, list_in, read_in, replace_in, status_in, Node, Tree};

    const REMEMBERED: &str = "sync-folder";

    struct Plugin(PluginHandle<Wry>);

    pub fn plugin() -> TauriPlugin<Wry> {
        tauri::plugin::Builder::new("folder")
            .setup(|app, api| {
                let handle =
                    api.register_android_plugin("dev.apcyprep.practice", "FolderPlugin")?;
                app.manage(Plugin(handle));
                Ok(())
            })
            .build()
    }

    fn failure(error: PluginInvokeError) -> Failure {
        let code = match &error {
            PluginInvokeError::InvokeRejected(refused) => match refused.code.as_deref() {
                Some("missing") => Code::Missing,
                Some("no-permission") => Code::NoPermission,
                Some("read-only") => Code::ReadOnly,
                Some("no-space") => Code::NoSpace,
                _ => Code::Io,
            },
            _ => Code::Io,
        };
        Failure::new(code, error)
    }

    pub struct Folder {
        data: PathBuf,
        plugin: PluginHandle<Wry>,
    }

    impl Folder {
        pub fn new(app: &AppHandle, data: PathBuf) -> Self {
            let plugin = app.state::<Plugin>().0.clone();
            Self { data, plugin }
        }

        /// Waits for the plugin, and so must not run on the main thread.
        fn call<T: DeserializeOwned>(&self, command: &str, args: impl Serialize) -> Result<T> {
            self.plugin
                .run_mobile_plugin(command, args)
                .map_err(failure)
        }

        /// The tree the learner picked and its name.
        fn picked(&self) -> Result<Option<(String, String)>> {
            match fs::read_to_string(self.data.join(REMEMBERED)) {
                Ok(text) => Ok(text
                    .split_once('\n')
                    .map(|(uri, label)| (uri.to_owned(), label.to_owned()))),
                Err(error) if error.kind() == io::ErrorKind::NotFound => Ok(None),
                Err(error) => Err(error.into()),
            }
        }

        /// Gives back every grant but the one for `keep`.
        fn release(&self, keep: Option<&str>) -> Result<()> {
            #[derive(Serialize)]
            struct Args<'a> {
                keep: Option<&'a str>,
            }
            self.call::<IgnoredAny>("release", Args { keep }).map(drop)
        }

        /// The picked tree. With none, every file call is `missing`.
        fn tree(&self) -> Result<Documents<'_>> {
            let (uri, _) = self
                .picked()?
                .ok_or_else(|| Failure::new(Code::Missing, "no folder is chosen"))?;
            Ok(Documents { folder: self, uri })
        }
    }

    /// The tree of documents under `uri`.
    struct Documents<'a> {
        folder: &'a Folder,
        uri: String,
    }

    impl Tree for Documents<'_> {
        fn children(&self, dir: Option<&str>) -> Result<Vec<Node>> {
            #[derive(Serialize)]
            struct Args<'a> {
                tree: &'a str,
                id: Option<&'a str>,
            }
            #[derive(Deserialize)]
            struct Listed {
                nodes: Vec<Node>,
            }
            let args = Args {
                tree: &self.uri,
                id: dir,
            };
            Ok(self.folder.call::<Listed>("children", args)?.nodes)
        }

        fn open(&self, id: &str, mode: &str) -> Result<File> {
            #[derive(Serialize)]
            struct Args<'a> {
                tree: &'a str,
                id: &'a str,
                mode: &'a str,
            }
            #[derive(Deserialize)]
            struct Opened {
                fd: RawFd,
            }
            let args = Args {
                tree: &self.uri,
                id,
                mode,
            };
            let opened: Opened = self.folder.call("open", args)?;
            // SAFETY: the plugin detached this descriptor, so it is ours alone to use and to close.
            Ok(unsafe { File::from_raw_fd(opened.fd) })
        }

        fn open_at(&self, path: &str) -> Result<Option<File>> {
            #[derive(Serialize)]
            struct Args<'a> {
                tree: &'a str,
                path: &'a str,
            }
            #[derive(Deserialize)]
            struct Opened {
                fd: Option<RawFd>,
            }
            let args = Args {
                tree: &self.uri,
                path,
            };
            let opened: Opened = self.folder.call("openAt", args)?;
            // SAFETY: as in `open`.
            Ok(opened.fd.map(|fd| unsafe { File::from_raw_fd(fd) }))
        }

        fn create(&self, parent: Option<&str>, name: &str, dir: bool) -> Result<Node> {
            #[derive(Serialize)]
            struct Args<'a> {
                tree: &'a str,
                parent: Option<&'a str>,
                name: &'a str,
                dir: bool,
            }
            let args = Args {
                tree: &self.uri,
                parent,
                name,
                dir,
            };
            self.folder.call("create", args)
        }

        fn remove(&self, id: &str) -> Result<()> {
            #[derive(Serialize)]
            struct Args<'a> {
                tree: &'a str,
                id: &'a str,
            }
            let args = Args {
                tree: &self.uri,
                id,
            };
            self.folder.call::<IgnoredAny>("remove", args).map(drop)
        }
    }

    /// Shows the system's folder picker. False when the learner leaves it without a folder.
    pub async fn pick(folder: &Folder) -> Result<bool> {
        #[derive(Deserialize)]
        struct Picked {
            uri: Option<String>,
            label: Option<String>,
        }
        let picked: Picked = folder
            .plugin
            .run_mobile_plugin_async("pick", ())
            .await
            .map_err(failure)?;
        let Some(uri) = picked.uri else {
            return Ok(false);
        };
        let remembered = format!("{uri}\n{}", picked.label.unwrap_or_default());
        store::replace(&folder.data, REMEMBERED, remembered.as_bytes(), None)?;
        // Only now that this folder is remembered may the old grant go. One left over does no harm.
        let _ = folder.release(Some(&uri));
        Ok(true)
    }

    pub fn status(folder: &Folder) -> Result<Status> {
        #[derive(Serialize)]
        struct Args<'a> {
            tree: &'a str,
        }
        #[derive(Deserialize)]
        struct Found {
            state: FolderState,
        }
        let Some((uri, label)) = folder.picked()? else {
            return Ok(Status {
                state: FolderState::Off,
                label: None,
                nested: None,
            });
        };
        let found: Found = folder.call("stat", Args { tree: &uri })?;
        Ok(status_in(&Documents { folder, uri }, found.state, label))
    }

    /// Stops using the folder and gives the grant back. Nothing in it is touched.
    pub fn forget(folder: &Folder) -> Result<()> {
        match fs::remove_file(folder.data.join(REMEMBERED)) {
            Ok(()) => File::open(&folder.data)?.sync_all()?,
            Err(error) if error.kind() == io::ErrorKind::NotFound => {}
            Err(error) => return Err(error.into()),
        }
        folder.release(None)
    }

    pub fn list(folder: &Folder) -> Result<Vec<Entry>> {
        list_in(&folder.tree()?)
    }

    pub fn read(folder: &Folder, path: &str, offset: u64, max: u64) -> Result<Chunk> {
        read_in(&folder.tree()?, path, offset, max)
    }

    pub fn append(folder: &Folder, path: &str, text: &str, expected: u64) -> Result<u64> {
        append_in(&folder.tree()?, path, text.as_bytes(), expected)
    }

    pub fn replace(folder: &Folder, path: &str, text: &str, expected: Option<u64>) -> Result<()> {
        replace_in(&folder.tree()?, path, text.as_bytes(), expected)
    }

    /// `replace` writes in place, so it leaves nothing behind to remove.
    pub fn clean(_folder: &Folder) -> Result<()> {
        Ok(())
    }

    /// The name the learner gave the device, or its model, and the webview's version.
    pub fn device(folder: &Folder) -> Result<(String, String)> {
        #[derive(Deserialize)]
        struct Device {
            name: String,
            webview: String,
        }
        let device: Device = folder.call("device", ())?;
        // A `device` record takes 64 characters.
        Ok((device.name.chars().take(64).collect(), device.webview))
    }

    pub fn keep_awake(folder: &Folder, on: bool) -> Result<()> {
        #[derive(Serialize)]
        struct Args {
            on: bool,
        }
        folder
            .call::<IgnoredAny>("keepAwake", Args { on })
            .map(drop)
    }
}

#[cfg(target_os = "android")]
pub use android::*;
