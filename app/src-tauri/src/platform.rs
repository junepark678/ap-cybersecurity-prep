//! The platform policy layer below `on_navigation` (ADR 0002 section 3).
//!
//! `on_navigation` lets a marked own-origin blob through so that an
//! `<a download>` export reaches the download hook. The same URL opened as a
//! document (a link without `download`, `location.href`) would then replace the
//! exam page, so the response is refused here, where the engine tells a
//! document load from a download. WebKitGTK supplies this response policy.
//!
//! It also presets GTK's print dialog so that a printed summary lands in
//! Downloads (#307).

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
/// directory the app was started from. Preselect Print to File, as a PDF at a
/// free `practice-summary-<time>.pdf` in Downloads, the way exports are named.
/// The dialog still opens, modal, and any printer GTK lists can be chosen.
pub fn print_to_downloads(window: &WebviewWindow) {
    use webkit2gtk::{glib, PrintOperationExt, WebViewExt};
    let app = window.app_handle().clone();
    let _ = window.with_webview(move |webview| {
        webview.inner().connect_print(move |_, operation| {
            let stamp = crate::guard::utc_stamp(std::time::SystemTime::now());
            let path = crate::export::downloads(&app)
                .and_then(|dir| crate::print::summary_path(&dir, &stamp).ok());
            let Some(uri) = path.and_then(|path| glib::filename_to_uri(path, None).ok()) else {
                return false;
            };
            // A GtkPrintSettings, through the type webkit2gtk already names:
            // the shell takes no gtk dependency of its own.
            let settings = operation
                .print_settings()
                .unwrap_or_else(glib::Object::new);
            // GTK names its file printer through its own translations.
            settings.set_printer(&glib::dgettext(Some("gtk30"), "Print to File"));
            settings.set("output-file-format", Some("pdf"));
            settings.set("output-uri", Some(uri.as_str()));
            operation.set_print_settings(&settings);
            // Not handled: WebKit goes on to run the dialog with these settings.
            false
        });
    });
}
