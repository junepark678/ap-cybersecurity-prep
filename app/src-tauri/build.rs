// Declaring the Trainer's commands (src/trainer/mod.rs) makes Tauri refuse each one that the capability does not
// grant by name (ADR 0010 section 3.7).
const COMMANDS: &[&str] = &[
    "trainer_private_list",
    "trainer_private_read",
    "trainer_private_append",
    "trainer_private_replace",
    "trainer_folder_status",
    "trainer_folder_pick",
    "trainer_folder_forget",
    "trainer_folder_list",
    "trainer_folder_read",
    "trainer_folder_append",
    "trainer_folder_replace",
    "trainer_device_info",
    "trainer_keep_awake",
];

fn main() {
    let manifest = tauri_build::AppManifest::new().commands(COMMANDS);
    tauri_build::try_build(tauri_build::Attributes::new().app_manifest(manifest))
        .expect("the Tauri build step failed");
}
