// Observations, never licence approvals. See windows-inventory.md for how to
// reproduce the fingerprints. Keep the rolling Evergreen URL separate from
// the specific Microsoft download whose bytes were inspected.
export const nsis = 'NSIS 3.13';
export const utils = 'nsis-tauri-utils 0.6.1';
export const template = 'tauri-bundler 2.11.1 NSIS template';
export const loader = 'Microsoft.Web.WebView2 1.0.3800.47 x64 static loader';
export const bootstrapper = 'MicrosoftEdgeWebview2Setup.exe 1.3.327.25';

export const components = {
  [nsis]: {
    licence: 'Zlib and CPL-1.0 with the NSIS LZMA linking exception',
    source: 'https://sourceforge.net/projects/nsis/files/NSIS%203/3.13/',
    archive: 'https://github.com/tauri-apps/binary-releases/releases/download/nsis-3.13/nsis-3.13.zip',
    sha256: 'ba63dffc4410ee89193e1cb5a41989991bd77c61068da17e3156d136b7b0b3d8',
    notices: [
      ['COPYING', 'COPYRIGHT\r\n---------', 15632, '388357c1215ff403c5ebde3a5ecd273e68f8b79a579996775245d1ee65442aba'],
    ],
    pending: 'Review installer Zlib, CPL-1.0 exception and source provision.',
  },
  [utils]: {
    licence: 'MIT OR Apache-2.0',
    source: 'https://github.com/tauri-apps/nsis-tauri-utils/tree/0e7fc3e4bb8abef88a58c2f8a0644c75bf4334ab',
    archive: 'https://github.com/tauri-apps/nsis-tauri-utils/releases/download/nsis_tauri_utils-v0.6.1/nsis_tauri_utils.zip',
    sha256: '83aede92017ac290a7f2bd606b01950cab2c0e88093d5f2dc9d2ae83bd94db96',
    notices: [
      ['LICENSE_MIT', 'MIT License\n\nCopyright (c) 2019 - 2022 Tauri', 1110, '1c1020fa10a6bf318717e82c911bcc54ebdfb9bb280460ae332bcb2f82f57fbe'],
    ],
    pending: 'Review the compiled plugin including linked dependencies and MIT notice.',
  },
  [template]: {
    licence: 'MIT OR Apache-2.0',
    source: 'https://github.com/tauri-apps/tauri/tree/e8a798648533627cda58889c09ec970a47e56dc8/crates/tauri-bundler',
    archive: 'https://static.crates.io/crates/tauri-bundler/tauri-bundler-2.11.1.crate',
    sha256: 'baa88c347158626827516c91a6435d02f8d0fed820c5a2d8b9020dd7ee12722d',
    notices: [
      ['LICENSE-MIT', 'Copyright 2017 Cargo-Bundle developers', 2159, '86fc515b82835f7cb6ad400cc64a9d3380d22d55b593e8c34f51efee9f6a250b'],
    ],
    pending: 'Review the generated installer actions and MIT notice.',
  },
  [loader]: {
    licence: 'BSD-3-Clause',
    source: 'https://www.nuget.org/packages/Microsoft.Web.WebView2/1.0.3800.47',
    archive: 'https://api.nuget.org/v3-flatcontainer/microsoft.web.webview2/1.0.3800.47/microsoft.web.webview2.1.0.3800.47.nupkg',
    sha256: '56c9f26bdd07916a2d1949fb58a5c7e434dfa1173577dca879206050c4e718db',
    notices: [
      ['LICENSE.txt', 'Copyright (C) Microsoft Corporation.', 1487, '0af8f1b807512aae39c2ac1aa4d0cae65cabecb6fd554b8439a5162a0d6eca55'],
      ['NOTICE.txt', 'NOTICES AND INFORMATION', 3894, '106423785c5b7eba0a8e61d1837f2132e9c828e20ad530f565d981c1df60dd90'],
    ],
    pending: 'Review the static SDK input and applicable Microsoft and third-party notices.',
  },
  [bootstrapper]: {
    licence: 'Microsoft Edge WebView2 Runtime terms',
    source: 'https://go.microsoft.com/fwlink/p/?LinkId=2124703',
    archive: 'https://msedge.sf.dl.delivery.mp.microsoft.com/filestreamingservice/files/6bc1cc9e-830a-4e02-b84e-12837808139d/MicrosoftEdgeWebview2Setup.exe',
    sha256: 'aa0d34bc63ae42c4f6164c2ee6ecfdf573004a2d073234ef23394a8d8ada2577',
    terms: 'https://developer.microsoft.com/microsoft-edge/api/eula/webview2?locale=en-us',
    evergreenHtmlSha256: 'ce6fa83e57c338256e5cabe9e1eea83076c271b0fdb253408213eeb08859d7b6',
    notices: [],
    pending: 'No reviewed end-user notice or agreement. Review distribution under sections 2, 3 and 9.',
  },
};

// 7-Zip exposes the installer and uninstaller as separate NSIS archives.
// Both use x86-unicode plugins even though the application is x64.
const shared = {
  '$PLUGINSDIR/System.dll': [nsis, 'afe032f942e2ed0bf7494ec08ba813f5739fb522c640bde81d30ecaf9f894432'],
  '$PLUGINSDIR/nsis_tauri_utils.dll': [utils, 'fc918620b9b0cf5166bf2d341e961c60a10b27161f668225e6bff41e5371a8b9'],
};

export const temporary = {
  ...shared,
  '$PLUGINSDIR/StartMenu.dll': [nsis, '39870682e7d1c026cd2b33ca25591db28250dde17de7eb1feec404222d534ffc'],
  '$PLUGINSDIR/nsDialogs.dll': [nsis, '9c76f4d53ceee2a471c936e0899688405e1009ce962d140e9acb49ed68d114cb'],
  '$PLUGINSDIR/modern-wizard.bmp': [nsis, '3ad2dc318056d0a2024af1804ea741146cfc18cc404649a44610cbf8b2056cf2'],
  '$TEMP/MicrosoftEdgeWebview2Setup.exe': [bootstrapper, components[bootstrapper].sha256],
};

export const uninstaller = {
  ...shared,
  '$PLUGINSDIR/LangDLL.dll': [nsis, '3c8b2629048c118e4fcf80188cbcdaad3a668270e49fd95d2809feccc98fe220'],
};
