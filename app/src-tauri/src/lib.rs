// The window and its native hooks (ADR 0002 section 3). Linux has export,
// print, single-instance and the Trainer's commands (ADR 0010 section 3.7);
// the Android shell (#541) has none of them yet.

#[cfg(target_os = "linux")]
mod export;
mod guard;
#[cfg(target_os = "linux")]
mod marking_status;
#[cfg(target_os = "linux")]
mod platform;
#[cfg(target_os = "linux")]
mod print;
#[cfg(target_os = "linux")]
mod trainer;

#[cfg(target_os = "linux")]
use tauri::Manager;
use tauri::{webview::NewWindowResponse, WebviewWindowBuilder};

/// What the Android placeholder page shows, to prove the native bridge works.
#[cfg(target_os = "android")]
#[tauri::command]
fn shell_info() -> String {
    format!("{} {}", std::env::consts::OS, std::env::consts::ARCH)
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    let builder = tauri::Builder::default();
    // Must be registered first: a second launch hands over and exits.
    #[cfg(target_os = "linux")]
    let builder = builder.plugin(tauri_plugin_single_instance::init(|app, _args, _cwd| {
        if let Some(window) = app.get_webview_window("main") {
            let _ = window.unminimize();
            let _ = window.set_focus();
        }
    }));
    #[cfg(target_os = "linux")]
    let builder = trainer::install(builder);
    // Tauri keeps only the last invoke handler: the Trainer's stays off Android until #542.
    #[cfg(target_os = "android")]
    let builder = builder.invoke_handler(tauri::generate_handler![shell_info]);
    builder
        .setup(|app| {
            #[cfg(target_os = "linux")]
            trainer::clean_up(app.handle());
            // `create: false` in tauri.conf.json: the hooks attach only at build time.
            let config = app
                .config()
                .app
                .windows
                .first()
                .ok_or("no window in tauri.conf.json")?
                .clone();
            let entry = guard::entry_url();
            let window = WebviewWindowBuilder::from_config(app.handle(), &config)?
                .on_new_window(|_url, _features| NewWindowResponse::Deny);
            #[cfg(target_os = "linux")]
            let window = {
                let download_entry = entry.clone();
                let exports = export::Exports::default();
                window.on_download(move |webview, event| {
                    let dir = export::downloads(&webview);
                    exports.handle(event, &download_entry, dir, |folder| {
                        platform::tell_export_kept(&webview, folder)
                    })
                })
            };
            let window = window
                .on_navigation(move |url| guard::allows_navigation(url, &entry))
                .build()?;
            #[cfg(target_os = "linux")]
            {
                platform::refuse_blob_documents(&window);
                platform::print_to_downloads(&window);
                marking_status::install(&window);
            }
            #[cfg(not(target_os = "linux"))]
            let _ = window;
            Ok(())
        })
        .run(tauri::generate_context!())
        .expect("the app shell failed to start");
}
