import unittest
from fastapi.testclient import TestClient
from app import app, gestor

class TestAPI(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_gets(self):
        for path in ('/','/config','/params','/analytics-list','/registo'):
            self.assertEqual(self.client.get(path).status_code, 200)
        self.assertEqual(len(self.client.get('/params').json()),4)

    def test_deploy(self):
        r = self.client.post('/deploy', json={'activityID':'teste-api','tema':'Rio','categorias':'agua,fauna'})
        self.assertEqual(r.status_code,200)
        self.assertTrue(r.text.endswith('/atividade/teste-api'))
        self.assertIn('text/plain',r.headers['content-type'])
        self.assertEqual(gestor.criar('teste-api', {}).configuracao.tema,'Rio')
        self.assertEqual(self.client.get('/deploy?activityID=teste-get').status_code,200)
        self.assertEqual(self.client.get('/atividade/teste-api').status_code,404)

    def test_analytics(self):
        r = self.client.post('/analytics',json={'activityID':'teste-api'})
        self.assertEqual(r.status_code,200)
        self.assertIn('quantAnalytics',r.json()[0])

    def test_erros(self):
        self.assertEqual(self.client.post('/deploy',json={}).status_code,400)
        self.assertEqual(self.client.post('/deploy',json={'activityID':'teste-invalido','minimo_observacoes':0}).status_code,400)
        self.assertEqual(self.client.post('/analytics',json={}).status_code,400)
