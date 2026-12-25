//! Text files under one root directory, as `PrivateStore` of `app/src/native/types.ts` describes them. The private
//! store on every platform, and the sync folder on Linux, are this. Android's sync folder reads and appends with
//! `read_file` and `append_file` on the descriptors its provider gives.
//!
//! Callers have checked each path against `paths`. Nothing below the root is followed if it is a symlink: every
//! component is opened with `O_NOFOLLOW` from a handle on the directory above it (`/proc/self/fd/<n>/<name>`, which
//! is `openat` through the standard library), so a link swapped in after a check is refused at the open.
//!
//! These functions take no lock. A caller that writes holds its own, so that the size it was promised still holds.

use std::fs::{self, File, OpenOptions};
use std::io::{self, Read, Seek, SeekFrom, Write};
use std::os::fd::AsRawFd;
use std::os::unix::fs::OpenOptionsExt;
use std::path::{Path, PathBuf};
use std::time::UNIX_EPOCH;

use serde::Serialize;

#[cfg(any(target_arch = "x86", target_arch = "x86_64"))]
mod flags {
    pub const DIRECTORY: i32 = 0o200000;
    pub const NOFOLLOW: i32 = 0o400000;
}
#[cfg(any(target_arch = "arm", target_arch = "aarch64"))]
mod flags {
    pub const DIRECTORY: i32 = 0o40000;
    pub const NOFOLLOW: i32 = 0o100000;
}
/// Opening a FIFO that someone put in the way must not wait for its other end.
const NONBLOCK: i32 = 0o4000;
/// What opening a symlink with `O_NOFOLLOW` reports.
const ELOOP: i32 = 40;

/// The start of our temporary names. Syncthing never sends a name starting `.syncthing.`, and `apcy-` keeps the
/// clean-up away from the temporary files Syncthing makes itself.
const TEMPORARY: &str = ".syncthing.apcy-";

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize)]
#[cfg_attr(test, derive(serde::Deserialize))]
#[serde(rename_all = "kebab-case")]
pub enum Code {
    SizeMismatch,
    Missing,
    NoPermission,
    ReadOnly,
    NoSpace,
    BadPath,
    Io,
}

/// What a command rejects with. `message` is for the Details view and never parsed.
#[derive(Debug, Serialize)]
pub struct Failure {
    pub code: Code,
    pub message: String,
}

impl Failure {
    pub fn new(code: Code, message: impl ToString) -> Self {
        Self {
            code,
            message: message.to_string(),
        }
    }
}

impl From<io::Error> for Failure {
    fn from(error: io::Error) -> Self {
        use io::ErrorKind as Kind;
        let code = match error.kind() {
            _ if error.raw_os_error() == Some(ELOOP) => Code::BadPath,
            Kind::NotFound => Code::Missing,
            Kind::PermissionDenied => Code::NoPermission,
            Kind::ReadOnlyFilesystem => Code::ReadOnly,
            Kind::StorageFull | Kind::QuotaExceeded => Code::NoSpace,
            _ => Code::Io,
        };
        Self::new(code, error)
    }
}

pub type Result<T> = std::result::Result<T, Failure>;

#[derive(Debug, PartialEq, Serialize)]
pub struct Entry {
    pub path: String,
    pub size: u64,
    /// Epoch milliseconds.
    pub mtime: u64,
}

#[derive(Debug, PartialEq, Serialize)]
pub struct Chunk {
    pub text: String,
    pub eof: bool,
}

/// An open directory.
struct Dir(File);

impl Dir {
    /// The root may itself be a symlink: it is what the learner picked.
    fn root(path: &Path) -> Result<Self> {
        let open = OpenOptions::new()
            .read(true)
            .custom_flags(flags::DIRECTORY)
            .open(path);
        open.map(Self).map_err(|error| match error.kind() {
            // Something else now stands where the folder was.
            io::ErrorKind::NotADirectory => Failure::new(Code::Missing, error),
            _ => error.into(),
        })
    }

    /// A name in this directory, reached through the handle rather than by the directory's path.
    fn at(&self, name: &str) -> PathBuf {
        PathBuf::from(format!("/proc/self/fd/{}/{name}", self.0.as_raw_fd()))
    }

    fn dir(&self, name: &str) -> Result<Self> {
        let open = OpenOptions::new()
            .read(true)
            .custom_flags(flags::DIRECTORY | flags::NOFOLLOW)
            .open(self.at(name));
        open.map(Self).map_err(|error| {
            // With O_DIRECTORY a symlink is reported as "not a directory", like a file is.
            if fs::symlink_metadata(self.at(name)).is_ok_and(|meta| meta.is_symlink()) {
                Failure::new(Code::BadPath, "a symlink stands in the path")
            } else {
                error.into()
            }
        })
    }

    /// `dir`, making it first if there is none and making the new name durable.
    fn make(&self, name: &str) -> Result<Self> {
        match fs::create_dir(self.at(name)) {
            Ok(()) => self.sync()?,
            Err(error) if error.kind() == io::ErrorKind::AlreadyExists => {}
            Err(error) => return Err(error.into()),
        }
        self.dir(name)
    }

    /// A regular file.
    fn file(&self, name: &str, options: &mut OpenOptions) -> Result<File> {
        let file = options
            .custom_flags(flags::NOFOLLOW | NONBLOCK)
            .open(self.at(name))?;
        if !file.metadata()?.is_file() {
            return Err(Failure::new(Code::Io, "not a regular file"));
        }
        Ok(file)
    }

    /// The size of a regular file, or `None` when the name is free.
    fn size(&self, name: &str) -> Result<Option<u64>> {
        match fs::symlink_metadata(self.at(name)) {
            Ok(meta) if meta.is_symlink() => {
                Err(Failure::new(Code::BadPath, "a symlink stands in the path"))
            }
            Ok(meta) if meta.is_file() => Ok(Some(meta.len())),
            Ok(_) => Err(Failure::new(Code::Io, "not a regular file")),
            Err(error) if error.kind() == io::ErrorKind::NotFound => Ok(None),
            Err(error) => Err(error.into()),
        }
    }

    fn sync(&self) -> Result<()> {
        Ok(self.0.sync_all()?)
    }
}

/// The directory that holds `path` under `root`, and the file's name in it.
fn parent<'a>(root: Dir, path: &'a str, make: bool) -> Result<(Dir, &'a str)> {
    let (dirs, name) = match path.rsplit_once('/') {
        Some((dirs, name)) => (Some(dirs), name),
        None => (None, path),
    };
    let mut dir = root;
    for part in dirs.into_iter().flat_map(|dirs| dirs.split('/')) {
        dir = if make {
            dir.make(part)?
        } else {
            dir.dir(part)?
        };
    }
    Ok((dir, name))
}

/// The size of the file at `path`, or `None` when it or a directory above it is not there. The root must be.
fn size_at(root: &Path, path: &str) -> Result<Option<u64>> {
    let root = Dir::root(root)?;
    match parent(root, path, false) {
        Ok((dir, name)) => dir.size(name),
        Err(failure) if failure.code == Code::Missing => Ok(None),
        Err(failure) => Err(failure),
    }
}

/// Every regular file that `file` allows, looking only into the directories `dir` allows.
pub fn list(root: &Path, file: fn(&str) -> bool, dir: fn(&str) -> bool) -> Result<Vec<Entry>> {
    let mut found = Vec::new();
    walk(&Dir::root(root)?, "", dir, &mut |_, _, path, entry| {
        if !file(path) {
            return Ok(());
        }
        let meta = match entry.metadata() {
            Ok(meta) => meta,
            Err(error) if error.kind() == io::ErrorKind::NotFound => return Ok(()),
            Err(error) => return Err(error.into()),
        };
        let since = meta.modified()?.duration_since(UNIX_EPOCH);
        found.push(Entry {
            path: path.to_owned(),
            size: meta.len(),
            mtime: since.map_or(0, |time| time.as_millis() as u64),
        });
        Ok(())
    })?;
    Ok(found)
}

type Visit<'a> = dyn FnMut(&Dir, &str, &str, &fs::DirEntry) -> Result<()> + 'a;

/// Calls `visit` with the directory, the name, the path and the entry of each regular file. Symlinks, other kinds of
/// file and names that are not UTF-8 are passed over.
fn walk(at: &Dir, prefix: &str, dir: fn(&str) -> bool, visit: &mut Visit<'_>) -> Result<()> {
    for entry in fs::read_dir(at.at("."))? {
        let entry = entry?;
        let Ok(name) = entry.file_name().into_string() else {
            continue;
        };
        let path = format!("{prefix}{name}");
        let kind = match entry.file_type() {
            Ok(kind) => kind,
            Err(error) if error.kind() == io::ErrorKind::NotFound => continue,
            Err(error) => return Err(error.into()),
        };
        if kind.is_file() {
            visit(at, &name, &path, &entry)?;
        } else if kind.is_dir() && dir(&path) {
            match at.dir(&name) {
                Ok(below) => walk(&below, &format!("{path}/"), dir, visit)?,
                Err(failure) if failure.code == Code::Missing => {}
                Err(failure) => return Err(failure),
            }
        }
    }
    Ok(())
}

/// Up to `max` bytes from `offset` of one version of the file. A byte that is not ASCII becomes U+FFFD, so that one
/// character still stands for one byte.
pub fn read(root: &Path, path: &str, offset: u64, max: u64) -> Result<Chunk> {
    let (dir, name) = parent(Dir::root(root)?, path, false)?;
    read_file(dir.file(name, OpenOptions::new().read(true))?, offset, max)
}

/// `read` of an open file.
pub fn read_file(mut file: File, offset: u64, max: u64) -> Result<Chunk> {
    file.seek(SeekFrom::Start(offset))?;
    let mut bytes = Vec::new();
    file.take(max.saturating_add(1)).read_to_end(&mut bytes)?;
    let eof = bytes.len() as u64 <= max;
    if !eof {
        bytes.pop();
    }
    let text = bytes
        .iter()
        .map(|&b| if b.is_ascii() { b as char } else { '\u{FFFD}' })
        .collect();
    Ok(Chunk { text, eof })
}

pub fn mismatch() -> Failure {
    Failure::new(Code::SizeMismatch, "the file has another size")
}

/// Adds `text` to a file of `expected` bytes, waits for it to reach the disk and returns the new size. An empty `text`
/// still syncs the file and its directory, and creates the file when `expected` is 0 and there is none: the log uses
/// that to make sure of bytes a crash may have left unsynced.
///
/// After a short write or a failed sync the file is cut back to `expected` bytes. Linux may report the next sync as done
/// without having written the lost pages, so a retry has to write them anew.
pub fn append(root: &Path, path: &str, text: &[u8], expected: u64) -> Result<u64> {
    append_synced(root, path, text, expected, File::sync_all)
}

/// `append` with the sync as a parameter, which a test makes fail.
fn append_synced(
    root: &Path,
    path: &str,
    text: &[u8],
    expected: u64,
    sync: impl Fn(&File) -> io::Result<()>,
) -> Result<u64> {
    // Only an append to nothing may create anything.
    if expected != 0 && size_at(root, path)?.is_none() {
        return Err(mismatch());
    }
    let creating = expected == 0;
    let (dir, name) = parent(Dir::root(root)?, path, creating)?;
    let mut file = dir.file(name, OpenOptions::new().append(true).create(creating))?;
    // A second instance of the app shares the private store: it waits here until this append is done.
    file.lock()?;
    append_file(&mut file, text, expected, |file| {
        sync(file)?;
        if creating || text.is_empty() {
            sync(&dir.0)
        } else {
            Ok(())
        }
    })
}

/// Writes `text` at the end of an open file of `expected` bytes and makes it durable with `sync`. After a failure the
/// file is cut back to `expected` bytes.
pub fn append_file(
    file: &mut File,
    text: &[u8],
    expected: u64,
    sync: impl Fn(&File) -> io::Result<()>,
) -> Result<u64> {
    if file.metadata()?.len() != expected {
        return Err(mismatch());
    }
    // A descriptor opened for appending writes at the end whatever this says. One from a provider that ignores append
    // mode writes there too.
    file.seek(SeekFrom::Start(expected))?;
    let written = file.write_all(text).and_then(|()| sync(file));
    if let Err(error) = written {
        // The first failure is the one to report, whether or not the cut works.
        let _ = file.set_len(expected).and_then(|()| file.sync_all());
        return Err(error.into());
    }
    Ok(expected + text.len() as u64)
}

/// Puts `text` in place of the whole file through a temporary file and a rename. With `expected`, where 0 also stands
/// for no file, a file of another size is left alone.
pub fn replace(root: &Path, path: &str, text: &[u8], expected: Option<u64>) -> Result<()> {
    if let Some(expected) = expected {
        if size_at(root, path)?.unwrap_or(0) != expected {
            return Err(mismatch());
        }
    }
    let (dir, name) = parent(Dir::root(root)?, path, true)?;
    // Refuses a symlink or a directory under the name.
    dir.size(name)?;
    let stamp = UNIX_EPOCH.elapsed().map_or(0, |time| time.as_nanos());
    let temporary = format!("{TEMPORARY}{}-{stamp}.tmp", std::process::id());
    let mut file = dir.file(&temporary, OpenOptions::new().write(true).create_new(true))?;
    let written = file
        .write_all(text)
        .and_then(|()| file.sync_all())
        .and_then(|()| fs::rename(dir.at(&temporary), dir.at(name)));
    if let Err(error) = written {
        let _ = fs::remove_file(dir.at(&temporary));
        return Err(error.into());
    }
    dir.sync()
}

/// Removes the temporary files a killed `replace` left in the directories `dir` allows.
pub fn clean(root: &Path, dir: fn(&str) -> bool) -> Result<()> {
    walk(&Dir::root(root)?, "", dir, &mut |at, name, _, _| {
        if name.starts_with(TEMPORARY) && name.ends_with(".tmp") {
            // A leftover that cannot be removed is no reason to leave the others.
            let _ = fs::remove_file(at.at(name));
        }
        Ok(())
    })
}

#[cfg(test)]
pub(crate) mod tests;
