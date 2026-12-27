/* Test only: a Debug.dll with the one engine function Hedgefire's link layer calls. The game's writes a line into the
   session's warnings log; this one prints it as `log TEXT`, for tests/scripts/test_net_dll.py to read. */
#include <stdarg.h>
#include <stdio.h>

__declspec(dllexport) void trace(const char *format, ...) __asm__("?dbTimeStampedTracefAux@@YAXPBDZZ");

void trace(const char *format, ...) {
    char line[1024];
    va_list values;
    va_start(values, format);
    vsnprintf(line, sizeof line, format, values);
    va_end(values);
    printf("log %s\n", line);
    fflush(stdout);
}
