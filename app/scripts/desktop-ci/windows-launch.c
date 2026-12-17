// The hosted runner is elevated even for current-user installs. High-integrity
// WebView2 hosts ignore WEBVIEW2_* overrides. Run only the installed application
// at standard integrity, with the same user, desktop, profile and environment.
// https://learn.microsoft.com/microsoft-edge/webview2/concepts/security
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <wchar.h>

static void fail(const char *step) {
    DWORD error = GetLastError();
    printf("error %s %lu\n", step, error);
    exit(1);
}

static DWORD integrity(HANDLE token) {
    struct {
        TOKEN_MANDATORY_LABEL label;
        BYTE sid[SECURITY_MAX_SID_SIZE];
    } info;
    DWORD size;
    if (!GetTokenInformation(token, TokenIntegrityLevel, &info, sizeof(info), &size))
        fail("integrity");
    PSID sid = info.label.Label.Sid;
    return *GetSidSubAuthority(sid, *GetSidSubAuthorityCount(sid) - 1);
}

int wmain(int argc, wchar_t **argv) {
    if (argc != 2) return 1;

    // Enrol before spawning so even a launcher crash closes the installed
    // process and its browser tree. Only this process owns the job handle.
    HANDLE job = CreateJobObjectW(NULL, NULL);
    JOBOBJECT_EXTENDED_LIMIT_INFORMATION limits = {0};
    limits.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
    if (!job || !SetInformationJobObject(job, JobObjectExtendedLimitInformation, &limits, sizeof(limits)) ||
        !AssignProcessToJobObject(job, GetCurrentProcess()))
        fail("job");

    HANDLE token;
    DWORD access = TOKEN_QUERY | TOKEN_DUPLICATE | TOKEN_ADJUST_DEFAULT | TOKEN_ASSIGN_PRIMARY;
    if (!OpenProcessToken(GetCurrentProcess(), access, &token))
        fail("token");
    DWORD original = integrity(token);
    HANDLE restricted = NULL;
    if (original > SECURITY_MANDATORY_MEDIUM_RID) {
        if (!CreateRestrictedToken(token, LUA_TOKEN | DISABLE_MAX_PRIVILEGE,
                                   0, NULL, 0, NULL, 0, NULL, &restricted))
            fail("restrict");
        BYTE sid[SECURITY_MAX_SID_SIZE];
        DWORD size = sizeof(sid);
        if (!CreateWellKnownSid(WinMediumLabelSid, NULL, sid, &size))
            fail("medium");
        TOKEN_MANDATORY_LABEL label = {{sid, SE_GROUP_INTEGRITY}};
        if (!SetTokenInformation(restricted, TokenIntegrityLevel, &label, sizeof(label) + size))
            fail("lower");
    }
    CloseHandle(token);

    // Pass the exact image path separately, with no app switches or inherited handles.
    STARTUPINFOW startup = {0};
    startup.cb = sizeof(startup);
    PROCESS_INFORMATION app;
    wchar_t command[32768];
    if (swprintf(command, 32768, L"\"%ls\"", argv[1]) < 0) return 1;
    DWORD level = restricted ? integrity(restricted) : original;
    if (level > SECURITY_MANDATORY_MEDIUM_RID) return 1;
    BOOL started = restricted
        ? CreateProcessAsUserW(restricted, argv[1], command, NULL, NULL, FALSE, 0,
                               NULL, NULL, &startup, &app)
        : CreateProcessW(argv[1], command, NULL, NULL, FALSE, 0, NULL, NULL, &startup, &app);
    if (!started) fail("create");
    if (restricted) CloseHandle(restricted);
    CloseHandle(app.hThread);
    printf("%lu %lu %lu\n", app.dwProcessId, original, level);
    fclose(stdout);

    // Keep the job alive and propagate the actual app's exit.
    DWORD code;
    if (WaitForSingleObject(app.hProcess, INFINITE) != WAIT_OBJECT_0 ||
        !GetExitCodeProcess(app.hProcess, &code)) return 1;
    CloseHandle(app.hProcess);
    ExitProcess(code);
}
