use super::*;
use std::cell::RefCell;
use std::sync::Barrier;
use std::thread;

const STAMP: &str = "20261217-101500";

struct Fixture {
    dir: PathBuf,
    entry: Url,
    blob: Url,
    exports: Exports,
    /// Every stage `handle` reported as kept.
    kept: RefCell<Vec<PathBuf>>,
}

impl Fixture {
    fn new() -> Self {
        let nonce = RandomState::new().hash_one(thread::current().id());
        let dir = std::env::temp_dir().join(format!("apcy-export-{nonce:016x}"));
        fs::create_dir(&dir).unwrap();
        Self {
            dir,
            entry: Url::parse("tauri://localhost/").unwrap(),
            blob: Url::parse(
                "blob:tauri://localhost/0b9a4f3e-5c1d-4e2a-9f10-7a6b8c9d0e1f#attempt-export",
            )
            .unwrap(),
            exports: Exports::default(),
            kept: RefCell::default(),
        }
    }

    fn handle(&self, event: DownloadEvent<'_>, dir: Option<PathBuf>) -> bool {
        let tell = |folder: &Path| self.kept.borrow_mut().push(folder.to_owned());
        self.exports.handle(event, &self.entry, dir, tell)
    }

    fn request(&self) -> PathBuf {
        let mut path = self.dir.join("hostile.sh");
        let event = DownloadEvent::Requested {
            url: self.blob.clone(),
            destination: &mut path,
        };
        assert!(self.handle(event, Some(self.dir.clone())));
        assert_eq!(path.parent().unwrap().parent(), Some(self.dir.as_path()));
        assert!(!path.try_exists().unwrap());
        path
    }

    fn finish(&self, path: Option<PathBuf>, success: bool) {
        let event = DownloadEvent::Finished {
            url: self.blob.clone(),
            path,
            success,
        };
        // The originally assigned directory must suffice even if the OS
        // no longer supplies a Downloads path.
        assert!(self.handle(event, None));
    }

    fn files(&self) -> Vec<PathBuf> {
        let mut files: Vec<_> = fs::read_dir(&self.dir)
            .unwrap()
            .map(|e| e.unwrap().path())
            .collect();
        files.sort();
        files
    }
}

impl Drop for Fixture {
    fn drop(&mut self) {
        fs::remove_dir_all(&self.dir).unwrap();
    }
}

#[test]
fn denied_requests_leave_no_staging_area_or_destination() {
    let f = Fixture::new();
    let mut unmarked = f.blob.clone();
    unmarked.set_fragment(None);
    let other = Url::parse("https://example.com/x").unwrap();
    let mut made_up = f.blob.clone();
    made_up.set_fragment(Some("made-up-export"));
    for (url, dir) in [
        (unmarked, Some(f.dir.clone())),
        (made_up, Some(f.dir.clone())),
        (other, Some(f.dir.clone())),
        (f.blob.clone(), None),
        (f.blob.clone(), Some(PathBuf::from("relative"))),
    ] {
        let mut destination = PathBuf::from("untouched");
        let event = DownloadEvent::Requested {
            url,
            destination: &mut destination,
        };
        assert!(!f.handle(event, dir));
        assert_eq!(destination, Path::new("untouched"));
    }
    assert!(f.files().is_empty());
}

#[test]
fn the_trainers_log_is_saved_under_its_own_name_and_never_over_a_file() {
    let mut f = Fixture::new();
    f.blob.set_fragment(Some("trainer-log-export"));
    for content in ["{\"n\":1}\n", "{\"n\":2}\n"] {
        let staged = f.request();
        fs::write(&staged, content).unwrap();
        f.finish(Some(staged), true);
    }
    // Sorted, `-2.jsonl` comes before `.jsonl`.
    let files = f.files();
    let names: Vec<_> = files
        .iter()
        .map(|file| file.file_name().unwrap().to_str().unwrap())
        .collect();
    assert_eq!(names.len(), 2, "{names:?}");
    let day = names[1]
        .strip_prefix("trainer-log-")
        .and_then(|rest| rest.strip_suffix(".jsonl"))
        .unwrap_or_else(|| panic!("{names:?}"));
    let digits: String = day
        .chars()
        .map(|c| if c.is_ascii_digit() { '0' } else { c })
        .collect();
    assert_eq!(digits, "0000-00-00", "{day}");
    assert_eq!(names[0], format!("trainer-log-{day}-2.jsonl"));
    assert_eq!(fs::read_to_string(&files[1]).unwrap(), "{\"n\":1}\n");
    assert_eq!(fs::read_to_string(&files[0]).unwrap(), "{\"n\":2}\n");
}

#[test]
fn two_requests_before_either_write_finish_in_reverse_order() {
    let f = Fixture::new();
    let first = f.request();
    let second = f.request();
    assert_ne!(first, second);
    fs::write(&second, "second").unwrap();
    f.finish(Some(second), true);
    assert!(!first.try_exists().unwrap());
    fs::write(&first, "first").unwrap();
    f.finish(Some(first), true);
    let mut bytes = Vec::new();
    for file in f.files() {
        let name = file.file_name().unwrap().to_str().unwrap();
        assert!(name.starts_with("practice-attempt-") && name.ends_with(".json"));
        bytes.push(fs::read_to_string(file).unwrap());
    }
    bytes.sort();
    assert_eq!(bytes, ["first", "second"]);
}

#[test]
fn concurrent_publishers_skip_a_late_external_file_and_each_other() {
    let f = Fixture::new();
    let mut stages = Vec::new();
    for content in ["one", "two", "three"] {
        let stage = Stage::create(&f.dir, STAMP.into()).unwrap();
        fs::write(stage.path(), content).unwrap();
        stages.push(stage);
    }
    let first = f.dir.join("practice-attempt-20261217-101500.json");
    fs::write(&first, "external").unwrap();
    let barrier = Barrier::new(stages.len());
    thread::scope(|scope| {
        for stage in stages {
            let barrier = &barrier;
            scope.spawn(move || {
                barrier.wait();
                stage.publish().unwrap();
            });
        }
    });
    assert_eq!(fs::read_to_string(first).unwrap(), "external");
    assert_eq!(f.files().len(), 4);
    let mut bytes = (2..=4)
        .map(|n| {
            fs::read_to_string(
                f.dir
                    .join(format!("practice-attempt-20261217-101500-{n}.json")),
            )
            .unwrap()
        })
        .collect::<Vec<_>>();
    bytes.sort();
    assert_eq!(bytes, ["one", "three", "two"]);
}

#[test]
fn pathless_failure_does_not_discard_a_live_download_of_the_same_blob() {
    let f = Fixture::new();
    let first = f.request();
    let second = f.request();
    fs::write(&second, "partial").unwrap();
    f.finish(None, false);
    fs::write(&first, "complete").unwrap();
    f.finish(Some(first), true);
    assert_eq!(f.files().len(), 1);
    assert_eq!(fs::read_to_string(&f.files()[0]).unwrap(), "complete");
}

#[test]
fn pathless_completions_wait_for_all_writers_and_fail_closed_if_ambiguous() {
    for success in [true, false] {
        let f = Fixture::new();
        let first = f.request();
        let second = f.request();
        fs::write(first, "blob").unwrap();
        f.finish(None, true);
        assert!(f.files().iter().all(|p| p.is_dir()));
        fs::write(second, "blob").unwrap();
        f.finish(None, success);
        assert_eq!(f.files().len(), if success { 2 } else { 0 });
        for path in f.files() {
            assert_eq!(fs::read_to_string(path).unwrap(), "blob");
        }
    }
}

#[test]
fn failed_missing_and_misdirected_downloads_never_publish() {
    let f = Fixture::new();
    let partial = f.request();
    fs::write(&partial, "partial").unwrap();
    f.finish(Some(partial), false);
    let missing = f.request();
    f.finish(Some(missing), true);
    assert!(f.files().is_empty());

    let external = f.dir.join("other.json");
    fs::write(&external, "external").unwrap();
    let abandoned = f.request();
    fs::write(abandoned, "partial").unwrap();
    f.finish(Some(external.clone()), true);
    assert_eq!(f.files(), std::slice::from_ref(&external));
    assert_eq!(fs::read_to_string(&external).unwrap(), "external");
    assert!(f.exports.pending.lock().unwrap().is_empty());
}

#[test]
fn unrelated_completion_cannot_publish_and_shutdown_discards_partial_bytes() {
    let mut f = Fixture::new();
    let staged = f.request();
    fs::write(&staged, "partial").unwrap();
    let event = DownloadEvent::Finished {
        url: Url::parse(
            "blob:tauri://localhost/11111111-1111-1111-1111-111111111111#attempt-export",
        )
        .unwrap(),
        path: Some(staged.clone()),
        success: true,
    };
    assert!(!f.handle(event, None));
    assert!(staged.is_file());
    f.exports = Exports::default();
    assert!(f.files().is_empty());
}

#[cfg(unix)]
#[test]
fn both_live_and_dangling_destination_symlinks_are_collisions() {
    use std::os::unix::fs::symlink;
    let f = Fixture::new();
    let stage = Stage::create(&f.dir, STAMP.into()).unwrap();
    fs::write(stage.path(), "payload").unwrap();
    let external = f.dir.join("external");
    fs::write(&external, "unrelated").unwrap();
    let absent = f.dir.join("missing");
    let first = f.dir.join("practice-attempt-20261217-101500.json");
    let second = f.dir.join("practice-attempt-20261217-101500-2.json");
    symlink(&external, &first).unwrap();
    symlink(&absent, &second).unwrap();
    stage.publish().unwrap();
    assert_eq!(fs::read_link(first).unwrap(), external);
    assert_eq!(fs::read_link(second).unwrap(), absent);
    assert_eq!(fs::read_to_string(external).unwrap(), "unrelated");
    assert!(!absent.try_exists().unwrap());
    assert_eq!(
        fs::read_to_string(f.dir.join("practice-attempt-20261217-101500-3.json")).unwrap(),
        "payload"
    );
}

#[cfg(unix)]
#[test]
fn staging_symlinks_are_never_published_or_followed_for_cleanup() {
    use std::os::unix::fs::symlink;
    let f = Fixture::new();
    let external = f.dir.join("attempt.json");
    fs::write(&external, "external").unwrap();
    let staged = f.request();
    symlink(&external, &staged).unwrap();
    f.finish(Some(staged), true);
    assert_eq!(f.files(), std::slice::from_ref(&external));

    let staged = f.request();
    let directory = staged.parent().unwrap();
    fs::remove_dir(directory).unwrap();
    symlink(&f.dir, directory).unwrap();
    f.finish(Some(staged.clone()), true);
    assert_eq!(fs::read_link(directory).unwrap(), f.dir);
    assert_eq!(fs::read_to_string(external).unwrap(), "external");
    assert_eq!(f.files().len(), 2);
}

#[cfg(unix)]
#[test]
fn replaced_downloads_symlink_cannot_redirect_publish_or_cleanup() {
    use std::os::unix::fs::symlink;
    let f = Fixture::new();
    let root = f.dir.join("Downloads");
    let stage = Stage::create(&root, STAMP.into()).unwrap();
    fs::rename(&root, f.dir.join("moved")).unwrap();
    symlink(&f.dir, &root).unwrap();
    fs::create_dir(&stage.directory).unwrap();
    let external = stage.path();
    fs::write(&external, "external").unwrap();
    assert!(stage.publish().is_err());
    assert_eq!(fs::read_to_string(external).unwrap(), "external");
    assert!(Stage::create(&root, STAMP.into()).is_err());
}

#[test]
fn downloads_replaced_by_a_real_directory_is_neither_published_from_nor_cleaned() {
    for publish in [false, true] {
        let f = Fixture::new();
        let root = f.dir.join("Downloads");
        let stage = Stage::create(&root, STAMP.into()).unwrap();
        fs::write(stage.path(), "original").unwrap();
        fs::rename(&root, f.dir.join("moved")).unwrap();
        fs::create_dir_all(&stage.directory).unwrap();
        fs::write(stage.path(), "replacement").unwrap();
        let replacement = stage.path();
        let original = f
            .dir
            .join("moved")
            .join(stage.directory.file_name().unwrap())
            .join("attempt.json");
        if publish {
            assert!(stage.publish().unwrap_err().kept.is_some());
        } else {
            drop(stage);
        }
        assert_eq!(fs::read_to_string(original).unwrap(), "original");
        assert_eq!(fs::read_to_string(replacement).unwrap(), "replacement");
        assert_eq!(fs::read_dir(&root).unwrap().count(), 1);
    }
}

#[cfg(unix)]
#[test]
fn a_finished_export_that_cannot_be_published_is_kept() {
    use std::os::unix::fs::PermissionsExt;
    let f = Fixture::new();
    let staged = f.request();
    fs::write(&staged, "complete").unwrap();
    fs::set_permissions(&f.dir, fs::Permissions::from_mode(0o500)).unwrap();
    let probe = f.dir.join("probe");
    if fs::write(&probe, "").is_ok() {
        fs::remove_file(&probe).unwrap();
        fs::set_permissions(&f.dir, fs::Permissions::from_mode(0o700)).unwrap();
        // Root writes anyway; desktop-linux.sh test reruns this unprivileged.
        assert!(
            std::env::var_os("APCY_UNPRIVILEGED").is_none(),
            "an unwritable Downloads was still writable"
        );
        eprintln!("skipped: an unwritable Downloads is still writable here");
        return;
    }
    // The file can be read before the link fails, but not after it.
    LOOKUP_FAILURE.set(Some((1, EIO)));
    f.finish(Some(staged.clone()), true);
    LOOKUP_FAILURE.set(None);
    fs::set_permissions(&f.dir, fs::Permissions::from_mode(0o700)).unwrap();
    assert_eq!(fs::read_to_string(&staged).unwrap(), "complete");
    assert_eq!(f.files(), [staged.parent().unwrap()]);
    assert_eq!(*f.kept.borrow(), [staged.parent().unwrap()]);
}

/// Linux's EIO: a read error that says nothing about the file.
const EIO: i32 = 5;

#[test]
fn an_export_that_cannot_be_read_before_publishing_is_kept_and_reported() {
    let f = Fixture::new();
    let staged = f.request();
    fs::write(&staged, "complete").unwrap();
    LOOKUP_FAILURE.set(Some((0, EIO)));
    f.finish(Some(staged.clone()), true);
    LOOKUP_FAILURE.set(None);
    assert_eq!(fs::read_to_string(&staged).unwrap(), "complete");
    assert_eq!(f.files(), [staged.parent().unwrap()]);
    assert_eq!(*f.kept.borrow(), [staged.parent().unwrap()]);
}

#[test]
fn only_a_missing_export_is_cleaned_up_and_nothing_reported() {
    let f = Fixture::new();
    let missing = f.request();
    f.finish(Some(missing), true);
    assert!(f.files().is_empty());
    assert!(f.kept.borrow().is_empty());
}
