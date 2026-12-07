#!/usr/bin/python3
"""MegaRAID controller and physical drive state as Prometheus textfile metrics, read with MegaCli.

Part of the role kvm_host (thomashoell/ansible-roles, MIT). Runs MegaCli twice (-AdpAllInfo, -PdList), prints the
metrics on stdout; the cron entry writes them to <textfile dir>/megacli.prom via a temporary file, so a failed run
(non-zero exit) leaves the previous file in place.

The metric names, labels and values match the collector this script replaced (megacli2prom), so existing series
continue: megacli_controller, megacli_controller_temperature_celsius, megacli_memory_size_bytes, megacli_drives,
megacli_memory_errors, megacli_pd_info, megacli_pd_temperature, megacli_pd_errors, megacli_pd_speed_bits.
Sizes and speeds use binary multipliers (1 GB = 1 Gb = 1024^3), like before.

Testing without a controller: --adapter-info FILE --pd-list FILE read saved MegaCli output instead.
"""

import argparse
import os
import re
import subprocess
import sys

MEGACLI = os.environ.get("MEGACLI", "/opt/MegaRAID/MegaCli/MegaCli64")

HELP = {
    "megacli_controller": "Controller information (value 1, the information is in the labels)",
    "megacli_controller_temperature_celsius": "ROC temperature",
    "megacli_memory_size_bytes": "Controller memory",
    "megacli_drives": "Number of virtual and physical drives by state",
    "megacli_memory_errors": "Controller memory errors",
    "megacli_pd_info": "Physical drive details (type label: what the value is)",
    "megacli_pd_temperature": "Physical drive temperature (type celsius or fahrenheit, the latter as type barbarians)",
    "megacli_pd_errors": "Physical drive error counters",
    "megacli_pd_speed_bits": "Physical drive and link speed",
}

UNITS = {"k": 1, "m": 2, "g": 3, "t": 4}


def size(text):
    """'558.911 GB', '1024MB', '6.0Gb/s' → integer with a binary multiplier; None if there is no number + unit.

    MegaCli prints sizes as rounded decimals of GB/TB, so the fraction of a byte is noise. (The old collector
    printed the float with Python 2's 12 significant digits – a few bytes off from this value.)
    """
    m = re.match(r"\s*([0-9.]+)\s*([kmgt])b", text, re.IGNORECASE)
    if not m:
        return None
    return round(float(m.group(1)) * 1024 ** UNITS[m.group(2).lower()])


def number(text):
    """Leading integer of a value ('3', '30C (86.00 F)' → 30); None if there is none."""
    m = re.match(r"\s*(-?[0-9]+(?:\.[0-9]+)?)", text)
    return m.group(1) if m else None


def split(line):
    """'Key   : value' → ('Key', 'value', indented); None for lines without a colon."""
    if ":" not in line:
        return None
    key, value = line.split(":", 1)
    return key.strip(), value.strip(), line[:1].isspace()


class Metrics:
    def __init__(self):
        self.samples = []

    def add(self, name, labels, value):
        if value is not None:
            self.samples.append((name, labels, value))

    def render(self):
        out = []
        for name in HELP:
            out.append(f"# HELP {name} {HELP[name]}")
            out.append(f"# TYPE {name} gauge")
            for metric, labels, value in self.samples:
                if metric == name:
                    pairs = ", ".join(f'{k}="{escape(labels[k])}"' for k in sorted(labels))
                    out.append(f"{name}{{{pairs}}} {value}")
        return "\n".join(out) + "\n"


def escape(value):
    return str(value).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def adapter_number(line):
    m = re.match(r"Adapter\s*#\s*(\d+)", line)
    return m.group(1) if m else None


# -AdpAllInfo: key → (metric, extra labels, converter). Indented keys belong to the "Device Present" block.
ADAPTER_INFO = {
    "Product Name": ("megacli_controller", "product_name", None),
    "FW Package Build": ("megacli_controller", "package_build", None),
    "FW Version": ("megacli_controller", "firmware_version", None),
    "BIOS Version": ("megacli_controller", "bios_version", None),
}
ADAPTER_VALUES = {
    # (key, indented): (metric, labels, converter)
    ("Memory Size", False): ("megacli_memory_size_bytes", {"type": "Total memory"}, size),
    ("Current Size of FW Cache", False): ("megacli_memory_size_bytes", {"type": "Write cache"}, size),
    ("ROC temperature", False): ("megacli_controller_temperature_celsius", {"type": "ROC temperature"}, number),
    ("Virtual Drives", False): ("megacli_drives", {"type": "virtual", "state": "Total"}, number),
    ("Degraded", True): ("megacli_drives", {"type": "virtual", "state": "Degraded"}, number),
    ("Offline", True): ("megacli_drives", {"type": "virtual", "state": "Offline"}, number),
    ("Physical Devices", False): ("megacli_drives", {"type": "physical", "state": "PhysicalTotal"}, number),
    ("Disks", True): ("megacli_drives", {"type": "physical", "state": "DisksTotal"}, number),
    ("Critical Disks", True): ("megacli_drives", {"type": "physical", "state": "Critical"}, number),
    ("Failed Disks", True): ("megacli_drives", {"type": "physical", "state": "Failed"}, number),
    ("Memory Correctable Errors", False): ("megacli_memory_errors", {"type": "correctable"}, number),
    ("Memory Uncorrectable Errors", False): ("megacli_memory_errors", {"type": "uncorrectable"}, number),
}


def parse_adapter_info(lines, metrics):
    adapter = None
    for line in lines:
        adapter = adapter_number(line) or adapter
        kv = split(line)
        if not kv or adapter is None:
            continue
        key, value, indented = kv
        if key in ADAPTER_INFO and not indented:
            metric, label, _ = ADAPTER_INFO[key]
            metrics.add(metric, {"adapter": adapter, label: value}, 1)
        elif (key, indented) in ADAPTER_VALUES:
            metric, labels, convert = ADAPTER_VALUES[(key, indented)]
            metrics.add(metric, {"adapter": adapter, **labels}, convert(value))


def yes_no(value):
    return 0 if value == "No" else 1


def firmware_state(value):
    return 255 if value == "Online, Spun Up" else 0


def position(value):
    """'DiskGroup: 0, Span: 0, Arm: 1' → {'disk_group': '0', 'span': '0', 'arm': '1'}"""
    names = {"DiskGroup": "disk_group", "Span": "span", "Arm": "arm"}
    result = {}
    for part in value.split(","):
        if ":" in part:
            k, v = part.split(":", 1)
            if k.strip() in names:
                result[names[k.strip()]] = number(v)
    return result


def parse_pd_list(lines, metrics):
    adapter = enclosure = slot = None
    for line in lines:
        adapter = adapter_number(line) or adapter
        kv = split(line)
        if not kv:
            continue
        key, value, _ = kv
        if key == "Enclosure Device ID":
            enclosure = value
            continue
        if key == "Slot Number":
            slot = value
            continue
        if None in (adapter, enclosure, slot):
            continue
        pd = {"adapter": adapter, "enclosure": enclosure, "slot": slot}

        def info(kind, val, pd=pd):
            metrics.add("megacli_pd_info", {**pd, "type": kind}, val)

        if key == "Drive's position":
            for kind, val in position(value).items():
                info(kind, val)
        elif key == "Device Id":
            info("device_id", number(value))
        elif key == "WWN":
            try:
                info("wwn", int(value, 16))
            except ValueError:
                pass
        elif key == "Sequence Number":
            info("sequence_number", number(value))
        elif key in ("Media Error Count", "Other Error Count", "Predictive Failure Count"):
            kind = {"Media": "media", "Other": "other", "Predictive": "predictive"}[key.split()[0]]
            metrics.add("megacli_pd_errors", {**pd, "type": kind}, number(value))
        elif key in ("Raw Size", "Non Coerced Size", "Coerced Size"):
            kind = {"Raw Size": "size_raw", "Non Coerced Size": "size_non_coerced", "Coerced Size": "size_coerced"}[key]
            info(kind, size(value))
        elif key == "Firmware state":
            info("state", firmware_state(value))
        elif key == "Connected Port Number":
            # '0(path0)'
            m = re.match(r"\s*(\d+)\s*\(path\s*(\d+)\)", value)
            if m:
                info("port", m.group(1))
                info("path", m.group(2))
        elif key == "Needs EKM Attention":
            info("ekm_attention_needed", yes_no(value))
        elif key in ("Device Speed", "Link Speed"):
            kind = "drive" if key == "Device Speed" else "link"
            metrics.add("megacli_pd_speed_bits", {**pd, "type": kind}, size(value))
        elif key == "Drive Temperature":
            # '30C (86.00 F)'
            m = re.match(r"\s*(-?\d+)\s*C\s*\(\s*(-?[0-9.]+)\s*F", value)
            if m:
                metrics.add("megacli_pd_temperature", {**pd, "type": "celsius"}, m.group(1))
                metrics.add("megacli_pd_temperature", {**pd, "type": "barbarians"}, m.group(2))
        elif key == "Drive has flagged a S.M.A.R.T alert":
            info("smart_alert", yes_no(value))


def megacli(*args):
    result = subprocess.run([MEGACLI, *args, "-nolog"], capture_output=True, text=True, check=True)
    return result.stdout.splitlines()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--adapter-info", help="saved output of MegaCli -AdpAllInfo -aAll instead of running it")
    parser.add_argument("--pd-list", help="saved output of MegaCli -PdList -aAll instead of running it")
    args = parser.parse_args()

    if args.adapter_info:
        with open(args.adapter_info, encoding="utf-8", errors="replace") as f:
            info = f.read().splitlines()
    else:
        info = megacli("-AdpAllInfo", "-aAll")
    if args.pd_list:
        with open(args.pd_list, encoding="utf-8", errors="replace") as f:
            pds = f.read().splitlines()
    else:
        pds = megacli("-PdList", "-aAll")

    metrics = Metrics()
    parse_adapter_info(info, metrics)
    parse_pd_list(pds, metrics)
    sys.stdout.write(metrics.render())


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError) as e:
        print(f"megacli-exporter: {e}", file=sys.stderr)
        sys.exit(1)
