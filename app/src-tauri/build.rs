// Declaring a command makes Tauri refuse it unless a capability grants it by name. capabilities/main.json grants
// the Trainer's (src/trainer/mod.rs, ADR 0010 section 3.7). capabilities/android.json grants shell_info, which
// only the Android shell has (#541).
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
    "shell_info",
];

fn main() {
    let manifest = tauri_build::AppManifest::new().commands(COMMANDS);
    tauri_build::try_build(tauri_build::Attributes::new().app_manifest(manifest))
        .expect("the Tauri build step failed");
}
