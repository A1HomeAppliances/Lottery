"""Platform services used by the backup / restore feature.

* Android : saves the backup into the phone's public *Download* folder and
            lets the user pick a backup file with the system file picker.
            Works without any storage permission (MediaStore on Android 10+,
            the system "Save as" screen on older versions).
* Desktop : plain folders — used for development and testing.

Both classes expose the same small state machine, so ``backend.py`` and the
web UI do not care which platform they run on:

    state: idle -> waiting -> saved | picked | cancelled | error
"""
import logging
import os
import shutil
import tempfile
from pathlib import Path

log = logging.getLogger("a1.services")

BACKUP_PREFIX = "A1_LuckySpin_backup_"
BACKUP_EXTS = (".json", ".db")          # .db = older backups, still accepted


def is_backup_name(name):
    return bool(name) and name.startswith(BACKUP_PREFIX) and name.lower().endswith(BACKUP_EXTS)


def mime_for(filename):
    return "application/json" if filename.lower().endswith(".json") else "application/octet-stream"


class BackupServices:
    """Shared state machine."""

    def __init__(self):
        self.work_dir = None     # app-private folder for temporary copies
        self.skip_auto = False   # next pick: skip auto-detect, open the picker
        self.reset()

    def _picked_copy_path(self):
        """Where a picked backup is copied to (never the shared /tmp)."""
        folder = self.work_dir or tempfile.gettempdir()
        os.makedirs(folder, exist_ok=True)
        return os.path.join(str(folder), "a1_restore_pick.tmp")

    def reset(self):
        self._op = None          # "save" | "pick"
        self._state = "idle"     # idle | waiting | saved | picked | cancelled | error
        self._name = ""
        self._path = None
        self._error = ""

    def _begin(self, op, name=""):
        self.reset()
        self._op, self._state, self._name = op, "waiting", name

    def _finish(self, state, name=None, path=None, error=""):
        self._state = state
        if name is not None:
            self._name = name
        self._path = path
        self._error = error

    def status(self):
        return {
            "op": self._op,
            "state": self._state,
            "name": self._name,
            "error": self._error,
        }

    def picked_path(self):
        return self._path if self._state == "picked" else None

    # --- to be implemented by the platforms --------------------------------
    def save_backup(self, src_path, filename):
        """Try to save without asking. Returns {"ok": True, "where": text}
        or {"ok": False, "fallback": True/False, "error": text}."""
        raise NotImplementedError

    def start_save_as(self, src_path, filename):
        raise NotImplementedError

    def start_pick(self):
        raise NotImplementedError


# ---------------------------------------------------------------------------
# Desktop (development)
# ---------------------------------------------------------------------------

class DesktopServices(BackupServices):

    def __init__(self, folder=None):
        super().__init__()
        self.folder = Path(
            folder or os.environ.get("A1_BACKUP_DIR") or (Path.home() / "Downloads")
        )

    def save_backup(self, src_path, filename):
        try:
            self.folder.mkdir(parents=True, exist_ok=True)
            dest = self.folder / filename
            shutil.copyfile(src_path, dest)
        except OSError as exc:
            log.exception("desktop save failed")
            return {"ok": False, "fallback": False, "error": str(exc)}
        return {"ok": True, "where": str(self.folder)}

    def start_save_as(self, src_path, filename):
        self._begin("save", filename)
        result = self.save_backup(src_path, filename)
        if result["ok"]:
            self._finish("saved")
        else:
            self._finish("error", error=result["error"])

    def start_pick(self):
        """Desktop has no file picker: use the newest backup in the folder."""
        self._begin("pick")
        candidates = sorted(
            (p for p in self.folder.glob(BACKUP_PREFIX + "*") if is_backup_name(p.name)),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        ) if self.folder.is_dir() else []
        if not candidates:
            self._finish("error", error="هیچ فایل بکاپی در پوشهٔ دانلود پیدا نشد.")
            return
        chosen = candidates[0]
        dest = Path(self._picked_copy_path())
        shutil.copyfile(chosen, dest)
        self._finish("picked", name=chosen.name, path=str(dest))


# ---------------------------------------------------------------------------
# Android
# ---------------------------------------------------------------------------

class AndroidServices(BackupServices):

    REQ_SAVE = 7101
    REQ_PICK = 7102
    RESULT_OK = -1

    def __init__(self):
        super().__init__()
        from android import activity
        from android.runnable import run_on_ui_thread
        from jnius import autoclass

        self._autoclass = autoclass
        self._run_on_ui_thread = run_on_ui_thread
        self._PythonActivity = autoclass("org.kivy.android.PythonActivity")
        self._Intent = autoclass("android.content.Intent")
        self._sdk = autoclass("android.os.Build$VERSION").SDK_INT
        self._pending_src = None
        activity.bind(on_activity_result=self._on_activity_result)

    # ---- helpers ---------------------------------------------------------

    @property
    def _activity(self):
        return self._PythonActivity.mActivity

    def _resolver(self):
        return self._activity.getContentResolver()

    def _copy_to_uri(self, src_path, uri):
        """Copy a local file into a content:// uri (plain Python I/O on a
        detached file descriptor — no Java byte arrays involved)."""
        pfd = self._resolver().openFileDescriptor(uri, "wt")
        fd = pfd.detachFd()
        with os.fdopen(fd, "wb") as out, open(src_path, "rb") as src:
            shutil.copyfileobj(src, out)

    def _copy_from_uri(self, uri, dest_path):
        pfd = self._resolver().openFileDescriptor(uri, "r")
        fd = pfd.detachFd()
        with os.fdopen(fd, "rb") as src, open(dest_path, "wb") as out:
            shutil.copyfileobj(src, out)

    def _display_name(self, uri, fallback):
        try:
            cursor = self._resolver().query(uri, None, None, None, None)
            try:
                if cursor is not None and cursor.moveToFirst():
                    index = cursor.getColumnIndex("_display_name")
                    if index >= 0:
                        return cursor.getString(index) or fallback
            finally:
                if cursor is not None:
                    cursor.close()
        except Exception:
            log.exception("could not read the file name")
        return fallback

    # ---- save into Downloads --------------------------------------------

    def save_backup(self, src_path, filename):
        try:
            if self._sdk >= 29:
                self._save_mediastore(src_path, filename)
                return {"ok": True, "where": "پوشهٔ Download"}
            if self._legacy_write_allowed():
                self._save_legacy(src_path, filename)
                return {"ok": True, "where": "پوشهٔ Download"}
            # Android 9 and older without storage permission:
            # use the system "Save as" screen instead.
            return {"ok": False, "fallback": True, "error": "need system picker"}
        except Exception as exc:
            log.exception("direct save to Downloads failed")
            return {"ok": False, "fallback": True, "error": str(exc)}

    def _save_mediastore(self, src_path, filename):
        ContentValues = self._autoclass("android.content.ContentValues")
        Downloads = self._autoclass("android.provider.MediaStore$Downloads")
        values = ContentValues()
        values.put("_display_name", filename)
        values.put("mime_type", mime_for(filename))
        values.put("relative_path", "Download/")
        uri = self._resolver().insert(Downloads.EXTERNAL_CONTENT_URI, values)
        if uri is None:
            raise RuntimeError("MediaStore insert returned nothing")
        self._copy_to_uri(src_path, uri)

    def _legacy_write_allowed(self):
        try:
            granted = self._activity.checkSelfPermission(
                "android.permission.WRITE_EXTERNAL_STORAGE")
            return granted == 0          # PackageManager.PERMISSION_GRANTED
        except Exception:
            return False

    def _save_legacy(self, src_path, filename):
        Environment = self._autoclass("android.os.Environment")
        folder = Environment.getExternalStoragePublicDirectory(
            Environment.DIRECTORY_DOWNLOADS).getAbsolutePath()
        os.makedirs(folder, exist_ok=True)
        dest = os.path.join(folder, filename)
        shutil.copyfile(src_path, dest)
        try:                              # make it show up in file managers / USB
            Scanner = self._autoclass("android.media.MediaScannerConnection")
            Scanner.scanFile(self._activity, [dest], None, None)
        except Exception:
            log.exception("media scan failed (file is saved anyway)")

    # ---- system pickers ---------------------------------------------------

    def start_save_as(self, src_path, filename):
        self._begin("save", filename)
        self._pending_src = src_path
        Intent = self._Intent
        intent = Intent(Intent.ACTION_CREATE_DOCUMENT)
        intent.addCategory(Intent.CATEGORY_OPENABLE)
        intent.setType(mime_for(filename))
        intent.putExtra(Intent.EXTRA_TITLE, filename)
        self._launch(intent, self.REQ_SAVE)

    def start_pick(self):
        """Restore: first look for the newest A1 backup in the Download
        folder by itself; only if none is found open the system picker."""
        self._begin("pick")
        if self.skip_auto:               # last auto-found file was unusable
            self.skip_auto = False
            self._open_picker()
            return
        try:
            from android.permissions import (
                Permission, check_permission, request_permissions)
            perm = Permission.READ_EXTERNAL_STORAGE
            if self._sdk <= 32 and not check_permission(perm):
                # Continue after the user answers (also fires if denied).
                request_permissions(
                    [perm], lambda perms, grants: self._auto_pick_or_picker())
                return
        except Exception:
            log.exception("storage permission request failed")
        self._auto_pick_or_picker()

    def _auto_pick_or_picker(self):
        try:
            found = self._auto_pick()
        except Exception:
            log.exception("auto-detect of the backup failed")
            found = False
        if not found:
            self._open_picker()

    def _auto_pick(self):
        """Copy the newest A1_LuckySpin_backup_* (.json / .db) from Download into the
        app. Returns True if one was found."""
        dest = self._picked_copy_path()

        if self._sdk >= 29:
            try:
                uri = self._find_in_mediastore()
                if uri is not None:
                    self._copy_from_uri(uri, dest)
                    self._finish("picked", name=self._display_name(uri, "backup.json"),
                                 path=dest)
                    return True
            except Exception:
                log.exception("MediaStore search failed")

        try:
            Environment = self._autoclass("android.os.Environment")
            folder = Path(Environment.getExternalStoragePublicDirectory(
                Environment.DIRECTORY_DOWNLOADS).getAbsolutePath())
            candidates = sorted(
                (p for p in folder.glob(BACKUP_PREFIX + "*") if is_backup_name(p.name)),
                key=lambda p: p.stat().st_mtime, reverse=True)
        except Exception:
            log.exception("Download folder scan failed")
            candidates = []
        for chosen in candidates:
            try:
                shutil.copyfile(chosen, dest)
            except OSError:
                continue
            self._finish("picked", name=chosen.name, path=dest)
            return True
        return False

    def _find_in_mediastore(self):
        Downloads = self._autoclass("android.provider.MediaStore$Downloads")
        ContentUris = self._autoclass("android.content.ContentUris")
        base = Downloads.EXTERNAL_CONTENT_URI
        cursor = self._resolver().query(
            base, ["_id", "_display_name"], "_display_name LIKE ?",
            [BACKUP_PREFIX + "%"], "date_modified DESC")
        if cursor is None:
            return None
        try:
            while cursor.moveToNext():
                name = cursor.getString(1)
                if is_backup_name(name):
                    return ContentUris.withAppendedId(base, cursor.getLong(0))
        finally:
            cursor.close()
        return None

    def _open_picker(self):
        Intent = self._Intent
        intent = Intent(Intent.ACTION_OPEN_DOCUMENT)
        intent.addCategory(Intent.CATEGORY_OPENABLE)
        intent.setType("*/*")
        try:                              # open the picker inside Download
            DocumentsContract = self._autoclass("android.provider.DocumentsContract")
            initial = DocumentsContract.buildDocumentUri(
                "com.android.externalstorage.documents", "primary:Download")
            intent.putExtra("android.provider.extra.INITIAL_URI", initial)
        except Exception:
            log.exception("could not set the picker start folder")
        self._launch(intent, self.REQ_PICK)

    def _launch(self, intent, code):
        activity = self._activity

        @self._run_on_ui_thread
        def go():
            try:
                activity.startActivityForResult(intent, code)
            except Exception as exc:
                log.exception("could not open the system picker")
                self._finish("error", error="باز کردن انتخاب فایل ممکن نشد: %s" % exc)

        go()

    def _on_activity_result(self, request_code, result_code, intent):
        if request_code not in (self.REQ_SAVE, self.REQ_PICK):
            return
        uri = intent.getData() if intent is not None else None
        if result_code != self.RESULT_OK or uri is None:
            self._finish("cancelled")
            return
        try:
            if request_code == self.REQ_SAVE:
                self._copy_to_uri(self._pending_src, uri)
                self._finish("saved", name=self._display_name(uri, self._name))
            else:
                dest = self._picked_copy_path()
                self._copy_from_uri(uri, dest)
                self._finish("picked", name=self._display_name(uri, "backup.json"),
                             path=dest)
        except Exception as exc:
            log.exception("system picker result failed")
            self._finish("error", error="خواندن یا نوشتن فایل ممکن نشد: %s" % exc)


class UnavailableServices(BackupServices):
    """Used if the Android services could not start: clear error messages."""

    MESSAGE = "این قابلیت روی این دستگاه در دسترس نیست."

    def save_backup(self, src_path, filename):
        return {"ok": False, "fallback": False, "error": self.MESSAGE}

    def start_save_as(self, src_path, filename):
        self._begin("save", filename)
        self._finish("error", error=self.MESSAGE)

    def start_pick(self):
        self._begin("pick")
        self._finish("error", error=self.MESSAGE)


def default_services():
    if "ANDROID_ARGUMENT" in os.environ:          # set by python-for-android
        try:
            return AndroidServices()
        except Exception:
            log.exception("Android services failed to start")
            return UnavailableServices()
    return DesktopServices()

