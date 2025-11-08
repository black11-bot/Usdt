#!/usr/bin/env python3
"""
main.py
Termux-friendly script that:
 - loads config.ini, abnumbers.txt, data.csv
 - logs to output.log
 - can run once or repeatedly (--loop --interval)
 - writes a PID file so you can stop it cleanly
"""

import configparser
import csv
import os
import time
import argparse
import signal
import sys

# File paths
CONFIG_FILE = "config.ini"
AB_FILE = "abnumbers.txt"
DATA_FILE = "data.csv"
LOG_FILE = "output.log"

running = True

def log(message):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"{ts} | {message}"
    print(line, flush=True)
    with open(LOG_FILE, "a", encoding="utf-8") as logf:
        logf.write(line + "\n")

def read_config():
    config = configparser.ConfigParser()
    if not os.path.exists(CONFIG_FILE):
        log("[ERROR] config.ini not found.")
        return None
    config.read(CONFIG_FILE)
    section = config["HackingZone"] if "HackingZone" in config else None
    return section

def read_abnumbers():
    if not os.path.exists(AB_FILE):
        log("[ERROR] abnumbers.txt not found.")
        return []
    data = []
    with open(AB_FILE, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) >= 4:
                account = {"api_id": parts[1], "api_hash": parts[2], "phone": parts[3]}
                data.append(account)
    return data

def read_csv_data():
    if not os.path.exists(DATA_FILE):
        log("[WARN] data.csv not found.")
        return []
    rows = []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            rows.append(row)
    return rows

def one_run():
    log("=== Termux Script Run Start ===")

    cfg = read_config()
    if cfg:
        log(f"[CONFIG] Loaded phone: {cfg.get('PhoneNumber', '<none>')}")
        log(f"[CONFIG] From Group: {cfg.get('fromgroup', '<none>')}")
        log(f"[CONFIG] To Group:   {cfg.get('ToGroup', '<none>')}")

    accounts = read_abnumbers()
    log(f"[INFO] Loaded {len(accounts)} account(s) from abnumbers.txt")

    csv_data = read_csv_data()
    log(f"[INFO] Loaded {len(csv_data)} rows from data.csv")

    if csv_data:
        log("[CSV PREVIEW]")
        for row in csv_data[:5]:
            try:
                log(", ".join(row))
            except Exception:
                log(str(row))

    log("=== Termux Script Run End ===")

def handle_sig(signum, frame):
    global running
    log(f"[SYSTEM] Received signal {signum}. Shutting down gracefully...")
    running = False

def write_pidfile(pidfile):
    try:
        with open(pidfile, "w") as f:
            f.write(str(os.getpid()))
    except Exception as e:
        log(f"[WARN] Couldn't write pidfile {pidfile}: {e}")

def remove_pidfile(pidfile):
    try:
        if os.path.exists(pidfile):
            os.remove(pidfile)
    except Exception as e:
        log(f"[WARN] Couldn't remove pidfile {pidfile}: {e}")

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--loop", action="store_true", help="Run continuously in a loop")
    p.add_argument("--interval", type=int, default=300, help="Interval (seconds) between runs when --loop is used (default 300s)")
    p.add_argument("--pidfile", type=str, default="main.pid", help="PID file path")
    return p.parse_args()

def main():
    global running
    args = parse_args()

    # register signals
    signal.signal(signal.SIGINT, handle_sig)
    signal.signal(signal.SIGTERM, handle_sig)

    if args.loop:
        write_pidfile(args.pidfile)
        log(f"[SYSTEM] Starting loop mode (interval={args.interval}s). PID file: {args.pidfile}")
        try:
            while running:
                one_run()
                # sleep
                           
