//! The path rules of ADR 0010 section 3.7: the patterns of `app/src/native/types.ts`, checked before the disk is
//! touched. `app/src/native/path-cases.json` lists the cases every side must agree on.
//!
//! Each rule names whole components, so `..`, a leading `/` and an empty component match none of them.

fn digits(text: &str, len: usize) -> bool {
    text.len() == len && text.bytes().all(|b| b.is_ascii_digit())
}

/// Sixteen lower-case hex digits.
pub fn is_device(text: &str) -> bool {
    text.len() == 16 && text.bytes().all(|b| matches!(b, b'0'..=b'9' | b'a'..=b'f'))
}

/// `yyyy-mm`.
fn is_month(text: &str) -> bool {
    text.split_once('-').is_some_and(|(year, month)| {
        digits(year, 4) && digits(month, 2) && matches!(month.parse::<u8>(), Ok(1..=12))
    })
}

/// A month file or a carry file, without its extension.
fn is_log(stem: &str) -> bool {
    is_month(stem) || stem.strip_prefix("carry-").is_some_and(is_device)
}

/// `stem` without the marks Syncthing adds to a conflict copy, `.sync-conflict-<date>-<time>-<device>`.
fn without_conflicts(mut stem: &str) -> &str {
    while let Some((head, mark)) = stem.rsplit_once(".sync-conflict-") {
        let parts: Vec<&str> = mark.split('-').collect();
        let [date, time, device] = parts[..] else {
            break;
        };
        let letters = |b: u8| b.is_ascii_uppercase() || b.is_ascii_digit();
        if !(digits(date, 8) && digits(time, 6) && device.len() == 7 && device.bytes().all(letters))
        {
            break;
        }
        stem = head;
    }
    stem
}

fn parts(path: &str) -> Vec<&str> {
    path.split('/').collect()
}

pub fn private(path: &str) -> bool {
    match parts(path)[..] {
        ["trainer", "device.json" | "sync.json" | "draft.json"] => true,
        ["trainer", "own", name] => name.strip_suffix(".jsonl").is_some_and(is_month),
        ["trainer", "seen", name] => name.strip_suffix(".jsonl").is_some_and(is_device),
        _ => false,
    }
}

/// The directories a private file can lie in.
pub fn private_dir(path: &str) -> bool {
    matches!(path, "trainer" | "trainer/own" | "trainer/seen")
}

pub fn folder_read(path: &str) -> bool {
    match parts(path)[..] {
        ["v1", device, name] => {
            is_device(device)
                && name
                    .strip_suffix(".jsonl")
                    .is_some_and(|stem| is_log(without_conflicts(stem)))
        }
        ["packs", name] => name.strip_suffix(".json").is_some_and(|pack| {
            (1..=24).contains(&pack.len())
                && pack
                    .bytes()
                    .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit())
        }),
        ["reports", name] => name.strip_suffix(".json").is_some_and(is_device),
        _ => false,
    }
}

/// What the installation whose id is `own` may write. `own` has passed [`is_device`].
pub fn folder_write(path: &str, own: &str) -> bool {
    match parts(path)[..] {
        ["v1", device, name] => device == own && name.strip_suffix(".jsonl").is_some_and(is_log),
        ["reports", name] => name.strip_suffix(".json") == Some(own),
        _ => false,
    }
}

/// The directories a folder file can lie in.
pub fn folder_dir(path: &str) -> bool {
    match parts(path)[..] {
        ["v1" | "packs" | "reports"] => true,
        ["v1", device] => is_device(device),
        _ => false,
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::collections::HashMap;
    use tauri::ipc::InvokeResponseBody;

    #[derive(serde::Deserialize)]
    struct Cases {
        device: Option<String>,
        accept: Vec<String>,
        refuse: Vec<String>,
    }

    #[test]
    fn the_shared_cases() {
        let shared = include_str!("../../../src/native/path-cases.json").to_owned();
        let cases: HashMap<String, Cases> = InvokeResponseBody::Json(shared).deserialize().unwrap();
        assert_eq!(cases.len(), 3);
        for (kind, set) in &cases {
            let allows = |path: &str| match kind.as_str() {
                "private" => private(path),
                "folderRead" => folder_read(path),
                "folderWrite" => folder_write(path, set.device.as_deref().unwrap()),
                other => panic!("unknown kind {other}"),
            };
            for path in &set.accept {
                assert!(allows(path), "{kind} must accept {path:?}");
            }
            for path in &set.refuse {
                assert!(!allows(path), "{kind} must refuse {path:?}");
            }
        }
    }

    #[test]
    fn every_listed_directory_leads_to_an_allowed_file() {
        for dir in ["trainer", "trainer/own", "trainer/seen"] {
            assert!(private_dir(dir), "{dir}");
        }
        for dir in ["v1", "v1/a1a1a1a1a1a1a1a1", "packs", "reports"] {
            assert!(folder_dir(dir), "{dir}");
        }
        for dir in ["localstorage", "v1/other", "app", ".stversions"] {
            assert!(!private_dir(dir) && !folder_dir(dir), "{dir}");
        }
    }
}
