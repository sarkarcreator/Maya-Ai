import unittest

from maya.licensing.activation import LicenseResult
from maya.licensing.entitlements import resolve_entitlement


class EntitlementTests(unittest.TestCase):

    def make_result(self, valid=True, tier="basic", reason="valid"):
        return LicenseResult(
            valid=valid,
            reason=reason,
            license_id="TEST-LICENSE",
            tier=tier,
            expires_at=None,
        )

    def test_basic_license_gets_standard_access(self):
        entitlement = resolve_entitlement(self.make_result(tier="basic"))

        self.assertTrue(entitlement.valid)
        self.assertEqual(entitlement.tier, "basic")
        self.assertTrue(entitlement.allows("standard"))
        self.assertFalse(entitlement.allows("advanced_agents"))
        self.assertFalse(entitlement.allows("premium_tools"))

    def test_pro_license_gets_all_defined_features(self):
        entitlement = resolve_entitlement(self.make_result(tier="pro"))

        self.assertTrue(entitlement.valid)
        self.assertEqual(entitlement.tier, "pro")
        self.assertTrue(entitlement.allows("standard"))
        self.assertTrue(entitlement.allows("advanced_agents"))
        self.assertTrue(entitlement.allows("premium_tools"))

    def test_invalid_license_gets_no_access(self):
        entitlement = resolve_entitlement(
            self.make_result(valid=False, tier="pro", reason="revoked")
        )

        self.assertFalse(entitlement.valid)
        self.assertEqual(entitlement.features, frozenset())
        self.assertFalse(entitlement.allows("standard"))

    def test_unknown_tier_is_rejected(self):
        entitlement = resolve_entitlement(self.make_result(tier="enterprise"))

        self.assertFalse(entitlement.valid)
        self.assertEqual(entitlement.reason, "unknown_tier")
        self.assertEqual(entitlement.features, frozenset())

    def test_missing_tier_is_rejected(self):
        entitlement = resolve_entitlement(self.make_result(tier=None))

        self.assertFalse(entitlement.valid)
        self.assertEqual(entitlement.reason, "missing_tier")

    def test_non_license_result_is_rejected(self):
        entitlement = resolve_entitlement(None)

        self.assertFalse(entitlement.valid)
        self.assertEqual(entitlement.reason, "invalid_result")


if __name__ == "__main__":
    unittest.main()