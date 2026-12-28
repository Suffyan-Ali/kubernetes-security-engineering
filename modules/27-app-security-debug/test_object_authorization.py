import unittest

def may_read(actor, actor_tenant, object_tenant):
    # Synthetic policy only; assume trusted, authenticated claims from an IdP.
    return bool(actor and actor_tenant and object_tenant and actor_tenant == object_tenant)

class TestTenantAuthorization(unittest.TestCase):
    def test_same_tenant(self): self.assertTrue(may_read("user-a","team-a","team-a"))
    def test_other_tenant(self): self.assertFalse(may_read("user-a","team-a","team-b"))
    def test_anonymous(self): self.assertFalse(may_read("","team-a","team-a"))
    def test_missing_claim(self): self.assertFalse(may_read("user-a","","team-a"))
    def test_missing_object_tenant(self): self.assertFalse(may_read("user-a","team-a",""))

if __name__ == "__main__":
    unittest.main()
