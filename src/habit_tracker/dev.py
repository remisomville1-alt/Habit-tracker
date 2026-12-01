import subprocess
import sys
import time
from pathlib import Path

TARGET = Path("src/habit_tracker/test_minimal.py")  # ou main.py selon votre fichier actuel
WATCH_DIR = Path("src")


def get_mtimes() -> dict[Path, int]:
    if not WATCH_DIR.exists():
        return {}
    return {
        p: p.stat().st_mtime_ns
        for p in WATCH_DIR.rglob("*.py")
        if "__pycache__" not in p.parts
    }


def stop_process(proc: subprocess.Popen | None) -> None:
    if proc is None or proc.poll() is not None:
        return
    if sys.platform == "win32":
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
    else:
        proc.terminate()
    try:
        proc.wait(timeout=3)
    except subprocess.TimeoutExpired:
        proc.kill()


def main() -> None:
    if not TARGET.exists():
        print(f"Fichier introuvable : {TARGET}")
        sys.exit(1)

    print(f"Lancement de {TARGET} (surveillance de {WATCH_DIR}/)...")
    proc = subprocess.Popen([sys.executable, str(TARGET)])
    prev = get_mtimes()

    try:
        while True:
            time.sleep(0.5)
            cur = get_mtimes()
            if cur != prev:
                prev = cur
                print("Changement détecté -> fermeture de l'ancienne fenêtre et relance...")
                stop_process(proc)
                proc = subprocess.Popen([sys.executable, str(TARGET)])
    except KeyboardInterrupt:
        print("\nArrêt du mode dev...")
        stop_process(proc)


if __name__ == "__main__":
    main()