"""Collect an existing WFP event for one disposable AppContainer probe."""

import os
from pathlib import Path, PureWindowsPath
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree


_PROBE = re.compile(
    r"^ELNOX_NETWORK_TEST pid=(?P<pid>\d+) package=(?P<package>S-1-15-2(?:-\d+)+)"
    r" capabilities=0 port=(?P<port>\d+) image=(?P<image>[^\r\n]+)$",
    re.MULTILINE,
)


def matching_drops(events, probe):
    image_tail = str(PureWindowsPath(probe["image"])).casefold()[2:]
    for event in events.iter():
        header = event.find("header")
        drop = event.find("classifyDrop")
        if header is None or drop is None or event.findtext("type") != "FWPM_NET_EVENT_TYPE_CLASSIFY_DROP":
            continue
        if (header.findtext("packageSid"), header.findtext("ipProtocol"), header.findtext("remotePort")) != (
            probe["package"], "6", probe["port"]
        ):
            continue
        if header.findtext("remoteAddrV4") not in {"127.0.0.1", "0x7f000001", "2130706433"}:
            continue
        if drop.findtext("msFwpDirection") != "MS_FWP_DIRECTION_OUT" or drop.findtext("isLoopback") != "true":
            continue
        try:
            image = bytes.fromhex(header.findtext("appId/data", "")).decode("utf-16-le").rstrip("\0").casefold()
        except (UnicodeError, ValueError):
            continue
        if not image.endswith(image_tail) or not drop.findtext("filterId", "").isdigit():
            continue
        yield drop


def _report_drops(reports, probe):
    for report in reports:
        try:
            root = ElementTree.parse(report).getroot()
        except (ElementTree.ParseError, OSError):
            continue
        for element in root.iter():
            element.tag = element.tag.rsplit("}", 1)[-1]
        drops = list(matching_drops(root, probe))
        for drop in drops:
            print(f"WFP outbound AppContainer loopback drop pid={probe['pid']} port={probe['port']} "
                  f"filter={drop.findtext('filterId')} layer={drop.findtext('layerId')}")
        if drops:
            return True
    return False


def observe(log, captures):
    probes = list(_PROBE.finditer(log.read_text(encoding="utf-8", errors="replace")))
    if len(probes) != 1:
        print("WFP observation unavailable: expected one verified AppContainer identity.")
        return
    probe = probes[0].groupdict()
    if _report_drops(captures, probe):
        return
    netsh = Path(os.environ["SystemRoot"]) / "System32/netsh.exe"
    with TemporaryDirectory(prefix="elnox-wfp-") as directory:
        report = Path(directory) / "events.xml"
        result = subprocess.run(
            [netsh, "wfp", "show", "netevents", f"file={report}", "protocol=6", "remoteaddr=127.0.0.1",
             f"remoteport={probe['port']}", "timewindow=120"],
            capture_output=True, timeout=15, check=False,
        )
        if result.returncode or not report.is_file():
            print(f"WFP observation unavailable: netsh exit={result.returncode}.")
            return
        if not _report_drops([report], probe):
            print("No attributable WFP drop was available. The socket result is unchanged.")


if __name__ == "__main__":
    observe(Path(sys.argv[1]), [Path(path) for path in sys.argv[2:]])
