// Declaring a command makes Tauri refuse it unless a capability grants it by name.
// capabilities/android.json grants shell_info, which only the Android shell has (#541).
const COMMANDS: &[&str] = &["shell_info"];

fn main() {
    let manifest = tauri_build::AppManifest::new().commands(COMMANDS);
    tauri_build::try_build(tauri_build::Attributes::new().app_manifest(manifest))
        .expect("the Tauri build step failed");
}
