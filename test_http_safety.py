import unittest

from zugang import herkunft_ok


class RequestSafetyTests(unittest.TestCase):
    def test_same_origin_browser_request(self):
        headers = {"Host": "192.168.1.20:8099", "Origin": "http://192.168.1.20:8099",
                   "Sec-Fetch-Site": "same-origin"}
        self.assertTrue(herkunft_ok(headers))

    def test_cross_origin_browser_request(self):
        headers = {"Host": "192.168.1.20:8099", "Origin": "https://attacker.example",
                   "Sec-Fetch-Site": "cross-site"}
        self.assertFalse(herkunft_ok(headers))

    def test_local_cli_without_browser_headers(self):
        self.assertTrue(herkunft_ok({"Host": "127.0.0.1:8099"}))


if __name__ == "__main__":
    unittest.main()
