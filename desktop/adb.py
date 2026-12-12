import shutil
import subprocess
from pathlib import Path

def locate(name):
    return shutil.which(name)

class AndroidBridge:
    def __init__(self):
        self.adb = locate("adb")
        self.fastboot = locate("fastboot")

    def run(self, tool, args, timeout=30):
        if not tool:
            return False, "Tool not found. Install Android SDK Platform Tools and add them to PATH."
        try:
            result = subprocess.run([tool, *args], capture_output=True, text=True, timeout=timeout)
            return result.returncode == 0, (result.stdout + result.stderr).strip()
        except subprocess.TimeoutExpired:
            return False, "Command timed out."
        except OSError as exc:
            return False, str(exc)

    def devices(self):
        ok, output = self.run(self.adb, ["devices", "-l"])
        if not ok:
            return []
        found = []
        for line in output.splitlines()[1:]:
            parts = line.split()
            if len(parts) >= 2 and not line.startswith("*"):
                found.append((parts[0], parts[1], " ".join(parts[2:])))
        return found

    def info(self, serial):
        props = ("ro.product.manufacturer", "ro.product.model",
                 "ro.build.version.release", "ro.build.version.sdk")
        lines = []
        for prop in props:
            ok, value = self.run(self.adb, ["-s", serial, "shell", "getprop", prop])
            lines.append(f"{prop}: {value if ok else 'Unavailable'}")
        return "\n".join(lines)

    def list_files(self, serial, path="/sdcard"):
        return self.run(self.adb, ["-s", serial, "shell", "ls", "-la", path], 45)

    def pull(self, serial, remote, local):
        return self.run(self.adb, ["-s", serial, "pull", remote, local], 300)

    def push(self, serial, local, remote):
        return self.run(self.adb, ["-s", serial, "push", local, remote], 300)

    def fastboot_devices(self):
        return self.run(self.fastboot, ["devices"])
