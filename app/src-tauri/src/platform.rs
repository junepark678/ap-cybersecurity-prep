//! The platform policy layer below `on_navigation` (ADR 0002 section 3).
//!
//! `on_navigation` lets a marked own-origin blob through so that an
//! `<a download>` export reaches the download hook. The same URL opened as a
//! document (a link without `download`, `location.href`) would then replace the
//! exam page, so the response is refused here, where the engine tells a
//! document load from a download. WebKitGTK supplies this response policy.
//!
//! It also presets GTK's print dialog so that a printed summary or grading copy
//! is staged in Downloads and published there once printing has finished (#307),
//! and says where a printed file or an export was kept if it could not be
//! published.

use std::path::Path;

use tauri::{Manager, Runtime, Webview, WebviewWindow};

pub fn refuse_blob_documents(window: &WebviewWindow) {
    use webkit2gtk::{
        glib::prelude::Cast, PolicyDecisionExt, PolicyDecisionType, ResponsePolicyDecision,
        ResponsePolicyDecisionExt, URIResponseExt, WebViewExt,
    };
    let _ = window.with_webview(|webview| {
        webview.inner().connect_decide_policy(|_, decision, kind| {
            if kind != PolicyDecisionType::Response {
                return false;
            }
            let blob = decision
                .downcast_ref::<ResponsePolicyDecision>()
                .and_then(|response| response.response())
                .and_then(|response| response.uri())
                .is_some_and(|uri| uri.starts_with("blob:"));
            if blob {
                decision.ignore();
            }
            blob
        });
    });
}

/// The page draws with 2D canvas and SVG only. A WebGL context needs a graphics
/// driver, and WebKit ends the web process when it cannot start one, so there is
/// none to ask for.
pub fn turn_off_webgl(window: &WebviewWindow) {
    use webkit2gtk::{SettingsExt, WebViewExt};
    let _ = window.with_webview(|webview| {
        if let Some(settings) = WebViewExt::settings(&webview.inner()) {
            settings.set_enable_webgl(false);
        }
    });
}

/// The results' print buttons call `window.print()`, and WebKitGTK then runs
/// GTK's print dialog. Left alone, its Print to File writes `output.pdf` into
/// whatever directory the app was started from. Preselect Print to File, as a
/// PDF in a private stage inside Downloads, and publish whatever single file
/// the job wrote there under a free name once it has finished (print.rs). The
/// dialog still opens, modal, and any printer or file GTK offers can be chosen;
/// the shell never touches a path the user picked outside the stage. A finished
/// file that cannot be published stays in the stage, and a dialog says where.
pub fn print_to_downloads(window: &WebviewWindow) {
    use std::cell::RefCell;
    use std::rc::Rc;
    use webkit2gtk::{glib, PrintOperationExt, WebViewExt};
    let app = window.app_handle().clone();
    let _ = window.with_webview(move |webview| {
        webview.inner().connect_print(move |view, operation| {
            let stamp = crate::guard::utc_stamp(std::time::SystemTime::now());
            let kind = crate::print::kind(view.title().as_deref());
            let Some(job) = crate::export::downloads(&app)
                .and_then(|dir| crate::print::Job::create(&dir, kind, &stamp).ok())
            else {
                return false;
            };
            // On an error the job is dropped here, which removes its stage.
            let Ok(uri) = glib::filename_to_uri(job.output(), None) else {
                return false;
            };
            // A GtkPrintSettings, through the type webkit2gtk already names.
            let settings = operation.print_settings().unwrap_or_else(glib::Object::new);
            // GTK names its file printer through its own translations.
            settings.set_printer(&glib::dgettext(Some("gtk30"), "Print to File"));
            settings.set("output-file-format", Some("pdf"));
            settings.set("output-uri", Some(uri.as_str()));
            operation.set_print_settings(&settings);

            // `failed` reports a job that went wrong and `finished` one that
            // ended. Whichever comes first takes the job. A job neither takes,
            // as on cancel, goes with the operation; each drop discards the stage.
            let job = Rc::new(RefCell::new(Some(job)));
            let failed = Rc::clone(&job);
            operation.connect_failed(move |_, error| {
                eprintln!("Printing failed: {error}");
                failed.borrow_mut().take();
            });
            let view = view.clone();
            operation.connect_finished(move |_| {
                let Some(job) = job.borrow_mut().take() else {
                    return;
                };
                match job.publish() {
                    Ok(Some(_)) => {}
                    Ok(None) => eprintln!("Printed to a printer or a file outside the stage"),
                    Err(unpublished) => {
                        eprintln!("Could not save the printed file: {unpublished}");
                        if let Some(folder) = &unpublished.kept {
                            tell_kept(&view, "The printed file", folder);
                        }
                    }
                }
            });
            // Not handled: WebKit goes on to run the dialog with these settings.
            false
        });
    });
}

/// The print dialog's message for an export that finished but could
/// not be published (export.rs). The webview runs it on the GTK main thread.
pub fn tell_export_kept<R: Runtime>(webview: &Webview<R>, folder: &Path) {
    let folder = folder.to_owned();
    let _ = webview.with_webview(move |webview| {
        tell_kept(&webview.inner(), "The exported file", &folder);
    });
}

/// A modal message, over the app window, naming the folder that still holds
/// a file (`what`) the shell could not save to Downloads.
fn tell_kept(view: &webkit2gtk::WebView, what: &str, folder: &Path) {
    use gtk::prelude::*;
    let parent = view
        .toplevel()
        .and_then(|widget| widget.downcast::<gtk::Window>().ok());
    let dialog = gtk::MessageDialog::new(
        parent.as_ref(),
        gtk::DialogFlags::MODAL | gtk::DialogFlags::DESTROY_WITH_PARENT,
        gtk::MessageType::Error,
        gtk::ButtonsType::Close,
        &format!("{what} could not be saved in Downloads"),
    );
    dialog.set_secondary_text(Some(&format!(
        "It is kept in this hidden folder:\n{}",
        folder.display()
    )));
    // SAFETY: the dialog is ours and nothing uses it after its response.
    dialog.connect_response(|dialog, _| unsafe { dialog.destroy() });
    dialog.show();
}
