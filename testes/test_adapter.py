import unittest
from fastapi.testclient import TestClient
from app import app, gestor
from padroes.adapter import InvenRAAdapter
from padroes.prototype import RegistoPrototipos, GestorAtividades


class TestAdapter(unittest.TestCase):
    def setUp(self):
        self.gestor = GestorAtividades(RegistoPrototipos())
        self.adapter = InvenRAAdapter(self.gestor)

    def test_conversao(self):
        a = self.adapter.criar('a', {'categorias': 'agua, fauna', 'minimo_observacoes': '5'})
        self.assertEqual(a.configuracao.categorias, ['agua', 'fauna'])
        self.assertEqual(a.configuracao.minimo_observacoes, 5)

    def test_json_params(self):
        a = self.adapter.criar('a', {'Inven!RAstdID': '1001', 'json_params': {'prototipo': 'agua', 'minimo_observacoes': '7'}})
        self.assertEqual(a.configuracao.categorias, ['agua', 'qualidade', 'consumo'])
        self.assertEqual(a.configuracao.minimo_observacoes, 7)

    def test_sem_mutacao_pedido(self):
        dados = {'json_params': {'categorias': ['agua'], 'minimo_observacoes': '2'}}
        a = self.adapter.criar('a', dados)
        a.configuracao.categorias.append('fauna')
        self.assertEqual(dados['json_params'], {'categorias': ['agua'], 'minimo_observacoes': '2'})

    def test_conflito(self):
        with self.assertRaises(ValueError):
            self.adapter.criar('a', {'tema': 'A', 'json_params': {'tema': 'B'}})

    def test_invalidos(self):
        for i, dados in enumerate([{'json_params': []}, {'minimo_observacoes': 'abc'}, {'minimo_observacoes': True}, {'minimo_observacoes': 0}, {'categorias': 'agua,'}, {'prototipo': 'x'}]):
            with self.subTest(dados=dados), self.assertRaises(ValueError):
                self.adapter.criar(str(i), dados)

    def test_interface_interna_tipificada(self):
        for i, dados in enumerate([{'categorias': 'agua'}, {'minimo_observacoes': '3'}]):
            with self.assertRaises(ValueError):
                self.gestor.criar(str(i), dados)

    def test_clones_e_idempotencia(self):
        a = self.adapter.criar('a', {'prototipo': 'agua'})
        b = self.adapter.criar('b', {'prototipo': 'agua'})
        a.configuracao.categorias.append('extra')
        self.assertNotIn('extra', b.configuracao.categorias)
        self.assertIs(a, self.adapter.criar('a', {'prototipo': 'geral'}))

    def test_api_json_aninhado(self):
        c = TestClient(app)
        r = c.post('/deploy', json={'activityID': 'adapter-nested', 'json_params': {'categorias': 'agua,fauna', 'minimo_observacoes': '4'}})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.text.endswith('/atividade/adapter-nested'))
        self.assertEqual(gestor.criar('adapter-nested', {}).configuracao.minimo_observacoes, 4)

    def test_api_form_e_query(self):
        c = TestClient(app)
        for r, id_ in [(c.post('/deploy', data={'activityID': 'adapter-form', 'minimo_observacoes': '6'}), 'adapter-form'), (c.get('/deploy?activityID=adapter-query&minimo_observacoes=6'), 'adapter-query')]:
            self.assertEqual(r.status_code, 200)
            self.assertEqual(gestor.criar(id_, {}).configuracao.minimo_observacoes, 6)

    def test_api_erro(self):
        c = TestClient(app)
        self.assertEqual(c.post('/deploy', json={'activityID': 'adapter-erro', 'json_params': {'minimo_observacoes': 'abc'}}).status_code, 400)
