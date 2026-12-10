#!/usr/bin/env python3
"""OTA-upload a firmware image to the nightstand's /update (HTTP digest auth as `admin`).

Usage (the admin password never goes on the command line):
    NIGHTSTAND_ADMIN_PASSWORD=... python3 scripts/ota_upload.py <device-ip> .pio/build/nightstand/firmware.bin
    python3 scripts/ota_upload.py --password-file ~/.nightstand-admin <device-ip> .pio/build/nightstand/firmware.bin

The password is read from --password-file if given (first line, trailing newline stripped), else from
$NIGHTSTAND_ADMIN_PASSWORD, else from $NIGHTSTAND_ADMIN_TOKEN.

It GETs /update first to fetch a digest challenge, so the POST carries the firmware on its first
try: an empty unauthenticated POST to /update resets the board. Needs only the standard library.
"""
import argparse
import hashlib
import os
import re
import sys
import urllib.error
import urllib.request
import uuid


def main() -> None:
    ap = argparse.ArgumentParser(description="OTA-upload firmware to a nightstand panel.")
    ap.add_argument("--password-file", help="file whose first line is the admin password")
    ap.add_argument("host")
    ap.add_argument("firmware")
    args = ap.parse_args()
    host, path = args.host, args.firmware
    user = "admin"
    if args.password_file:
        with open(args.password_file, encoding="utf-8") as fh:
            pw = fh.readline().rstrip("\r\n")
    else:
        pw = os.environ.get("NIGHTSTAND_ADMIN_PASSWORD") or os.environ.get("NIGHTSTAND_ADMIN_TOKEN")
    if not pw:
        sys.exit("no admin password: set NIGHTSTAND_ADMIN_PASSWORD or pass --password-file")
    url = f"http://{host}/update"

    try:
        urllib.request.urlopen(url, timeout=10)
        sys.exit("expected a 401 challenge from /update")
    except urllib.error.HTTPError as e:
        if e.code != 401:
            raise
        chal = e.headers["WWW-Authenticate"]
    f = dict(re.findall(r'(\w+)="?([^",]*)"?', chal))
    realm, nonce, opaque = f["realm"], f["nonce"], f.get("opaque")

    def md5(s: str) -> str:
        return hashlib.md5(s.encode()).hexdigest()

    ha1 = md5(f"{user}:{realm}:{pw}")
    ha2 = md5("POST:/update")
    nc, cnonce = "00000001", uuid.uuid4().hex[:16]
    resp = md5(f"{ha1}:{nonce}:{nc}:{cnonce}:auth:{ha2}")
    auth = (f'Digest username="{user}", realm="{realm}", nonce="{nonce}", uri="/update", '
            f'algorithm=MD5, response="{resp}", qop=auth, nc={nc}, cnonce="{cnonce}"')
    if opaque:
        auth += f', opaque="{opaque}"'

    with open(path, "rb") as fh:
        data = fh.read()
    b = uuid.uuid4().hex
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"update\"; filename=\"firmware.bin\"\r\n"
            f"Content-Type: application/octet-stream\r\n\r\n").encode() + data + f"\r\n--{b}--\r\n".encode()
    req = urllib.request.Request(url, data=body, method="POST", headers={
        "Authorization": auth, "Content-Type": f"multipart/form-data; boundary={b}"})
    print(f"uploading {len(data)} bytes to {url}")
    try:
        r = urllib.request.urlopen(req, timeout=180)
        print(r.status, r.read()[:300].decode(errors="replace"))
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read()[:300].decode(errors="replace"))
        sys.exit(1)


if __name__ == "__main__":
    main()
