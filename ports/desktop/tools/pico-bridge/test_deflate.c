// This file is part of the CircuitPython project: https://circuitpython.org
//
// SPDX-FileCopyrightText: Copyright (c) 2026 Vladimir Smitka
//
// SPDX-License-Identifier: MIT

// pb_deflate on stdin, the result on stdout: test_deflate [CAP] (exit 3 when it did not fit).
// tests/test_pico_deflate.py checks the output with Python's zlib.

#include <stdio.h>
#include <stdlib.h>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif

#include "deflate.h"

int main(int argc, char **argv) {
    static uint8_t in[PB_DEFLATE_MAX_IN + 1], out[2 * PB_DEFLATE_MAX_IN];
    #ifdef _WIN32
    // Bytes, not text: no CR before LF, no end at 0x1A.
    _setmode(_fileno(stdin), _O_BINARY);
    _setmode(_fileno(stdout), _O_BINARY);
    #endif
    size_t cap = argc > 1 ? (size_t)atoi(argv[1]) : sizeof(out);
    size_t len = fread(in, 1, sizeof(in), stdin);
    size_t n = pb_deflate(in, len, out, cap);
    if (n == 0) {
        return 3;
    }
    fwrite(out, 1, n, stdout);
    return 0;
}
