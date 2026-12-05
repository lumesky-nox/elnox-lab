"""Disposable application identifiers with an explicit absence of release authority."""

from scripts.elnox_dist.source import DistributionRefusal


NAME = "elnox-desktop-rehearsal"
IDENTITY = {
    "format": "elnox-desktop-identity-v1", "product": "elnox", "purpose": "offline-rehearsal",
    "application_name": "elnox Desktop Rehearsal", "executable_name": NAME,
    "windows_application_id": "elnox.Rehearsal.Desktop", "macos_bundle_id": "invalid.elnox.desktop-rehearsal",
    "linux_desktop_file": f"{NAME}.desktop", "application_data_namespace": NAME,
    "protocol_scheme": None, "artifact_pattern": "elnox-desktop-rehearsal-{target}.zip", "package_family": None,
    "publisher": None, "channel": "local-rehearsal", "update_feed": None, "signing_identity": None,
    "installation": "unavailable", "distribution": "owner-approval-required",
}


def validate(received) -> None:
    if received != IDENTITY:
        raise DistributionRefusal("Desktop identity differs from the isolated rehearsal identity or claims distribution authority")


def metadata(target: str) -> dict:
    if target.startswith("darwin-"):
        return {"format": "app-metadata-rehearsal", "CFBundleIdentifier": IDENTITY["macos_bundle_id"],
                "CFBundleName": IDENTITY["application_name"], "CFBundleExecutable": NAME, "CFBundlePackageType": "APPL"}
    if target == "win32-x64":
        return {"format": "portable-metadata-rehearsal", "application_id": IDENTITY["windows_application_id"],
                "executable": NAME + ".exe", "package_family": None, "publisher": None}
    return {"format": "desktop-entry-rehearsal", "desktop_file": IDENTITY["linux_desktop_file"],
            "Type": "Application", "Name": IDENTITY["application_name"], "Exec": NAME, "Icon": NAME,
            "Terminal": False}
