//! The platform policy layer below `on_navigation` (ADR 0002 section 3).
//!
//! `on_navigation` lets a marked own-origin blob through so that an
//! `<a download>` export reaches the download hook. The same URL opened as a
//! document (a link without `download`, `location.href`) would then replace the
//! exam page, so the response is refused here, where the engine tells a
//! document load from a download. Only WebKitGTK is implemented and verified;
//! WebView2 and WKWebView still need their own check (B0.8).

use tauri::WebviewWindow;

#[cfg(target_os = "linux")]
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

#[cfg(not(target_os = "linux"))]
pub fn refuse_blob_documents(_window: &WebviewWindow) {}
