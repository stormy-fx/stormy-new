#!/usr/bin/env python3
"""Fetch, test and save free HTTP proxies into guest_proxies.json.

Free proxies die quickly. Re-run this whenever guest generation starts
failing:

    python3 refresh_proxies.py            # keep up to 15 verified proxies
    python3 refresh_proxies.py --count 5  # keep fewer

Only proxies that (a) reach Garena and (b) have a different exit IP than
your own connection are kept. Use proxies at your own risk: the app
disables TLS verification, so a malicious proxy could intercept traffic.
"""
import argparse
import concurrent.futures as cf
import json
import os
import re
import time

import requests
import urllib3

urllib3.disable_warnings()

SOURCES = [
    "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt",
    "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt",
    "https://raw.githubusercontent.com/proxifly/free-proxy-list/main/proxies/protocols/http/data.txt",
    "https://api.proxyscrape.com/v4/free-proxy-list/get?request=display_proxies&protocol=http&proxy_format=ipport&format=text",
]
GARENA_URL = "https://100067.connect.garena.com/"
IP_URL = "https://api.ipify.org?format=json"
OUT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "guest_proxies.json")


def _download_candidates(limit: int):
    found = []
    for url in SOURCES:
        try:
            r = requests.get(url, timeout=15)
            found += re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}:\d{2,5}\b", r.text or "")
            print(f"source ok: {url.split('/')[2]} -> {len(found)} total")
        except Exception as exc:
            print(f"source fail: {url.split('/')[2]} -> {type(exc).__name__}")
    return list(dict.fromkeys(found))[:limit]


def _direct_ip() -> str:
    try:
        return requests.get(IP_URL, timeout=8).json().get("ip") or ""
    except Exception:
        return ""


def _test(proxy: str):
    session_proxy = {"http": f"http://{proxy}", "https": f"http://{proxy}"}
    try:
        r = requests.get(GARENA_URL, proxies=session_proxy, timeout=5, verify=False,
                         headers={"User-Agent": "GarenaMSDK/4.0.30"})
        if r.status_code != 404:  # direct request returns 404, so must the proxy
            return None
        ip = requests.get(IP_URL, proxies=session_proxy, timeout=6).json().get("ip")
        if not ip:
            return None
        return (proxy, ip)
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=15)
    ap.add_argument("--pool", type=int, default=900, help="candidates to test")
    args = ap.parse_args()

    direct = _direct_ip()
    print("direct exit ip:", direct or "unknown")
    candidates = _download_candidates(args.pool)
    print("candidates:", len(candidates))
    if not candidates:
        raise SystemExit("no proxy list downloaded")

    t0 = time.time()
    good = []
    with cf.ThreadPoolExecutor(max_workers=60) as ex:
        for res in ex.map(_test, candidates):
            if res and res[1] != direct:
                good.append(res)
    good.sort(key=lambda x: x[0])
    chosen = [g[0] for g in good[:args.count]]
    print(f"verified {len(good)} proxies in {int(time.time() - t0)}s, saving {len(chosen)}")
    if chosen:
        with open(OUT_FILE, "w", encoding="utf-8") as f:
            json.dump(chosen, f, indent=2)
        print("saved ->", OUT_FILE)
    else:
        print("no working proxy found, guest_proxies.json unchanged")


if __name__ == "__main__":
    main()
