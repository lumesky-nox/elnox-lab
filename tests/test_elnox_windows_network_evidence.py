"""Strict correlation tests for the disposable Windows filtering observer."""

from pathlib import Path
import runpy
import subprocess
from types import SimpleNamespace
from xml.etree import ElementTree

import pytest


_OBSERVER = runpy.run_path(
    str(Path(__file__).resolve().parents[1] / "docs/internal/fixtures/windows_network_evidence.py")
)
_MATCHING_DROPS = _OBSERVER["matching_drops"]
_PROBE = {"pid": "42", "package": "S-1-15-2-12345", "port": "65432", "image": r"C:\lane\worker.exe"}
_IMAGE = r"\Device\HarddiskVolume9\lane\worker.exe"


@pytest.fixture
def drop_event():
    event = ElementTree.fromstring(
        f"""<netEvent>
        <header>
          <packageSid>{_PROBE["package"]}</packageSid>
          <ipProtocol>6</ipProtocol><remotePort>{_PROBE["port"]}</remotePort>
          <remoteAddrV4>127.0.0.1</remoteAddrV4>
          <appId><data>{(_IMAGE + chr(0)).encode("utf-16-le").hex()}</data></appId>
        </header>
        <type>FWPM_NET_EVENT_TYPE_CLASSIFY_DROP</type>
        <classifyDrop>
          <msFwpDirection>MS_FWP_DIRECTION_OUT</msFwpDirection>
          <isLoopback>true</isLoopback><filterId>123</filterId><layerId>48</layerId>
        </classifyDrop>
        </netEvent>"""
    )
    return event


def test_matching_native_drop_requires_the_fixture_identity(drop_event):
    drop, = _MATCHING_DROPS(drop_event, _PROBE)
    assert drop.findtext("filterId") == "123"


@pytest.mark.parametrize(
    ("field", "different_value"),
    [
        ("type", "FWPM_NET_EVENT_TYPE_CLASSIFY_ALLOW"),
        ("header/packageSid", "S-1-15-2-67890"),
        ("header/ipProtocol", "17"),
        ("header/remotePort", "65431"),
        ("header/remoteAddrV4", "127.0.0.2"),
        ("header/appId/data", r"\Device\HarddiskVolume9\other\worker.exe".encode("utf-16-le").hex()),
        ("classifyDrop/msFwpDirection", "MS_FWP_DIRECTION_IN"),
        ("classifyDrop/isLoopback", "false"),
    ],
)
def test_does_not_count_unrelated_filter_events(drop_event, field, different_value):
    drop_event.find(field).text = different_value
    assert not list(_MATCHING_DROPS(drop_event, _PROBE))


def test_failed_socket_query_tries_recent_events_and_reports_the_native_code(tmp_path, monkeypatch, capsys):
    calls = []

    def run(args, **kwargs):
        calls.append(args)
        if len(calls) == 1:
            return SimpleNamespace(returncode=1, stdout=b"Query failed: Error 0x80320000", stderr=b"")
        (tmp_path / "events.xml").write_text("<events/>")
        return SimpleNamespace(returncode=0, stdout=b"", stderr=b"")

    monkeypatch.setattr(subprocess, "run", run)
    assert _OBSERVER["_netevents_report"](Path("netsh.exe"), tmp_path, _PROBE) == tmp_path / "events.xml"
    assert calls[0][-2] == "remoteport=65432"
    assert calls[1][4:] == [f"file={tmp_path / 'events.xml'}", "timewindow=120"]
    output = capsys.readouterr().out
    assert "error=0x80320000" in output
    assert "recent produced a report" in output
