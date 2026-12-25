//! Navigation and download rules of ADR 0002 section 3.
//!
//! Only the URL is used for routing. The shell chooses all export paths.

#[cfg(any(target_os = "linux", test))]
use std::time::{SystemTime, UNIX_EPOCH};

use tauri::Url;

/// The markers the page puts on a blob it wants saved, one for each kind of file
/// the shell names. A marker routes a download and confers no trust.
pub const EXPORT_FRAGMENT: &str = "attempt-export";
pub const TRAINER_LOG_FRAGMENT: &str = "trainer-log-export";

/// What a marked blob holds, which decides the shell's name for it.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Export {
    Attempt,
    TrainerLog,
}

/// Tauri simplifies the embedded index.html URL to the origin root.
const LINUX_ENTRY: &str = "tauri://localhost/";
/// Android's WebView has no custom schemes, so Tauri serves the app from here.
const ANDROID_ENTRY: &str = "http://tauri.localhost/";

pub fn entry_url() -> Url {
    let entry = if cfg!(target_os = "android") {
        ANDROID_ENTRY
    } else {
        LINUX_ENTRY
    };
    Url::parse(entry).expect("the app entry URL is valid")
}

/// Canonical lowercase 8-4-4-4-12 hexadecimal, the shape of `crypto.randomUUID()`.
fn is_uuid(text: &str) -> bool {
    text.len() == 36
        && text.bytes().enumerate().all(|(i, b)| match i {
            8 | 13 | 18 | 23 => b == b'-',
            _ => b.is_ascii_digit() || (b'a'..=b'f').contains(&b),
        })
}

/// The export that `url` asks for, if it is a `blob:` URL whose inner origin is
/// exactly the app origin, whose path is a generated UUID, with no credentials
/// and the fragment exactly one of the two markers.
pub fn export_of(url: &Url, entry: &Url) -> Option<Export> {
    if url.scheme() != "blob" || url.query().is_some() {
        return None;
    }
    let export = match url.fragment()? {
        EXPORT_FRAGMENT => Export::Attempt,
        TRAINER_LOG_FRAGMENT => Export::TrainerLog,
        _ => return None,
    };
    let inner = Url::parse(url.path()).ok()?;
    let own = inner.scheme() == entry.scheme()
        && inner.host_str() == entry.host_str()
        && inner.port() == entry.port()
        && inner.username().is_empty()
        && inner.password().is_none()
        && inner.query().is_none()
        && inner.fragment().is_none()
        && inner.path().strip_prefix('/').is_some_and(is_uuid);
    own.then_some(export)
}

/// `on_navigation`: the exact entry URL or, where the shell can save one, a
/// marked export blob; nothing else.
pub fn allows_navigation(url: &Url, entry: &Url) -> bool {
    // Android has no export, so it allows the entry URL alone.
    allows(url, entry, cfg!(target_os = "linux"))
}

fn allows(url: &Url, entry: &Url, exports: bool) -> bool {
    url == entry || (exports && export_of(url, entry).is_some())
}

/// `YYYYMMDD-HHMMSS` in UTC (civil-from-days, no date dependency).
#[cfg(any(target_os = "linux", test))]
pub fn utc_stamp(now: SystemTime) -> String {
    let secs = now
        .duration_since(UNIX_EPOCH)
        .map_or(0, |d| d.as_secs() as i64);
    let (days, rem) = (secs.div_euclid(86_400), secs.rem_euclid(86_400));
    let z = days + 719_468;
    let era = z.div_euclid(146_097);
    let doe = z.rem_euclid(146_097);
    let yoe = (doe - doe / 1_460 + doe / 36_524 - doe / 146_096) / 365;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let day = doy - (153 * mp + 2) / 5 + 1;
    let month = if mp < 10 { mp + 3 } else { mp - 9 };
    let year = yoe + era * 400 + i64::from(month <= 2);
    format!(
        "{year:04}{month:02}{day:02}-{:02}{:02}{:02}",
        rem / 3_600,
        rem % 3_600 / 60,
        rem % 60
    )
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::time::Duration;

    const ID: &str = "0b9a4f3e-5c1d-4e2a-9f10-7a6b8c9d0e1f";

    fn url(text: &str) -> Url {
        Url::parse(text).unwrap()
    }

    fn entry() -> Url {
        url("tauri://localhost/")
    }

    /// URLs that are not the entry URL of the app served from `origin`.
    fn other_urls(origin: &str) -> Vec<String> {
        let mut others: Vec<String> = ["index.html", "?x=1", "#x"]
            .iter()
            .map(|rest| format!("{origin}/{rest}"))
            .collect();
        others.push(format!("{origin}:1/"));
        for other in [
            "tauri://evil/",
            "https://tauri.localhost/",
            "https://example.com/",
            "file:///etc/passwd",
            "data:text/html,hi",
            "about:blank",
            "javascript:alert(1)",
        ] {
            others.push(other.to_string());
        }
        others
    }

    /// Blobs that are not this app's attempt export.
    fn other_blobs(origin: &str) -> Vec<String> {
        let (scheme, host) = origin.split_once("://").unwrap();
        let upper = ID.to_uppercase();
        vec![
            format!("blob:{origin}/{ID}"),
            format!("blob:{origin}/{ID}#"),
            format!("blob:{origin}/{ID}#attempt-export2"),
            format!("blob:{origin}/{ID}#Attempt-Export"),
            format!("blob:{origin}/{ID}?x#attempt-export"),
            format!("blob:{scheme}://evil/{ID}#attempt-export"),
            format!("blob:https://tauri.localhost/{ID}#attempt-export"),
            format!("blob:https://example.com/{ID}#attempt-export"),
            format!("blob:{scheme}://user:pw@{host}/{ID}#attempt-export"),
            format!("blob:{scheme}://user@{host}/{ID}#attempt-export"),
            format!("blob:{origin}/{upper}#attempt-export"),
            format!("blob:{origin}/{ID}/x#attempt-export"),
            format!("blob:{origin}/{ID}x#attempt-export"),
            format!("blob:{origin}/prefix{ID}#attempt-export"),
            format!("blob:{origin}/report#attempt-export"),
            format!("blob:{origin}/#attempt-export"),
            format!("blob:{origin}//{ID}#attempt-export"),
            format!("blob:null/{ID}#attempt-export"),
            format!("blob:blob:{origin}/{ID}#attempt-export"),
            format!("blob:{origin}:9/{ID}#attempt-export"),
            format!("blob:{origin}/{ID}#trainer-log"),
            format!("blob:{origin}/{ID}#trainer-log-export2"),
            format!("blob:{origin}/{ID}#Trainer-Log-Export"),
            format!("blob:{origin}/{ID}#made-up-export"),
            format!("blob:{origin}/{ID}?x#trainer-log-export"),
            format!("blob:{scheme}://evil/{ID}#trainer-log-export"),
            format!("blob:{origin}/report#trainer-log-export"),
        ]
    }

    #[test]
    fn entry_is_exact() {
        let entry = entry();
        assert_eq!(entry, entry_url());
        assert!(allows_navigation(&entry, &entry));
        for other in other_urls("tauri://localhost") {
            assert!(!allows_navigation(&url(&other), &entry), "{other}");
        }
    }

    #[test]
    fn marked_own_origin_uuid_blob_is_allowed() {
        assert!(allows_navigation(
            &url(&format!("blob:tauri://localhost/{ID}#attempt-export")),
            &entry()
        ));
        assert!(allows_navigation(
            &url(&format!("blob:tauri://localhost/{ID}#trainer-log-export")),
            &entry()
        ));
        let https = url("https://tauri.localhost/");
        assert_eq!(
            export_of(
                &url(&format!("blob:https://tauri.localhost/{ID}#attempt-export")),
                &https
            ),
            Some(Export::Attempt)
        );
        // Each marker picks its own name and no other.
        assert_eq!(
            export_of(
                &url(&format!("blob:tauri://localhost/{ID}#trainer-log-export")),
                &entry()
            ),
            Some(Export::TrainerLog)
        );
    }

    #[test]
    fn other_blobs_are_denied() {
        let entry = entry();
        for other in other_blobs("tauri://localhost") {
            assert!(!allows_navigation(&url(&other), &entry), "{other}");
        }
    }

    #[test]
    fn android_allows_the_entry_url_alone() {
        let entry = url(ANDROID_ENTRY);
        assert!(allows(&entry, &entry, false));
        let origin = "http://tauri.localhost";
        let mut others = other_urls(origin);
        others.extend(other_blobs(origin));
        // Not even the desktop's entry URL or this origin's own export blob.
        others.push(LINUX_ENTRY.to_string());
        others.push(format!("blob:{origin}/{ID}#attempt-export"));
        others.push(format!("blob:{origin}/{ID}#trainer-log-export"));
        for other in others {
            assert!(!allows(&url(&other), &entry, false), "{other}");
        }
    }

    #[test]
    fn uuid_shape() {
        assert!(is_uuid(ID));
        for bad in [
            "",
            "0b9a4f3e5c1d4e2a9f107a6b8c9d0e1f",
            "0b9a4f3e-5c1d-4e2a-9f10-7a6b8c9d0e1g",
            "0B9A4F3E-5C1D-4E2A-9F10-7A6B8C9D0E1F",
        ] {
            assert!(!is_uuid(bad), "{bad}");
        }
    }

    #[test]
    fn stamp_is_utc_civil_time() {
        let at = |secs| UNIX_EPOCH + Duration::from_secs(secs);
        assert_eq!(utc_stamp(at(0)), "19700101-000000");
        assert_eq!(utc_stamp(at(951_782_400)), "20000229-000000");
        assert_eq!(utc_stamp(at(1_797_502_500)), "20261217-101500");
    }
}
