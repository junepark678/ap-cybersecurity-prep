//! Navigation and download rules of ADR 0002 section 3.
//!
//! Pure functions over URLs and paths so the rules are unit tested without a
//! window. Nothing here reads a name, a path or a type from page content.

use std::path::{Path, PathBuf};
use std::time::{SystemTime, UNIX_EPOCH};

use tauri::{webview::DownloadEvent, Url};

/// The marker the page puts on an attempt-export blob. It routes a download and
/// confers no trust.
pub const EXPORT_FRAGMENT: &str = "attempt-export";
const EXPORT_STEM: &str = "practice-attempt";

/// The URL the window is created with (`WebviewUrl::App("index.html")`, which
/// Tauri simplifies to the origin root): `tauri://localhost/` on Linux and
/// macOS, `https://tauri.localhost/` on Windows with `useHttpsScheme`.
pub fn entry_url(https: bool) -> Url {
    let text = match (cfg!(windows), https) {
        (false, _) => "tauri://localhost/",
        (true, true) => "https://tauri.localhost/",
        (true, false) => "http://tauri.localhost/",
    };
    Url::parse(text).expect("static entry URL")
}

/// Canonical lowercase 8-4-4-4-12 hexadecimal, the shape of `crypto.randomUUID()`.
fn is_uuid(text: &str) -> bool {
    text.len() == 36
        && text.bytes().enumerate().all(|(i, b)| match i {
            8 | 13 | 18 | 23 => b == b'-',
            _ => b.is_ascii_digit() || (b'a'..=b'f').contains(&b),
        })
}

/// A `blob:` URL whose inner origin is exactly the app origin, whose path is a
/// generated UUID, with no credentials and the fragment exactly `#attempt-export`.
pub fn is_attempt_export(url: &Url, entry: &Url) -> bool {
    if url.scheme() != "blob" || url.query().is_some() || url.fragment() != Some(EXPORT_FRAGMENT) {
        return false;
    }
    let Ok(inner) = Url::parse(url.path()) else {
        return false;
    };
    inner.scheme() == entry.scheme()
        && inner.host_str() == entry.host_str()
        && inner.port() == entry.port()
        && inner.username().is_empty()
        && inner.password().is_none()
        && inner.query().is_none()
        && inner.fragment().is_none()
        && inner.path().strip_prefix('/').is_some_and(is_uuid)
}

/// `on_navigation`: the exact entry URL or an attempt-export blob; nothing else.
pub fn allows_navigation(url: &Url, entry: &Url) -> bool {
    url == entry || is_attempt_export(url, entry)
}

/// `on_download`: only attempt-export blobs, saved into `dir` under a name built
/// here. Cancels when there is no Downloads folder.
pub fn allows_download(event: DownloadEvent<'_>, entry: &Url, dir: Option<PathBuf>) -> bool {
    match event {
        DownloadEvent::Requested { url, destination } if is_attempt_export(&url, entry) => {
            let Some(dir) = dir else { return false };
            if std::fs::create_dir_all(&dir).is_err() {
                return false;
            }
            *destination = free_export_path(&dir, &utc_stamp(SystemTime::now()));
            true
        }
        DownloadEvent::Requested { .. } => false,
        _ => true,
    }
}

/// `<stem>-<stamp>.json`, then `<stem>-<stamp>-2.json` and so on: never an existing file.
pub fn free_export_path(dir: &Path, stamp: &str) -> PathBuf {
    let mut path = dir.join(format!("{EXPORT_STEM}-{stamp}.json"));
    let mut counter = 1u32;
    while path.exists() {
        counter += 1;
        path = dir.join(format!("{EXPORT_STEM}-{stamp}-{counter}.json"));
    }
    path
}

/// `YYYYMMDD-HHMMSS` in UTC (civil-from-days, no date dependency).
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

    #[test]
    fn entry_is_exact() {
        let entry = entry();
        assert!(allows_navigation(&entry, &entry));
        for other in [
            "tauri://localhost/index.html",
            "tauri://localhost/?x=1",
            "tauri://localhost/#x",
            "tauri://localhost:1/",
            "tauri://evil/",
            "https://tauri.localhost/",
            "https://example.com/",
            "file:///etc/passwd",
            "data:text/html,hi",
            "about:blank",
            "javascript:alert(1)",
        ] {
            assert!(!allows_navigation(&url(other), &entry), "{other}");
        }
    }

    #[test]
    fn marked_own_origin_uuid_blob_is_allowed() {
        assert!(allows_navigation(
            &url(&format!("blob:tauri://localhost/{ID}#attempt-export")),
            &entry()
        ));
        let https = url("https://tauri.localhost/");
        assert!(is_attempt_export(
            &url(&format!("blob:https://tauri.localhost/{ID}#attempt-export")),
            &https
        ));
    }

    #[test]
    fn other_blobs_are_denied() {
        let entry = entry();
        for other in [
            format!("blob:tauri://localhost/{ID}"),
            format!("blob:tauri://localhost/{ID}#"),
            format!("blob:tauri://localhost/{ID}#attempt-export2"),
            format!("blob:tauri://localhost/{ID}#Attempt-Export"),
            format!("blob:tauri://localhost/{ID}?x#attempt-export"),
            format!("blob:tauri://evil/{ID}#attempt-export"),
            format!("blob:https://tauri.localhost/{ID}#attempt-export"),
            format!("blob:https://example.com/{ID}#attempt-export"),
            format!("blob:tauri://user:pw@localhost/{ID}#attempt-export"),
            format!("blob:tauri://user@localhost/{ID}#attempt-export"),
            format!(
                "blob:tauri://localhost/{}#attempt-export",
                ID.to_uppercase()
            ),
            format!("blob:tauri://localhost/{ID}/x#attempt-export"),
            format!("blob:tauri://localhost/{ID}x#attempt-export"),
            format!("blob:tauri://localhost/prefix{ID}#attempt-export"),
            "blob:tauri://localhost/report#attempt-export".to_string(),
            "blob:tauri://localhost/#attempt-export".to_string(),
            format!("blob:tauri://localhost//{ID}#attempt-export"),
            format!("blob:null/{ID}#attempt-export"),
            format!("blob:blob:tauri://localhost/{ID}#attempt-export"),
            format!("blob:tauri://localhost:9/{ID}#attempt-export"),
        ] {
            assert!(!allows_navigation(&url(&other), &entry), "{other}");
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
    fn download_hook_accepts_only_export_blobs() {
        let dir = std::env::temp_dir().join(format!("apcy-guard-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        let mut dest = PathBuf::from("/must/not/be/used");
        let ok = url(&format!("blob:tauri://localhost/{ID}#attempt-export"));
        let event = DownloadEvent::Requested {
            url: ok.clone(),
            destination: &mut dest,
        };
        assert!(allows_download(event, &entry(), Some(dir.clone())));
        assert_eq!(dest.parent(), Some(dir.as_path()));
        let name = dest.file_name().unwrap().to_str().unwrap().to_owned();
        assert!(
            name.starts_with("practice-attempt-") && name.ends_with(".json"),
            "{name}"
        );

        for bad in [
            format!("blob:tauri://localhost/{ID}"),
            "https://example.com/x".to_string(),
        ] {
            let mut dest = PathBuf::from("/untouched");
            let event = DownloadEvent::Requested {
                url: url(&bad),
                destination: &mut dest,
            };
            assert!(
                !allows_download(event, &entry(), Some(dir.clone())),
                "{bad}"
            );
            assert_eq!(dest, PathBuf::from("/untouched"));
        }
        let mut dest = PathBuf::from("/untouched");
        let event = DownloadEvent::Requested {
            url: ok,
            destination: &mut dest,
        };
        assert!(!allows_download(event, &entry(), None));
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn export_names_never_overwrite() {
        let dir = std::env::temp_dir().join(format!("apcy-names-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        std::fs::create_dir_all(&dir).unwrap();
        let first = free_export_path(&dir, "20261217-101500");
        assert_eq!(
            first.file_name().unwrap(),
            "practice-attempt-20261217-101500.json"
        );
        std::fs::write(&first, "x").unwrap();
        let second = free_export_path(&dir, "20261217-101500");
        assert_eq!(
            second.file_name().unwrap(),
            "practice-attempt-20261217-101500-2.json"
        );
        std::fs::write(&second, "x").unwrap();
        let third = free_export_path(&dir, "20261217-101500");
        assert_eq!(
            third.file_name().unwrap(),
            "practice-attempt-20261217-101500-3.json"
        );
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn stamp_is_utc_civil_time() {
        let at = |secs| UNIX_EPOCH + Duration::from_secs(secs);
        assert_eq!(utc_stamp(at(0)), "19700101-000000");
        assert_eq!(utc_stamp(at(951_782_400)), "20000229-000000");
        assert_eq!(utc_stamp(at(1_797_502_500)), "20261217-101500");
    }
}
