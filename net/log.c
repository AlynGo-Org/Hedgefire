#include "log.h"

#include <stdarg.h>
#include <stdio.h>
#include <windows.h>

typedef void(__cdecl *Trace)(const char *format, ...);

void hf_log(const char *format, ...) {
    static Trace trace;
    char line[256];
    va_list values;
    if (!trace) {
        HMODULE debug = GetModuleHandleA("Debug.dll"); /* the engine's, loaded with the executable */
        if (debug) trace = (Trace)(void *)GetProcAddress(debug, "?dbTimeStampedTracefAux@@YAXPBDZZ");
        if (!trace) return;
    }
    va_start(values, format);
    vsnprintf(line, sizeof line, format, values);
    va_end(values);
    trace("Hedgefire link - %s", line);
}
