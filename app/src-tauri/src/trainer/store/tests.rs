use super::*;
use crate::trainer::paths;
use std::io::{BufRead, BufReader, Write};
use std::os::unix::fs::{symlink, PermissionsExt};
use std::process::{Command, Stdio};
use std::sync::atomic::{AtomicU32, Ordering};
use std::time::Duration;

const LOG: &str = "v1/a1a1a1a1a1a1a1a1/2026-12.jsonl";
const REPORT: &str = "reports/a1a1a1a1a1a1a1a1.json";

/// A fresh directory, removed on drop.
pub(crate) struct Scratch(pub PathBuf);

impl Scratch {
    pub fn new() -> Self {
        Self::under(&std::env::temp_dir())
    }

    pub fn under(base: &Path) -> Self {
        static NEXT: AtomicU32 = AtomicU32::new(0);
        let number = NEXT.fetch_add(1, Ordering::Relaxed);
        let path = base.join(format!("apcy-store-{}-{number}", std::process::id()));
        fs::create_dir(&path).unwrap();
        Self(path)
    }
}

impl Drop for Scratch {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}

fn code<T: std::fmt::Debug>(result: Result<T>) -> Code {
    result.unwrap_err().code
}

/// Every name under `root`, however deep.
fn names(root: &Path) -> Vec<String> {
    let mut all = Vec::new();
    let mut pending = vec![root.to_owned()];
    while let Some(dir) = pending.pop() {
        for entry in fs::read_dir(dir).unwrap() {
            let entry = entry.unwrap();
            if entry.file_type().unwrap().is_dir() {
                pending.push(entry.path());
            }
            all.push(
                entry
                    .path()
                    .strip_prefix(root)
                    .unwrap()
                    .display()
                    .to_string(),
            );
        }
    }
    all.sort();
    all
}

fn listed(root: &Path) -> Vec<String> {
    let mut paths: Vec<String> = list(root, paths::folder_read, paths::folder_dir)
        .unwrap()
        .into_iter()
        .map(|entry| entry.path)
        .collect();
    paths.sort();
    paths
}

fn contents(root: &Path, path: &str) -> String {
    fs::read_to_string(root.join(path)).unwrap()
}

#[test]
fn append_creates_at_size_zero_and_then_only_extends() {
    let root = Scratch::new();
    let root = &root.0;
    assert_eq!(code(append(root, LOG, b"one\n", 4)), Code::SizeMismatch);
    assert!(names(root).is_empty(), "a refused append creates nothing");

    assert_eq!(append(root, LOG, b"one\n", 0).unwrap(), 4);
    assert_eq!(append(root, LOG, b"two\n", 4).unwrap(), 8);
    for wrong in [0, 4, 9] {
        assert_eq!(code(append(root, LOG, b"no\n", wrong)), Code::SizeMismatch);
    }
    assert_eq!(contents(root, LOG), "one\ntwo\n");
}

#[test]
fn an_empty_append_creates_and_syncs() {
    let root = Scratch::new();
    let root = &root.0;
    let synced = std::cell::Cell::new(0);
    let empty = |expected| {
        append_synced(root, LOG, b"", expected, |file| {
            synced.set(synced.get() + 1);
            file.sync_all()
        })
    };
    assert_eq!(empty(0).unwrap(), 0);
    assert_eq!(contents(root, LOG), "");
    assert_eq!(synced.get(), 2, "the file and its directory");

    append(root, LOG, b"one\n", 0).unwrap();
    assert_eq!(empty(4).unwrap(), 4);
    assert_eq!(synced.get(), 4);
    assert_eq!(code(empty(3)), Code::SizeMismatch);
    assert_eq!(contents(root, LOG), "one\n");
}

#[test]
fn a_failed_sync_leaves_the_file_at_its_old_size() {
    let root = Scratch::new();
    let root = &root.0;
    let fail = |file: &File| {
        let what = if file.metadata()?.is_dir() {
            "directory"
        } else {
            "file"
        };
        Err(io::Error::other(format!("cannot sync the {what}")))
    };
    let dir_fails = |file: &File| {
        if file.metadata()?.is_dir() {
            fail(file)
        } else {
            Ok(())
        }
    };
    for (old, text) in [(0, b"one\n"), (4, b"two\n")] {
        let failed = append_synced(root, LOG, text, old, fail).unwrap_err();
        assert_eq!(
            (failed.code, failed.message.as_str()),
            (Code::Io, "cannot sync the file")
        );
        assert_eq!(contents(root, LOG).len() as u64, old);
        // The retry writes the bytes again.
        assert_eq!(append(root, LOG, text, old).unwrap(), old + 4);
    }
    assert_eq!(contents(root, LOG), "one\ntwo\n");

    fs::remove_file(root.join(LOG)).unwrap();
    assert_eq!(
        code(append_synced(root, LOG, b"new\n", 0, dir_fails)),
        Code::Io
    );
    assert_eq!(contents(root, LOG), "");
}

#[test]
fn replace_keeps_to_the_size_it_was_given() {
    let root = Scratch::new();
    let root = &root.0;
    assert_eq!(
        code(replace(root, REPORT, b"a", Some(1))),
        Code::SizeMismatch
    );
    assert!(names(root).is_empty(), "a refused replace creates nothing");

    replace(root, REPORT, b"first", Some(0)).unwrap();
    assert_eq!(
        code(replace(root, REPORT, b"x", Some(0))),
        Code::SizeMismatch
    );
    assert_eq!(
        code(replace(root, REPORT, b"x", Some(4))),
        Code::SizeMismatch
    );
    assert_eq!(contents(root, REPORT), "first");
    replace(root, REPORT, b"second", Some(5)).unwrap();
    replace(root, REPORT, b"3", None).unwrap();
    assert_eq!(contents(root, REPORT), "3");
    assert_eq!(
        names(root),
        ["reports", REPORT],
        "no temporary file is left"
    );
}

#[test]
fn read_counts_bytes_and_marks_those_that_are_not_ascii() {
    let root = Scratch::new();
    let root = &root.0;
    fs::create_dir_all(root.join("packs")).unwrap();
    fs::write(root.join("packs/p.json"), b"a\xc3\xa9b").unwrap();
    let chunk = |offset, max| read(root, "packs/p.json", offset, max).unwrap();
    let got = |text: &str, eof| Chunk {
        text: text.into(),
        eof,
    };
    assert_eq!(chunk(0, 100), got("a\u{FFFD}\u{FFFD}b", true));
    assert_eq!(chunk(0, 4), got("a\u{FFFD}\u{FFFD}b", true));
    assert_eq!(chunk(0, 3), got("a\u{FFFD}\u{FFFD}", false));
    assert_eq!(chunk(3, 9), got("b", true));
    assert_eq!(chunk(9, 9), got("", true));
    assert_eq!(chunk(0, u64::MAX).text.chars().count(), 4);
    assert_eq!(code(read(root, "packs/none.json", 0, 9)), Code::Missing);
    assert_eq!(code(read(root, LOG, 0, 9)), Code::Missing);
}

#[test]
fn list_gives_only_allowed_files_with_size_and_time() {
    let root = Scratch::new();
    let root = &root.0;
    append(root, LOG, b"one\n", 0).unwrap();
    for name in [
        "v1/a1a1a1a1a1a1a1a1/.syncthing.2026-12.jsonl.tmp",
        "v1/a1a1a1a1a1a1a1a1/~syncthing~2026-12.jsonl.tmp",
        "v1/a1a1a1a1a1a1a1a1/notes.txt",
        ".stfolder",
    ] {
        fs::write(root.join(name), "x").unwrap();
    }
    fs::create_dir_all(root.join(".stversions/v1/a1a1a1a1a1a1a1a1")).unwrap();
    fs::write(root.join(format!(".stversions/{LOG}")), "old").unwrap();
    let entries = list(root, paths::folder_read, paths::folder_dir).unwrap();
    assert_eq!(entries.len(), 1, "{entries:?}");
    assert_eq!((entries[0].path.as_str(), entries[0].size), (LOG, 4));
    assert!(entries[0].mtime > 1_700_000_000_000);
}

/// `name` under a root is made a symlink to something outside it. Nothing may be read, listed or written there.
#[test]
fn symlinks_are_refused_at_every_level() {
    let outside = Scratch::new();
    let outside = &outside.0;
    fs::create_dir_all(outside.join("a1a1a1a1a1a1a1a1")).unwrap();
    fs::write(outside.join("a1a1a1a1a1a1a1a1/2026-12.jsonl"), "secret\n").unwrap();
    let before = names(outside);
    for (name, target) in [
        ("v1", outside.clone()),
        ("v1/a1a1a1a1a1a1a1a1", outside.join("a1a1a1a1a1a1a1a1")),
        (LOG, outside.join("a1a1a1a1a1a1a1a1/2026-12.jsonl")),
        (LOG, outside.join("not-there")),
    ] {
        let root = Scratch::new();
        let root = &root.0;
        fs::create_dir_all(root.join(name).parent().unwrap()).unwrap();
        symlink(&target, root.join(name)).unwrap();
        assert!(listed(root).is_empty(), "{name}");
        assert_eq!(code(read(root, LOG, 0, 99)), Code::BadPath, "{name}");
        for expected in [0, 7] {
            let appended = code(append(root, LOG, b"x\n", expected));
            let replaced = code(replace(root, LOG, b"x\n", Some(expected)));
            assert_eq!(
                (appended, replaced),
                (Code::BadPath, Code::BadPath),
                "{name}"
            );
        }
        assert_eq!(
            code(replace(root, LOG, b"x\n", None)),
            Code::BadPath,
            "{name}"
        );
        clean(root, paths::folder_dir).unwrap();
        assert_eq!(names(outside), before, "{name}");
        assert_eq!(
            contents(outside, "a1a1a1a1a1a1a1a1/2026-12.jsonl"),
            "secret\n"
        );
    }
}

#[test]
fn the_picked_folder_may_be_a_symlink() {
    let real = Scratch::new();
    let links = Scratch::new();
    let root = links.0.join("folder");
    symlink(&real.0, &root).unwrap();
    append(&root, LOG, b"one\n", 0).unwrap();
    assert_eq!(contents(&real.0, LOG), "one\n");
}

#[test]
fn a_directory_for_a_file_and_a_file_for_a_directory_are_errors() {
    let root = Scratch::new();
    let root = &root.0;
    fs::create_dir_all(root.join(LOG)).unwrap();
    assert_eq!(code(read(root, LOG, 0, 9)), Code::Io);
    assert_eq!(code(append(root, LOG, b"x", 0)), Code::Io);
    assert_eq!(code(append(root, LOG, b"x", 5)), Code::Io);
    assert_eq!(code(replace(root, LOG, b"x", None)), Code::Io);
    assert!(listed(root).is_empty());
    assert!(root.join(LOG).is_dir());

    fs::remove_dir_all(root.join("v1")).unwrap();
    fs::write(root.join("v1"), "in the way").unwrap();
    assert_eq!(code(read(root, LOG, 0, 9)), Code::Io);
    assert_eq!(code(append(root, LOG, b"x", 0)), Code::Io);
    assert_eq!(code(replace(root, LOG, b"x", None)), Code::Io);
    assert!(listed(root).is_empty());
    assert_eq!(contents(root, "v1"), "in the way");
}

#[test]
fn a_removed_folder_is_missing_and_is_not_made_again() {
    let scratch = Scratch::new();
    let root = scratch.0.join("gone");
    for root_is_a_file in [false, true] {
        if root_is_a_file {
            fs::write(&root, "not a folder").unwrap();
        }
        assert_eq!(
            code(list(&root, paths::folder_read, paths::folder_dir)),
            Code::Missing
        );
        assert_eq!(code(read(&root, LOG, 0, 9)), Code::Missing);
        assert_eq!(code(append(&root, LOG, b"x", 0)), Code::Missing);
        assert_eq!(code(append(&root, LOG, b"x", 3)), Code::Missing);
        assert_eq!(code(replace(&root, LOG, b"x", None)), Code::Missing);
        assert_eq!(code(replace(&root, LOG, b"x", Some(0))), Code::Missing);
        assert_eq!(root.is_file(), root_is_a_file);
        assert!(!root.is_dir());
    }
}

#[test]
fn clean_removes_our_temporary_files_and_no_others() {
    let root = Scratch::new();
    let root = &root.0;
    let kept = [
        ".syncthing.2026-12.jsonl.tmp",
        "2026-12.jsonl",
        "~syncthing~x.tmp",
    ];
    let dir = root.join("v1/a1a1a1a1a1a1a1a1");
    fs::create_dir_all(&dir).unwrap();
    fs::create_dir_all(root.join("reports")).unwrap();
    for name in kept {
        fs::write(dir.join(name), "x").unwrap();
    }
    fs::write(dir.join(".syncthing.apcy-12-34.tmp"), "half").unwrap();
    fs::write(root.join("reports/.syncthing.apcy-9-9.tmp"), "half").unwrap();
    clean(root, paths::folder_dir).unwrap();
    let mut left: Vec<String> = fs::read_dir(&dir)
        .unwrap()
        .map(|entry| entry.unwrap().file_name().into_string().unwrap())
        .collect();
    left.sort();
    assert_eq!(left, kept);
    assert!(fs::read_dir(root.join("reports")).unwrap().next().is_none());
}

/// Root may write anywhere, so this skips as root; `tools/desktop-linux.sh test` runs it again as nobody.
#[test]
fn withdrawn_permission_is_reported() {
    let scratch = Scratch::new();
    let root = &scratch.0;
    append(root, LOG, b"one\n", 0).unwrap();
    let dir = root.join("v1/a1a1a1a1a1a1a1a1");
    let mode =
        |path: &Path, bits| fs::set_permissions(path, fs::Permissions::from_mode(bits)).unwrap();
    mode(&dir, 0o555);
    if fs::write(dir.join("probe"), "").is_ok() {
        assert!(std::env::var_os("APCY_UNPRIVILEGED").is_none());
        eprintln!("skipped: this user writes into read-only directories");
        return;
    }
    mode(&root.join(LOG), 0o444);
    assert_eq!(code(append(root, LOG, b"x", 4)), Code::NoPermission);
    assert_eq!(code(replace(root, LOG, b"x", None)), Code::NoPermission);
    mode(&dir, 0o000);
    assert_eq!(code(read(root, LOG, 0, 9)), Code::NoPermission);
    assert_eq!(
        code(list(root, paths::folder_read, paths::folder_dir)),
        Code::NoPermission
    );
    mode(&dir, 0o755);
    assert_eq!(contents(root, LOG), "one\n");
}

/// Needs `APCY_TINY_DIR`, a directory on a file system of a few pages, such as
/// `podman run --tmpfs /tiny:size=64k`. `tools/desktop-linux.sh test` gives one.
#[test]
fn a_full_disk_is_no_space_and_keeps_what_was_there() {
    let Some(base) = std::env::var_os("APCY_TINY_DIR") else {
        eprintln!("skipped: APCY_TINY_DIR is not set");
        return;
    };
    let scratch = Scratch::under(Path::new(&base));
    let root = &scratch.0;
    let big = vec![b'x'; 1 << 20];
    append(root, LOG, b"one\n", 0).unwrap();
    replace(root, REPORT, b"report", None).unwrap();

    assert_eq!(code(append(root, LOG, &big, 4)), Code::NoSpace);
    assert_eq!(contents(root, LOG), "one\n", "the short write is cut off");
    assert_eq!(append(root, LOG, b"two\n", 4).unwrap(), 8);

    assert_eq!(code(replace(root, REPORT, &big, None)), Code::NoSpace);
    assert_eq!(contents(root, REPORT), "report");
    assert_eq!(names(root).len(), 5, "{:?}", names(root));
}

/// Needs `APCY_RO_DIR`, a read-only mount holding `v1/a1a1a1a1a1a1a1a1/2026-12.jsonl` with `one\n`.
#[test]
fn a_read_only_mount_is_read_only() {
    let Some(root) = std::env::var_os("APCY_RO_DIR") else {
        eprintln!("skipped: APCY_RO_DIR is not set");
        return;
    };
    let root = Path::new(&root);
    assert_eq!(listed(root), [LOG]);
    assert_eq!(read(root, LOG, 0, 99).unwrap().text, "one\n");
    assert_eq!(code(append(root, LOG, b"x", 4)), Code::ReadOnly);
    assert_eq!(code(replace(root, LOG, b"x", None)), Code::ReadOnly);
    assert_eq!(code(replace(root, REPORT, b"x", Some(0))), Code::ReadOnly);
}

/// One append of the kill test, long enough for a kill to land inside it.
const CHUNK: usize = 8 << 20;
/// The writer stops after this many, so that it never fills the tmpfs.
const CHUNKS: usize = 12;

fn chunk(number: usize) -> Vec<u8> {
    let mut bytes = format!("{number:08} ").into_bytes();
    bytes.resize(CHUNK - 1, b'a' + (number % 26) as u8);
    bytes.push(b'\n');
    bytes
}

fn version(number: usize) -> Vec<u8> {
    format!("{number:07}\n").into_bytes().repeat(8192)
}

/// Appends and replaces in turn, naming each round that both calls finished. Only the test below runs it.
#[test]
#[ignore]
fn writes_until_killed() {
    let Some(root) = std::env::var_os("APCY_KILL_DIR") else {
        return;
    };
    let root = Path::new(&root);
    for number in 0..CHUNKS {
        append(root, LOG, &chunk(number), (number * CHUNK) as u64).unwrap();
        replace(root, REPORT, &version(number), None).unwrap();
        println!("ACK:{number}");
    }
}

/// Needs `APCY_TMPFS_DIR`, a directory on a tmpfs of about 128 MB. On a copy-on-write disk a kill seldom lands
/// inside a write.
#[test]
fn a_kill_leaves_the_old_content_and_at_most_part_of_the_new() {
    let Some(base) = std::env::var_os("APCY_TMPFS_DIR") else {
        // Past libtest's capture, so that a run without the tmpfs says so.
        let _ = writeln!(
            std::io::stderr(),
            "skipped the kill test: APCY_TMPFS_DIR is not set"
        );
        return;
    };
    const KILLS: u64 = 40;
    let mut inside = 0;
    for round in 0..KILLS {
        let scratch = Scratch::under(Path::new(&base));
        let root = &scratch.0;
        let mut child = Command::new(std::env::current_exe().unwrap())
            .args(["--exact", "trainer::store::tests::writes_until_killed"])
            .args(["--ignored", "--nocapture", "--test-threads=1"])
            .env("APCY_KILL_DIR", root)
            .stdout(Stdio::piped())
            .spawn()
            .unwrap();
        let mut lines = BufReader::new(child.stdout.take().unwrap()).lines();
        let acked = |line: String| {
            line.split_once("ACK:")
                .map(|(_, n)| n.parse::<usize>().unwrap())
        };
        let mut last = lines
            .by_ref()
            .find_map(|line| acked(line.unwrap()))
            .expect("the writer finished a round");
        if round % 2 == 0 {
            // Kill as soon as an append is under way.
            while fs::metadata(root.join(LOG)).unwrap().len() % CHUNK as u64 == 0
                && child.try_wait().unwrap().is_none()
            {}
        } else {
            // Spread the other kills over time, so that they land in the steps of replace too.
            std::thread::sleep(Duration::from_micros(round * 997 % 20_000));
        }
        child.kill().unwrap();
        child.wait().unwrap();
        last = lines
            .filter_map(|line| acked(line.unwrap()))
            .last()
            .unwrap_or(last);

        let log = fs::read(root.join(LOG)).unwrap();
        inside += usize::from(log.len() % CHUNK != 0);
        assert!(
            log.len() >= (last + 1) * CHUNK,
            "nothing acknowledged is lost"
        );
        for (number, part) in log.chunks(CHUNK).enumerate() {
            assert!(
                chunk(number).starts_with(part),
                "round {round}, chunk {number}"
            );
        }
        let report = fs::read(root.join(REPORT)).unwrap();
        assert!(
            (last..=last + 1).any(|number| report == version(number)),
            "a replaced file is one whole version ({} bytes, last {last})",
            report.len()
        );
        clean(root, paths::folder_dir).unwrap();
        assert_eq!(names(root).len(), 5, "{:?}", names(root));
    }
    let _ = writeln!(
        std::io::stderr(),
        "kill test: {inside} of {KILLS} kills ended inside a write"
    );
    assert!(inside > 0, "no kill landed inside a write");
}
