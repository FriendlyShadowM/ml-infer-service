#!/usr/bin/env python3
"""Simple concurrent load tester that posts JSON payloads and reports latency percentiles.

Usage (from project root, after installing requests into your venv):
    .\.venv\Scripts\python .\scripts\load_test.py --url http://localhost:8000/predict --concurrency 50 --duration 30

Install requests if needed:
    .\.venv\Scripts\python -m pip install requests
"""
import time
import argparse
import threading
import requests
import statistics


def worker(url, payload, end_time, results, lock):
    while time.time() < end_time:
        t0 = time.perf_counter()
        try:
            r = requests.post(url, json=payload, timeout=10)
            elapsed_ms = (time.perf_counter() - t0) * 1000
            with lock:
                results.append(elapsed_ms)
        except Exception as e:
            # record a failure as None
            with lock:
                results.append(None)


def main():
    parser = argparse.ArgumentParser(description="Simple load tester for the ML inference service")
    parser.add_argument("--url", required=True, help="POST URL (e.g. http://localhost:8000/predict)")
    parser.add_argument("--concurrency", type=int, default=50)
    parser.add_argument("--duration", type=int, default=30, help="duration seconds")
    parser.add_argument("--payload", default='[0.1,0.0,0.2,0.3,0.9,0.5,0.1,0.7,0.2,0.4,0.6,0.8,0.0,0.1,0.3,0.2]')
    args = parser.parse_args()

    url = args.url
    concurrency = args.concurrency
    duration = args.duration
    payload = {"features": eval(args.payload)}

    print(f"Running load test against {url} with concurrency={concurrency} for {duration}s")
    end_time = time.time() + duration

    results = []
    lock = threading.Lock()
    threads = []
    for _ in range(concurrency):
        t = threading.Thread(target=worker, args=(url, payload, end_time, results, lock), daemon=True)
        t.start()
        threads.append(t)

    for t in threads:
        t.join()

    # analyze
    total = len(results)
    failures = sum(1 for r in results if r is None)
    successes = [r for r in results if r is not None]
    success_count = len(successes)
    duration_actual = duration
    rps = total / duration_actual if duration_actual > 0 else 0

    print(f"Total requests sent: {total} (successes: {success_count}, failures: {failures})")
    print(f"Overall throughput: {rps:.2f} req/s")

    if success_count:
        successes.sort()
        def pct(p):
            k = int(round((p/100.0) * (success_count - 1)))
            return successes[k]
        print(f"p50 = {pct(50):.2f} ms")
        print(f"p90 = {pct(90):.2f} ms")
        print(f"p95 = {pct(95):.2f} ms")
        print(f"p99 = {pct(99):.2f} ms")
        print(f"avg = {statistics.mean(successes):.2f} ms, median = {statistics.median(successes):.2f} ms")
    else:
        print("No successful requests to report latencies.")


if __name__ == '__main__':
    main()
