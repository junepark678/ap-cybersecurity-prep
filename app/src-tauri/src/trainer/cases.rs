//! `app/src/native/folder-cases.json`, the cases both platforms' folders answer alike. Here they run over the Linux
//! folder and over Android's file logic with a directory in place of the provider. On an emulator
//! `app/scripts/android/folder-cases.mjs` runs the same file through the commands.

use std::cell::Cell;
use std::collections::BTreeMap;
use std::fs::{self, File, OpenOptions};
use std::path::{Path, PathBuf};
use std::time::{Duration, SystemTime, UNIX_EPOCH};

use serde::Deserialize;
use tauri::ipc::InvokeResponseBody;

use super::folder_android::{self as android, Node, Tree};
use super::store::{self, tests::Scratch, Chunk, Code, Entry, Failure, Result};
use super::{check, check_folder_write, folder, paths, FolderState, Status};

#[derive(Deserialize)]
struct Table {
    device: String,
    cases: Vec<Case>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Case {
    name: String,
    /// What another program has put into the folder.
    #[serde(default)]
    files: BTreeMap<String, String>,
    #[serde(default)]
    dirs: Vec<String>,
    /// `gone`: chosen, then removed. `none`: none chosen.
    folder: Option<String>,
    steps: Vec<Step>,
}

/// One of `call`, `status` and `file`, and what it is to give.
#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
struct Step {
    call: Option<String>,
    #[serde(default)]
    args: Args,
    status: Option<WantStatus>,
    file: Option<String>,
    content: Option<String>,
    error: Option<Code>,
    returns: Option<u64>,
    read: Option<WantRead>,
    /// The files a list gives, each with its size.
    sizes: Option<BTreeMap<String, u64>>,
}

#[derive(Debug, Default, Deserialize)]
#[serde(rename_all = "camelCase", default, deny_unknown_fields)]
struct Args {
    path: String,
    text: String,
    offset: u64,
    max: u64,
    expected_size: Option<u64>,
}

#[derive(Debug, Deserialize)]
struct WantStatus {
    state: FolderState,
    nested: Option<String>,
    #[serde(default)]
    marker: bool,
}

#[derive(Debug, Deserialize)]
struct WantRead {
    text: String,
    eof: bool,
}

/// A platform's side of the folder commands.
trait Folder {
    fn status(&self) -> Result<Status>;
    fn list(&self) -> Result<Vec<Entry>>;
    fn read(&self, path: &str, offset: u64, max: u64) -> Result<Chunk>;
    fn append(&self, path: &str, text: &str, expected: u64) -> Result<u64>;
    fn replace(&self, path: &str, text: &str, expected: Option<u64>) -> Result<()>;
}

/// Linux, over its app data directory.
struct Linux(PathBuf);

impl Folder for Linux {
    fn status(&self) -> Result<Status> {
        folder::status(&self.0)
    }
    fn list(&self) -> Result<Vec<Entry>> {
        folder::list(&self.0)
    }
    fn read(&self, path: &str, offset: u64, max: u64) -> Result<Chunk> {
        folder::read(&self.0, path, offset, max)
    }
    fn append(&self, path: &str, text: &str, expected: u64) -> Result<u64> {
        folder::append(&self.0, path, text, expected)
    }
    fn replace(&self, path: &str, text: &str, expected: Option<u64>) -> Result<()> {
        folder::replace(&self.0, path, text, expected)
    }
}

/// How a provider may differ from Android's own.
#[derive(Clone, Copy, Default, PartialEq)]
enum Quirk {
    #[default]
    None,
    /// `wa` opens at the start of the file.
    NoAppend,
    /// `wa` empties the file.
    Truncates,
    /// The next new document gets another name.
    Renames,
    /// A file does not open by its path, though it is there.
    NoPath,
}

/// A directory as a tree of documents: an id is the path below it. It renames on a taken name, as a provider does.
struct Provider {
    root: PathBuf,
    quirk: Cell<Quirk>,
    /// How often `children` was asked.
    queries: Cell<usize>,
}

impl Provider {
    fn new(root: &Path, quirk: Quirk) -> Self {
        Self {
            root: root.to_owned(),
            quirk: Cell::new(quirk),
            queries: Cell::new(0),
        }
    }
}

impl Tree for Provider {
    fn children(&self, dir: Option<&str>) -> Result<Vec<Node>> {
        self.queries.set(self.queries.get() + 1);
        let dir = dir.unwrap_or("");
        let mut nodes = Vec::new();
        for entry in fs::read_dir(self.root.join(dir))? {
            let entry = entry?;
            let name = entry.file_name().into_string().unwrap();
            let meta = entry.metadata()?;
            nodes.push(Node {
                id: Path::new(dir).join(&name).to_str().unwrap().to_owned(),
                name,
                dir: meta.is_dir(),
                size: meta.len(),
                mtime: millis(meta.modified()?),
            });
        }
        Ok(nodes)
    }

    fn open(&self, id: &str, mode: &str) -> Result<File> {
        let mut options = OpenOptions::new();
        match (mode, self.quirk.get()) {
            ("r", _) => options.read(true),
            ("rw", _) => options.read(true).write(true),
            ("wa", Quirk::NoAppend) => options.write(true),
            ("wa", Quirk::Truncates) => options.write(true).truncate(true),
            ("wa", _) => options.append(true),
            other => panic!("unexpected mode {}", other.0),
        };
        Ok(options.open(self.root.join(id))?)
    }

    /// Only Android's own provider has ids that are paths.
    fn open_at(&self, path: &str) -> Result<Option<File>> {
        match self.quirk.get() {
            Quirk::None => self.open(path, "r").map(Some),
            Quirk::NoPath => Err(Failure::new(Code::Io, "the provider failed")),
            _ => Ok(None),
        }
    }

    fn create(&self, parent: Option<&str>, name: &str, dir: bool) -> Result<Node> {
        let parent = Path::new(parent.unwrap_or(""));
        let taken = self.root.join(parent).join(name).exists();
        // Renaming happens once. The other quirks are how the provider always opens.
        let renames = self.quirk.get() == Quirk::Renames;
        if renames {
            self.quirk.set(Quirk::None);
        }
        let name = if taken || renames {
            format!("{name} (1)")
        } else {
            name.to_owned()
        };
        let id = parent.join(&name).to_str().unwrap().to_owned();
        if dir {
            fs::create_dir(self.root.join(&id))?;
        } else {
            File::create_new(self.root.join(&id))?;
        }
        Ok(Node {
            id,
            name,
            dir,
            size: 0,
            mtime: 1,
        })
    }

    fn remove(&self, id: &str) -> Result<()> {
        let path = self.root.join(id);
        if path.is_dir() {
            fs::remove_dir(path)?;
        } else {
            fs::remove_file(path)?;
        }
        Ok(())
    }
}

/// Android's commands over a `Provider`, with no tree when none is chosen.
struct Android(Option<Provider>);

impl Android {
    fn tree(&self) -> Result<&Provider> {
        self.0
            .as_ref()
            .ok_or_else(|| Failure::new(Code::Missing, "no folder is chosen"))
    }
}

impl Folder for Android {
    fn status(&self) -> Result<Status> {
        let Some(tree) = &self.0 else {
            return Ok(Status {
                state: FolderState::Off,
                label: None,
                nested: None,
                marker: false,
            });
        };
        let state = if tree.root.is_dir() {
            FolderState::Ready
        } else {
            FolderState::Missing
        };
        let label = tree.root.display().to_string();
        Ok(android::status_in(tree, state, label))
    }
    fn list(&self) -> Result<Vec<Entry>> {
        android::list_in(self.tree()?)
    }
    fn read(&self, path: &str, offset: u64, max: u64) -> Result<Chunk> {
        android::read_in(self.tree()?, path, offset, max)
    }
    fn append(&self, path: &str, text: &str, expected: u64) -> Result<u64> {
        android::append_in(self.tree()?, path, text.as_bytes(), expected)
    }
    fn replace(&self, path: &str, text: &str, expected: Option<u64>) -> Result<()> {
        android::replace_in(self.tree()?, path, text.as_bytes(), expected)
    }
}

enum Gave {
    Nothing,
    Size(u64),
    Read(Chunk),
    List(Vec<Entry>),
}

fn millis(time: SystemTime) -> u64 {
    time.duration_since(UNIX_EPOCH).unwrap().as_millis() as u64
}

/// One command, with the checks the command layer makes first.
fn call(data: &Path, folder: &dyn Folder, command: &str, args: &Args) -> Result<Gave> {
    let (path, text, size) = (&args.path, &args.text, args.expected_size);
    Ok(match command {
        "private_list" => Gave::List(store::list(data, paths::private, paths::private_dir)?),
        "private_read" => {
            check(paths::private(path))?;
            Gave::Read(store::read(data, path, args.offset, args.max)?)
        }
        "private_append" => {
            check(paths::private(path))?;
            let size = store::append(data, path, text.as_bytes(), size.unwrap())?;
            Gave::Size(size)
        }
        "private_replace" => {
            check(paths::private(path))?;
            store::replace(data, path, text.as_bytes(), size)?;
            Gave::Nothing
        }
        "folder_list" => Gave::List(folder.list()?),
        "folder_read" => {
            check(paths::folder_read(path))?;
            Gave::Read(folder.read(path, args.offset, args.max)?)
        }
        "folder_append" => {
            check_folder_write(data, path)?;
            Gave::Size(folder.append(path, text, size.unwrap())?)
        }
        "folder_replace" => {
            check_folder_write(data, path)?;
            folder.replace(path, text, size)?;
            Gave::Nothing
        }
        other => panic!("unknown command {other}"),
    })
}

fn run(platform: &str, open: impl Fn(&Path, Option<&Path>) -> Box<dyn Folder>) {
    let shared = include_str!("../../../src/native/folder-cases.json").to_owned();
    let table: Table = InvokeResponseBody::Json(shared).deserialize().unwrap();
    assert!(!table.cases.is_empty());
    for case in &table.cases {
        // Every file a case lists was written after this. A file system's clock may lag a little.
        let started = millis(SystemTime::now() - Duration::from_secs(2));
        let (data, outer) = (Scratch::new(), Scratch::new());
        let (data, root) = (&data.0, outer.0.join("apcy-cases"));
        fs::create_dir(&root).unwrap();
        for (path, text) in &case.files {
            let path = root.join(path);
            fs::create_dir_all(path.parent().unwrap()).unwrap();
            fs::write(path, text).unwrap();
        }
        for dir in &case.dirs {
            fs::create_dir_all(root.join(dir)).unwrap();
        }
        let id = format!(r#"{{"v":1,"dev":"{}"}}"#, table.device);
        store::replace(data, "trainer/device.json", id.as_bytes(), None).unwrap();
        let chosen = (case.folder.as_deref() != Some("none")).then_some(root.as_path());
        let folder = open(data, chosen);
        if case.folder.as_deref() == Some("gone") {
            fs::remove_dir_all(&root).unwrap();
        }
        for (at, step) in case.steps.iter().enumerate() {
            let context = format!("{platform}: {}, step {at}: {step:?}", case.name);
            if let Some(want) = &step.status {
                let status = folder.status().unwrap();
                assert_eq!(status.state, want.state, "{context}");
                assert_eq!(status.nested, want.nested, "{context}");
                assert_eq!(status.marker, want.marker, "{context}");
                let labelled = status
                    .label
                    .is_some_and(|label| label.ends_with("apcy-cases"));
                assert_eq!(labelled, chosen.is_some(), "{context}");
            } else if let Some(file) = &step.file {
                let found = fs::read_to_string(root.join(file)).ok();
                assert_eq!(found, step.content, "{context}");
            } else {
                let command = step.call.as_deref().unwrap();
                match call(data, folder.as_ref(), command, &step.args) {
                    Err(failure) => {
                        assert_eq!(Some(failure.code), step.error, "{context}: {failure:?}")
                    }
                    Ok(gave) => {
                        assert_eq!(None, step.error, "{context}: was to fail");
                        match gave {
                            Gave::Nothing => {}
                            Gave::Size(size) => assert_eq!(Some(size), step.returns, "{context}"),
                            Gave::Read(chunk) => {
                                let want = step.read.as_ref().unwrap();
                                assert_eq!(chunk.text, want.text, "{context}");
                                assert_eq!(chunk.eof, want.eof, "{context}");
                            }
                            Gave::List(entries) => {
                                let now = millis(SystemTime::now());
                                for entry in &entries {
                                    let timely = (started..=now).contains(&entry.mtime);
                                    assert!(timely, "{context}: {entry:?}");
                                }
                                let sizes: BTreeMap<_, _> = entries
                                    .into_iter()
                                    .map(|entry| (entry.path, entry.size))
                                    .collect();
                                assert_eq!(Some(&sizes), step.sizes.as_ref(), "{context}")
                            }
                        }
                    }
                }
            }
        }
    }
}

#[test]
fn the_folder_cases_on_linux() {
    run("linux", |data, chosen| {
        if let Some(chosen) = chosen {
            folder::remember(data, chosen).unwrap();
        }
        Box::new(Linux(data.to_owned()))
    });
}

#[test]
fn the_folder_cases_over_a_provider() {
    for (name, quirk) in [("android", Quirk::None), ("no append", Quirk::NoAppend)] {
        run(name, |_, chosen| {
            Box::new(Android(chosen.map(|root| Provider::new(root, quirk))))
        });
    }
}

const LOG: &str = "v1/a1a1a1a1a1a1a1a1/2026-12.jsonl";

#[test]
fn a_file_that_changed_since_it_was_listed_is_read_as_it_is_now_or_missing() {
    const OTHER: &str = "v1/b2b2b2b2b2b2b2b2/2026-12.jsonl";
    // Where a file does not open by its path, for whatever reason, a query for each level finds it.
    for (quirk, queries) in [(Quirk::None, 0), (Quirk::NoAppend, 3), (Quirk::NoPath, 3)] {
        let root = Scratch::new();
        let tree = Provider::new(&root.0, quirk);
        let read = |path| android::read_in(&tree, path, 0, 100).map(|chunk| chunk.text);
        android::append_in(&tree, LOG, b"one\n", 0).unwrap();
        android::append_in(&tree, OTHER, b"other\n", 0).unwrap();
        assert_eq!(android::list_in(&tree).unwrap().len(), 2);
        tree.queries.set(0);
        assert_eq!(read(LOG).unwrap(), "one\n");
        assert_eq!(tree.queries.get(), queries);
        // Replaced as Syncthing does it: another file is renamed over it.
        let temporary = root.0.join("v1/.syncthing.tmp");
        fs::write(&temporary, "one\ntwo\n").unwrap();
        fs::rename(&temporary, root.0.join(LOG)).unwrap();
        assert_eq!(read(LOG).unwrap(), "one\ntwo\n");
        // Moved over the other one.
        fs::rename(root.0.join(LOG), root.0.join(OTHER)).unwrap();
        assert_eq!(read(LOG).unwrap_err().code, Code::Missing);
        assert_eq!(read(OTHER).unwrap(), "one\ntwo\n");
        // Deleted, and then with its directory.
        fs::remove_file(root.0.join(OTHER)).unwrap();
        assert_eq!(read(OTHER).unwrap_err().code, Code::Missing);
        fs::remove_dir_all(root.0.join("v1")).unwrap();
        assert_eq!(read(OTHER).unwrap_err().code, Code::Missing);
    }
}

#[test]
fn a_provider_that_empties_on_append_is_noticed_and_the_file_written_anew() {
    let root = Scratch::new();
    let tree = Provider::new(&root.0, Quirk::Truncates);
    android::append_in(&tree, LOG, b"one\n", 0).unwrap();
    let failure = android::append_in(&tree, LOG, b"two\n", 4).unwrap_err();
    assert_eq!(failure.code, Code::Io);
    // What the sync pass does next with a file that is not the start of its own.
    android::replace_in(&tree, LOG, b"one\ntwo\n", Some(0)).unwrap();
    assert_eq!(fs::read_to_string(root.0.join(LOG)).unwrap(), "one\ntwo\n");
    // Nothing to add opens the file for reading.
    assert_eq!(android::append_in(&tree, LOG, b"", 8).unwrap(), 8);
    assert_eq!(fs::read_to_string(root.0.join(LOG)).unwrap(), "one\ntwo\n");
}

#[test]
fn a_document_created_under_another_name_is_taken_back() {
    for path in ["v1", "v1/a1a1a1a1a1a1a1a1", LOG] {
        let root = Scratch::new();
        let tree = Provider::new(&root.0, Quirk::None);
        let existing = Path::new(path).parent().unwrap();
        fs::create_dir_all(root.0.join(existing)).unwrap();
        tree.quirk.set(Quirk::Renames);
        let failure = android::append_in(&tree, LOG, b"one\n", 0).unwrap_err();
        assert_eq!(failure.code, Code::Io, "{path}");
        assert!(!root.0.join(path).exists(), "{path}");
        let left = root.0.join(format!("{path} (1)"));
        assert!(!left.exists(), "{path}");
    }
}
