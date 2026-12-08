[app]
title = A1 Lucky Spin
package.name = a1luckyspin
package.domain = com.a1
source.dir = .
# html/css/js = the web UI shown in the WebView.
# "db" is intentionally NOT listed so your local test lottery.db is never shipped.
source.include_exts = py,png,jpg,ttf,html,css,js,svg,woff2,woff
source.exclude_dirs = bin, .buildozer, __pycache__, .git
source.exclude_patterns = *.bak, *.log, lottery.db, *.db
version = 1.0

# --- Branding (EIVAN / A1) ---
# Legacy launcher icon (1024x1024, gold A1 mark on #0B0D12).
icon.filename = %(source.dir)s/assets/brand/icon.png
# Adaptive icon (Android 8+): the mark sits inside the 66% safe zone.
icon.adaptive_foreground.filename = %(source.dir)s/assets/brand/icon-foreground.png
icon.adaptive_background.filename = %(source.dir)s/assets/brand/icon-background.png
# Splash while Python starts: full lock-up on the app background colour.
presplash.filename = %(source.dir)s/assets/brand/presplash.png
presplash.color = #0B0D12

# KivyMD / pillow / materialyoucolor / libthorvg are no longer needed: the UI is
# HTML now, Kivy only hosts the WebView.  sqlite3 is REQUIRED on Android.
requirements = python3==3.11.5, sqlite3, kivy==2.3.0, pyjnius, android

orientation = all
#orientation = portrait
fullscreen = 1
android.permissions = INTERNET
android.archs = arm64-v8a, armeabi-v7a

android.api = 33
android.minapi = 24
android.ndk = 25b
android.ndk_path = /home/godhome/.buildozer/android/platform/android-ndk-r25b
android.accept_sdk_license = True
android.logcat_filters = *:S python:D
android.skip_update = True
android.build_tools_version = True

p4a.branch = develop

[buildozer]
pip_index_url = https://pypi.org/simple
log_level = 2
warn_on_root = 1
