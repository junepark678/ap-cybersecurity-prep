//! The Trainer's native commands (ADR 0010 section 3.7). Every path is checked against `paths` before a disk is
//! touched. The private store is `store` over the app data directory. The sync folder is reached through `folder`,
//! the one part each platform has its own of: `folder` on Linux, `folder_android` over Android's folder picker.
//!
//! `build.rs`, `capabilities/main.json`, `app/scripts/check-desktop-config.mjs` and `check-android-config.mjs` name the
//! same commands.

#[cfg(test)]
mod cases;
#[cfg(target_os = "linux")]
mod folder;
/// Compiled for tests too: all but its plugin calls run over any tree of documents.
#[cfg(any(target_os = "android", test))]
mod folder_android;
mod paths;
#[cfg(target_os = "linux")]
mod picker_linux;
mod store;

#[cfg(target_os = "android")]
use folder_android as folder;

use std::path::{Path, PathBuf};
use std::sync::{Mutex, MutexGuard, PoisonError};

use serde::{Deserialize, Serialize};
use tauri::{ipc::InvokeResponseBody, AppHandle, Builder, Manager, State, WebviewWindow, Wry};

use store::{Chunk, Code, Entry, Failure, Result};

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "kebab-case")]
pub enum FolderState {
    Off,
    Ready,
    Missing,
    NoPermission,
    ReadOnly,
}

#[derive(Debug, Serialize)]
pub struct Status {
    pub state: FolderState,
    pub label: Option<String>,
    pub nested: Option<String>,
    /// Syncthing keeps this folder: it holds the `.stfolder` that Syncthing makes in each of its own. On Linux one in a
    /// folder above counts too. Android shows nothing above the chosen folder.
    pub marker: bool,
}

const MARKER: &str = ".stfolder";
/// The name that the steps give the shared folder.
const USUAL: &str = "apcy-sync";

/// The directory directly inside the chosen one that holds `v1/`, when the chosen one does not: the learner chose one
/// level too high (ADR 0010 C30). Before any progress is there, and with no marker in the chosen one, it is the usual
/// one or the only one with a marker. The second value is whether the chosen one holds a marker. `top` are the
/// directories of the chosen one, each with whatever `inside` needs to give the names of those below it. Hidden ones,
/// such as Syncthing's `.stversions`, are passed over.
fn look<T>(top: Vec<(String, T)>, inside: impl Fn(&T) -> Vec<String>) -> (Option<String>, bool) {
    let has = |wanted: &str| top.iter().any(|(name, _)| name == wanted);
    let marker = has(MARKER);
    if has("v1") {
        return (None, marker);
    }
    let mut below: Vec<_> = top
        .iter()
        .filter(|(name, _)| !name.starts_with('.'))
        .map(|(name, dir)| (name, inside(dir)))
        .collect();
    // Someone who shares other folders too is sent to the usual one first.
    below.sort_by_key(|(name, _)| (*name != USUAL, *name));
    let with = |wanted: &str| -> Vec<&str> {
        let holds = |names: &[String]| names.iter().any(|name| name == wanted);
        let found = below.iter().filter(|(_, names)| holds(names));
        found.map(|(name, _)| name.as_str()).collect()
    };
    let kept = || match with(MARKER)[..] {
        // Of several others, none is known to be the one.
        [name, ..] if name == USUAL => Some(name),
        [name] => Some(name),
        _ => None,
    };
    let progress = with("v1").first().copied();
    let found = progress.or_else(|| if marker { None } else { kept() });
    (found.map(str::to_owned), marker)
}

/// A writer holds its store's lock from the size check to the last byte. The two stores have a lock each, so that a
/// slow folder never holds up saving an answer.
#[derive(Default)]
struct Trainer {
    private_writes: Mutex<()>,
    folder_writes: Mutex<()>,
    /// GTK's cookie while the screen is kept awake.
    #[cfg(target_os = "linux")]
    awake: Mutex<Option<u32>>,
}

fn lock<T>(mutex: &Mutex<T>) -> MutexGuard<'_, T> {
    mutex.lock().unwrap_or_else(PoisonError::into_inner)
}

/// The app data directory, the one the webview keeps its storage in.
fn data_dir(app: &AppHandle) -> Result<PathBuf> {
    let dir = app
        .path()
        .app_data_dir()
        .map_err(|error| Failure::new(Code::Io, error))?;
    std::fs::create_dir_all(&dir)?;
    Ok(dir)
}

/// What `folder` needs to find the sync folder.
#[cfg(target_os = "linux")]
fn folder_of(app: &AppHandle) -> Result<PathBuf> {
    data_dir(app)
}

#[cfg(target_os = "android")]
fn folder_of(app: &AppHandle) -> Result<folder::Folder> {
    Ok(folder::Folder::new(app, data_dir(app)?))
}

fn check(allowed: bool) -> Result<()> {
    if allowed {
        Ok(())
    } else {
        Err(Failure::new(Code::BadPath, "not an allowed path"))
    }
}

/// Checks a folder write against this installation's id, read anew each time because the log may change it.
fn check_folder_write(data: &Path, path: &str) -> Result<()> {
    #[derive(Deserialize)]
    struct Device {
        dev: String,
    }
    let own = store::read(data, "trainer/device.json", 0, 4096)
        .ok()
        .and_then(|chunk| {
            InvokeResponseBody::Json(chunk.text)
                .deserialize::<Device>()
                .ok()
        })
        .map(|device| device.dev)
        .filter(|dev| paths::is_device(dev))
        .ok_or_else(|| Failure::new(Code::BadPath, "trainer/device.json names no device"))?;
    check(paths::folder_write(path, &own))
}

#[tauri::command(async)]
fn trainer_private_list(app: AppHandle) -> Result<Vec<Entry>> {
    store::list(&data_dir(&app)?, paths::private, paths::private_dir)
}

#[tauri::command(async)]
fn trainer_private_read(app: AppHandle, path: String, offset: u64, max: u64) -> Result<Chunk> {
    check(paths::private(&path))?;
    store::read(&data_dir(&app)?, &path, offset, max)
}

#[tauri::command(async)]
fn trainer_private_append(
    app: AppHandle,
    state: State<'_, Trainer>,
    path: String,
    text: String,
    expected_size: u64,
) -> Result<u64> {
    check(paths::private(&path))?;
    let _writing = lock(&state.private_writes);
    store::append(&data_dir(&app)?, &path, text.as_bytes(), expected_size)
}

#[tauri::command(async)]
fn trainer_private_replace(
    app: AppHandle,
    state: State<'_, Trainer>,
    path: String,
    text: String,
    expected_size: Option<u64>,
) -> Result<()> {
    check(paths::private(&path))?;
    let _writing = lock(&state.private_writes);
    store::replace(&data_dir(&app)?, &path, text.as_bytes(), expected_size)
}

#[tauri::command(async)]
fn trainer_folder_status(app: AppHandle) -> Result<Status> {
    folder::status(&folder_of(&app)?)
}

#[tauri::command]
async fn trainer_folder_pick(app: AppHandle, window: WebviewWindow) -> Result<&'static str> {
    Ok(if choose(app, window).await? {
        "picked"
    } else {
        "cancelled"
    })
}

/// Asks the learner for the folder and remembers it. False when they cancel.
#[cfg(target_os = "linux")]
async fn choose(app: AppHandle, window: WebviewWindow) -> Result<bool> {
    let Some(chosen) = picker_linux::pick(window).await? else {
        return Ok(false);
    };
    folder::remember(&data_dir(&app)?, &chosen)?;
    Ok(true)
}

#[cfg(target_os = "android")]
async fn choose(app: AppHandle, _window: WebviewWindow) -> Result<bool> {
    folder::pick(&folder_of(&app)?).await
}

#[tauri::command(async)]
fn trainer_folder_forget(app: AppHandle) -> Result<()> {
    folder::forget(&folder_of(&app)?)
}

#[tauri::command(async)]
fn trainer_folder_list(app: AppHandle) -> Result<Vec<Entry>> {
    folder::list(&folder_of(&app)?)
}

#[tauri::command(async)]
fn trainer_folder_read(app: AppHandle, path: String, offset: u64, max: u64) -> Result<Chunk> {
    check(paths::folder_read(&path))?;
    folder::read(&folder_of(&app)?, &path, offset, max)
}

#[tauri::command(async)]
fn trainer_folder_append(
    app: AppHandle,
    state: State<'_, Trainer>,
    path: String,
    text: String,
    expected_size: u64,
) -> Result<u64> {
    let data = data_dir(&app)?;
    check_folder_write(&data, &path)?;
    let _writing = lock(&state.folder_writes);
    folder::append(&folder_of(&app)?, &path, &text, expected_size)
}

#[tauri::command(async)]
fn trainer_folder_replace(
    app: AppHandle,
    state: State<'_, Trainer>,
    path: String,
    text: String,
    expected_size: Option<u64>,
) -> Result<()> {
    let data = data_dir(&app)?;
    check_folder_write(&data, &path)?;
    let _writing = lock(&state.folder_writes);
    folder::replace(&folder_of(&app)?, &path, &text, expected_size)
}

#[derive(Serialize)]
struct DeviceInfo {
    name: String,
    platform: &'static str,
    app: String,
    webview: String,
}

#[tauri::command(async)]
fn trainer_device_info(app: AppHandle) -> Result<DeviceInfo> {
    let (name, webview) = device(&app)?;
    Ok(DeviceInfo {
        name,
        platform: std::env::consts::OS,
        app: app.package_info().version.to_string(),
        webview,
    })
}

/// The device's name and the webview's version.
#[cfg(target_os = "linux")]
fn device(_app: &AppHandle) -> Result<(String, String)> {
    Ok((
        gtk::glib::host_name().into(),
        tauri::webview_version().unwrap_or_default(),
    ))
}

#[cfg(target_os = "android")]
fn device(app: &AppHandle) -> Result<(String, String)> {
    folder::device(&folder_of(app)?)
}

/// Keeps the screen from blanking while `on`. A session with nothing to ask resolves all the same. GTK runs on the
/// main thread, which is where a command that is not `async` runs.
#[cfg(target_os = "linux")]
#[tauri::command]
fn trainer_keep_awake(window: WebviewWindow, state: State<'_, Trainer>, on: bool) -> Result<()> {
    use gtk::prelude::{GtkApplicationExt, GtkWindowExt};
    let window = window
        .gtk_window()
        .map_err(|error| Failure::new(Code::Io, error))?;
    let Some(application) = window.application() else {
        return Err(Failure::new(Code::Io, "the window has no application"));
    };
    let mut held = lock(&state.awake);
    match (on, *held) {
        (true, None) => {
            let cookie = application.inhibit(
                Some(&window),
                gtk::ApplicationInhibitFlags::IDLE,
                Some("Focus session"),
            );
            *held = (cookie != 0).then_some(cookie);
        }
        (false, Some(cookie)) => {
            application.uninhibit(cookie);
            *held = None;
        }
        _ => {}
    }
    Ok(())
}

/// Off the main thread, where waiting for the plugin would never end.
#[cfg(target_os = "android")]
#[tauri::command(async)]
fn trainer_keep_awake(app: AppHandle, on: bool) -> Result<()> {
    folder::keep_awake(&folder_of(&app)?, on)
}

/// Adds the commands and their state to the shell.
pub fn install(builder: Builder<Wry>) -> Builder<Wry> {
    #[cfg(target_os = "android")]
    let builder = builder.plugin(folder::plugin());
    builder
        .manage(Trainer::default())
        .invoke_handler(tauri::generate_handler![
            trainer_private_list,
            trainer_private_read,
            trainer_private_append,
            trainer_private_replace,
            trainer_folder_status,
            trainer_folder_pick,
            trainer_folder_forget,
            trainer_folder_list,
            trainer_folder_read,
            trainer_folder_append,
            trainer_folder_replace,
            trainer_device_info,
            trainer_keep_awake,
        ])
}

/// At start, removes the temporary files a killed write left. Off the main thread, as the folder may be slow.
pub fn clean_up(app: &AppHandle) {
    let app = app.clone();
    std::thread::spawn(move || {
        let Ok(data) = data_dir(&app) else { return };
        let state = app.state::<Trainer>();
        {
            let _writing = lock(&state.private_writes);
            let _ = store::clean(&data, paths::private_dir);
        }
        let _writing = lock(&state.folder_writes);
        // Without a folder, or with one that is away, there is nothing to do until a later start.
        let _ = folder_of(&app).and_then(|folder| folder::clean(&folder));
    });
}

#[cfg(test)]
mod tests {
    use super::*;
    use store::tests::Scratch;

    #[test]
    fn folder_writes_follow_the_id_in_device_json() {
        let data = Scratch::new();
        let data = &data.0;
        let mine = "v1/a1a1a1a1a1a1a1a1/2026-12.jsonl";
        let other = "v1/b2b2b2b2b2b2b2b2/2026-12.jsonl";
        let code = |path| check_folder_write(data, path).map_err(|failure| failure.code);
        let identify = |text: &str| {
            store::replace(data, "trainer/device.json", text.as_bytes(), None).unwrap()
        };
        assert_eq!(
            code(mine),
            Err(Code::BadPath),
            "with no id nothing is writable"
        );
        identify(r#"{"v":1,"dev":"a1a1a1a1a1a1a1a1"}"#);
        assert_eq!(code(mine), Ok(()));
        assert_eq!(code(other), Err(Code::BadPath));
        identify(r#"{"v":1,"dev":"b2b2b2b2b2b2b2b2"}"#);
        assert_eq!(code(mine), Err(Code::BadPath));
        assert_eq!(code(other), Ok(()));
        for broken in ["", "{", r#"{"v":1}"#, r#"{"v":1,"dev":"../../x"}"#] {
            identify(broken);
            assert_eq!(code(other), Err(Code::BadPath), "{broken}");
        }
    }
}
