import os, secrets, unittest
from unittest.mock import patch
os.environ.update(LOGIN_PASSWORD=secrets.token_hex(20), SIGNING_KEY=secrets.token_hex(20))
from app import app

class Api(unittest.TestCase):
    c = app.test_client()
    url = '/api/v1/liquidaciones'
    def login(self,p):
        return self.c.post('/api/v1/auth/login',json={'usuario':'demo','password':p})
    def query(self,t):
        return self.c.get(self.url,headers={'Authorization':'Bearer '+t})
    def test_health(self): self.assertEqual(self.c.get('/health').json['status'],'ok')
    def test_missing(self): self.assertEqual(self.c.get(self.url).status_code,401)
    def test_bad(self): self.assertEqual(self.login('').status_code,401)
    def test_invalid(self): self.assertEqual(self.query('invalid').status_code,401)
    def test_valid(self): self.assertEqual(len(self.query(self.login(os.environ['LOGIN_PASSWORD']).json['token']).json),2)
    def test_expired(self):
        with patch('time.time',return_value=1000):
            t=self.login(os.environ['LOGIN_PASSWORD']).json['token']
        self.assertEqual(self.query(t).status_code,401)
