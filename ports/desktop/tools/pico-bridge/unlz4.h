// This file is part of the CircuitPython project: https://circuitpython.org
//
// SPDX-FileCopyrightText: Copyright (c) 2026 Vladimir Smitka
//
// SPDX-License-Identifier: MIT

#pragma once

#include <stddef.h>
#include <stdint.h>

// An LZ4 block (lz4_Block_format.md) into out, at most cap bytes: the bytes written, or -1 when
// it is malformed or does not fit.
int pb_unlz4(const uint8_t *in, size_t len, uint8_t *out, size_t cap);
