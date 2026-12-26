/* Tells G HUB which program is in front on Linux.
   G HUB switches profiles by the Windows program in front, but a game in another Proton prefix is invisible to it.
   The same small program is used under several names:
     <game>-signal.exe    its path is added to the game's profile in G HUB
     desktop-signal.exe   belongs to no profile, so G HUB goes back to the desktop profile
   While the file <own name>.on exists (written by linux/gamefocus.py), an invisible window of this program is put in front,
   inside the G HUB prefix only. It never takes the focus from anything on the Linux desktop. */
#include <windows.h>
#include <stdio.h>
#include <string.h>

static BOOL exists(const char *path) { return GetFileAttributesA(path) != INVALID_FILE_ATTRIBUTES; }

int WINAPI WinMain(HINSTANCE self, HINSTANCE prev, LPSTR args, int show)
{
    char name[MAX_PATH], on[MAX_PATH + 8], *dot;
    HWND mine = NULL;
    BOOL was_on = FALSE, desktop;
    WNDCLASSA cls = {0};
    MSG msg;
    (void)prev; (void)args; (void)show;

    GetModuleFileNameA(NULL, name, MAX_PATH);
    if ((dot = strrchr(name, '.'))) *dot = 0;
    snprintf(on, sizeof on, "%s.on", name);
    desktop = strstr(name, "desktop-signal") != NULL;
    cls.lpfnWndProc = DefWindowProcA; cls.hInstance = self; cls.lpszClassName = "GameSignal";
    RegisterClassA(&cls);

    for (;; Sleep(200)) {
        HWND front = GetForegroundWindow(), root = GetDesktopWindow();
        BOOL is_on = exists(on), nothing_in_front = !front || front == root;
        if (is_on && (!was_on || (front != mine && nothing_in_front))) {
            /* a new window each time: Wine does not bring the old one to the front again */
            char kind[32] = "";
            HWND fresh = CreateWindowExA(WS_EX_TOOLWINDOW, "GameSignal", "GameSignal", WS_POPUP, 0, 0, 1, 1, NULL, NULL, self, NULL);
            if (front) GetClassNameA(front, kind, sizeof kind);
            SetForegroundWindow(fresh);
            if (mine) DestroyWindow(mine);
            mine = fresh;
            if (desktop && !nothing_in_front && strcmp(kind, "GameSignal")) { /* G HUB's own window: give it back */
                Sleep(400);
                if (IsWindow(front) && exists(on)) SetForegroundWindow(front);
            }
        }
        was_on = is_on;
        while (PeekMessageA(&msg, NULL, 0, 0, PM_REMOVE)) DispatchMessageA(&msg);
    }
}
