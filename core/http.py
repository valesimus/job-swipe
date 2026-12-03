# HTTP GET с таймаутом и повтором. Только стандартная библиотека.
import time
import urllib.request

UA = "job-collector/0.1 (personal job search)"


def get(url, retries=2, timeout=20):
    last = None
    for i in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read().decode("utf-8", errors="replace")
        except Exception as e:  # сеть, 4xx/5xx
            last = e
            time.sleep(1 + i)
    raise RuntimeError(f"GET {url}: {last}")
