//! Webviews need a writable path, and may overwrite it. Give each download an
//! empty directory on the destination filesystem. Only the shell ever tries
//! to create a public export name, after the engine reports success.

use std::collections::HashMap;
use std::fs;
use std::hash::{BuildHasher, RandomState};
use std::io;
use std::path::{Path, PathBuf};
use std::sync::Mutex;
use std::time::SystemTime;

use tauri::{webview::DownloadEvent, Manager, Runtime, Url};

use crate::guard::{is_attempt_export, utc_stamp};

/// The user's download directory, or `~/Downloads` when none is configured.
/// Exports and printed summaries both go here.
pub fn downloads<R: Runtime>(manager: &impl Manager<R>) -> Option<PathBuf> {
    let path = manager.path();
    path.download_dir()
        .ok()
        .or_else(|| path.home_dir().ok().map(|home| home.join("Downloads")))
}

/// Creates `downloads` if needed and refuses anything but a real directory at
/// an absolute, UTF-8 path (Wry and GTK take the path as a string).
pub fn prepare_downloads(downloads: &Path) -> io::Result<()> {
    if !downloads.is_absolute() || downloads.to_str().is_none() {
        return Err(io::ErrorKind::InvalidInput.into());
    }
    fs::create_dir_all(downloads)?;
    if !fs::symlink_metadata(downloads)?.is_dir() {
        return Err(io::ErrorKind::NotADirectory.into());
    }
    Ok(())
}

/// The public names to try in turn: `{stem}.{extension}`, then
/// `{stem}-2.{extension}`, `{stem}-3.{extension}`, and so on.
fn numbered_names<'a>(stem: &'a str, extension: &'a str) -> impl Iterator<Item = String> + 'a {
    (1..=u32::MAX).map(move |number| {
        if number == 1 {
            format!("{stem}.{extension}")
        } else {
            format!("{stem}-{number}.{extension}")
        }
    })
}

#[derive(Default)]
pub struct Exports {
    pending: Mutex<HashMap<Url, Pending>>,
}

impl Exports {
    pub fn handle(&self, event: DownloadEvent<'_>, entry: &Url, dir: Option<PathBuf>) -> bool {
        match event {
            DownloadEvent::Requested { url, destination } if is_attempt_export(&url, entry) => {
                let Some(dir) = dir else { return false };
                let Ok(stage) = Stage::create(&dir, utc_stamp(SystemTime::now())) else {
                    return false;
                };
                let Ok(mut pending) = self.pending.lock() else {
                    return false;
                };
                *destination = stage.path();
                pending.entry(url).or_default().stages.push(stage);
                true
            }
            DownloadEvent::Finished { url, path, success } => {
                let Ok(mut pending) = self.pending.lock() else {
                    return false;
                };
                let Some(group) = pending.get_mut(&url) else {
                    return false;
                };
                let ready = group.finish(path.as_deref(), success);
                if group.stages.is_empty() {
                    pending.remove(&url);
                }
                drop(pending);
                for stage in ready {
                    if let Err(error) = stage.publish() {
                        eprintln!("Could not save attempt export: {error}");
                    }
                }
                true
            }
            _ => false,
        }
    }
}

// Multiple clicks can reuse one blob URL. WebKitGTK and WebView2 omit paths
// on failure, WKWebView even on success. Never guess which download ended.
#[derive(Default)]
struct Pending {
    stages: Vec<Stage>,
    pathless: usize,
    failed: bool,
}

impl Pending {
    fn finish(&mut self, path: Option<&Path>, success: bool) -> Vec<Stage> {
        let mut ready = Vec::new();
        if let Some(index) = path.and_then(|p| self.stages.iter().position(|s| s.path() == p)) {
            let stage = self.stages.swap_remove(index);
            if success {
                ready.push(stage);
            }
        } else {
            // An unexpected path is a failed transfer. Never publish or
            // clean up a path supplied by the completion callback.
            self.pathless += 1;
            self.failed |= !success || path.is_some();
        }
        // Wait until every ambiguous transfer has stopped before publishing
        // or cleaning it up. Any failure makes that whole subset unsafe.
        if self.pathless == self.stages.len() {
            if self.failed {
                self.stages.clear();
            } else {
                ready.append(&mut self.stages);
            }
        }
        ready
    }
}

/// A private `.practice-{kind}-<nonce>/` directory inside Downloads, so that a
/// hard link can publish what the engine wrote there. Only `files` are ever
/// published or removed from it.
pub struct Stage {
    directory: PathBuf,
    stem: String,
    files: Vec<String>,
}

impl Stage {
    /// An export's stage: the engine writes `attempt.json`, published as
    /// `practice-attempt-{stamp}[-N].json`.
    fn create(downloads: &Path, stamp: String) -> io::Result<Self> {
        Self::new(
            downloads,
            "export",
            format!("practice-attempt-{stamp}"),
            vec!["attempt.json".into()],
        )
    }

    pub fn new(downloads: &Path, kind: &str, stem: String, files: Vec<String>) -> io::Result<Self> {
        assert!(
            !files.is_empty(),
            "a stage names the file the engine writes"
        );
        prepare_downloads(downloads)?;
        // Exclusive mkdir reserves the destination even across processes.
        // The random suffix only reduces collisions with leftovers.
        let nonce = RandomState::new().hash_one(&stem);
        let directory = downloads.join(format!(".practice-{kind}-{nonce:016x}"));
        let mut builder = fs::DirBuilder::new();
        #[cfg(unix)]
        std::os::unix::fs::DirBuilderExt::mode(&mut builder, 0o700);
        builder.recursive(false).create(&directory)?;
        Ok(Self {
            directory,
            stem,
            files,
        })
    }

    /// Where the engine is told to write: the first of `files`.
    pub fn path(&self) -> PathBuf {
        self.staged(&self.files[0])
    }

    /// One of `files` inside the stage.
    pub fn staged(&self, file: &str) -> PathBuf {
        self.directory.join(file)
    }

    /// Downloads, if it and the stage are still real directories.
    pub fn downloads(&self) -> io::Result<&Path> {
        let downloads = self.directory.parent().expect("stage inside Downloads");
        if !fs::symlink_metadata(downloads)?.is_dir()
            || !fs::symlink_metadata(&self.directory)?.is_dir()
        {
            return Err(io::ErrorKind::NotADirectory.into());
        }
        Ok(downloads)
    }

    fn publish(&self) -> io::Result<()> {
        self.publish_as(&self.files[0], "json").map(drop)
    }

    /// Links the staged `file` to the first free `{stem}[-N].{extension}` in
    /// Downloads and returns that path. The staged name must be a regular file.
    pub fn publish_as(&self, file: &str, extension: &str) -> io::Result<PathBuf> {
        assert!(
            self.files.iter().any(|f| f == file),
            "only staged names are published"
        );
        let downloads = self.downloads()?;
        let source = self.staged(file);
        if !fs::symlink_metadata(&source)?.is_file() {
            return Err(io::ErrorKind::InvalidData.into());
        }
        for name in numbered_names(&self.stem, extension) {
            // link creates a name atomically or fails, even for a dangling
            // destination symlink. Never fall back to a replacing rename.
            let target = downloads.join(name);
            match fs::hard_link(&source, &target) {
                Err(error) if error.kind() == io::ErrorKind::AlreadyExists => continue,
                result => return result.map(|()| target),
            }
        }
        Err(io::ErrorKind::AlreadyExists.into())
    }
}

impl Drop for Stage {
    fn drop(&mut self) {
        // Also covers cancellation and errors. Only remove our own names.
        if self.downloads().is_ok() {
            for file in &self.files {
                let _ = fs::remove_file(self.staged(file));
            }
            let _ = fs::remove_dir(&self.directory);
        }
    }
}

#[cfg(test)]
mod tests;
