import unittest
from orders import checkout


class CheckoutTests(unittest.TestCase):
    def test_success(self):
        stock = {"tea": 4}
        self.assertEqual(checkout(stock, "tea", 2, 300, str), "600")
        self.assertEqual(stock["tea"], 2)

    def test_timeout(self):
        def timeout(amount):
            raise TimeoutError

        stock = {"tea": 4}
        with self.assertRaises(TimeoutError):
            checkout(stock, "tea", 2, 300, timeout)
        self.assertEqual(stock["tea"], 4)
