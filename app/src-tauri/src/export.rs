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

use crate::guard::{export_of, utc_stamp, Export};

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
/// `{stem}-2.{extension}`, `{stem}-3.{extension}`, and so on. Without an
/// extension, `{stem}`, `{stem}-2`, and so on.
fn numbered_names<'a>(
    stem: &'a str,
    extension: Option<&'a str>,
) -> impl Iterator<Item = String> + 'a {
    (1..=u32::MAX).map(move |number| {
        let numbered = if number == 1 {
            stem.to_owned()
        } else {
            format!("{stem}-{number}")
        };
        match extension {
            Some(extension) => format!("{numbered}.{extension}"),
            None => numbered,
        }
    })
}

#[derive(Default)]
pub struct Exports {
    pending: Mutex<HashMap<Url, Pending>>,
}

impl Exports {
    /// `tell_kept` is given the stage of a finished export that could not be
    /// published, so that the user can be told where it is.
    pub fn handle(
        &self,
        event: DownloadEvent<'_>,
        entry: &Url,
        dir: Option<PathBuf>,
        tell_kept: impl Fn(&Path),
    ) -> bool {
        match event {
            DownloadEvent::Requested { url, destination } => {
                let (Some(export), Some(dir)) = (export_of(&url, entry), dir) else {
                    return false;
                };
                let Ok(stage) = Stage::for_export(&dir, export) else {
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
                    if let Err(unpublished) = stage.publish() {
                        eprintln!("Could not save the export: {unpublished}");
                        if let Some(folder) = &unpublished.kept {
                            tell_kept(folder);
                        }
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

/// A device and inode pair, read without following a symlink.
type Identity = (u64, u64);

/// The identity of the real directory at `path`; an error for anything else.
fn directory_identity(path: &Path) -> io::Result<Identity> {
    use std::os::unix::fs::MetadataExt;
    let metadata = fs::symlink_metadata(path)?;
    if !metadata.is_dir() {
        return Err(io::ErrorKind::NotADirectory.into());
    }
    Ok((metadata.dev(), metadata.ino()))
}

/// A private `.practice-{kind}-<nonce>/` directory inside Downloads, so that a
/// hard link can publish what the engine wrote there. It records which
/// directories Downloads and the stage were. If either has since been replaced,
/// nothing is published from it or removed from it.
pub struct Stage {
    directory: PathBuf,
    stem: String,
    files: Vec<String>,
    identity: [Identity; 2],
    keep: bool,
}

impl Stage {
    /// The stage of an export the page asked for. The shell names the file by its
    /// kind: the attempt's as below, the Trainer's log `trainer-log-{day}[-N].jsonl`.
    fn for_export(downloads: &Path, export: Export) -> io::Result<Self> {
        match export {
            Export::Attempt => Self::create(downloads, utc_stamp(SystemTime::now())),
            Export::TrainerLog => Self::new(
                downloads,
                "export",
                format!("trainer-log-{}", today()?),
                vec!["trainer-log.jsonl".into()],
            ),
        }
    }

    /// An attempt's stage: the engine writes `attempt.json`, published as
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
        let parent = directory_identity(downloads)?;
        // Exclusive mkdir reserves the destination even across processes.
        // The random suffix only reduces collisions with leftovers.
        let nonce = RandomState::new().hash_one(&stem);
        let directory = downloads.join(format!(".practice-{kind}-{nonce:016x}"));
        let mut builder = fs::DirBuilder::new();
        #[cfg(unix)]
        std::os::unix::fs::DirBuilderExt::mode(&mut builder, 0o700);
        builder.recursive(false).create(&directory)?;
        let identity = [parent, directory_identity(&directory)?];
        Ok(Self {
            directory,
            stem,
            files,
            identity,
            keep: false,
        })
    }

    /// Where the engine is told to write: the first of `files`.
    pub fn path(&self) -> PathBuf {
        self.staged(&self.files[0])
    }

    /// A name inside the stage.
    pub fn staged(&self, file: &str) -> PathBuf {
        self.directory.join(file)
    }

    /// The stage folder itself.
    pub fn directory(&self) -> &Path {
        &self.directory
    }

    /// Downloads, if it and the stage are still the directories created.
    pub fn downloads(&self) -> io::Result<&Path> {
        let downloads = self.directory.parent().expect("stage inside Downloads");
        if [
            directory_identity(downloads)?,
            directory_identity(&self.directory)?,
        ] != self.identity
        {
            return Err(io::Error::other("Downloads or its stage was replaced"));
        }
        Ok(downloads)
    }

    fn publish(self) -> Result<PathBuf, Unpublished> {
        let (file, stem) = (self.files[0].clone(), self.stem.clone());
        let extension = file.rsplit_once('.').map(|(_, extension)| extension);
        self.publish_as(&file, &stem, extension)
    }

    /// Links the staged `file` to the first free `{stem}[-N][.{extension}]` in
    /// Downloads and returns that path; the stage is then removed. The staged
    /// name must be a regular file. The stage is removed after a failure only
    /// if the name was found to be missing or not a regular file, and the
    /// directories are the ones created. Otherwise it is kept as it is.
    pub fn publish_as(
        self,
        file: &str,
        stem: &str,
        extension: Option<&str>,
    ) -> Result<PathBuf, Unpublished> {
        // Whether the staged name is a regular file: unknown until it is read.
        let mut regular = None;
        let error = match self.link(file, stem, extension, &mut regular) {
            Ok(target) => return Ok(target),
            Err(error) => error,
        };
        let kept = (regular != Some(false) || self.downloads().is_err()).then(|| self.keep());
        Err(Unpublished { error, kept })
    }

    /// Records in `regular` what the staged name was found to be before
    /// linking, so that a failure never needs to read it again.
    fn link(
        &self,
        file: &str,
        stem: &str,
        extension: Option<&str>,
        regular: &mut Option<bool>,
    ) -> io::Result<PathBuf> {
        let downloads = self.downloads()?;
        let source = self.staged(file);
        let metadata = match staged_metadata(&source) {
            Err(error) if error.kind() == io::ErrorKind::NotFound => {
                *regular = Some(false);
                return Err(error);
            }
            // Any other error leaves it unknown, so the stage is kept.
            result => result?,
        };
        *regular = Some(metadata.is_file());
        if !metadata.is_file() {
            return Err(io::ErrorKind::InvalidData.into());
        }
        for name in numbered_names(stem, extension) {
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

    /// Leaves the stage and everything in it in place, and returns its path.
    pub fn keep(mut self) -> PathBuf {
        self.keep = true;
        self.directory.clone()
    }
}

/// The learner's own day, `YYYY-MM-DD`, as the Trainer counts days.
fn today() -> io::Result<String> {
    gtk::glib::DateTime::now_local()
        .and_then(|now| now.format("%Y-%m-%d"))
        .map(Into::into)
        .map_err(io::Error::other)
}

/// The staged file's metadata, without following a symlink.
fn staged_metadata(path: &Path) -> io::Result<fs::Metadata> {
    #[cfg(test)]
    if let Some((allowed, code)) = LOOKUP_FAILURE.get() {
        if allowed == 0 {
            return Err(io::Error::from_raw_os_error(code));
        }
        LOOKUP_FAILURE.set(Some((allowed - 1, code)));
    }
    fs::symlink_metadata(path)
}

#[cfg(test)]
thread_local! {
    /// Tests only: once this many more staged-file lookups on this thread have
    /// succeeded, the rest fail with this OS error.
    pub static LOOKUP_FAILURE: std::cell::Cell<Option<(u32, i32)>> =
        const { std::cell::Cell::new(None) };
}

/// A staged file that was not published.
#[derive(Debug)]
pub struct Unpublished {
    pub error: io::Error,
    /// The stage folder, if it was kept with the file still in it.
    pub kept: Option<PathBuf>,
}

impl std::fmt::Display for Unpublished {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{}", self.error)?;
        if let Some(folder) = &self.kept {
            write!(f, "; it is kept in {}", folder.display())?;
        }
        Ok(())
    }
}

impl Drop for Stage {
    fn drop(&mut self) {
        if self.keep {
            return;
        }
        // Also covers cancellation and failed writes. The engine writes only
        // into this private stage, so whatever it left directly in it goes.
        if let Err(error) = self.downloads() {
            eprintln!("Left {} in place: {error}", self.directory.display());
            return;
        }
        if let Ok(entries) = fs::read_dir(&self.directory) {
            for entry in entries.flatten() {
                if entry.file_type().is_ok_and(|kind| !kind.is_dir()) {
                    let _ = fs::remove_file(entry.path());
                }
            }
        }
        let _ = fs::remove_dir(&self.directory);
    }
}

#[cfg(test)]
mod tests;
