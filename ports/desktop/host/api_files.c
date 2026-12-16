// This file is part of the CircuitPython project: https://circuitpython.org
//
// SPDX-FileCopyrightText: Copyright (c) 2026 Vladimir Smitka
//
// SPDX-License-Identifier: MIT

#include "api_files.h"

#include <dirent.h>
#include <errno.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

// Its WORD is 32 bits, Windows's and FatFs's 16.
#define WORD sha256_word_t
#include "lib/crypto-algorithms/sha256.h"
#undef WORD

#ifdef _WIN32
#include <direct.h>
#include <windows.h>
#define make_folder(path) _mkdir(path)
#else
#define make_folder(path) mkdir(path, 0777)
#endif

#include "extmod/vfs_posix.h"
#include "supervisor/filesystem.h"

#define PATH_LEN 4096
#define DEPTH_MAX 32

bool api_files_available(void) {
    return supervisor_filesystem_posix_root() != NULL;
}

static int _fail(api_buf_t *out, int status, const char *message) {
    out->len = 0;
    api_buf_add(out, "{\"error\": ", 10);
    api_buf_json_string(out, message, strlen(message));
    api_buf_add(out, "}", 1);
    return status;
}

static int _fail_errno(api_buf_t *out) {
    int e = errno;
    int status = e == ENOENT ? 404 : e == ENOTEMPTY || e == EEXIST || e == EISDIR || e == ENOTDIR ? 409 : 503;
    return _fail(out, status, strerror(e));
}

// Windows's narrow file functions take the system's code page.
static bool _to_system(const char *utf8, char *out, size_t cap) {
    #ifdef _WIN32
    wchar_t wide[PATH_LEN];
    BOOL lost = FALSE;
    return MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, utf8, -1, wide, PATH_LEN) > 0
           && WideCharToMultiByte(CP_ACP, WC_NO_BEST_FIT_CHARS, wide, -1, out, (int)cap, NULL, &lost) > 0 && !lost;
    #else
    size_t n = strlen(utf8);
    if (n >= cap) {
        return false;
    }
    memcpy(out, utf8, n + 1);
    return true;
    #endif
}

void api_files_json_path(api_buf_t *b, const char *path) {
    #ifdef _WIN32
    wchar_t wide[PATH_LEN];
    char utf8[PATH_LEN];
    if (MultiByteToWideChar(CP_ACP, 0, path, -1, wide, PATH_LEN) > 0
        && WideCharToMultiByte(CP_UTF8, 0, wide, -1, utf8, sizeof(utf8), NULL, NULL) > 0) {
        api_buf_json_string(b, utf8, strlen(utf8));
        return;
    }
    #endif
    api_buf_json_string(b, path, strlen(path));
}

// path from the root, its separators as one '/', without those at its ends. False: ".." or, on
// Windows, a drive or a stream (':').
static bool _clean(const char *path, char *out, size_t cap) {
    size_t n = 0;
    while (*path != '\0') {
        size_t part = strcspn(path, "/\\");
        if (part == 2 && path[0] == '.' && path[1] == '.') {
            return false;
        }
        #ifdef _WIN32
        if (memchr(path, ':', part) != NULL) {
            return false;
        }
        #endif
        if (part > 0 && !(part == 1 && path[0] == '.')) {
            if (n + part + 2 > cap) {
                return false;
            }
            if (n > 0) {
                out[n++] = '/';
            }
            memcpy(out + n, path, part);
            n += part;
        }
        path += part;
        path += strspn(path, "/\\");
    }
    out[n] = '\0';
    return true;
}

static bool _inside(const char *full) {
    const char *root = supervisor_filesystem_posix_root();
    return mp_vfs_posix_inside(root, strlen(root), full);
}

static bool _is_folder(const char *full) {
    struct stat st;
    return stat(full, &st) == 0 && S_ISDIR(st.st_mode);
}

static int _by_name(const void *a, const void *b) {
    return strcmp(*(char *const *)a, *(char *const *)b);
}

// A folder's names, sorted; NULL when it cannot be read.
static char **_names(const char *full, size_t *count) {
    *count = 0;
    DIR *dir = opendir(full);
    if (dir == NULL) {
        return NULL;
    }
    size_t n = 0, cap = 16;
    char **names = malloc(cap * sizeof(*names));
    for (struct dirent *e; names != NULL && (e = readdir(dir)) != NULL;) {
        if (strcmp(e->d_name, ".") == 0 || strcmp(e->d_name, "..") == 0) {
            continue;
        }
        if (n == cap) {
            char **more = realloc(names, 2 * cap * sizeof(*names));
            if (more == NULL) {
                break;
            }
            names = more;
            cap *= 2;
        }
        names[n] = strdup(e->d_name);
        n += names[n] != NULL;
    }
    closedir(dir);
    if (names != NULL) {
        qsort(names, n, sizeof(*names), _by_name);
    }
    *count = n;
    return names;
}

static void _free_names(char **names, size_t count) {
    for (size_t i = 0; i < count; i++) {
        free(names[i]);
    }
    free(names);
}

// full + "/" + name in full, a buffer of PATH_LEN whose path ends at n.
static bool _append(char *full, size_t n, const char *name) {
    return (size_t)snprintf(full + n, PATH_LEN - n, "/%s", name) < PATH_LEN - n;
}

// The folder full's entries, each path made in full in place; from rel on it is the path on the drive.
static bool _list(char *full, size_t rel, bool recursive, int depth, api_buf_t *out, bool *first) {
    size_t count, n = strlen(full);
    char **names = _names(full, &count);
    if (names == NULL) {
        return false;
    }
    for (size_t i = 0; i < count; i++) {
        struct stat st;
        if (!_append(full, n, names[i]) || stat(full, &st) != 0) {
            continue;
        }
        bool folder = S_ISDIR(st.st_mode);
        api_buf_add(out, *first ? "{\"path\": " : ", {\"path\": ", *first ? 9 : 11);
        *first = false;
        api_files_json_path(out, full + rel);
        api_buf_printf(out, ", \"dir\": %s, \"size\": %lu}", folder ? "true" : "false",
            folder ? 0ul : (unsigned long)st.st_size);
        if (folder && recursive && depth < DEPTH_MAX && _inside(full)) {
            _list(full, rel, true, depth + 1, out, first);
        }
    }
    full[n] = '\0';
    _free_names(names, count);
    return true;
}

static bool _delete(char *full, int depth) {
    struct stat st;
    #ifdef _WIN32
    DWORD attributes = GetFileAttributesA(full);
    bool link = attributes != INVALID_FILE_ATTRIBUTES && (attributes & FILE_ATTRIBUTE_REPARSE_POINT);
    if (stat(full, &st) != 0) {
        return false;
    }
    #else
    if (lstat(full, &st) != 0) {
        return false;
    }
    bool link = S_ISLNK(st.st_mode);
    #endif
    if (!S_ISDIR(st.st_mode)) {
        return remove(full) == 0;
    }
    // A link to a folder goes itself, not what it leads to.
    if (!link && depth < DEPTH_MAX) {
        size_t count, n = strlen(full);
        char **names = _names(full, &count);
        bool ok = names != NULL;
        for (size_t i = 0; ok && i < count; i++) {
            ok = _append(full, n, names[i]) && _delete(full, depth + 1);
        }
        int e = errno;
        full[n] = '\0';
        _free_names(names, count);
        errno = e;
        if (!ok) {
            return false;
        }
    }
    return rmdir(full) == 0;
}

// The folders of full from rel on; with all, its last part too.
static bool _make_folders(char *full, size_t rel, bool all) {
    for (char *p = full + rel;; p++) {
        char c = *p;
        if (c == '/' || (c == '\0' && all)) {
            *p = '\0';
            bool ok = _is_folder(full) || make_folder(full) == 0;
            *p = c;
            if (!ok) {
                return false;
            }
        }
        if (c == '\0') {
            return true;
        }
    }
}

static bool _read_file(const char *full, api_buf_t *out) {
    FILE *f = fopen(full, "rb");
    if (f == NULL) {
        return false;
    }
    static char chunk[16384];
    for (size_t n; (n = fread(chunk, 1, sizeof(chunk), f)) > 0;) {
        api_buf_add(out, chunk, n);
    }
    bool ok = !ferror(f);
    fclose(f);
    return ok;
}

static int _write_file(char *full, size_t rel, const char *data, size_t len, api_buf_t *out) {
    if (_is_folder(full)) {
        return _fail(out, 409, "a folder of that name is there");
    }
    if (!_make_folders(full, rel, false)) {
        return _fail_errno(out);
    }
    FILE *f = fopen(full, "wb");
    if (f == NULL) {
        return _fail_errno(out);
    }
    bool ok = fwrite(data, 1, len, f) == len;
    ok = fclose(f) == 0 && ok;
    api_buf_t back = {0};
    if (!ok || !_read_file(full, &back)) {
        int status = _fail_errno(out);
        api_buf_free(&back);
        return status;
    }
    CRYAL_SHA256_CTX ctx;
    BYTE hash[SHA256_BLOCK_SIZE];
    sha256_init(&ctx);
    sha256_update(&ctx, (const BYTE *)(back.data ? back.data : ""), back.len);
    sha256_final(&ctx, hash);
    bool same = back.len == len && (len == 0 || memcmp(back.data, data, len) == 0);
    api_buf_printf(out, "{\"size\": %lu, \"matches_sent\": %s, \"sha256\": \"", (unsigned long)back.len,
        same ? "true" : "false");
    for (size_t i = 0; i < sizeof(hash); i++) {
        api_buf_printf(out, "%02x", hash[i]);
    }
    api_buf_add(out, "\"}", 2);
    api_buf_free(&back);
    return 200;
}

int api_files(api_files_op_t op, const char *path, bool recursive, const char *data, size_t len, api_buf_t *out) {
    const char *root = supervisor_filesystem_posix_root();
    if (root == NULL) {
        return _fail(out, 409, "the drive is a FAT image: its files are the program's alone while it runs");
    }
    static char clean[PATH_LEN], local[PATH_LEN], full[PATH_LEN];      // the VM thread's
    if (!_clean(path, clean, sizeof(clean))) {
        return _fail(out, 400, "the path leads out of the drive");
    }
    if (clean[0] == '\0' && op != API_FILES_LIST) {
        return _fail(out, 400, "path= is needed");
    }
    size_t rel = strlen(root) + 1;
    if (!_to_system(clean, local, sizeof(local))
        || (size_t)snprintf(full, sizeof(full), "%s%s%s", root, local[0] ? "/" : "", local) >= sizeof(full)) {
        return _fail(out, 400, "the computer cannot have a file of that name");
    }
    if (!_inside(full)) {
        return _fail(out, 400, "the path leads out of the drive");
    }
    errno = 0;
    struct stat st;
    bool there = stat(full, &st) == 0;
    switch (op) {
        case API_FILES_LIST: {
            if (!there || !S_ISDIR(st.st_mode)) {
                return _fail(out, 404, "no such folder");
            }
            bool first = true;
            api_buf_add(out, "[", 1);
            if (!_list(full, rel, recursive, 0, out, &first)) {
                return _fail_errno(out);
            }
            api_buf_add(out, "]", 1);
            return 200;
        }
        case API_FILES_READ:
            if (!there || !S_ISREG(st.st_mode)) {
                return _fail(out, 404, "no such file");
            }
            return _read_file(full, out) ? 200 : _fail_errno(out);
        case API_FILES_WRITE:
            return _write_file(full, rel, data, len, out);
        case API_FILES_MKDIR:
            if (!_make_folders(full, rel, true)) {
                return _fail_errno(out);
            }
            break;
        case API_FILES_DELETE:
            if (there && S_ISDIR(st.st_mode) && !recursive) {
                size_t count;
                char **names = _names(full, &count);
                _free_names(names, count);
                if (count > 0) {
                    return _fail(out, 409, "the folder is not empty (recursive=1 deletes it with its files)");
                }
            }
            if (!_delete(full, 0)) {
                return _fail_errno(out);
            }
            break;
    }
    api_buf_add(out, "{}", 2);
    return 200;
}
