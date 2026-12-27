/* The G HUB icon next to the clock: shows that G HUB runs, also when its window is closed.
   Left click: open the window. Right click: a menu with "Open" and "Close completely".
   It only writes a small file. ghub-run.bat opens the window, the ghub command on Linux closes everything.
   The picture is read from Logitech's own lghub.exe on this PC, so no file of Logitech is part of this project. */
#include <windows.h>
#include <shellapi.h>
#include <string.h>

#define CLICKED (WM_APP + 1)
static NOTIFYICONDATAA icon;
static UINT taskbar_new;

static void request(const char *path)
{
    HANDLE f = CreateFileA(path, GENERIC_WRITE, 0, NULL, OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    if (f != INVALID_HANDLE_VALUE) CloseHandle(f);
}

static void menu(HWND w)
{
    HWND before = GetForegroundWindow();
    HMENU m = CreatePopupMenu();
    POINT p;
    int choice;
    AppendMenuA(m, MF_STRING, 1, "Open Logitech G HUB");
    AppendMenuA(m, MF_SEPARATOR, 0, NULL);
    AppendMenuA(m, MF_STRING, 2, "Close completely (special buttons stop)");
    SetMenuDefaultItem(m, 1, FALSE);
    GetCursorPos(&p);
    SetForegroundWindow(w);                 /* needed, otherwise the menu stays open after a click elsewhere */
    choice = TrackPopupMenu(m, TPM_RETURNCMD | TPM_RIGHTBUTTON, p.x, p.y, 0, w, NULL);
    PostMessageA(w, WM_NULL, 0, 0);
    DestroyMenu(m);
    if (before && IsWindow(before)) SetForegroundWindow(before);      /* so that the automatic profile stays right */
    if (choice == 1) request("C:\\ghub-proton-bridge\\show.window");
    if (choice == 2) request("C:\\ghub-proton-bridge\\stop.all");
}

static LRESULT CALLBACK proc(HWND w, UINT msg, WPARAM wp, LPARAM lp)
{
    if (msg == CLICKED && lp == WM_LBUTTONUP) request("C:\\ghub-proton-bridge\\show.window");
    else if (msg == CLICKED && lp == WM_RBUTTONUP) menu(w);
    else if (msg == taskbar_new && msg) Shell_NotifyIconA(NIM_ADD, &icon);
    else return DefWindowProcA(w, msg, wp, lp);
    return 0;
}

int WINAPI WinMain(HINSTANCE self, HINSTANCE prev, LPSTR args, int show)
{
    WNDCLASSA cls = {0};
    MSG msg;
    int tries;
    (void)prev; (void)args; (void)show;

    cls.lpfnWndProc = proc; cls.hInstance = self; cls.lpszClassName = "GhubTray";
    RegisterClassA(&cls);
    taskbar_new = RegisterWindowMessageA("TaskbarCreated");
    icon.cbSize = sizeof icon;
    icon.uID = 1;
    icon.uFlags = NIF_ICON | NIF_MESSAGE | NIF_TIP;
    icon.uCallbackMessage = CLICKED;
    strcpy(icon.szTip, "Logitech G HUB");
    icon.hWnd = CreateWindowExA(WS_EX_TOOLWINDOW, "GhubTray", "Logitech G HUB", WS_POPUP, 0, 0, 1, 1, NULL, NULL, self, NULL);
    if (!icon.hWnd) return 1;
    ExtractIconExA("C:\\Program Files\\LGHUB\\lghub.exe", 0, NULL, &icon.hIcon, 1);
    if (!icon.hIcon) icon.hIcon = LoadIconA(NULL, (LPCSTR)IDI_APPLICATION);
    for (tries = 0; tries < 30 && !Shell_NotifyIconA(NIM_ADD, &icon); tries++) Sleep(1000);

    while (GetMessageA(&msg, NULL, 0, 0) > 0) { TranslateMessage(&msg); DispatchMessageA(&msg); }
    Shell_NotifyIconA(NIM_DELETE, &icon);
    return 0;
}
