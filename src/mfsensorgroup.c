/* MFSENSORGROUP.dll stand-in. Lives only in the G HUB folder.
   Windows has this file, Proton does not, and lghub_agent.exe does not start without it.
   G HUB asks it to watch webcam activity. The answer here is "not implemented". */
#include <windows.h>
void clear_key_names(void); /* keynames.c */

__declspec(dllexport) HRESULT WINAPI MFCreateSensorActivityMonitor(void *callback, void **monitor)
{
    (void)callback;
    if (monitor) *monitor = NULL;
    return E_NOTIMPL;
}

BOOL WINAPI DllMain(HINSTANCE self, DWORD reason, void *reserved)
{
    (void)self; (void)reserved;
    if (reason == DLL_PROCESS_ATTACH) clear_key_names();
    return TRUE;
}
