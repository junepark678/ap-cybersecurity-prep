//! Where "Print summary" saves by default (#307). The print dialog still opens,
//! with Print to File preselected (platform.rs sets the dialog up). Its output
//! goes to a private stage inside Downloads, never to a public name: GTK would
//! replace, or write through, anything that appeared at a public name after
//! the dialog checked it. Once the job has finished, the file is published the
//! way an export is, with an atomic hard link to the first free
//! `practice-summary-{stamp}[-N].pdf`.

use std::fs;
use std::io;
use std::path::{Path, PathBuf};

use crate::export::Stage;

/// What GTK's file printer may write: it renames the output when the user
/// switches the dialog's format, so each format has its own staged name.
const FORMATS: [&str; 3] = ["pdf", "ps", "svg"];

/// One print dialog's default output.
pub struct Job {
    stage: Stage,
    stem: String,
}

impl Job {
    /// Creates the stage in `downloads` (and Downloads itself, if missing).
    pub fn create(downloads: &Path, stamp: &str) -> io::Result<Self> {
        let stem = format!("practice-summary-{stamp}");
        let files = FORMATS.iter().map(|f| format!("{stem}.{f}")).collect();
        let stage = Stage::new(downloads, "print", stem.clone(), files)?;
        Ok(Self { stage, stem })
    }

    /// The file the dialog's Print to File is preset to write.
    pub fn output(&self) -> PathBuf {
        self.stage.path()
    }

    /// Call once the print job has finished successfully. Publishes what Print
    /// to File wrote into the stage and returns its public path, or `None` when
    /// the stage is empty because the user chose a printer or a file of their
    /// own. Dropping the job, here or on cancel or failure, removes the stage.
    pub fn publish(self) -> io::Result<Option<PathBuf>> {
        // Never look through a Downloads folder that was swapped for a link.
        self.stage.downloads()?;
        for format in FORMATS {
            let file = format!("{}.{format}", self.stem);
            match fs::symlink_metadata(self.stage.staged(&file)) {
                Ok(_) => return self.stage.publish_as(&file, format).map(Some),
                Err(error) if error.kind() == io::ErrorKind::NotFound => continue,
                Err(error) => return Err(error),
            }
        }
        Ok(None)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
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
        let job = Job::create(&d.0, STAMP).unwrap();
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
        let job = Job::create(&d.0, STAMP).unwrap();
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
    fn a_late_regular_file_at_the_chosen_name_is_kept_and_the_pdf_numbered() {
        let d = Dir::new();
        let job = Job::create(&d.0, STAMP).unwrap();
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
        let job = Job::create(&d.0, STAMP).unwrap();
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
        let job = Job::create(&d.0, STAMP).unwrap();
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
        let job = Job::create(&d.0, STAMP).unwrap();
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
        let job = Job::create(&downloads, STAMP).unwrap();
        assert_eq!(fs::read_dir(&downloads).unwrap().count(), 1);
        // Cancel: WebKit finishes without writing, or the operation goes away.
        drop(job);
        assert_eq!(fs::read_dir(&downloads).unwrap().count(), 0);
        // Finished, but the user had picked a printer or a file of their own.
        let job = Job::create(&downloads, STAMP).unwrap();
        assert_eq!(job.publish().unwrap(), None);
        assert_eq!(fs::read_dir(&downloads).unwrap().count(), 0);
    }

    #[test]
    fn a_failed_print_discards_its_partial_output() {
        let d = Dir::new();
        let job = Job::create(&d.0, STAMP).unwrap();
        fs::write(job.output(), &PDF[..10]).unwrap();
        drop(job);
        assert!(d.names().is_empty());
    }

    #[test]
    fn another_format_chosen_in_the_dialog_keeps_its_extension() {
        let d = Dir::new();
        let job = Job::create(&d.0, STAMP).unwrap();
        let ps = job.output().with_extension("ps");
        fs::write(&ps, "%!PS").unwrap();
        let published = job.publish().unwrap().unwrap();
        assert_eq!(published, d.0.join("practice-summary-20261220-093000.ps"));
        assert_eq!(d.names(), ["practice-summary-20261220-093000.ps"]);
    }

    #[cfg(unix)]
    #[test]
    fn a_staged_symlink_is_never_published() {
        let d = Dir::new();
        let job = Job::create(&d.0, STAMP).unwrap();
        fs::write(d.0.join("secret"), "x").unwrap();
        std::os::unix::fs::symlink(d.0.join("secret"), job.output()).unwrap();
        assert_eq!(
            job.publish().unwrap_err().kind(),
            io::ErrorKind::InvalidData
        );
        assert_eq!(d.names(), ["secret"]);
    }

    #[test]
    fn a_missing_downloads_directory_is_created_like_an_export() {
        let d = Dir::new();
        let downloads = d.0.join("Downloads");
        let job = Job::create(&downloads, STAMP).unwrap();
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
            assert!(Job::create(&dir, STAMP).is_err());
        }
        #[cfg(unix)]
        {
            let link = d.0.join("linked");
            std::os::unix::fs::symlink(&d.0, &link).unwrap();
            assert_eq!(
                Job::create(&link, STAMP).err().unwrap().kind(),
                io::ErrorKind::NotADirectory
            );
        }
    }

    #[cfg(unix)]
    #[test]
    fn a_downloads_folder_replaced_by_a_symlink_before_publishing_gets_nothing() {
        let d = Dir::new();
        let downloads = d.0.join("Downloads");
        let job = Job::create(&downloads, STAMP).unwrap();
        d.print(&job);
        let moved = d.0.join("moved");
        fs::rename(&downloads, &moved).unwrap();
        let other = d.0.join("other");
        fs::create_dir(&other).unwrap();
        std::os::unix::fs::symlink(&other, &downloads).unwrap();
        assert!(job.publish().is_err());
        assert_eq!(fs::read_dir(&other).unwrap().count(), 0);
    }
}
