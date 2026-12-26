/* Clear key names in G HUB.
   Proton answers GetKeyNameText with Linux names and the same name for both sides: "Control" and "Control".
   Here lghub_agent.exe gets "Left Ctrl" and "Right Ctrl". Only the names shown change, never the keys.
   How: the program's own import table entry for GetKeyNameTextW points to key_name() below, in memory only.
   No file of G HUB is changed. */
#include <windows.h>

static int (WINAPI *proton_name)(LONG, LPWSTR, int);

static const struct { WORD scan; const WCHAR *name; } names[] = {
    {0x01, L"Esc"}, {0x0e, L"Backspace"}, {0x0f, L"Tab"}, {0x1c, L"Enter"}, {0x39, L"Space"}, {0x3a, L"Caps Lock"},
    {0x46, L"Scroll Lock"}, {0x145, L"Num Lock"}, {0x1d, L"Left Ctrl"}, {0x11d, L"Right Ctrl"}, {0x2a, L"Left Shift"},
    {0x36, L"Right Shift"}, {0x136, L"Right Shift"}, {0x38, L"Left Alt"}, {0x138, L"Right Alt (AltGr)"},
    {0x15b, L"Left Win"}, {0x15c, L"Right Win"}, {0x15d, L"Menu"}, {0x137, L"Print Screen"},
    {0x147, L"Home"}, {0x148, L"Up"}, {0x149, L"Page Up"}, {0x14b, L"Left"}, {0x14d, L"Right"}, {0x14f, L"End"},
    {0x150, L"Down"}, {0x151, L"Page Down"}, {0x152, L"Insert"}, {0x153, L"Delete"},
    {0x11c, L"Num Enter"}, {0x135, L"Num /"}, {0x37, L"Num *"}, {0x4a, L"Num -"}, {0x4e, L"Num +"},
    {0x47, L"Num 7"}, {0x48, L"Num 8"}, {0x49, L"Num 9"}, {0x4b, L"Num 4"}, {0x4c, L"Num 5"}, {0x4d, L"Num 6"},
    {0x4f, L"Num 1"}, {0x50, L"Num 2"}, {0x51, L"Num 3"}, {0x52, L"Num 0"}, {0x53, L"Num Del"},
};

static int WINAPI key_name(LONG lparam, LPWSTR out, int size)
{
    WORD scan = (lparam >> 16) & 0x1ff;
    if (out && size > 0)
        for (unsigned i = 0; i < sizeof names / sizeof *names; i++)
            if (names[i].scan == scan) { lstrcpynW(out, names[i].name, size); return lstrlenW(out); }
    return proton_name(lparam, out, size);
}

void clear_key_names(void)
{
    BYTE *base = (BYTE *)GetModuleHandleA(NULL);
    IMAGE_NT_HEADERS *nt = (IMAGE_NT_HEADERS *)(base + ((IMAGE_DOS_HEADER *)base)->e_lfanew);
    DWORD table = nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT].VirtualAddress, old;
    HMODULE user32 = GetModuleHandleA("user32.dll");
    void *real = user32 ? (void *)GetProcAddress(user32, "GetKeyNameTextW") : NULL;
    if (!table || !real) return;
    for (IMAGE_IMPORT_DESCRIPTOR *dll = (IMAGE_IMPORT_DESCRIPTOR *)(base + table); dll->Name; dll++)
        for (void **entry = (void **)(base + dll->FirstThunk); *entry; entry++)
            if (*entry == real && VirtualProtect(entry, sizeof *entry, PAGE_READWRITE, &old)) {
                proton_name = real;
                *entry = key_name;
                VirtualProtect(entry, sizeof *entry, old, &old);
            }
}
