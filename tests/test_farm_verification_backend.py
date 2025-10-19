import unittest
from app import app

class FarmVerificationTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_load_farm(self):
        result = self.app.get('/api/farm/TEST001')
        self.assertEqual(result.status_code, 200)

    def test_verify_farm(self):
        result = self.app.post('/api/farm/TEST001/verify')
        self.assertEqual(result.status_code, 200)

if __name__ == '__main__':
    unittest.main()