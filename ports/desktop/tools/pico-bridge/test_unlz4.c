// This file is part of the CircuitPython project: https://circuitpython.org
//
// SPDX-FileCopyrightText: Copyright (c) 2026 Vladimir Smitka
//
// SPDX-License-Identifier: MIT

// pb_unlz4 on an LZ4 block on stdin, the bytes on stdout: test_unlz4 [CAP] (exit 3 when it is
// malformed or over CAP). tests/test_pico_lz4.py feeds it.

#include <stdio.h>
#include <stdlib.h>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif

#include "unlz4.h"

int main(int argc, char **argv) {
    static uint8_t in[16384], out[16384];
    #ifdef _WIN32
    // Bytes, not text: no CR before LF, no end at 0x1A.
    _setmode(_fileno(stdin), _O_BINARY);
    _setmode(_fileno(stdout), _O_BINARY);
    #endif
    size_t cap = argc > 1 ? (size_t)atoi(argv[1]) : 4096;
    size_t len = fread(in, 1, sizeof(in), stdin);
    int n = pb_unlz4(in, len, out, cap);
    if (n < 0) {
        return 3;
    }
    fwrite(out, 1, (size_t)n, stdout);
    return 0;
}
