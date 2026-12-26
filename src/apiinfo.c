/* apiinfo.dll, registered only in the G HUB prefix for Windows.Foundation.Metadata.ApiInformation.
   G HUB asks "does this Windows have LampArray?". Proton answers E_NOTIMPL and lghub_agent.exe quits.
   Here the answer to every such question is a plain "no". Everything else is passed on to Proton's wintypes.dll. */
#include <windows.h>

typedef HRESULT (WINAPI *get_factory)(void *, void **);
typedef struct { void **vtable; } com_object;

static const GUID IID_IApiInformationStatics =
    {0x997439fe, 0xf681, 0x4a11, {0xb4, 0x16, 0xc1, 0x3a, 0x47, 0xe8, 0xba, 0x36}};

static HRESULT WINAPI no_2(void *self, void *a, void *b, unsigned char *result)
{
    (void)self; (void)a; (void)b;
    if (!result) return E_POINTER;
    *result = 0;
    return S_OK;
}

static HRESULT WINAPI no_3(void *self, void *a, void *b, UINT32 n, unsigned char *result)
{
    (void)n;
    return no_2(self, a, b, result);
}

__declspec(dllexport) HRESULT WINAPI DllGetActivationFactory(void *name, void **factory)
{
    HMODULE proton = LoadLibraryW(L"C:\\windows\\system32\\wintypes.dll");
    get_factory real = proton ? (get_factory)(void *)GetProcAddress(proton, "DllGetActivationFactory") : NULL;
    com_object *info = NULL;
    DWORD old;
    HRESULT hr;

    if (!real) return E_FAIL;
    if (FAILED(hr = real(name, factory))) return hr;

    /* vtable: 0 QueryInterface, 2 Release, 7..13 the seven Is...Present questions; number 8 has one more argument */
    if (SUCCEEDED(((HRESULT (WINAPI *)(void *, const GUID *, void **))((com_object *)*factory)->vtable[0])
                  (*factory, &IID_IApiInformationStatics, (void **)&info)) && info) {
        void **v = info->vtable;
        if (v[7] != (void *)no_2 && VirtualProtect(&v[7], 7 * sizeof *v, PAGE_READWRITE, &old)) {
            for (int i = 7; i <= 13; i++) v[i] = i == 8 ? (void *)no_3 : (void *)no_2;
            VirtualProtect(&v[7], 7 * sizeof *v, old, &old);
        }
        ((ULONG (WINAPI *)(void *))v[2])(info);
    }
    return hr;
}

__declspec(dllexport) HRESULT WINAPI DllCanUnloadNow(void) { return S_FALSE; }
