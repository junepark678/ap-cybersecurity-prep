// The window, its two hooks and the single-instance guard (ADR 0002 section 3).
// The page calls no Tauri API; guard.rs checks URLs, export.rs handles downloads
// and print.rs stages and publishes the PDF that "Print summary" saves by default.

mod export;
mod guard;
mod platform;
mod print;

use tauri::{webview::NewWindowResponse, Manager, WebviewWindowBuilder};

fn main() {
    tauri::Builder::default()
        // Must be registered first: a second launch hands over and exits.
        .plugin(tauri_plugin_single_instance::init(|app, _args, _cwd| {
            if let Some(window) = app.get_webview_window("main") {
                let _ = window.unminimize();
                let _ = window.set_focus();
            }
        }))
        .setup(|app| {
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
            Ok(())
        })
        .run(tauri::generate_context!())
        .expect("the desktop shell failed to start");
}
