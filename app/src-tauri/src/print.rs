//! Where "Print summary" saves by default (#307). The print dialog still opens,
//! with Print to File preselected and its output set to a free name in the
//! same Downloads directory exports use (platform.rs sets the dialog up).

use std::fs;
use std::io;
use std::path::{Path, PathBuf};

use crate::export::{numbered_names, prepare_downloads};

/// The first of `practice-summary-{stamp}.pdf`, `practice-summary-{stamp}-2.pdf`,
/// ... that names nothing in `downloads`, not even a dangling symlink.
///
/// GTK writes the file only when the user prints, so the name cannot be
/// reserved here; GTK's dialog asks before it replaces a file that appears
/// in the meantime.
pub fn summary_path(downloads: &Path, stamp: &str) -> io::Result<PathBuf> {
    prepare_downloads(downloads)?;
    let stem = format!("practice-summary-{stamp}");
    for name in numbered_names(&stem, "pdf") {
        let path = downloads.join(name);
        match fs::symlink_metadata(&path) {
            Ok(_) => continue,
            Err(error) if error.kind() == io::ErrorKind::NotFound => return Ok(path),
            Err(error) => return Err(error),
        }
    }
    Err(io::ErrorKind::AlreadyExists.into())
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::hash::{BuildHasher, RandomState};
    use std::thread;

    const STAMP: &str = "20261220-093000";

    struct Dir(PathBuf);

    impl Dir {
        fn new() -> Self {
            let nonce = RandomState::new().hash_one(thread::current().id());
            let dir = std::env::temp_dir().join(format!("apcy-print-{nonce:016x}"));
            fs::create_dir(&dir).unwrap();
            Self(dir)
        }

        fn names(&self) -> Vec<String> {
            let mut names: Vec<_> = fs::read_dir(&self.0)
                .unwrap()
                .map(|e| e.unwrap().file_name().into_string().unwrap())
                .collect();
            names.sort();
            names
        }
    }

    impl Drop for Dir {
        fn drop(&mut self) {
            fs::remove_dir_all(&self.0).unwrap();
        }
    }

    #[test]
    fn numbered_names_start_bare_then_count_from_two() {
        let names: Vec<_> = numbered_names("practice-summary-x", "pdf").take(3).collect();
        assert_eq!(
            names,
            [
                "practice-summary-x.pdf",
                "practice-summary-x-2.pdf",
                "practice-summary-x-3.pdf"
            ]
        );
    }

    #[test]
    fn an_empty_downloads_directory_gets_the_bare_name_and_nothing_is_created() {
        let d = Dir::new();
        let path = summary_path(&d.0, STAMP).unwrap();
        assert_eq!(path, d.0.join("practice-summary-20261220-093000.pdf"));
        assert!(d.names().is_empty());
    }

    #[test]
    fn taken_names_are_skipped_and_never_touched() {
        let d = Dir::new();
        fs::write(d.0.join("practice-summary-20261220-093000.pdf"), "earlier").unwrap();
        fs::create_dir(d.0.join("practice-summary-20261220-093000-2.pdf")).unwrap();
        #[cfg(unix)]
        std::os::unix::fs::symlink(
            d.0.join("missing"),
            d.0.join("practice-summary-20261220-093000-3.pdf"),
        )
        .unwrap();
        // An export at the same second does not take a summary name.
        fs::write(d.0.join("practice-attempt-20261220-093000.json"), "{}").unwrap();
        let before = d.names();
        let path = summary_path(&d.0, STAMP).unwrap();
        let expected = if cfg!(unix) { 4 } else { 3 };
        assert_eq!(
            path,
            d.0.join(format!("practice-summary-20261220-093000-{expected}.pdf"))
        );
        assert_eq!(d.names(), before);
        assert_eq!(
            fs::read_to_string(d.0.join("practice-summary-20261220-093000.pdf")).unwrap(),
            "earlier"
        );
    }

    #[test]
    fn a_missing_downloads_directory_is_created_like_an_export() {
        let d = Dir::new();
        let downloads = d.0.join("Downloads");
        let path = summary_path(&downloads, STAMP).unwrap();
        assert!(downloads.is_dir());
        assert_eq!(path.parent(), Some(downloads.as_path()));
    }

    #[test]
    fn relative_or_non_directory_downloads_are_refused() {
        let d = Dir::new();
        let file = d.0.join("Downloads");
        fs::write(&file, "").unwrap();
        for dir in [PathBuf::from("Downloads"), file] {
            assert!(summary_path(&dir, STAMP).is_err());
        }
        #[cfg(unix)]
        {
            let link = d.0.join("linked");
            std::os::unix::fs::symlink(&d.0, &link).unwrap();
            assert_eq!(
                summary_path(&link, STAMP).unwrap_err().kind(),
                io::ErrorKind::NotADirectory
            );
        }
    }
}
