"""Design fixture: signed local manifests and atomic version pointers in temporary trees.

Requires Python 3 and OpenSSL 3. No network, package installation or OS update API.
The public key and expected feed are receiver inputs. The file simulates a pointer
switch between immutable releases; it is not an installer or a platform signer.
"""
import hashlib
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


def openssl(*args, check=True):
    return subprocess.run(["openssl", *args], check=check, capture_output=True)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def envelope(root, fields, key):
    manifest = root / "release.json"
    signature = root / "release.sig"
    manifest.write_text(json.dumps(fields, sort_keys=True))
    openssl("pkeyutl", "-sign", "-rawin", "-inkey", key, "-in", manifest, "-out", signature)
    return manifest, signature


def admit(public_key, policy, originating_feed, manifest, signature, artifact):
    if originating_feed != policy["feed"]:
        return False
    result = openssl("pkeyutl", "-verify", "-rawin", "-pubin", "-inkey", public_key,
                     "-in", manifest, "-sigfile", signature, check=False)
    if result.returncode:
        return False
    fields = json.loads(manifest.read_bytes())
    return all(fields.get(k) == v for k, v in policy.items()) and fields.get("sha256") == digest(artifact)


def recover(install, receipt):
    """Finish a previously admitted move only on its own instance and expected bytes."""
    journal = json.loads((install / "journal").read_bytes())
    if journal["receipt"] != receipt or json.loads((install / "receipt").read_bytes()) != receipt:
        return False
    current = (install / "current").read_text()
    if current not in (journal["previous"], journal["target"]):
        return False
    # Keys in this fixture are content digests, never paths supplied by a manifest.
    target = journal["target"]
    if len(target) != 64 or any(c not in "0123456789abcdef" for c in target):
        return False
    if digest(install / target) != target:
        return False
    staged = install / "next"
    staged.write_text(target)
    os.replace(staged, install / "current")
    (install / "journal").unlink()
    return True


class UpdateTests(unittest.TestCase):
    def test_receiver_policy(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            key, public, other = (root / name for name in ("issuer", "issuer.pub", "other"))
            for private in (key, other):
                openssl("genpkey", "-algorithm", "ED25519", "-out", private)
            openssl("pkey", "-in", key, "-pubout", "-out", public)
            artifact = root / "artifact"
            artifact.write_bytes(b"fixture version 2")
            for product in ("hermes", "elnox"):
                policy = dict(product=product, family=product + ".desktop", variant="bundled",
                              channel="stable", target="linux-x64", feed="fixture://" + product, version=2)
                fields = dict(policy, sha256=digest(artifact))
                def verify(values, signer=key, feed=policy["feed"]):
                    manifest, sig = envelope(root, values, signer)
                    return admit(public, policy, feed, manifest, sig, artifact)

                self.assertTrue(verify(fields))
                for name in policy:
                    with self.subTest(product=product, changed=name):
                        self.assertFalse(verify(dict(fields, **{name: "foreign"})))
                self.assertFalse(verify(fields, signer=other))
                self.assertFalse(verify(fields, feed="fixture://unapproved"))
                self.assertFalse(verify(dict(fields, sha256="0" * 64)))

    def test_recovery_preserves_other_installation(self):
        for owner, survivor in (("hermes", "elnox"), ("elnox", "hermes")):
            with self.subTest(owner=owner), tempfile.TemporaryDirectory() as scratch:
                root = Path(scratch)
                for name in (owner, survivor):
                    install = root / name
                    install.mkdir()
                    (install / "receipt").write_text(json.dumps([name, name + "-instance"]))
                    (install / "current").write_text("prior")
                    (install / "userdata").write_text(name + " fixture data")
                install, other = root / owner, root / survivor
                def snapshot(directory):
                    return {p.name: p.read_bytes() for p in directory.iterdir()}

                before = snapshot(other)
                receipt = json.loads((install / "receipt").read_bytes())
                artifact = install / "payload"
                artifact.write_bytes(b"new fixture bytes")
                target = digest(artifact)
                artifact.rename(install / target)
                intent = json.dumps(dict(previous="prior", target=target, receipt=receipt))
                (other / "journal").write_text(intent)
                self.assertFalse(recover(other, receipt))
                (other / "journal").unlink()
                (install / "journal").write_text(intent)
                (install / "current").write_text("independently-replaced")
                self.assertFalse(recover(install, receipt))
                (install / "current").write_text("prior")
                self.assertTrue(recover(install, receipt))
                self.assertEqual((install / "current").read_text(), target)
                # Simulate interruption after pointer replacement, before journal cleanup.
                (install / "journal").write_text(intent)
                self.assertTrue(recover(install, receipt))
                self.assertEqual(snapshot(other), before)
                self.assertEqual((install / "userdata").read_text(), owner + " fixture data")


if __name__ == "__main__":
    unittest.main()
