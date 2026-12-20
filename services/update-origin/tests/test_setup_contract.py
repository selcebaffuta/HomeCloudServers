"""Check schema v1 with the real Setup verifier from a read-only checkout."""

import io
import json
import os
import unittest
from unittest import mock

from test_update_origin import ORIGIN, SignedOriginFixture
from homecloud_update_origin.publisher import Publisher


@unittest.skipUnless(os.environ.get("HOMECLOUD_SETUP_CONTRACT") == "1",
                     "Requires HomeCloudSetup on PYTHONPATH")
class SetupContractTest(SignedOriginFixture, unittest.TestCase):
    def test_setup_verifies_the_promoted_release_and_rejects_modified_downloads(self):
        from homecloud_setup import update_agent, update_trust

        publication = self.root / "publication"
        publisher = Publisher(publication, self.public_key, ORIGIN)
        trust_private, trust_root = self.keypair("trust-root")
        _, metadata, trust_signature = self.trust_release(
            1, [self.key_entry(self.public_key)], private_key=trust_private, root_public=trust_root,
        )
        trust_receipt = publisher.publish_trust(
            channel="stable", metadata_path=metadata, signature_path=trust_signature,
            root_public_key=trust_root,
        )
        published_trust = publication / trust_receipt["metadata_path"]
        trust = update_trust.accept_trust_metadata(
            published_trust, published_trust.with_suffix(".json.sig"), trust_root,
            self.root / "client" / "trust-state.json", require_root=False,
        )
        keys = update_trust.materialize_active_keys(trust, self.root / "active-keys")

        for os_version in ("12", "13"):
            with self.subTest(os_version=os_version):
                _, plan, detached, bundle = self.release(sequence=4, os_version=os_version)
                staged = publisher.publish(channel="staging", plan_path=plan,
                                           signature_path=detached, bundle_path=bundle)
                promoted = publisher.promote(platform=f"debian-{os_version}-arm64",
                                             expected_plan_sha256=staged["plan_sha256"])
                endpoint = publication / promoted["metadata_path"]
                signature = endpoint.with_suffix(".json.sig")
                source = {"allowed_hosts": ["updates.homecloud.test"]}
                self.assertEqual(update_agent._verify_signature_with_keys(endpoint, signature, keys), keys[0])
                verified = update_agent.validate_plan(json.loads(endpoint.read_bytes()), source)
                with mock.patch.object(update_agent, "read_os_release", return_value=("debian", os_version)), \
                     mock.patch.object(update_agent.platform, "machine", return_value="aarch64"):
                    self.assertEqual(update_agent._require_local_platform(verified), promoted["platform"])

                target = verified["homecloud"]
                payload = (publication / "releases" / f"{target['bundle_sha256']}.tar.gz").read_bytes()
                download = self.root / f"download-{os_version}.tar.gz"
                cases = ((payload, None), (b"!" + payload[1:], "Hash bundle"), (payload[:-1], "Dimensione bundle"))
                for body, error in cases:
                    response = io.BytesIO(body)
                    response.geturl = lambda: target["bundle_url"]
                    opener = mock.Mock()
                    opener.open.return_value = response
                    with mock.patch.object(update_agent.urllib.request, "build_opener", return_value=opener):
                        if error is None:
                            update_agent._download(source, target["bundle_url"], download, update_agent.MAX_BUNDLE_SIZE,
                                                   target["bundle_sha256"], target["bundle_size"])
                            self.assertEqual(download.read_bytes(), payload)
                            download.unlink()
                        else:
                            with self.assertRaisesRegex(update_agent.UpdateAgentError, error):
                                update_agent._download(source, target["bundle_url"], download, update_agent.MAX_BUNDLE_SIZE,
                                                       target["bundle_sha256"], target["bundle_size"])
                            self.assertFalse(download.exists())

                invalid = self.root / "invalid.sig"
                invalid.write_bytes(b"incorrect fixture signature")
                with self.assertRaisesRegex(update_agent.UpdateAgentError, "Firma"):
                    update_agent._verify_signature_with_keys(endpoint, invalid, keys)
