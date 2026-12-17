import unittest
from padroes.prototype import RegistoPrototipos, GestorAtividades

class TestPrototype(unittest.TestCase):
    def setUp(self):
        self.registo = RegistoPrototipos()
        self.gestor = GestorAtividades(self.registo)

    def test_clones_independentes(self):
        a = self.gestor.criar('a', {'prototipo':'residuos'})
        b = self.gestor.criar('b', {'prototipo':'residuos'})
        a.configuracao.categorias.append('papel')
        self.assertNotIn('papel', b.configuracao.categorias)
        self.assertNotIn('papel', self.registo.clonar('residuos').categorias)
        self.assertIsNot(a.configuracao, b.configuracao)

    def test_personalizacao(self):
        a = self.gestor.criar('a', {'tema':'Rio','categorias':['agua','fauna'],'minimo_observacoes':5})
        self.assertEqual(a.configuracao.categorias, ['agua','fauna'])
        self.assertEqual(a.configuracao.minimo_observacoes, 5)
        self.assertEqual(a.configuracao.tema, 'Rio')

    def test_repeticao(self):
        self.assertIs(self.gestor.criar('a', {}), self.gestor.criar('a', {}))

    def test_invalido(self):
        with self.assertRaises(ValueError):
            self.gestor.criar('a', {'minimo_observacoes':0})
        self.assertEqual(self.gestor.criar('a', {}).configuracao.minimo_observacoes, 3)

    def test_prototipo_desconhecido(self):
        with self.assertRaises(ValueError):
            self.gestor.criar('a', {'prototipo':'x'})
