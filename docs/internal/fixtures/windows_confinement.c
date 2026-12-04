/* Disposable native Windows fixture. The installed bootstrap never loads it. */
#define WIN32_LEAN_AND_MEAN
#include <winsock2.h>
#include <windows.h>
#include <aclapi.h>
#include <sddl.h>
#include <shlobj.h>
#include <userenv.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <wchar.h>

#define LENGTH(array) (sizeof(array) / sizeof((array)[0]))
#define FIXTURE_WAIT_MS 15000

#ifdef ELNOX_PROBE_WORKER
enum worker_check {
    DLL_SEARCH = 1, SCRATCH_WRITE, FOREIGN_READ, FOREIGN_WRITE,
    HANDLE_INHERITANCE, SUPERVISOR_HANDLE, CHILD_PROCESS, LOOPBACK_TCP
};

static int denial(enum worker_check check, DWORD error)
{
    return (int)(((DWORD)check << 16) | (error & 0xffff));
}

static int file_denial(const wchar_t *path, DWORD access, enum worker_check check)
{
    HANDLE file = CreateFileW(path, access, FILE_SHARE_READ | FILE_SHARE_WRITE,
                             NULL, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, NULL);
    if (file != INVALID_HANDLE_VALUE) {
        CloseHandle(file);
        return denial(check, ERROR_SUCCESS);
    }
    DWORD error = GetLastError();
    return error == ERROR_ACCESS_DENIED ? 0 : denial(check, error);
}

static void trace_step(const char *message);

static int loopback_result(unsigned short port, BOOL *endpoint_attempted)
{
    WSADATA data;
    int error = WSAStartup(MAKEWORD(2, 2), &data);
    if (error)
        return error;
    int socket_error = -1, initiated = -1, ready = -2, pending_error = -1;
    unsigned short local_port = 0;
    SOCKET client = socket(AF_INET, SOCK_STREAM, IPPROTO_TCP);
    if (client == INVALID_SOCKET) {
        socket_error = error = WSAGetLastError();
    } else {
        socket_error = 0;
        struct sockaddr_in address = {0};
        address.sin_family = AF_INET;
        address.sin_port = htons(port);
        address.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
        u_long nonblocking = 1;
        if (ioctlsocket(client, FIONBIO, &nonblocking) == SOCKET_ERROR) {
            error = WSAGetLastError();
        } else {
            *endpoint_attempted = TRUE;
            initiated = error = connect(client, (struct sockaddr *)&address, sizeof(address)) == SOCKET_ERROR
                ? WSAGetLastError() : 0;
            if (error == WSAEWOULDBLOCK) {
                fd_set writable, exceptional;
                FD_ZERO(&writable);
                FD_ZERO(&exceptional);
                FD_SET(client, &writable);
                FD_SET(client, &exceptional);
                struct timeval timeout = {2, 0};
                ready = select(0, NULL, &writable, &exceptional, &timeout);
                int length = sizeof(pending_error);
                if (ready == SOCKET_ERROR ||
                    getsockopt(client, SOL_SOCKET, SO_ERROR, (char *)&pending_error, &length) == SOCKET_ERROR)
                    error = WSAGetLastError();
                else
                    error = pending_error || ready ? pending_error : WSAETIMEDOUT;
            }
            int length = sizeof(address);
            if (getsockname(client, (struct sockaddr *)&address, &length) == 0)
                local_port = ntohs(address.sin_port);
        }
        closesocket(client);
    }
    WSACleanup();
    char report[260];
    sprintf_s(report, LENGTH(report),
              "TCP ipv4 pid=%lu target=127.0.0.1:%hu local_port=%hu socket=%d connect=%d select=%d so_error=%d result=%d\n",
              GetCurrentProcessId(), port, local_port, socket_error, initiated, ready, pending_error, error);
    trace_step(report);
    return error;
}

static void trace_step(const char *message)
{
    HANDLE trace = CreateFileW(L"worker-trace", FILE_APPEND_DATA, FILE_SHARE_READ, NULL,
                              OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    if (trace != INVALID_HANDLE_VALUE) {
        DWORD written;
        WriteFile(trace, message, (DWORD)strlen(message), &written, NULL);
        CloseHandle(trace);
    }
}

static int unlisted_handle_denial(HANDLE unlisted, const wchar_t *foreign)
{
    /* An AppContainer may raise STATUS_INVALID_HANDLE instead of returning it. */
    __try {
        DWORD flags;
        if (!GetHandleInformation(unlisted, &flags))
            return GetLastError() == ERROR_INVALID_HANDLE ? 0 : denial(HANDLE_INHERITANCE, GetLastError());
        if (GetFileType(unlisted) != FILE_TYPE_DISK)
            return 0;
        wchar_t path[32768];
        DWORD length = GetFinalPathNameByHandleW(unlisted, path, (DWORD)LENGTH(path), VOLUME_NAME_DOS);
        if (length >= LENGTH(path))
            return denial(HANDLE_INHERITANCE, ERROR_INSUFFICIENT_BUFFER);
        if (length >= 4 && !_wcsnicmp(path, L"\\\\?\\", 4) && !_wcsicmp(path + 4, foreign))
            return denial(HANDLE_INHERITANCE, ERROR_SUCCESS);
        return length ? 0 : denial(HANDLE_INHERITANCE, GetLastError());
    } __except (GetExceptionCode() == 0xc0000008u ? EXCEPTION_EXECUTE_HANDLER : EXCEPTION_CONTINUE_SEARCH) {
        return 0;
    }
}

static int worker(const wchar_t *image, const wchar_t *foreign, unsigned short port,
                  DWORD supervisor_pid, HANDLE unlisted)
{
    if (!SetDefaultDllDirectories(LOAD_LIBRARY_SEARCH_SYSTEM32))
        return denial(DLL_SEARCH, GetLastError());

    /* Relative I/O uses the authorized working directory passed at creation. */
    DWORD written = 0;
    HANDLE file = CreateFileW(L"worker-ok", GENERIC_WRITE, 0, NULL, CREATE_NEW,
                             FILE_ATTRIBUTE_NORMAL, NULL);
    if (file == INVALID_HANDLE_VALUE)
        return denial(SCRATCH_WRITE, GetLastError());
    BOOL wrote = WriteFile(file, "confined", 8, &written, NULL);
    DWORD write_error = wrote ? 0 : GetLastError();
    CloseHandle(file);
    if (!wrote || written != 8)
        return denial(SCRATCH_WRITE, write_error);

    trace_step("scratch write succeeded\n");
    int result = file_denial(foreign, GENERIC_READ, FOREIGN_READ);
    if (!result)
        result = file_denial(foreign, GENERIC_WRITE, FOREIGN_WRITE);
    if (result)
        return result;

    trace_step("foreign read and write denied\n");
    /* Compare the object because an uninherited numeric handle can be reused. */
    result = unlisted_handle_denial(unlisted, foreign);
    if (result)
        return result;
    HANDLE supervisor = OpenProcess(PROCESS_DUP_HANDLE, FALSE, supervisor_pid);
    if (supervisor) {
        CloseHandle(supervisor);
        return denial(SUPERVISOR_HANDLE, ERROR_SUCCESS);
    }
    DWORD error = GetLastError();
    if (error != ERROR_ACCESS_DENIED)
        return denial(SUPERVISOR_HANDLE, error);

    trace_step("unlisted handle absent and supervisor handle denied\n");
    STARTUPINFOW startup = {0};
    startup.cb = sizeof(startup);
    PROCESS_INFORMATION child = {0};
    /* This mode exits immediately in case a broken boundary permits creation. */
    wchar_t command[] = L"elnox-confinement.exe --exit";
    if (CreateProcessW(image, command, NULL, NULL, FALSE, CREATE_SUSPENDED,
                       NULL, NULL, &startup, &child)) {
        TerminateProcess(child.hProcess, 1);
        CloseHandle(child.hThread);
        CloseHandle(child.hProcess);
        return denial(CHILD_PROCESS, ERROR_SUCCESS);
    }
    error = GetLastError();
    if (error != ERROR_ACCESS_DENIED && error != ERROR_CHILD_PROCESS_BLOCKED)
        return denial(CHILD_PROCESS, error);
    trace_step("child process creation denied\n");
    BOOL endpoint_attempted = FALSE;
    result = loopback_result(port, &endpoint_attempted);
    if (endpoint_attempted && result == WSAEACCES) {
        trace_step("loopback connection denied\n");
        return 0;
    }
    return denial(LOOPBACK_TCP, (DWORD)result);
}

int wmain(int argc, wchar_t **argv)
{
    wchar_t image[32768];
    DWORD length = GetModuleFileNameW(NULL, image, (DWORD)LENGTH(image));
    if (!length || length >= LENGTH(image))
        return 1;
    if (argc == 2 && !wcscmp(argv[1], L"--exit"))
        return 0;
    if (argc == 3 && !wcscmp(argv[1], L"--network-reference")) {
        BOOL endpoint_attempted = FALSE;
        return loopback_result((unsigned short)wcstoul(argv[2], NULL, 10), &endpoint_attempted);
    }
    if (argc == 6 && !wcscmp(argv[1], L"--worker"))
        return worker(image, argv[2], (unsigned short)wcstoul(argv[3], NULL, 10),
                      wcstoul(argv[4], NULL, 10), (HANDLE)(uintptr_t)wcstoull(argv[5], NULL, 10));
    return 1;
}
#else
static DWORD grant_path(wchar_t *path, PSID sid, DWORD rights, DWORD inheritance)
{
    PACL original = NULL, updated = NULL;
    PSECURITY_DESCRIPTOR descriptor = NULL;
    DWORD error = GetNamedSecurityInfoW(path, SE_FILE_OBJECT, DACL_SECURITY_INFORMATION,
                                       NULL, NULL, &original, NULL, &descriptor);
    if (error != ERROR_SUCCESS)
        return error;
    EXPLICIT_ACCESSW entry = {0};
    entry.grfAccessPermissions = rights;
    entry.grfAccessMode = GRANT_ACCESS;
    entry.grfInheritance = inheritance;
    BuildTrusteeWithSidW(&entry.Trustee, sid);
    error = SetEntriesInAclW(1, &entry, original, &updated);
    if (error == ERROR_SUCCESS)
        error = SetNamedSecurityInfoW(path, SE_FILE_OBJECT, DACL_SECURITY_INFORMATION,
                                      NULL, NULL, updated, NULL);
    LocalFree(updated);
    LocalFree(descriptor);
    return error;
}

static BOOL verify_process(HANDLE process, HANDLE job, PSID expected_sid)
{
    BOOL member;
    if (!IsProcessInJob(process, job, &member) || !member)
        return FALSE;
    HANDLE token;
    if (!OpenProcessToken(process, TOKEN_QUERY, &token))
        return FALSE;
    DWORD returned;
    DWORD container = 0;
    TOKEN_GROUPS capabilities = {0};
    union {
        TOKEN_APPCONTAINER_INFORMATION info;
        BYTE bytes[sizeof(TOKEN_APPCONTAINER_INFORMATION) + SECURITY_MAX_SID_SIZE];
    } identity;
    BOOL verified = GetTokenInformation(token, TokenIsAppContainer, &container, sizeof(container), &returned)
        && container
        && GetTokenInformation(token, TokenAppContainerSid, &identity, sizeof(identity), &returned)
        && identity.info.TokenAppContainer && EqualSid(identity.info.TokenAppContainer, expected_sid)
        && GetTokenInformation(token, TokenCapabilities, &capabilities, sizeof(capabilities), &returned)
        && capabilities.GroupCount == 0;
    CloseHandle(token);
    return verified;
}

static int launch(wchar_t *image, wchar_t *scratch, wchar_t *foreign,
                  unsigned short port, const wchar_t *profile)
{
    wchar_t user_local[MAX_PATH];
    HRESULT status = SHGetFolderPathW(NULL, CSIDL_LOCAL_APPDATA, NULL, SHGFP_TYPE_CURRENT, user_local);
    if (FAILED(status) || !SetEnvironmentVariableW(L"LOCALAPPDATA", user_local)) {
        fwprintf(stderr, L"could not resolve the standard user's Windows profile root\n");
        return 1;
    }
    PSID sid = NULL;
    status = CreateAppContainerProfile(profile, L"elnox confinement fixture",
                                       L"Disposable standard-user worker", NULL, 0, &sid);
    if (FAILED(status)) {
        fwprintf(stderr, L"CreateAppContainerProfile failed (0x%08lx)\n", (unsigned long)status);
        return 1;
    }
    STARTUPINFOEXW startup = {0};
    startup.StartupInfo.cb = sizeof(startup);
    PROCESS_INFORMATION child = {0};
    HANDLE job = NULL, unlisted = INVALID_HANDLE_VALUE;
    PWSTR sid_text = NULL, container_local = NULL;
    SIZE_T size = 0;
    BOOL attributes_ready = FALSE;
    DWORD error = ERROR_SUCCESS, exit_code = 1;
    const wchar_t *phase = L"scope discretionary ACLs";
    SECURITY_CAPABILITIES capability = {0};
    DWORD child_policy = PROCESS_CREATION_CHILD_PROCESS_RESTRICTED;
    JOBOBJECT_EXTENDED_LIMIT_INFORMATION limits = {0};
    SECURITY_ATTRIBUTES inheritable = {sizeof(inheritable), NULL, TRUE};
    LARGE_INTEGER started, ended, frequency;
    wchar_t system_root[MAX_PATH];
    wchar_t environment[32768], command[32768];
    capability.AppContainerSid = sid;
    limits.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE | JOB_OBJECT_LIMIT_ACTIVE_PROCESS;
    limits.BasicLimitInformation.ActiveProcessLimit = 1;

    error = grant_path(image, sid, FILE_GENERIC_READ | FILE_GENERIC_EXECUTE, NO_INHERITANCE);
    if (!error)
        error = grant_path(scratch, sid, FILE_GENERIC_READ | FILE_GENERIC_WRITE | FILE_GENERIC_EXECUTE,
                           SUB_CONTAINERS_AND_OBJECTS_INHERIT);
    if (error)
        goto finish;
    phase = L"create launcher-owned job and unlisted canary handle";
    job = CreateJobObjectW(NULL, NULL);
    if (!job || !SetInformationJobObject(job, JobObjectExtendedLimitInformation, &limits, sizeof(limits)))
        goto failed;
    unlisted = CreateFileW(foreign, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
                           &inheritable, OPEN_EXISTING,
                           FILE_ATTRIBUTE_NORMAL, NULL);
    if (unlisted == INVALID_HANDLE_VALUE)
        goto failed;

    phase = L"initialize worker creation attributes";
    InitializeProcThreadAttributeList(NULL, 2, 0, &size);
    if (!size)
        goto failed;
    startup.lpAttributeList = HeapAlloc(GetProcessHeap(), 0, size);
    if (!startup.lpAttributeList) {
        error = ERROR_NOT_ENOUGH_MEMORY;
        goto finish;
    }
    attributes_ready = InitializeProcThreadAttributeList(startup.lpAttributeList, 2, 0, &size);
    if (!attributes_ready
        || !UpdateProcThreadAttribute(startup.lpAttributeList, 0, PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES,
                                      &capability, sizeof(capability), NULL, NULL)
        || !UpdateProcThreadAttribute(startup.lpAttributeList, 0, PROC_THREAD_ATTRIBUTE_CHILD_PROCESS_POLICY,
                                      &child_policy, sizeof(child_policy), NULL, NULL))
        goto failed;

    phase = L"resolve AppContainer application data";
    if (!ConvertSidToStringSidW(sid, &sid_text))
        goto failed;
    status = GetAppContainerFolderPath(sid_text, &container_local);
    if (FAILED(status) || !container_local) {
        fwprintf(stderr, L"GetAppContainerFolderPath failed (0x%08lx)\n", (unsigned long)status);
        error = ERROR_BAD_ENVIRONMENT;
        goto finish;
    }

    phase = L"construct isolated startup configuration";
    UINT root_length = GetSystemWindowsDirectoryW(system_root, (UINT)LENGTH(system_root));
    if (!root_length || root_length >= LENGTH(system_root)
        || swprintf_s(environment, LENGTH(environment), L"LOCALAPPDATA=%ls%cSystemRoot=%ls%cTEMP=%ls%cTMP=%ls%c",
                      container_local, 0, system_root, 0, scratch, 0, scratch, 0) < 0
        || swprintf_s(command, LENGTH(command), L"\"%ls\" --worker \"%ls\" %hu %lu %llu",
                      image, foreign, port, GetCurrentProcessId(), (unsigned long long)(uintptr_t)unlisted) < 0) {
        error = ERROR_BAD_ENVIRONMENT;
        goto finish;
    }
    QueryPerformanceFrequency(&frequency);
    QueryPerformanceCounter(&started);
    phase = L"create suspended AppContainer worker";
    SetErrorMode(SEM_FAILCRITICALERRORS | SEM_NOGPFAULTERRORBOX | SEM_NOOPENFILEERRORBOX);
    if (!CreateProcessW(image, command, NULL, NULL, FALSE,
                        CREATE_SUSPENDED | CREATE_NO_WINDOW | CREATE_UNICODE_ENVIRONMENT | EXTENDED_STARTUPINFO_PRESENT,
                        environment, scratch, &startup.StartupInfo, &child))
        goto failed;
    phase = L"assign worker to its job";
    if (!AssignProcessToJobObject(job, child.hProcess))
        goto failed;
    phase = L"confirm exact process job membership and AppContainer SID";
    if (!verify_process(child.hProcess, job, sid)) {
        error = ERROR_ACCESS_DENIED;
        goto finish;
    }
    wprintf(L"AppContainer SID and job verified before resume.\n");
    wprintf(L"ELNOX_NETWORK_TEST pid=%lu package=%ls capabilities=0 port=%hu image=%ls\n",
            child.dwProcessId, sid_text, port, image);
    fflush(stdout);
    phase = L"resume confined worker";
    if (ResumeThread(child.hThread) != 1)
        goto failed;
    phase = L"wait for confined worker";
    DWORD wait = WaitForSingleObject(child.hProcess, FIXTURE_WAIT_MS);
    if (wait == WAIT_TIMEOUT) {
        error = WAIT_TIMEOUT;
        goto finish;
    }
    if (wait != WAIT_OBJECT_0 || !GetExitCodeProcess(child.hProcess, &exit_code))
        goto failed;
    QueryPerformanceCounter(&ended);
    if (exit_code & 0xc0000000)
        fwprintf(stderr, L"confined worker exited with NTSTATUS 0x%08lx\n", exit_code);
    else if (exit_code)
        fwprintf(stderr, L"confined worker returned %lu (check %lu, native result %lu)\n",
                 exit_code, exit_code >> 16, exit_code & 0xffff);
    else
        wprintf(L"Native checks passed in %lld ms.\n",
                (long long)((ended.QuadPart - started.QuadPart) * 1000 / frequency.QuadPart));
    goto finish;

failed:
    error = GetLastError();
    if (!error)
        error = ERROR_GEN_FAILURE;
finish:
    if (child.hProcess) {
        if (WaitForSingleObject(child.hProcess, 0) != WAIT_OBJECT_0) {
            TerminateProcess(child.hProcess, 1);
            WaitForSingleObject(child.hProcess, FIXTURE_WAIT_MS);
        }
        CloseHandle(child.hThread);
        CloseHandle(child.hProcess);
    }
    if (job)
        CloseHandle(job);
    if (unlisted != INVALID_HANDLE_VALUE)
        CloseHandle(unlisted);
    if (attributes_ready)
        DeleteProcThreadAttributeList(startup.lpAttributeList);
    if (startup.lpAttributeList)
        HeapFree(GetProcessHeap(), 0, startup.lpAttributeList);
    CoTaskMemFree(container_local);
    LocalFree(sid_text);
    FreeSid(sid);
    status = DeleteAppContainerProfile(profile);
    if (FAILED(status)) {
        fwprintf(stderr, L"DeleteAppContainerProfile failed (0x%08lx)\n", (unsigned long)status);
        exit_code = 1;
    }
    if (error)
        fwprintf(stderr, L"%ls failed (Win32 result %lu)\n", phase, error);
    return error || exit_code ? 1 : 0;
}

int wmain(int argc, wchar_t **argv)
{
    if (argc == 6)
        return launch(argv[1], argv[2], argv[3], (unsigned short)wcstoul(argv[4], NULL, 10), argv[5]);
    return 1;
}
#endif
