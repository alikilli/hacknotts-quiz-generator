import unittest

from cooldown import Cooldown


class CooldownTests(unittest.TestCase):
    def test_hosts_and_expiry(self):
        now = 0
        cooldown = Cooldown(10, lambda: now)
        self.assertEqual(cooldown.check("a"), 0)
        self.assertEqual(cooldown.check("a"), 10)
        now = 9.5
        self.assertEqual(cooldown.check("b"), 0)
        self.assertEqual(cooldown.check("a"), 1)
        now = 10
        self.assertEqual(cooldown.check("a"), 0)
        self.assertEqual(cooldown.check("b"), 10)
        now = 25
        self.assertEqual(cooldown.check("c"), 0)
        self.assertEqual(list(cooldown.expiry), ["c"])
