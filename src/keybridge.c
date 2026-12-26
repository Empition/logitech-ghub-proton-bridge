/* Windows side of the key bridge.
   G HUB presses keys with SendInput, which only reaches windows in its own Proton prefix, never the game.
   This program takes those keys and hands them to linux/keybridge.py on the same PC.
   It looks ONLY at input made by a program (the INJECTED flag). What you type yourself is never read or sent. */
#include <winsock2.h>
#include <windows.h>
#include <stdio.h>
#include <string.h>

static SOCKET sock = INVALID_SOCKET;

static BOOL pass_on(const char *line) { return sock != INVALID_SOCKET && send(sock, line, (int)strlen(line), 0) > 0; }

static LRESULT CALLBACK on_key(int code, WPARAM w, LPARAM l)
{
    KBDLLHOOKSTRUCT *k = (KBDLLHOOKSTRUCT *)l;
    char line[48];
    /* VK_PACKET is typed text (a character, not a key). A virtual keyboard cannot press that, so it stays as it is. */
    if (code == HC_ACTION && (k->flags & LLKHF_INJECTED) && k->vkCode != VK_PACKET) {
        UINT scan = k->scanCode & 0xff;
        if (!scan) scan = MapVirtualKeyA(k->vkCode, MAPVK_VK_TO_VSC) & 0xff;
        snprintf(line, sizeof line, "K %u %d %u %d\n", scan, !!(k->flags & LLKHF_EXTENDED), (UINT)k->vkCode, !(k->flags & LLKHF_UP));
        if (pass_on(line)) return 1; /* handled: do not also press it inside the prefix */
    }
    return CallNextHookEx(NULL, code, w, l);
}

static LRESULT CALLBACK on_mouse(int code, WPARAM w, LPARAM l)
{
    MSLLHOOKSTRUCT *m = (MSLLHOOKSTRUCT *)l;
    int x = HIWORD(m->mouseData);
    char line[48] = "";
    if (code == HC_ACTION && (m->flags & LLMHF_INJECTED)) {
        switch (w) {
        case WM_LBUTTONDOWN: strcpy(line, "B 1 1\n"); break;
        case WM_LBUTTONUP:   strcpy(line, "B 1 0\n"); break;
        case WM_RBUTTONDOWN: strcpy(line, "B 2 1\n"); break;
        case WM_RBUTTONUP:   strcpy(line, "B 2 0\n"); break;
        case WM_MBUTTONDOWN: strcpy(line, "B 3 1\n"); break;
        case WM_MBUTTONUP:   strcpy(line, "B 3 0\n"); break;
        case WM_XBUTTONDOWN: snprintf(line, sizeof line, "B %d 1\n", 3 + x); break;
        case WM_XBUTTONUP:   snprintf(line, sizeof line, "B %d 0\n", 3 + x); break;
        case WM_MOUSEWHEEL:  snprintf(line, sizeof line, "W %d\n", (short)x); break;
        case WM_MOUSEHWHEEL: snprintf(line, sizeof line, "H %d\n", (short)x); break;
        }
        if (*line && pass_on(line)) return 1;
    }
    return CallNextHookEx(NULL, code, w, l);
}

static BOOL connect_to_linux(void)
{
    struct sockaddr_in here = {0};
    char secret[80];
    int port, one = 1, n;
    FILE *f = fopen("C:\\ghub-proton-bridge\\bridge.token", "r"); /* "port secret", readable only by the user */
    if (!f) return FALSE;
    n = fscanf(f, "%d %70s", &port, secret);
    fclose(f);
    if (n != 2) return FALSE;
    strcat(secret, "\n");

    here.sin_family = AF_INET;
    here.sin_port = htons((u_short)port);
    here.sin_addr.s_addr = htonl(INADDR_LOOPBACK); /* this PC only */
    sock = socket(AF_INET, SOCK_STREAM, 0);
    if (!connect(sock, (struct sockaddr *)&here, sizeof here)) {
        setsockopt(sock, IPPROTO_TCP, TCP_NODELAY, (char *)&one, sizeof one);
        if (pass_on(secret)) return TRUE;
    }
    closesocket(sock);
    sock = INVALID_SOCKET;
    return FALSE;
}

int WINAPI WinMain(HINSTANCE self, HINSTANCE prev, LPSTR args, int show)
{
    WSADATA wsa;
    MSG msg;
    (void)prev; (void)args; (void)show;
    WSAStartup(MAKEWORD(2, 2), &wsa);
    connect_to_linux();
    SetWindowsHookExA(WH_KEYBOARD_LL, on_key, self, 0);
    SetWindowsHookExA(WH_MOUSE_LL, on_mouse, self, 0);
    SetTimer(NULL, 1, 2000, NULL);
    while (GetMessageA(&msg, NULL, 0, 0) > 0) {
        /* every 2 seconds: still there? If not, connect again. Until then G HUB works as without the bridge. */
        if (msg.message == WM_TIMER && !pass_on("P\n")) {
            if (sock != INVALID_SOCKET) closesocket(sock);
            sock = INVALID_SOCKET;
            connect_to_linux();
        }
        DispatchMessageA(&msg);
    }
    return 0;
}
