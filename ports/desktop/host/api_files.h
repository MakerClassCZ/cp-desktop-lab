// This file is part of the CircuitPython project: https://circuitpython.org
//
// SPDX-FileCopyrightText: Copyright (c) 2026 Vladimir Smitka
//
// SPDX-License-Identifier: MIT

#pragma once

#include <stdbool.h>
#include <stddef.h>

#include "api_json.h"

// The drive's files for the control API (/api/files, /api/file, /api/dir), on the VM thread.

typedef enum {
    API_FILES_LIST,             // a folder's entries as JSON; recursive: its folders' too
    API_FILES_READ,             // a file's bytes
    API_FILES_WRITE,            // data into a file, its folders made, read back; size and hash as JSON
    API_FILES_DELETE,           // a file or a folder; recursive: a folder that is not empty
    API_FILES_MKDIR,            // a folder and those above it
} api_files_op_t;

// path is from the drive's root, in UTF-8. Returns the HTTP status; out has the answer, with an
// error status its JSON.
int api_files(api_files_op_t op, const char *path, bool recursive, const char *data, size_t len, api_buf_t *out);
// Whether the drive is a folder: the files of a FAT image are the program's alone while it runs.
bool api_files_available(void);
// A name or path from the system's form (Windows: its code page) as a JSON string.
void api_files_json_path(api_buf_t *b, const char *path);
