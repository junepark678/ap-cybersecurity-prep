//! Where a print from the results saves by default (#307): "Print summary", or
//! the copy of the written work for hand grading. The print dialog still opens,
//! with Print to File preselected (platform.rs sets the dialog up). Its output
//! goes to a private stage inside Downloads, never to a public name: GTK would
//! replace, or write through, anything that appeared at a public name after
//! the dialog checked it. Once the job has finished, the file is published the
//! way an export is, with an atomic hard link to the first free
//! `{name}[-N].{extension}` in Downloads. The chooser opens in the stage, so
//! the user may rename the file there: whatever single file the job wrote is
//! published under its own name.

use std::fs;
use std::io;
use std::path::{Path, PathBuf};

use crate::export::{Stage, Unpublished};

/// What a print is, which names its file. The page gives its document the
/// grading copy's name as a title while that prints
/// (app/src/screens/results/grading-print.ts); any other title is a summary's.
/// The title only chooses between these names, and never becomes one.
const SUMMARY: &str = "practice-summary";
const GRADING: &str = "practice-grading";

pub fn kind(title: Option<&str>) -> &'static str {
    match title {
        Some(GRADING) => GRADING,
        _ => SUMMARY,
    }
}

/// One print dialog's default output.
pub struct Job {
    stage: Stage,
}

impl Job {
    /// Creates the stage in `downloads` (and Downloads itself, if missing).
    pub fn create(downloads: &Path, kind: &'static str, stamp: &str) -> io::Result<Self> {
        let stem = format!("{kind}-{stamp}");
        let file = format!("{stem}.pdf");
        let stage = Stage::new(downloads, "print", stem, vec![file])?;
        Ok(Self { stage })
    }

    /// The file the dialog's Print to File is preset to write.
    pub fn output(&self) -> PathBuf {
        self.stage.path()
    }

    /// Call once the print job has finished successfully. If the stage holds
    /// exactly one regular file, publishes it under its own name and returns
    /// the public path. An empty stage means the user chose a printer or a
    /// file outside the stage: it is removed, that path is never touched, and
    /// this returns `None`. Anything else is kept in the stage and reported.
    /// Dropping the job instead, on cancel or failure, discards the stage.
    pub fn publish(self) -> Result<Option<PathBuf>, Unpublished> {
        let entries = match self.entries() {
            Ok(entries) => entries,
            Err(error) => return Err(self.keep(error)),
        };
        let file = match entries.as_slice() {
            [] => return Ok(None),
            [(name, true)] => name.clone(),
            _ => {
                let names: Vec<_> = entries.iter().map(|(name, _)| name.as_str()).collect();
                let error = io::Error::other(format!(
                    "expected one printed file, found {}",
                    names.join(", ")
                ));
                return Err(self.keep(error));
            }
        };
        let (stem, extension) = match file.rsplit_once('.') {
            Some((stem, extension)) if !stem.is_empty() => (stem, Some(extension)),
            _ => (file.as_str(), None),
        };
        self.stage.publish_as(&file, stem, extension).map(Some)
    }

    /// The stage's entries, each with whether it is a regular file, if the
    /// directories are still the ones created. Names that are not UTF-8 are
    /// reported, not published.
    fn entries(&self) -> io::Result<Vec<(String, bool)>> {
        self.stage.downloads()?;
        let mut entries = Vec::new();
        for entry in fs::read_dir(self.stage.directory())? {
            let entry = entry?;
            let regular = entry.file_type()?.is_file();
            let name = entry
                .file_name()
                .into_string()
                .map_err(|name| io::Error::other(format!("{name:?} is not UTF-8")))?;
            entries.push((name, regular));
        }
        Ok(entries)
    }

    fn keep(self, error: io::Error) -> Unpublished {
        Unpublished {
            error,
            kept: Some(self.stage.keep()),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::export::LOOKUP_FAILURE;
    use std::hash::{BuildHasher, RandomState};
    use std::thread;

    const STAMP: &str = "20261220-093000";
    const BARE: &str = "practice-summary-20261220-093000.pdf";
    const PDF: &[u8] = b"%PDF-1.5\n1 0 obj\n<< /Type /Page >>\nendobj\n%%EOF\n";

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

        /// What GTK's file printer does once the user presses Print.
        fn print(&self, job: &Job) {
            fs::write(job.output(), PDF).unwrap();
        }
    }

    impl Drop for Dir {
        fn drop(&mut self) {
            fs::remove_dir_all(&self.0).unwrap();
        }
    }

    #[test]
    fn the_dialog_writes_into_a_private_stage_not_a_public_name() {
        let d = Dir::new();
        let job = Job::create(&d.0, SUMMARY, STAMP).unwrap();
        let output = job.output();
        let stage = output.parent().unwrap();
        assert_eq!(stage.parent(), Some(d.0.as_path()));
        let name = stage.file_name().unwrap().to_str().unwrap();
        assert!(
            name.starts_with(".practice-print-") && name.len() == 32,
            "{name}"
        );
        // GTK's file chooser shows the name the summary will be published under.
        assert_eq!(output.file_name().unwrap(), BARE);
        assert!(!output.exists());
        #[cfg(unix)]
        {
            use std::os::unix::fs::PermissionsExt;
            assert_eq!(
                fs::metadata(stage).unwrap().permissions().mode() & 0o777,
                0o700
            );
        }
    }

    #[test]
    fn a_finished_print_is_published_under_the_bare_name_and_the_stage_removed() {
        let d = Dir::new();
        let job = Job::create(&d.0, SUMMARY, STAMP).unwrap();
        d.print(&job);
        let published = job.publish().unwrap().unwrap();
        assert_eq!(published, d.0.join(BARE));
        assert_eq!(fs::read(&published).unwrap(), PDF);
        assert_eq!(d.names(), [BARE]);
        #[cfg(unix)]
        {
            use std::os::unix::fs::MetadataExt;
            assert_eq!(fs::metadata(&published).unwrap().nlink(), 1);
        }
    }

    #[test]
    fn only_the_grading_copys_own_title_changes_the_name() {
        let d = Dir::new();
        for title in [None, Some(""), Some("Practice Exam"), Some("../practice-grading")] {
            assert_eq!(kind(title), SUMMARY);
        }
        let job = Job::create(&d.0, kind(Some("practice-grading")), STAMP).unwrap();
        d.print(&job);
        let published = job.publish().unwrap().unwrap();
        assert_eq!(published, d.0.join("practice-grading-20261220-093000.pdf"));
        assert_eq!(d.names(), ["practice-grading-20261220-093000.pdf"]);
    }

    #[test]
    fn a_late_regular_file_at_the_chosen_name_is_kept_and_the_pdf_numbered() {
        let d = Dir::new();
        let job = Job::create(&d.0, SUMMARY, STAMP).unwrap();
        // Appears while the dialog is open, after GTK checked the name.
        fs::write(d.0.join(BARE), "earlier").unwrap();
        d.print(&job);
        let published = job.publish().unwrap().unwrap();
        assert_eq!(
            published,
            d.0.join("practice-summary-20261220-093000-2.pdf")
        );
        assert_eq!(fs::read_to_string(d.0.join(BARE)).unwrap(), "earlier");
        assert_eq!(fs::read(&published).unwrap(), PDF);
        assert_eq!(d.names(), ["practice-summary-20261220-093000-2.pdf", BARE]);
    }

    #[cfg(unix)]
    #[test]
    fn a_late_dangling_symlink_is_never_written_through() {
        let d = Dir::new();
        let target = d.0.join("elsewhere.pdf");
        let job = Job::create(&d.0, SUMMARY, STAMP).unwrap();
        std::os::unix::fs::symlink(&target, d.0.join(BARE)).unwrap();
        d.print(&job);
        let published = job.publish().unwrap().unwrap();
        assert_eq!(
            published,
            d.0.join("practice-summary-20261220-093000-2.pdf")
        );
        assert!(!target.exists(), "the PDF went through the symlink");
        assert_eq!(fs::read_link(d.0.join(BARE)).unwrap(), target);
        assert_eq!(d.names(), ["practice-summary-20261220-093000-2.pdf", BARE]);
    }

    #[test]
    fn a_late_directory_is_kept_and_the_pdf_numbered() {
        let d = Dir::new();
        let job = Job::create(&d.0, SUMMARY, STAMP).unwrap();
        fs::create_dir(d.0.join(BARE)).unwrap();
        fs::write(d.0.join(BARE).join("inside"), "x").unwrap();
        d.print(&job);
        let published = job.publish().unwrap().unwrap();
        assert_eq!(
            published,
            d.0.join("practice-summary-20261220-093000-2.pdf")
        );
        assert_eq!(
            fs::read_to_string(d.0.join(BARE).join("inside")).unwrap(),
            "x"
        );
        assert_eq!(d.names(), ["practice-summary-20261220-093000-2.pdf", BARE]);
    }

    #[test]
    fn names_taken_before_and_during_the_dialog_are_all_skipped() {
        let d = Dir::new();
        fs::write(d.0.join(BARE), "earlier").unwrap();
        // An export at the same second does not take a summary name.
        fs::write(d.0.join("practice-attempt-20261220-093000.json"), "{}").unwrap();
        let job = Job::create(&d.0, SUMMARY, STAMP).unwrap();
        fs::create_dir(d.0.join("practice-summary-20261220-093000-2.pdf")).unwrap();
        d.print(&job);
        let published = job.publish().unwrap().unwrap();
        assert_eq!(
            published,
            d.0.join("practice-summary-20261220-093000-3.pdf")
        );
    }

    #[test]
    fn cancellation_leaves_nothing_behind() {
        let d = Dir::new();
        let downloads = d.0.join("Downloads");
        let job = Job::create(&downloads, SUMMARY, STAMP).unwrap();
        assert_eq!(fs::read_dir(&downloads).unwrap().count(), 1);
        // Cancel: WebKit finishes without writing, or the operation goes away.
        drop(job);
        assert_eq!(fs::read_dir(&downloads).unwrap().count(), 0);
        // Finished, but the user had picked a printer or a file of their own.
        let job = Job::create(&downloads, SUMMARY, STAMP).unwrap();
        assert_eq!(job.publish().unwrap(), None);
        assert_eq!(fs::read_dir(&downloads).unwrap().count(), 0);
    }

    #[test]
    fn a_failed_print_discards_its_partial_output() {
        let d = Dir::new();
        let job = Job::create(&d.0, SUMMARY, STAMP).unwrap();
        fs::write(job.output(), &PDF[..10]).unwrap();
        drop(job);
        assert!(d.names().is_empty());
    }

    #[test]
    fn any_extension_written_into_the_stage_is_kept() {
        let d = Dir::new();
        let job = Job::create(&d.0, SUMMARY, STAMP).unwrap();
        let ps = job.output().with_extension("ps");
        fs::write(&ps, "%!PS").unwrap();
        let published = job.publish().unwrap().unwrap();
        assert_eq!(published, d.0.join("practice-summary-20261220-093000.ps"));
        assert_eq!(d.names(), ["practice-summary-20261220-093000.ps"]);
    }

    #[cfg(unix)]
    #[test]
    fn a_staged_symlink_is_never_published_and_is_kept() {
        let d = Dir::new();
        let job = Job::create(&d.0, SUMMARY, STAMP).unwrap();
        fs::write(d.0.join("secret"), "x").unwrap();
        std::os::unix::fs::symlink(d.0.join("secret"), job.output()).unwrap();
        let stage = job.output().parent().unwrap().to_owned();
        let unpublished = job.publish().unwrap_err();
        assert_eq!(unpublished.kept.as_deref(), Some(stage.as_path()));
        assert_eq!(fs::read_link(stage.join(BARE)).unwrap(), d.0.join("secret"));
        assert_eq!(d.names().len(), 2);
        assert_eq!(fs::read_to_string(d.0.join("secret")).unwrap(), "x");
    }

    #[test]
    fn a_missing_downloads_directory_is_created_like_an_export() {
        let d = Dir::new();
        let downloads = d.0.join("Downloads");
        let job = Job::create(&downloads, SUMMARY, STAMP).unwrap();
        assert!(downloads.is_dir());
        assert_eq!(
            job.output().parent().unwrap().parent(),
            Some(downloads.as_path())
        );
    }

    #[test]
    fn relative_or_non_directory_downloads_are_refused() {
        let d = Dir::new();
        let file = d.0.join("Downloads");
        fs::write(&file, "").unwrap();
        for dir in [PathBuf::from("Downloads"), file] {
            assert!(Job::create(&dir, SUMMARY, STAMP).is_err());
        }
        #[cfg(unix)]
        {
            let link = d.0.join("linked");
            std::os::unix::fs::symlink(&d.0, &link).unwrap();
            assert_eq!(
                Job::create(&link, SUMMARY, STAMP).err().unwrap().kind(),
                io::ErrorKind::NotADirectory
            );
        }
    }

    #[cfg(unix)]
    #[test]
    fn a_downloads_folder_replaced_by_a_symlink_before_publishing_gets_nothing() {
        let d = Dir::new();
        let downloads = d.0.join("Downloads");
        let job = Job::create(&downloads, SUMMARY, STAMP).unwrap();
        d.print(&job);
        let moved = d.0.join("moved");
        fs::rename(&downloads, &moved).unwrap();
        let other = d.0.join("other");
        fs::create_dir(&other).unwrap();
        std::os::unix::fs::symlink(&other, &downloads).unwrap();
        assert!(job.publish().is_err());
        assert_eq!(fs::read_dir(&other).unwrap().count(), 0);
    }

    #[test]
    fn a_renamed_file_is_published_under_its_own_name() {
        let d = Dir::new();
        fs::write(d.0.join("my-summary.pdf"), "earlier").unwrap();
        let job = Job::create(&d.0, SUMMARY, STAMP).unwrap();
        // The user typed another basename in the chooser, which opens in the stage.
        let renamed = job.output().with_file_name("my-summary.pdf");
        fs::write(&renamed, PDF).unwrap();
        let published = job.publish().unwrap().unwrap();
        assert_eq!(published, d.0.join("my-summary-2.pdf"));
        assert_eq!(fs::read(&published).unwrap(), PDF);
        assert_eq!(
            fs::read_to_string(d.0.join("my-summary.pdf")).unwrap(),
            "earlier"
        );
        assert_eq!(d.names(), ["my-summary-2.pdf", "my-summary.pdf"]);

        // A name with no extension keeps having none.
        let job = Job::create(&d.0, SUMMARY, STAMP).unwrap();
        fs::write(job.output().with_file_name("notes"), PDF).unwrap();
        assert_eq!(job.publish().unwrap().unwrap(), d.0.join("notes"));
        assert_eq!(fs::read(d.0.join("notes")).unwrap(), PDF);
    }

    #[test]
    fn an_empty_stage_publishes_nothing_and_goes() {
        let d = Dir::new();
        let job = Job::create(&d.0, SUMMARY, STAMP).unwrap();
        // Finished, but the user picked a printer or a file outside the stage.
        assert_eq!(job.publish().unwrap(), None);
        assert!(d.names().is_empty());
    }

    #[test]
    fn two_files_in_the_stage_are_kept_and_neither_published() {
        let d = Dir::new();
        let job = Job::create(&d.0, SUMMARY, STAMP).unwrap();
        d.print(&job);
        fs::write(job.output().with_file_name("other.pdf"), "other").unwrap();
        let stage = job.output().parent().unwrap().to_owned();
        let unpublished = job.publish().unwrap_err();
        assert_eq!(unpublished.kept.as_deref(), Some(stage.as_path()));
        assert_eq!(d.names().len(), 1, "only the stage");
        assert_eq!(fs::read(stage.join(BARE)).unwrap(), PDF);
        assert_eq!(
            fs::read_to_string(stage.join("other.pdf")).unwrap(),
            "other"
        );
    }

    #[cfg(unix)]
    #[test]
    fn a_failed_publish_keeps_the_staged_pdf() {
        use std::os::unix::fs::PermissionsExt;
        let d = Dir::new();
        let job = Job::create(&d.0, SUMMARY, STAMP).unwrap();
        d.print(&job);
        let staged = job.output();
        fs::set_permissions(&d.0, fs::Permissions::from_mode(0o500)).unwrap();
        let probe = d.0.join("probe");
        if fs::write(&probe, "").is_ok() {
            fs::remove_file(&probe).unwrap();
            fs::set_permissions(&d.0, fs::Permissions::from_mode(0o700)).unwrap();
            // Root writes anyway; desktop-linux.sh test reruns this unprivileged.
            assert!(
                std::env::var_os("APCY_UNPRIVILEGED").is_none(),
                "an unwritable Downloads was still writable"
            );
            eprintln!("skipped: an unwritable Downloads is still writable here");
            return;
        }
        // The PDF can be read before the link fails, but not after it.
        LOOKUP_FAILURE.set(Some((1, EIO)));
        let result = job.publish();
        LOOKUP_FAILURE.set(None);
        fs::set_permissions(&d.0, fs::Permissions::from_mode(0o700)).unwrap();
        let unpublished = result.unwrap_err();
        assert_eq!(unpublished.error.kind(), io::ErrorKind::PermissionDenied);
        assert_eq!(unpublished.kept.as_deref(), staged.parent());
        assert_eq!(fs::read(&staged).unwrap(), PDF);
        assert_eq!(d.names().len(), 1, "only the stage");
    }

    /// Linux's EIO: a read error that says nothing about the file.
    const EIO: i32 = 5;

    #[test]
    fn a_pdf_that_cannot_be_read_before_publishing_is_kept() {
        let d = Dir::new();
        let job = Job::create(&d.0, SUMMARY, STAMP).unwrap();
        d.print(&job);
        let staged = job.output();
        LOOKUP_FAILURE.set(Some((0, EIO)));
        let result = job.publish();
        LOOKUP_FAILURE.set(None);
        let unpublished = result.unwrap_err();
        assert_eq!(unpublished.error.raw_os_error(), Some(EIO));
        assert_eq!(unpublished.kept.as_deref(), staged.parent());
        assert_eq!(fs::read(&staged).unwrap(), PDF);
        assert_eq!(d.names().len(), 1, "only the stage");
    }

    /// Moves Downloads aside and puts a different real directory in its
    /// place, holding the same stage and file names.
    fn replace_downloads(d: &Dir, job: &Job) -> (PathBuf, PathBuf) {
        let downloads = d.0.join("Downloads");
        let moved = d.0.join("moved");
        fs::rename(&downloads, &moved).unwrap();
        let stage = job
            .output()
            .parent()
            .unwrap()
            .file_name()
            .unwrap()
            .to_owned();
        fs::create_dir_all(downloads.join(&stage)).unwrap();
        fs::write(job.output(), "replacement").unwrap();
        (moved.join(stage).join(BARE), job.output())
    }

    #[test]
    fn a_downloads_folder_replaced_by_a_real_directory_keeps_everything_on_cancel() {
        let d = Dir::new();
        let job = Job::create(&d.0.join("Downloads"), SUMMARY, STAMP).unwrap();
        d.print(&job);
        let (original, replacement) = replace_downloads(&d, &job);
        drop(job);
        assert_eq!(fs::read(original).unwrap(), PDF);
        assert_eq!(fs::read_to_string(replacement).unwrap(), "replacement");
    }

    #[test]
    fn a_downloads_folder_replaced_by_a_real_directory_publishes_nothing() {
        let d = Dir::new();
        let downloads = d.0.join("Downloads");
        let job = Job::create(&downloads, SUMMARY, STAMP).unwrap();
        d.print(&job);
        let (original, replacement) = replace_downloads(&d, &job);
        let unpublished = job.publish().unwrap_err();
        assert!(unpublished.kept.is_some());
        assert_eq!(fs::read(&original).unwrap(), PDF);
        assert_eq!(fs::read_to_string(&replacement).unwrap(), "replacement");
        // Neither Downloads gained a public file.
        assert_eq!(fs::read_dir(&downloads).unwrap().count(), 1);
        assert_eq!(fs::read_dir(d.0.join("moved")).unwrap().count(), 1);
    }
}
