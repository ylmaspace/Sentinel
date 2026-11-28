"""Read-only, fixed-operation Windows system snapshot interface.

No arbitrary command strings are accepted. PowerShell calls are fixed, time-bounded,
and return a small JSON snapshot. No elevation is requested.
"""
from __future__ import annotations
import json, platform, subprocess

def system_snapshot() -> dict:
    if platform.system() != "Windows":
        return {"supported": False, "reason": "Windows-only snapshot adapter", "execution": "read-only"}
    script = r"""
$cpu = (Get-CimInstance Win32_Processor | Measure-Object -Property LoadPercentage -Average).Average
$os = Get-CimInstance Win32_OperatingSystem
$mem = [math]::Round((($os.TotalVisibleMemorySize - $os.FreePhysicalMemory) / $os.TotalVisibleMemorySize) * 100, 1)
$drives = Get-CimInstance Win32_LogicalDisk -Filter "DriveType=3" | Select-Object DeviceID,Size,FreeSpace
$procs = Get-Process | Sort-Object WorkingSet64 -Descending | Select-Object -First 30 ProcessName,Id,WorkingSet64
[pscustomobject]@{cpu_percent=$cpu;memory_percent=$mem;os_caption=$os.Caption;os_version=$os.Version;drives=$drives;processes=$procs} | ConvertTo-Json -Depth 4 -Compress
"""
    try:
        completed = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
            capture_output=True, text=True, timeout=8, check=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        data = json.loads(completed.stdout)
        return {"supported": True, "data": data, "read_only": True, "elevated": False}
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError) as exc:
        return {"supported": True, "error": type(exc).__name__, "read_only": True, "elevated": False}
