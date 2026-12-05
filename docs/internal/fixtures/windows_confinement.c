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
#define OVERLAP_WAIT_MS 95000
#define PROVIDER_PROOF_SIZE 32
#define BROKER_VERSION 1
#define GENERATION_SIZE 32
#define FRAME_HEADER (4 + GENERATION_SIZE)
#define MAX_FRAME_BODY 128
#define MAX_STREAM_BODY 512
#define MAX_STREAM_CHUNKS 16
#define BROKER_WAIT_MS 2500
#define READINESS_GRANTS (4 * 43)

enum frame_type { BEGIN_REQUEST = 1, CANCEL_REQUEST, STREAM_CHUNK, STREAM_END, STREAM_ERROR, STREAM_CANCELLED };
enum fixture_mode {
    DIRECT_PROBE, STREAM_PROBE, CANCEL_PROBE, STALE_PROBE, MALFORMED_PROBE,
    DISCONNECT_PROBE, HUNG_PROBE, LIMIT_PROBE, DUPLICATE_END_PROBE, STALE_CANCEL_PROBE, WORKER_EXIT_PROBE,
    SUPERVISOR_EXIT_PROBE, PYTHON_STREAM_PROBE, LISTENER_TRANSFER_PROBE, PYTHON_LISTENER_PROBE, PYTHON_IOCP_PROBE,
    PYTHON_ASGI_PROBE, PYTHON_EPOCH_PROBE, TRUSTED_PROVIDER_PROBE
};
enum listener_offer { OWNED_OFFER, STALE_OFFER, SHORT_OFFER, REPLAY_OFFER, WRONG_PORT_OFFER,
                      NO_LISTEN_OFFER, WRONG_PROCESS_OFFER, INVALID_SHARE_OFFER, WRONG_ADDRESS_OFFER,
                      INTERRUPTED_OFFER };
enum stream_failure { PEER_CLOSED = 1, PEER_TIMEOUT, RESPONSE_LIMIT, BAD_FRAME, BAD_PROVIDER_PROOF, PROVIDER_UNAVAILABLE };

#define EPOCH_OFFER_SIZE (4 + 32 + 32 + 32 + 5 + 8 + 8)

static BOOL uses_asgi(enum fixture_mode mode)
{
    return mode == PYTHON_ASGI_PROBE || mode == PYTHON_EPOCH_PROBE;
}

typedef struct {
    BYTE type;
    WORD length;
    BYTE body[MAX_FRAME_BODY];
} BrokerFrame;

static BOOL load_identifier(const wchar_t *wide, char *id)
{
    if (wcslen(wide) != GENERATION_SIZE)
        return FALSE;
    for (size_t index = 0; index < GENERATION_SIZE; index++) {
        if (!wcschr(L"0123456789abcdef", wide[index]))
            return FALSE;
        id[index] = (char)wide[index];
    }
    return TRUE;
}

static void encode_header(BYTE *buffer, BYTE version, BYTE type, WORD length, const char *generation)
{
    buffer[0] = version;
    buffer[1] = type;
    buffer[2] = (BYTE)(length >> 8);
    buffer[3] = (BYTE)length;
    memcpy(buffer + 4, generation, GENERATION_SIZE);
}

static DWORD decode_header(const BYTE *header, const char *generation, BrokerFrame *frame)
{
    if (header[0] != BROKER_VERSION || memcmp(header + 4, generation, GENERATION_SIZE))
        return ERROR_INVALID_DATA;
    frame->type = header[1];
    frame->length = (WORD)(((WORD)header[2] << 8) | header[3]);
    return frame->length <= MAX_FRAME_BODY ? ERROR_SUCCESS : ERROR_INVALID_DATA;
}

static DWORD read_exact(HANDLE pipe, void *data, DWORD size)
{
    BYTE *cursor = data;
    while (size) {
        DWORD count;
        if (!ReadFile(pipe, cursor, size, &count, NULL))
            return GetLastError();
        if (!count)
            return ERROR_HANDLE_EOF;
        cursor += count;
        size -= count;
    }
    return ERROR_SUCCESS;
}

#ifdef ELNOX_PROBE_WORKER
#include <iphlpapi.h>

static int finish_connect(SOCKET client, int *ready, int *pending_error)
{
    fd_set writable, exceptional;
    FD_ZERO(&writable);
    FD_ZERO(&exceptional);
    FD_SET(client, &writable);
    FD_SET(client, &exceptional);
    struct timeval timeout = {2, 0};
    *ready = select(0, NULL, &writable, &exceptional, &timeout);
    int length = sizeof(*pending_error);
    if (*ready == SOCKET_ERROR ||
        getsockopt(client, SOL_SOCKET, SO_ERROR, (char *)pending_error, &length) == SOCKET_ERROR)
        return WSAGetLastError();
    return *pending_error || *ready ? *pending_error : WSAETIMEDOUT;
}

enum worker_check {
    DLL_SEARCH = 1, SCRATCH_WRITE, FOREIGN_READ, FOREIGN_WRITE,
    HANDLE_INHERITANCE, SUPERVISOR_HANDLE, CHILD_PROCESS, LOOPBACK_TCP, BROKER_EXCHANGE, LISTENER_TRANSFER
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
    ULONGLONG started = GetTickCount64();
    ULONG compartment = GetCurrentThreadCompartmentId();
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
            if (error == WSAEWOULDBLOCK)
                error = finish_connect(client, &ready, &pending_error);
            int length = sizeof(address);
            if (getsockname(client, (struct sockaddr *)&address, &length) == 0)
                local_port = ntohs(address.sin_port);
        }
        closesocket(client);
    }
    WSACleanup();
    char report[320];
    sprintf_s(report, LENGTH(report),
              "TCP ipv4 pid=%lu target=127.0.0.1:%hu local_port=%hu socket=%d connect=%d select=%d so_error=%d result=%d compartment=%lu elapsed_ms=%llu\n",
              GetCurrentProcessId(), port, local_port, socket_error, initiated, ready, pending_error, error, compartment,
              GetTickCount64() - started);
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

static DWORD send_request(HANDLE pipe, BYTE version, BYTE type, const char *generation,
                          const char *body, WORD size)
{
    BYTE buffer[FRAME_HEADER + MAX_FRAME_BODY];
    encode_header(buffer, version, type, size, generation);
    if (size)
        memcpy(buffer + FRAME_HEADER, body, size);
    DWORD written;
    if (!WriteFile(pipe, buffer, FRAME_HEADER + size, &written, NULL))
        return GetLastError();
    return written == (DWORD)FRAME_HEADER + size ? ERROR_SUCCESS : ERROR_WRITE_FAULT;
}

static DWORD receive_reply(HANDLE pipe, const char *generation, BrokerFrame *frame)
{
    BYTE header[FRAME_HEADER];
    DWORD error = read_exact(pipe, header, sizeof(header));
    if (!error)
        error = decode_header(header, generation, frame);
    return error ? error : read_exact(pipe, frame->body, frame->length);
}

static BYTE expected_failure(enum fixture_mode mode)
{
    switch (mode) {
    case DISCONNECT_PROBE: return PEER_CLOSED;
    case HUNG_PROBE: return PEER_TIMEOUT;
    case LIMIT_PROBE: return RESPONSE_LIMIT;
    case DUPLICATE_END_PROBE:
    case STALE_CANCEL_PROBE: return BAD_FRAME;
    default: return 0;
    }
}

static DWORD broker_exchange(HANDLE request, HANDLE reply, const char *generation, enum fixture_mode mode)
{
    static const char prompt[] = "Fenko streaming fixture";
    static const char *chunks[] = {"first", " second", " third"};
    char requested[GENERATION_SIZE];
    memcpy(requested, generation, sizeof(requested));
    if (mode == STALE_PROBE)
        requested[0] = requested[0] == '0' ? '1' : '0';
    DWORD error = send_request(request, mode == MALFORMED_PROBE ? 0 : BROKER_VERSION,
                               BEGIN_REQUEST, requested, prompt, sizeof(prompt) - 1);
    if (error)
        return error;

    BrokerFrame frame;
    unsigned chunk = 0;
    BYTE reason = expected_failure(mode);
    BYTE terminal = mode == CANCEL_PROBE ? STREAM_CANCELLED : reason ? STREAM_ERROR : STREAM_END;
    while ((error = receive_reply(reply, generation, &frame)) == ERROR_SUCCESS && frame.type == STREAM_CHUNK) {
        if (chunk >= LENGTH(chunks) || frame.length != strlen(chunks[chunk])
            || memcmp(frame.body, chunks[chunk], frame.length))
            return ERROR_INVALID_DATA;
        chunk++;
        if (chunk == 1 && mode == WORKER_EXIT_PROBE)
            ExitProcess(42);
        if (chunk == 1 && (mode == CANCEL_PROBE || mode == STALE_CANCEL_PROBE)) {
            if (mode == STALE_CANCEL_PROBE)
                requested[0] = requested[0] == '0' ? '1' : '0';
            error = send_request(request, BROKER_VERSION, CANCEL_REQUEST, requested, NULL, 0);
            if (error)
                return error;
        }
    }
    if (error)
        return error;
    unsigned required = mode == CANCEL_PROBE || mode == STALE_CANCEL_PROBE ? 1 : reason ? 0 : (unsigned)LENGTH(chunks);
    if (frame.type != terminal || frame.length != (reason ? 1 : 0) || (reason && frame.body[0] != reason)
        || chunk != required)
        return ERROR_INVALID_DATA;
    CloseHandle(request);
    DWORD count;
    if (ReadFile(reply, frame.body, 1, &count, NULL) || GetLastError() != ERROR_BROKEN_PIPE)
        return ERROR_INVALID_DATA;
    CloseHandle(reply);
    return ERROR_SUCCESS;
}

static DWORD accept_transferred(SOCKET listener)
{
    fd_set pending;
    FD_ZERO(&pending);
    FD_SET(listener, &pending);
    struct timeval timeout = {5, 0};
    int ready = select(0, &pending, NULL, NULL, &timeout);
    if (ready != 1)
        return ready == SOCKET_ERROR ? (DWORD)WSAGetLastError() : WAIT_TIMEOUT;
    SOCKET peer = accept(listener, NULL, NULL);
    if (peer == INVALID_SOCKET)
        return (DWORD)WSAGetLastError();
    DWORD error = ERROR_SUCCESS;
    DWORD budget = 2000;
    if (setsockopt(peer, SOL_SOCKET, SO_RCVTIMEO, (char *)&budget, sizeof(budget)) == SOCKET_ERROR
        || setsockopt(peer, SOL_SOCKET, SO_SNDTIMEO, (char *)&budget, sizeof(budget)) == SOCKET_ERROR) {
        error = (DWORD)WSAGetLastError();
    } else {
        char marker;
        int count = recv(peer, &marker, 1, 0);
        if (count == SOCKET_ERROR)
            error = (DWORD)WSAGetLastError();
        else if (count != 1 || marker != 'Q' || send(peer, "A", 1, 0) != 1)
            error = ERROR_INVALID_DATA;
    }
    closesocket(peer);
    return error;
}

static DWORD transferred_listener(HANDLE request, HANDLE reply)
{
    WSAPROTOCOL_INFOW info;
    DWORD error = read_exact(reply, &info, sizeof(info));
    if (error)
        return error;
    WSADATA data;
    error = (DWORD)WSAStartup(MAKEWORD(2, 2), &data);
    if (error)
        return error;
    SOCKET listener = WSASocketW(FROM_PROTOCOL_INFO, FROM_PROTOCOL_INFO, FROM_PROTOCOL_INFO, &info, 0,
                                 WSA_FLAG_NO_HANDLE_INHERIT | WSA_FLAG_OVERLAPPED);
    if (listener == INVALID_SOCKET) {
        error = (DWORD)WSAGetLastError();
    } else {
        struct sockaddr_in address;
        int accepting, size = sizeof(address), accepting_size = sizeof(accepting);
        DWORD sent = 0;
        if (getsockname(listener, (struct sockaddr *)&address, &size) == SOCKET_ERROR
            || getsockopt(listener, SOL_SOCKET, SO_ACCEPTCONN, (char *)&accepting, &accepting_size) == SOCKET_ERROR)
            error = (DWORD)WSAGetLastError();
        else if (address.sin_family != AF_INET || address.sin_addr.s_addr != htonl(INADDR_LOOPBACK)
                 || !address.sin_port || !accepting)
            error = ERROR_INVALID_DATA;
        else if (!WriteFile(request, "R", 1, &sent, NULL) || sent != 1)
            error = ERROR_WRITE_FAULT;
        else
            error = accept_transferred(listener);
        closesocket(listener);
    }
    WSACleanup();
    return error;
}

static int worker(const wchar_t *image, const wchar_t *foreign, unsigned short port,
                  DWORD supervisor_pid, HANDLE unlisted, HANDLE request, HANDLE reply,
                  const char *generation, enum fixture_mode mode)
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
    if (mode == LISTENER_TRANSFER_PROBE) {
        error = transferred_listener(request, reply);
        if (!error) {
            trace_step("verified confined worker accepted on the original transferred listener\n");
        } else {
            char report[96];
            sprintf_s(report, LENGTH(report), "confined listener did not accept: native result %lu\n", error);
            trace_step(report);
        }
        return error ? denial(LISTENER_TRANSFER, error) : 0;
    }
    result = (int)broker_exchange(request, reply, generation, mode);
    if (result)
        return denial(BROKER_EXCHANGE, (DWORD)result);
    trace_step("bounded broker stream reached its expected terminal frame\n");
    if (mode != DIRECT_PROBE)
        return 0;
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
    char generation[GENERATION_SIZE];
    if (argc == 10 && !wcscmp(argv[1], L"--worker") && load_identifier(argv[8], generation))
        return worker(image, argv[2], (unsigned short)wcstoul(argv[3], NULL, 10),
                      wcstoul(argv[4], NULL, 10), (HANDLE)(uintptr_t)wcstoull(argv[5], NULL, 10),
                      (HANDLE)(uintptr_t)wcstoull(argv[6], NULL, 10), (HANDLE)(uintptr_t)wcstoull(argv[7], NULL, 10),
                      generation, (enum fixture_mode)wcstoul(argv[9], NULL, 10));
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

static BOOL same_token_user(HANDLE token)
{
    HANDLE parent;
    if (!OpenProcessToken(GetCurrentProcess(), TOKEN_QUERY, &parent))
        return FALSE;
    union {
        TOKEN_USER user;
        BYTE bytes[sizeof(TOKEN_USER) + SECURITY_MAX_SID_SIZE];
    } reference, child;
    DWORD returned;
    BOOL same = GetTokenInformation(parent, TokenUser, &reference, sizeof(reference), &returned)
        && GetTokenInformation(token, TokenUser, &child, sizeof(child), &returned)
        && EqualSid(reference.user.User.Sid, child.user.User.Sid);
    CloseHandle(parent);
    return same;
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
        && capabilities.GroupCount == 0 && same_token_user(token);
    CloseHandle(token);
    return verified;
}

typedef struct {
    HANDLE request;
    HANDLE reply;
    HANDLE worker;
    HANDLE storage_owner;
    const char *generation;
    ULONGLONG deadline;
} ProviderChannel;

static DWORD live_channel(const ProviderChannel *channel)
{
    if (channel->storage_owner && WaitForSingleObject(channel->storage_owner, 0) != WAIT_TIMEOUT)
        return ERROR_PROCESS_ABORTED;
    if (WaitForSingleObject(channel->worker, 0) != WAIT_TIMEOUT)
        return ERROR_BROKEN_PIPE;
    return GetTickCount64() < channel->deadline ? ERROR_SUCCESS : WAIT_TIMEOUT;
}

/* Peek first so that a split or stalled pipe frame never blocks the broker. */
static DWORD poll_request(const ProviderChannel *channel, BrokerFrame *frame)
{
    BYTE header[FRAME_HEADER];
    DWORD count, pending;
    if (!PeekNamedPipe(channel->request, header, sizeof(header), &count, &pending, NULL))
        return GetLastError();
    if (count != sizeof(header))
        return ERROR_NO_DATA;
    DWORD error = decode_header(header, channel->generation, frame);
    if (error)
        return error;
    if (pending < (DWORD)sizeof(header) + frame->length)
        return ERROR_NO_DATA;
    error = read_exact(channel->request, header, sizeof(header));
    return error ? error : read_exact(channel->request, frame->body, frame->length);
}

static DWORD check_cancel(const ProviderChannel *channel)
{
    DWORD error = live_channel(channel);
    if (error)
        return error;
    BrokerFrame frame;
    error = poll_request(channel, &frame);
    if (error == ERROR_NO_DATA)
        return ERROR_SUCCESS;
    if (error)
        return error;
    return frame.type == CANCEL_REQUEST && frame.length == 0 ? ERROR_CANCELLED : ERROR_INVALID_DATA;
}

static DWORD send_reply(const ProviderChannel *channel, BYTE type, const void *body, WORD size)
{
    BYTE buffer[FRAME_HEADER + MAX_FRAME_BODY];
    encode_header(buffer, BROKER_VERSION, type, size, channel->generation);
    if (size)
        memcpy(buffer + FRAME_HEADER, body, size);
    DWORD total = FRAME_HEADER + size;
    for (DWORD offset = 0; offset < total;) {
        DWORD error = live_channel(channel);
        if (error)
            return error;
        DWORD written;
        if (!WriteFile(channel->reply, buffer + offset, total - offset, &written, NULL))
            return GetLastError();
        offset += written;
        if (!written)
            Sleep(5);
    }
    return ERROR_SUCCESS;
}

static DWORD await_begin(const ProviderChannel *channel, BrokerFrame *frame)
{
    DWORD error;
    do {
        error = live_channel(channel);
        if (error)
            return error;
        error = poll_request(channel, frame);
        if (error == ERROR_NO_DATA)
            Sleep(5);
    } while (error == ERROR_NO_DATA);
    if (!error && (frame->type != BEGIN_REQUEST || !frame->length))
        return ERROR_INVALID_DATA;
    return error;
}

static DWORD provider_io(const ProviderChannel *channel, SOCKET peer, void *buffer, int size, BOOL sending)
{
    char *cursor = buffer;
    while (size) {
        DWORD error = check_cancel(channel);
        if (error)
            return error;
        fd_set ready;
        FD_ZERO(&ready);
        FD_SET(peer, &ready);
        struct timeval interval = {0, 20000};
        int selected = select(0, sending ? NULL : &ready, sending ? &ready : NULL, NULL, &interval);
        if (selected == SOCKET_ERROR)
            return (DWORD)WSAGetLastError();
        if (!selected)
            continue;
        int count = sending ? send(peer, cursor, size, 0) : recv(peer, cursor, size, 0);
        if (count == SOCKET_ERROR) {
            error = (DWORD)WSAGetLastError();
            if (error == WSAEWOULDBLOCK)
                continue;
            return error;
        }
        if (!count)
            return ERROR_HANDLE_EOF;
        cursor += count;
        size -= count;
    }
    return ERROR_SUCCESS;
}

static DWORD connect_provider(const ProviderChannel *channel, SOCKET peer, unsigned short port)
{
    u_long nonblocking = 1;
    if (ioctlsocket(peer, FIONBIO, &nonblocking) == SOCKET_ERROR)
        return (DWORD)WSAGetLastError();
    struct sockaddr_in address = {0};
    address.sin_family = AF_INET;
    address.sin_port = htons(port);
    address.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    if (connect(peer, (struct sockaddr *)&address, sizeof(address)) != SOCKET_ERROR)
        return ERROR_SUCCESS;
    DWORD error = (DWORD)WSAGetLastError();
    if (error != WSAEWOULDBLOCK)
        return error;
    for (;;) {
        error = check_cancel(channel);
        if (error)
            return error;
        fd_set writable, exceptional;
        FD_ZERO(&writable);
        FD_ZERO(&exceptional);
        FD_SET(peer, &writable);
        FD_SET(peer, &exceptional);
        struct timeval interval = {0, 20000};
        int ready = select(0, NULL, &writable, &exceptional, &interval);
        if (ready == SOCKET_ERROR)
            return (DWORD)WSAGetLastError();
        if (ready) {
            int pending = 0, length = sizeof(pending);
            if (getsockopt(peer, SOL_SOCKET, SO_ERROR, (char *)&pending, &length) == SOCKET_ERROR)
                return (DWORD)WSAGetLastError();
            return (DWORD)pending;
        }
    }
}

static DWORD relay_provider_stream(const ProviderChannel *channel, SOCKET peer)
{
    unsigned total = 0;
    for (unsigned index = 0; index <= MAX_STREAM_CHUNKS; index++) {
        BYTE size[2];
        DWORD error = provider_io(channel, peer, size, sizeof(size), FALSE);
        if (error)
            return error;
        WORD length = (WORD)(((WORD)size[0] << 8) | size[1]);
        if (!length) {
            /* EOF authenticates the terminal boundary and rejects a second completion. */
            error = provider_io(channel, peer, size, 1, FALSE);
            return error == ERROR_HANDLE_EOF ? ERROR_SUCCESS : error ? error : ERROR_INVALID_DATA;
        }
        if (index == MAX_STREAM_CHUNKS || length > MAX_FRAME_BODY || length > MAX_STREAM_BODY - total)
            return ERROR_BUFFER_OVERFLOW;
        BYTE body[MAX_FRAME_BODY];
        error = provider_io(channel, peer, body, length, FALSE);
        if (!error)
            error = send_reply(channel, STREAM_CHUNK, body, length);
        if (error)
            return error;
        total += length;
    }
    return ERROR_INVALID_DATA;
}

static BYTE stream_failure_reason(DWORD error)
{
    switch (error) {
    case ERROR_HANDLE_EOF: return PEER_CLOSED;
    case WAIT_TIMEOUT:
    case WSAETIMEDOUT: return PEER_TIMEOUT;
    case ERROR_BUFFER_OVERFLOW: return RESPONSE_LIMIT;
    case ERROR_INVALID_DATA: return BAD_FRAME;
    case ERROR_ACCESS_DENIED: return BAD_PROVIDER_PROOF;
    default: return PROVIDER_UNAVAILABLE;
    }
}

static DWORD serve_provider(const ProviderChannel *channel, unsigned short port, const char *proof,
                            enum fixture_mode mode)
{
    BrokerFrame request;
    DWORD error = await_begin(channel, &request);
    if (error)
        return error;
    WSADATA data;
    error = (DWORD)WSAStartup(MAKEWORD(2, 2), &data);
    if (error)
        return error;
    SOCKET peer = socket(AF_INET, SOCK_STREAM, IPPROTO_TCP);
    error = peer == INVALID_SOCKET ? (DWORD)WSAGetLastError() : connect_provider(channel, peer, port);
    char observed[PROVIDER_PROOF_SIZE];
    if (!error)
        error = provider_io(channel, peer, observed, sizeof(observed), FALSE);
    if (!error && memcmp(proof, observed, sizeof(observed)))
        error = ERROR_ACCESS_DENIED;
    /* The socket receives no conversation bytes until its launch proof matches. */
    BYTE size[] = {(BYTE)(request.length >> 8), (BYTE)request.length};
    if (!error)
        error = provider_io(channel, peer, size, sizeof(size), TRUE);
    if (!error)
        error = provider_io(channel, peer, request.body, request.length, TRUE);
    if (!error)
        error = relay_provider_stream(channel, peer);
    if (peer != INVALID_SOCKET)
        closesocket(peer);
    WSACleanup();

    ProviderChannel terminal = *channel;
    terminal.deadline = GetTickCount64() + 500;
    BYTE state = error == ERROR_CANCELLED ? STREAM_CANCELLED : error ? STREAM_ERROR : STREAM_END;
    BYTE reason = state == STREAM_ERROR ? stream_failure_reason(error) : 0;
    DWORD report = send_reply(&terminal, state, reason ? &reason : NULL, reason ? 1 : 0);
    if (report)
        return report;
    if ((!error && mode != CANCEL_PROBE)
        || (error == ERROR_CANCELLED && mode == CANCEL_PROBE)
        || (reason && mode >= DISCONNECT_PROBE && mode <= STALE_CANCEL_PROBE)
        || mode == TRUSTED_PROVIDER_PROBE)
        return ERROR_SUCCESS;
    return error ? error : ERROR_INVALID_DATA;
}

static DWORD wait_listener_ack(const ProviderChannel *channel, const BYTE *expected, DWORD size, char *grants)
{
    for (;;) {
        DWORD error = live_channel(channel);
        if (error)
            return error;
        DWORD pending;
        if (!PeekNamedPipe(channel->request, NULL, 0, NULL, &pending, NULL))
            return GetLastError();
        DWORD length = size + (grants ? READINESS_GRANTS : 0);
        if (pending >= length) {
            BYTE ack[4 + GENERATION_SIZE + 2 + EPOCH_OFFER_SIZE + READINESS_GRANTS];
            if (pending != length || length > sizeof(ack))
                return ERROR_INVALID_DATA;
            error = read_exact(channel->request, ack, length);
            if (error || memcmp(ack, expected, size))
                return error ? error : ERROR_INVALID_DATA;
            if (grants) {
                for (DWORD index = size; index < length; index++) {
                    BYTE ch = ack[index];
                    if (!((ch >= '0' && ch <= '9') || (ch >= 'a' && ch <= 'z') || (ch >= 'A' && ch <= 'Z')
                          || ch == '_' || ch == '-'))
                        return ERROR_INVALID_DATA;
                }
                memcpy(grants, ack + size, READINESS_GRANTS);
                grants[READINESS_GRANTS] = '\0';
            }
            return ERROR_SUCCESS;
        }
        Sleep(5);
    }
}

static DWORD write_listener_offer(HANDLE pipe, const void *message, DWORD size)
{
    DWORD written;
    if (!WriteFile(pipe, message, size, &written, NULL))
        return GetLastError();
    return written == size ? ERROR_SUCCESS : ERROR_WRITE_FAULT;
}

static DWORD offer_python_listener(ProviderChannel *channel, const WSAPROTOCOL_INFOW *info,
                                   DWORD recipient, unsigned short port, enum listener_offer scenario,
                                   char *grants, const char *epoch_offer)
{
    BYTE message[4 + GENERATION_SIZE + 8 + sizeof(*info)] = "ELW1";
    const DWORD identity = 4 + GENERATION_SIZE;
    const DWORD header = identity + 4;
    memcpy(message + 4, channel->generation, GENERATION_SIZE);
    if (scenario == STALE_OFFER)
        message[4] = message[4] == '0' ? '1' : '0';
    message[identity] = (BYTE)(recipient >> 24);
    message[identity + 1] = (BYTE)(recipient >> 16);
    message[identity + 2] = (BYTE)(recipient >> 8);
    message[identity + 3] = (BYTE)recipient;
    unsigned short offered = scenario == WRONG_PORT_OFFER ? (unsigned short)(port ^ 1) : port;
    message[header] = (BYTE)(offered >> 8);
    message[header + 1] = (BYTE)offered;
    message[header + 2] = (BYTE)(sizeof(*info) >> 8);
    message[header + 3] = (BYTE)(sizeof(*info) & 0xffu);
    if (scenario != INVALID_SHARE_OFFER)
        memcpy(message + header + 4, info, sizeof(*info));
    DWORD length = (DWORD)sizeof(message) - (scenario == SHORT_OFFER || scenario == INTERRUPTED_OFFER ? 1u : 0u);
    DWORD error = write_listener_offer(channel->reply, message, length);
    if (!error && scenario == REPLAY_OFFER)
        error = write_listener_offer(channel->reply, message, length);
    if (!error && epoch_offer)
        error = write_listener_offer(channel->reply, epoch_offer, EPOCH_OFFER_SIZE);
    if (!error && scenario == INTERRUPTED_OFFER) {
        /* Hold the final byte and EOF until the fixture terminates one endpoint. */
        wprintf(L"ELNOX_PENDING_LISTENER pid=%lu port=%hu\n", recipient, port);
        fflush(stdout);
        DWORD wait = WaitForSingleObject(channel->worker, BROKER_WAIT_MS);
        return wait == WAIT_OBJECT_0 ? ERROR_BROKEN_PIPE : wait == WAIT_TIMEOUT ? WAIT_TIMEOUT : GetLastError();
    }
    /* EOF is part of admission: the worker consumes exactly one descriptor. */
    CloseHandle(channel->reply);
    channel->reply = NULL;
    BYTE ack[4 + GENERATION_SIZE + 2 + EPOCH_OFFER_SIZE] = "ELR1";
    memcpy(ack + 4, channel->generation, GENERATION_SIZE);
    ack[identity] = (BYTE)(port >> 8);
    ack[identity + 1] = (BYTE)port;
    DWORD ack_size = identity + 2;
    if (epoch_offer) {
        ack[3] = '2';
        memcpy(ack + ack_size, epoch_offer, EPOCH_OFFER_SIZE);
        ack_size += EPOCH_OFFER_SIZE;
    }
    return error ? error : wait_listener_ack(channel, ack, ack_size, grants);
}

static DWORD publish_confined_listener(ProviderChannel *channel, DWORD worker, enum fixture_mode mode,
                                       enum listener_offer scenario, const char *epoch_offer)
{
    WSADATA data;
    DWORD error = (DWORD)WSAStartup(MAKEWORD(2, 2), &data);
    if (error)
        return error;
    SOCKET listener = WSASocketW(AF_INET, SOCK_STREAM, IPPROTO_TCP, NULL, 0,
                                 WSA_FLAG_NO_HANDLE_INHERIT | WSA_FLAG_OVERLAPPED);
    struct sockaddr_in address = {0};
    address.sin_family = AF_INET;
    address.sin_addr.s_addr = htonl(scenario == WRONG_ADDRESS_OFFER ? INADDR_LOOPBACK + 1 : INADDR_LOOPBACK);
    int address_size = sizeof(address), exclusive = 1;
    DWORD recipient = scenario == WRONG_PROCESS_OFFER ? GetCurrentProcessId() : worker;
    WSAPROTOCOL_INFOW info;
    char grants[READINESS_GRANTS + 1];
    if (listener == INVALID_SOCKET
        || setsockopt(listener, SOL_SOCKET, SO_EXCLUSIVEADDRUSE, (const char *)&exclusive, sizeof(exclusive)) == SOCKET_ERROR
        || bind(listener, (const struct sockaddr *)&address, sizeof(address)) == SOCKET_ERROR
        || (scenario != NO_LISTEN_OFFER && listen(listener, 1) == SOCKET_ERROR)
        || getsockname(listener, (struct sockaddr *)&address, &address_size) == SOCKET_ERROR
        || WSADuplicateSocketW(listener, recipient, &info) == SOCKET_ERROR) {
        error = (DWORD)WSAGetLastError();
    } else if (mode != LISTENER_TRANSFER_PROBE) {
        error = offer_python_listener(channel, &info, recipient, ntohs(address.sin_port), scenario,
                                      uses_asgi(mode) ? grants : NULL, epoch_offer);
    } else {
        error = write_listener_offer(channel->reply, &info, sizeof(info));
        if (!error)
            error = wait_listener_ack(channel, (const BYTE *)"R", 1, NULL);
    }
    if (!error && channel->storage_owner && WaitForSingleObject(channel->storage_owner, 0) != WAIT_TIMEOUT)
        error = ERROR_PROCESS_ABORTED;
    if (listener != INVALID_SOCKET)
        closesocket(listener);
    WSACleanup();
    if (!error) {
        wprintf(L"ELNOX_CONFINED_LISTENER pid=%lu port=%hu\n", worker, ntohs(address.sin_port));
        if (uses_asgi(mode))
            wprintf(L"ELNOX_FIXTURE_GRANTS %hs\n", grants);
        fflush(stdout);
    }
    return error;
}

typedef struct {
    HANDLE owner;
    HANDLE request;
    HANDLE reply;
    DWORD wait_ms;
} SessionPipes;

static int launch(wchar_t *image, wchar_t *scratch, wchar_t *foreign,
                  unsigned short port, const wchar_t *profile, unsigned short provider_port, const char *proof,
                  wchar_t *python_root, enum fixture_mode mode, SessionPipes *sessions)
{
    HANDLE storage_owner = sessions ? sessions->owner : NULL;
    BOOL python_listener = mode == PYTHON_LISTENER_PROBE || mode == PYTHON_IOCP_PROBE || uses_asgi(mode);
    BOOL broker = python_root == NULL || mode == PYTHON_STREAM_PROBE || python_listener;
    char generation[GENERATION_SIZE];
    const wchar_t *generation_text = wcsrchr(profile, L'.');
    if (broker && (!generation_text || !load_identifier(++generation_text, generation)))
        return 1;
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
    HANDLE request_read = NULL, request_write = NULL, reply_read = NULL, reply_write = NULL;
    HANDLE allowed[4];
    size_t allowed_count = 2;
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
    if (!error) {
        DWORD scratch_rights = FILE_GENERIC_READ | FILE_GENERIC_WRITE | FILE_GENERIC_EXECUTE;
        /* SQLite must delete its own journals and sidecars within the disposable scratch tree. */
        if (python_root && !python_listener)
            scratch_rights |= FILE_DELETE_CHILD;
        error = grant_path(scratch, sid, scratch_rights, SUB_CONTAINERS_AND_OBJECTS_INHERIT);
    }
    if (!error && python_root)
        error = grant_path(python_root, sid, FILE_GENERIC_READ | FILE_GENERIC_EXECUTE,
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
    if (broker) {
        phase = L"create the bounded provider control pipes";
        DWORD reply_mode = PIPE_READMODE_BYTE | PIPE_NOWAIT;
        if (!CreatePipe(&request_read, &request_write, &inheritable, 4096)
            || !CreatePipe(&reply_read, &reply_write, &inheritable, 4096)
            || !SetHandleInformation(request_read, HANDLE_FLAG_INHERIT, 0)
            || !SetHandleInformation(reply_write, HANDLE_FLAG_INHERIT, 0)
            || !SetNamedPipeHandleState(reply_write, &reply_mode, NULL, NULL))
            goto failed;
        allowed[0] = request_write;
        allowed[1] = reply_read;
        if (sessions) {
            allowed[2] = sessions->request;
            allowed[3] = sessions->reply;
            allowed_count = 4;
        }
    }

    phase = L"initialize worker creation attributes";
    DWORD attribute_count = broker ? 3 : 2;
    InitializeProcThreadAttributeList(NULL, attribute_count, 0, &size);
    if (!size)
        goto failed;
    startup.lpAttributeList = HeapAlloc(GetProcessHeap(), 0, size);
    if (!startup.lpAttributeList) {
        error = ERROR_NOT_ENOUGH_MEMORY;
        goto finish;
    }
    attributes_ready = InitializeProcThreadAttributeList(startup.lpAttributeList, attribute_count, 0, &size);
    if (!attributes_ready
        || !UpdateProcThreadAttribute(startup.lpAttributeList, 0, PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES,
                                      &capability, sizeof(capability), NULL, NULL)
        || !UpdateProcThreadAttribute(startup.lpAttributeList, 0, PROC_THREAD_ATTRIBUTE_CHILD_PROCESS_POLICY,
                                      &child_policy, sizeof(child_policy), NULL, NULL)
        || (broker && !UpdateProcThreadAttribute(startup.lpAttributeList, 0, PROC_THREAD_ATTRIBUTE_HANDLE_LIST,
                                                 allowed, allowed_count * sizeof(*allowed), NULL, NULL)))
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
    int command_length;
    if (sessions) {
        command_length = swprintf_s(command, LENGTH(command),
                                    L"\"%ls\" -I -S -B \"%ls\\bootstrap.py\" \"%ls\" %llu %llu %ls epoch %llu %llu",
                                    image, python_root, foreign, (unsigned long long)(uintptr_t)request_write,
                                    (unsigned long long)(uintptr_t)reply_read, generation_text,
                                    (unsigned long long)(uintptr_t)sessions->request,
                                    (unsigned long long)(uintptr_t)sessions->reply);
    } else if (mode == PYTHON_STREAM_PROBE || python_listener) {
        command_length = swprintf_s(command, LENGTH(command),
                                    L"\"%ls\" -I -S -B \"%ls\\bootstrap.py\" \"%ls\" %llu %llu %ls%ls",
                                    image, python_root, foreign, (unsigned long long)(uintptr_t)request_write,
                                    (unsigned long long)(uintptr_t)reply_read, generation_text,
                                    mode == PYTHON_ASGI_PROBE ? L" asgi"
                                    : mode == PYTHON_IOCP_PROBE ? L" iocp"
                                    : python_listener ? L" listener" : L"");
    } else if (broker) {
        command_length = swprintf_s(command, LENGTH(command), L"\"%ls\" --worker \"%ls\" %hu %lu %llu %llu %llu %ls %u",
                                    image, foreign, port, GetCurrentProcessId(), (unsigned long long)(uintptr_t)unlisted,
                                    (unsigned long long)(uintptr_t)request_write, (unsigned long long)(uintptr_t)reply_read,
                                    generation_text, (unsigned)mode);
    } else {
        command_length = swprintf_s(command, LENGTH(command), L"\"%ls\" -I -S -B \"%ls\\bootstrap.py\" \"%ls\"",
                                    image, python_root, foreign);
    }
    if (!root_length || root_length >= LENGTH(system_root)
        || swprintf_s(environment, LENGTH(environment),
                      L"LOCALAPPDATA=%ls%cPYTHONPATH=%ls%cSystemRoot=%ls%cTEMP=%ls%cTMP=%ls%c",
                      container_local, 0, scratch, 0, system_root, 0, scratch, 0, scratch, 0) < 0
        || command_length < 0) {
        error = ERROR_BAD_ENVIRONMENT;
        goto finish;
    }
    QueryPerformanceFrequency(&frequency);
    QueryPerformanceCounter(&started);
    phase = L"create suspended AppContainer worker";
    SetErrorMode(SEM_FAILCRITICALERRORS | SEM_NOGPFAULTERRORBOX | SEM_NOOPENFILEERRORBOX);
    if (!CreateProcessW(image, command, NULL, NULL, broker,
                        CREATE_SUSPENDED | CREATE_NO_WINDOW | CREATE_UNICODE_ENVIRONMENT | EXTENDED_STARTUPINFO_PRESENT,
                        environment, scratch, &startup.StartupInfo, &child))
        goto failed;
    if (sessions) {
        CloseHandle(sessions->request);
        CloseHandle(sessions->reply);
        sessions->request = sessions->reply = NULL;
    }
    if (broker) {
        CloseHandle(request_write);
        request_write = NULL;
        CloseHandle(reply_read);
        reply_read = NULL;
    }
    phase = L"assign worker to its job";
    if (!AssignProcessToJobObject(job, child.hProcess))
        goto failed;
    phase = L"confirm exact process job membership and AppContainer SID";
    if (!verify_process(child.hProcess, job, sid)) {
        error = ERROR_ACCESS_DENIED;
        goto finish;
    }
    wprintf(L"AppContainer SID and job verified before resume.\n");
    if (mode == SUPERVISOR_EXIT_PROBE)
        wprintf(L"ELNOX_BROKER_CHILD pid=%lu\n", child.dwProcessId);
    fflush(stdout);
    phase = L"resume confined worker";
    if (ResumeThread(child.hThread) != 1)
        goto failed;
    if (broker) {
        DWORD admission_budget = uses_asgi(mode) ? 8000 : BROKER_WAIT_MS;
        ProviderChannel channel = {request_read, reply_write, child.hProcess, storage_owner,
                                   generation, GetTickCount64() + admission_budget};
        if (mode == LISTENER_TRANSFER_PROBE || python_listener) {
            phase = L"transfer the confined worker listener";
            error = publish_confined_listener(&channel, child.dwProcessId, mode,
                                              python_listener ? (enum listener_offer)port : OWNED_OFFER,
                                              mode == PYTHON_EPOCH_PROBE ? proof : NULL);
        } else {
            phase = L"serve the authenticated streaming provider probe";
            error = serve_provider(&channel, provider_port, proof, mode);
        }
        if (channel.reply)
            CloseHandle(channel.reply);
        reply_write = NULL;
        if (error)
            goto finish;
        if (mode == DIRECT_PROBE)
            wprintf(L"ELNOX_NETWORK_TEST pid=%lu package=%ls capabilities=0 port=%hu image=%ls\n",
                    child.dwProcessId, sid_text, port, image);
        fflush(stdout);
    }
    phase = L"wait for confined worker";
    HANDLE observed[] = {child.hProcess, storage_owner};
    DWORD wait = storage_owner ? WaitForMultipleObjects(2, observed, FALSE, sessions->wait_ms)
                               : WaitForSingleObject(child.hProcess, FIXTURE_WAIT_MS);
    if (storage_owner && wait == WAIT_OBJECT_0 + 1) {
        phase = L"trusted storage owner lifetime";
        error = ERROR_PROCESS_ABORTED;
        goto finish;
    }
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
    if (request_read)
        CloseHandle(request_read);
    if (request_write)
        CloseHandle(request_write);
    if (reply_read)
        CloseHandle(reply_read);
    if (reply_write)
        CloseHandle(reply_write);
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

static HANDLE parse_handle(const wchar_t *text)
{
    wchar_t *end;
    unsigned long long value = wcstoull(text, &end, 10);
    return !*text || *end || !value ? NULL : (HANDLE)(uintptr_t)value;
}

int wmain(int argc, wchar_t **argv)
{
    if (argc == 6 && !wcscmp(argv[1], L"--trusted-provider")) {
        wchar_t *end;
        unsigned long port = wcstoul(argv[2], &end, 10);
        char proof[PROVIDER_PROOF_SIZE], generation[GENERATION_SIZE];
        HANDLE owner = parse_handle(argv[5]);
        HANDLE request = GetStdHandle(STD_INPUT_HANDLE), reply = GetStdHandle(STD_OUTPUT_HANDLE);
        if (!port || port > 65535 || *end || !load_identifier(argv[3], proof)
            || !load_identifier(argv[4], generation) || !owner
            || !SetHandleInformation(owner, HANDLE_FLAG_INHERIT, 0)
            || GetFileType(request) != FILE_TYPE_PIPE || GetFileType(reply) != FILE_TYPE_PIPE
            || WaitForSingleObject(owner, 0) != WAIT_TIMEOUT)
            return 1;
        ProviderChannel channel = {request, reply, owner, NULL, generation, GetTickCount64() + BROKER_WAIT_MS};
        DWORD error = serve_provider(&channel, (unsigned short)port, proof, TRUSTED_PROVIDER_PROBE);
        CloseHandle(owner);
        return error ? 1 : 0;
    }
    BOOL overlap = argc == 10 && !wcscmp(argv[1], L"--python-epoch-overlap");
    if (argc == 10 && (overlap || !wcscmp(argv[1], L"--python-epoch"))) {
        BYTE epoch_offer[EPOCH_OFFER_SIZE], extra;
        HANDLE input = GetStdHandle(STD_INPUT_HANDLE);
        SessionPipes sessions = {parse_handle(argv[7]), parse_handle(argv[8]), parse_handle(argv[9]),
                                 overlap ? OVERLAP_WAIT_MS : FIXTURE_WAIT_MS};
        DWORD count;
        if (!sessions.owner || !sessions.request || !sessions.reply || sessions.request == sessions.reply
            || GetFileType(sessions.request) != FILE_TYPE_PIPE || GetFileType(sessions.reply) != FILE_TYPE_PIPE
            || !SetHandleInformation(sessions.owner, HANDLE_FLAG_INHERIT, 0)
            || WaitForSingleObject(sessions.owner, 0) != WAIT_TIMEOUT
            || read_exact(input, epoch_offer, sizeof(epoch_offer))
            || ReadFile(input, &extra, 1, &count, NULL) || GetLastError() != ERROR_BROKEN_PIPE)
            return 1;
        int result = launch(argv[2], argv[4], argv[5], 0, argv[6], 0, (const char *)epoch_offer,
                            argv[3], PYTHON_EPOCH_PROBE, &sessions);
        CloseHandle(sessions.owner);
        if (sessions.request)
            CloseHandle(sessions.request);
        if (sessions.reply)
            CloseHandle(sessions.reply);
        return result;
    }
    if (argc == 7 && !wcscmp(argv[1], L"--python"))
        return launch(argv[2], argv[4], argv[5], 0, argv[6], 0, NULL, argv[3], DIRECT_PROBE, NULL);
    if (argc == 8 && (!wcscmp(argv[1], L"--python-listener") || !wcscmp(argv[1], L"--python-iocp")
                     || !wcscmp(argv[1], L"--python-asgi"))) {
        wchar_t *end;
        unsigned long scenario = wcstoul(argv[7], &end, 10);
        if (!*argv[7] || *end || scenario > INTERRUPTED_OFFER ||
            (scenario == INTERRUPTED_OFFER && wcscmp(argv[1], L"--python-listener")))
            return 1;
        enum fixture_mode mode = !wcscmp(argv[1], L"--python-asgi") ? PYTHON_ASGI_PROBE
            : !wcscmp(argv[1], L"--python-iocp") ? PYTHON_IOCP_PROBE : PYTHON_LISTENER_PROBE;
        return launch(argv[2], argv[4], argv[5], (unsigned short)scenario, argv[6], 0, NULL, argv[3], mode, NULL);
    }
    if (argc == 9 && !wcscmp(argv[1], L"--python-stream")) {
        char proof[PROVIDER_PROOF_SIZE];
        if (!load_identifier(argv[8], proof))
            return 1;
        return launch(argv[2], argv[4], argv[5], 0, argv[6], (unsigned short)wcstoul(argv[7], NULL, 10),
                      proof, argv[3], PYTHON_STREAM_PROBE, NULL);
    }
    if (argc != 8 && argc != 9)
        return 1;
    char proof[PROVIDER_PROOF_SIZE];
    if (!load_identifier(argv[7], proof))
        return 1;
    enum fixture_mode mode = DIRECT_PROBE;
    if (argc == 9) {
        wchar_t *end;
        unsigned long selected = wcstoul(argv[8], &end, 10);
        if (!selected || *end || selected == PYTHON_STREAM_PROBE || selected > LISTENER_TRANSFER_PROBE)
            return 1;
        mode = (enum fixture_mode)selected;
    }
    return launch(argv[1], argv[2], argv[3], (unsigned short)wcstoul(argv[4], NULL, 10), argv[5],
                  (unsigned short)wcstoul(argv[6], NULL, 10), proof, NULL, mode, NULL);
}
#endif
