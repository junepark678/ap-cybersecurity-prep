//! The platform policy layer below `on_navigation` (ADR 0002 section 3).
//!
//! `on_navigation` lets a marked own-origin blob through so that an
//! `<a download>` export reaches the download hook. The same URL opened as a
//! document (a link without `download`, `location.href`) would then replace the
//! exam page, so the response is refused here, where the engine tells a
//! document load from a download. WebKitGTK supplies this response policy.
//!
//! It also presets GTK's print dialog so that a printed summary is staged in
//! Downloads and published there once printing has finished (#307).

use tauri::{Manager, WebviewWindow};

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

/// "Print summary" calls `window.print()`, and WebKitGTK then runs GTK's print
/// dialog. Left alone, its Print to File writes `output.pdf` into whatever
/// directory the app was started from. Preselect Print to File, as a PDF in a
/// private stage inside Downloads, and publish it under a free
/// `practice-summary-<time>[-N].pdf` once the job has finished (print.rs).
/// The dialog still opens, modal, and any printer or file GTK offers can be
/// chosen; the shell never touches a path the user picked.
pub fn print_to_downloads(window: &WebviewWindow) {
    use std::cell::RefCell;
    use std::rc::Rc;
    use webkit2gtk::{glib, PrintOperationExt, WebViewExt};
    let app = window.app_handle().clone();
    let _ = window.with_webview(move |webview| {
        webview.inner().connect_print(move |_, operation| {
            let stamp = crate::guard::utc_stamp(std::time::SystemTime::now());
            let Some(job) = crate::export::downloads(&app)
                .and_then(|dir| crate::print::Job::create(&dir, &stamp).ok())
            else {
                return false;
            };
            // On an error the job is dropped here, which removes its stage.
            let Ok(uri) = glib::filename_to_uri(job.output(), None) else {
                return false;
            };
            // A GtkPrintSettings, through the type webkit2gtk already names:
            // the shell takes no gtk dependency of its own.
            let settings = operation.print_settings().unwrap_or_else(glib::Object::new);
            // GTK names its file printer through its own translations.
            settings.set_printer(&glib::dgettext(Some("gtk30"), "Print to File"));
            settings.set("output-file-format", Some("pdf"));
            settings.set("output-uri", Some(uri.as_str()));
            operation.set_print_settings(&settings);

            // `failed` reports a job that went wrong and `finished` one that
            // ended. Whichever comes first takes the job. A job neither takes,
            // as on cancel, goes with the operation; each drop removes the stage.
            let job = Rc::new(RefCell::new(Some(job)));
            let failed = Rc::clone(&job);
            operation.connect_failed(move |_, error| {
                eprintln!("Printing failed: {error}");
                failed.borrow_mut().take();
            });
            operation.connect_finished(move |_| {
                let Some(job) = job.borrow_mut().take() else {
                    return;
                };
                if let Err(error) = job.publish() {
                    eprintln!("Could not save the printed summary: {error}");
                }
            });
            // Not handled: WebKit goes on to run the dialog with these settings.
            false
        });
    });
}
