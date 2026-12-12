"""The functions the model may ask for, and how we describe them to the model."""
import shutil


def get_disk_usage(path):
    disk = shutil.disk_usage(path)
    return {
        "path": path,
        "free_gb": round(disk.free / 1e9, 1),
        "used_gb": round(disk.used / 1e9, 1),
        "total_gb": round(disk.total / 1e9, 1),
    }


def get_memory_usage():
    info = {}
    for line in open("/proc/meminfo"):
        key, value = line.split(":")
        info[key] = int(value.split()[0]) * 1024
    total = info["MemTotal"]
    available = info["MemAvailable"]
    return {
        "total_gb": round(total / 1e9, 1),
        "available_gb": round(available / 1e9, 1),
    }


DISK_TOOL = {
    "type": "function",
    "function": {
        "name": "get_disk_usage",
        "description": "Get how much disk space is used and free on this server for a path.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "A folder path, like /"},
            },
            "required": ["path"],
        },
    },
}

MEMORY_TOOL = {
    "type": "function",
    "function": {
        "name": "get_memory_usage",
        "description": "Get how much RAM is used and free on this server.",
        "parameters": {"type": "object", "properties": {}},
    },
}
