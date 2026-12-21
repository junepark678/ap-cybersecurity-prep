//! Linux delivery of the results page's marking status (ADR 0002 section 3).

use gtk::{atk, glib, prelude::*};
use tauri::WebviewWindow;
use webkit2gtk::{
    JavascriptResult, LoadEvent, UserContentInjectedFrames, UserContentManagerExt, UserScript,
    UserScriptInjectionTime, WebViewExt,
};

const WORLD: &str = "apcy.marking-status";
const HANDLER: &str = "markingStatus";

pub fn install(window: &WebviewWindow) {
    let _ = window.with_webview(|webview| {
        let view = webview.inner();
        let Some(layout) = view.parent().and_downcast::<gtk::Box>() else {
            return;
        };
        let Some(manager) = view.user_content_manager() else {
            return;
        };

        let entry = crate::guard::entry_url();
        let tray = gtk::Box::new(gtk::Orientation::Vertical, 0);
        tray.set_no_show_all(true);
        // Reserve a line for the duration of Results so the WebView does not
        // resize as judgments are saved, cleared or settled.
        let (_, line_height) = tray.create_pango_layout(Some("Ag")).pixel_size();
        tray.set_size_request(-1, line_height + 12);

        let weak_view = view.downgrade();
        let status_tray = tray.clone();
        let local_entry = entry.clone();
        // The reply-capable signal is separate from Wry's Tauri IPC signal.
        // WebKit supplies the default undefined reply to the isolated script.
        let signal = manager.connect_local(
            &format!("script-message-with-reply-received::{HANDLER}"),
            false,
            move |args| {
                let current = weak_view.upgrade().and_then(|view| view.uri());
                if current.as_deref() == Some(local_entry.as_str()) {
                    let message = script_text(&args[1], JavascriptResult::js_value);
                    let status = message
                        .as_deref()
                        .and_then(|message| message.strip_prefix(':'))
                        .filter(|line| line.len() <= 160 && !line.chars().any(char::is_control));
                    show_status(&status_tray, status);
                }
                Some(true.to_value())
            },
        );
        if !manager.register_script_message_handler_with_reply(HANDLER, Some(WORLD)) {
            manager.disconnect(signal);
            return;
        }
        layout.pack_end(&tray, false, false, 0);
        let loading_tray = tray.clone();
        view.connect_load_changed(move |_, event| {
            if event == LoadEvent::Started {
                show_status(&loading_tray, None);
            }
        });
        view.connect_web_process_terminated(move |_, _| show_status(&tray, None));
        manager.add_script(&UserScript::for_world(
            include_str!("marking-status.js"),
            UserContentInjectedFrames::TopFrame,
            UserScriptInjectionTime::End,
            WORLD,
            &[entry.as_str()],
            &[],
        ));
    });
}

// webkit2gtk omits the typed reply-signal binding. Infer its JavaScriptCore
// value type from the existing binding so GLib can check the signal argument.
fn script_text<T>(value: &glib::Value, _: fn(&JavascriptResult) -> Option<T>) -> Option<String>
where
    T: for<'a> glib::value::FromValue<'a> + ToString,
{
    value.get::<T>().ok().map(|value| value.to_string())
}

fn show_status(tray: &gtk::Box, status: Option<&str>) {
    for previous in tray.children() {
        // A disappearing notification is not a new announcement.
        if let Some(accessible) = previous.accessible() {
            accessible.set_role(atk::Role::Label);
        }
        tray.remove(&previous);
    }
    let Some(status) = status else {
        tray.hide();
        return;
    };
    tray.show();
    if status.is_empty() {
        return;
    }

    let label = gtk::Label::new(Some(status));
    label.set_can_focus(false);
    label.set_xalign(0.0);
    label.set_line_wrap(true);
    label.set_margin_start(12);
    label.set_margin_end(12);
    label.set_margin_top(6);
    label.set_margin_bottom(6);
    if let Some(accessible) = label.accessible() {
        accessible.set_role(atk::Role::Notification);
    }
    // Orca reads the text on the source of the GTK notification event.
    tray.pack_start(&label, false, false, 0);
    label.show();
}
