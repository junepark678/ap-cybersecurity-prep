// The window and its native hooks (ADR 0002 section 3).

mod export;
mod guard;
#[cfg(target_os = "linux")]
mod marking_status;
mod platform;
mod print;
mod trainer;

use tauri::{webview::NewWindowResponse, Manager, WebviewWindowBuilder};

fn main() {
    let builder = tauri::Builder::default()
        // Must be registered first: a second launch hands over and exits.
        .plugin(tauri_plugin_single_instance::init(|app, _args, _cwd| {
            if let Some(window) = app.get_webview_window("main") {
                let _ = window.unminimize();
                let _ = window.set_focus();
            }
        }));
    trainer::install(builder)
        .setup(|app| {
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
            let download_entry = entry.clone();
            let exports = export::Exports::default();
            let window = WebviewWindowBuilder::from_config(app.handle(), &config)?
                .on_navigation(move |url| guard::allows_navigation(url, &entry))
                .on_download(move |webview, event| {
                    let dir = export::downloads(&webview);
                    exports.handle(event, &download_entry, dir, |folder| {
                        platform::tell_export_kept(&webview, folder)
                    })
                })
                .on_new_window(|_url, _features| NewWindowResponse::Deny)
                .build()?;
            platform::refuse_blob_documents(&window);
            platform::print_to_downloads(&window);
            #[cfg(target_os = "linux")]
            marking_status::install(&window);
            Ok(())
        })
        .run(tauri::generate_context!())
        .expect("the desktop shell failed to start");
}
