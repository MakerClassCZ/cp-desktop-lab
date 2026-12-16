// This file is part of the CircuitPython project: https://circuitpython.org
//
// SPDX-FileCopyrightText: Copyright (c) 2026 Vladimir Smitka
//
// SPDX-License-Identifier: MIT

// A directory CIRCUITPY reloads code.py when the host changes a file in it, as a board does when
// a computer writes to its drive. Hidden files and directories (editor swap files, .git) do not
// count, nor does boot_out.txt, nor anything while Python itself may write the drive.

#include "py/mpconfig.h"

#if CIRCUITPY_FILESYSTEM_POSIX

#include <pthread.h>
#include <time.h>

#include "supervisor/filesystem.h"
#include "supervisor/shared/reload.h"

#include "desktop_port.h"

static int64_t _quiet_until;

static int64_t _now_ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (int64_t)t.tv_sec * 1000 + t.tv_nsec / 1000000;
}

void desktop_watch_quiet(int ms) {
    __atomic_store_n(&_quiet_until, _now_ms() + ms, __ATOMIC_RELEASE);
}

void desktop_watch_quiet_end(void) {
    int64_t left = __atomic_load_n(&_quiet_until, __ATOMIC_ACQUIRE) - _now_ms();
    if (left > 0) {
        struct timespec t = { (time_t)(left / 1000), (long)(left % 1000) * 1000000 };
        nanosleep(&t, NULL);
    }
}

void desktop_watch_changed(void) {
    if (_now_ms() < __atomic_load_n(&_quiet_until, __ATOMIC_ACQUIRE)) {
        return;
    }
    supervisor_vfs_t *circuitpy = filesystem_circuitpy();
    if (circuitpy != NULL && !filesystem_is_writable_by_python(circuitpy)) {
        autoreload_trigger();
        desktop_wake_vm();
    }
}

void desktop_watch_thread(void *(*main)(void *), void *arg) {
    pthread_t thread;
    if (pthread_create(&thread, NULL, main, arg) == 0) {
        pthread_detach(thread);
    }
}

#endif
