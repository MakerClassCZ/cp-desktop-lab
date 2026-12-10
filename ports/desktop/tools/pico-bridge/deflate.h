// This file is part of the CircuitPython project: https://circuitpython.org
//
// SPDX-FileCopyrightText: Copyright (c) 2026 Vladimir Smitka
//
// SPDX-License-Identifier: MIT

#pragma once

#include <stddef.h>
#include <stdint.h>

// The largest input pb_deflate takes: one PB_SPI_WRITE_Z's worth.
#define PB_DEFLATE_MAX_IN 4096

// in as raw deflate (one block, fixed Huffman codes) into out: the bytes written, 0 when it does
// not fit in cap or len is over PB_DEFLATE_MAX_IN.
size_t pb_deflate(const uint8_t *in, size_t len, uint8_t *out, size_t cap);
