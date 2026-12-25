//! The GTK folder chooser.

use std::path::PathBuf;

use gtk::prelude::*;
use tauri::WebviewWindow;

use super::store::{Code, Failure, Result};

/// Asks for a folder in a modal dialog over `window`. `None` when the learner cancels or closes it.
pub async fn pick(window: WebviewWindow) -> Result<Option<PathBuf>> {
    let (send, mut receive) = tauri::async_runtime::channel(1);
    let shown = window.clone();
    window
        .run_on_main_thread(move || {
            let parent = shown.gtk_window().ok();
            let dialog = gtk::FileChooserDialog::new(
                Some("Choose the sync folder"),
                parent.as_ref(),
                gtk::FileChooserAction::SelectFolder,
            );
            dialog.add_button("_Cancel", gtk::ResponseType::Cancel);
            dialog.add_button("_Choose", gtk::ResponseType::Accept);
            dialog.set_default_response(gtk::ResponseType::Accept);
            dialog.set_modal(true);
            // Without a start folder GTK opens on an empty "Recent" list, where a typed location is ignored.
            dialog.set_current_folder(gtk::glib::home_dir());
            dialog.connect_response(move |dialog, response| {
                let folder = (response == gtk::ResponseType::Accept)
                    .then(|| dialog.filename())
                    .flatten();
                let _ = send.try_send(folder);
                // SAFETY: the dialog is ours and nothing uses it after its response.
                unsafe { dialog.destroy() };
            });
            dialog.show();
        })
        .map_err(|error| Failure::new(Code::Io, error))?;
    Ok(receive.recv().await.flatten())
}
