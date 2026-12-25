/* A line in the game's own log (LogFiles\warnings.<session>.txt), where the players already look. */
#ifndef HF_LOG_H
#define HF_LOG_H

void hf_log(const char *format, ...) __attribute__((format(printf, 1, 2)));

#endif
