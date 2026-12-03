from modelos.atividade import ConfiguracaoAtividade, InstanciaAtividade
from threading import RLock
from dataclasses import asdict

class RegistoPrototipos:
    def __init__(self):
        instrucoes = 'Registar observações ambientais e escrever uma reflexão final.'
        self._prototipos = {
            'geral': ConfiguracaoAtividade('Sustentabilidade no espaço escolar', instrucoes, ['residuos','reciclagem','espacos_verdes'], 3),
            'espacos_verdes': ConfiguracaoAtividade('Espaços verdes', instrucoes, ['vegetacao','biodiversidade'], 3),
            'residuos': ConfiguracaoAtividade('Resíduos', instrucoes, ['residuos','reciclagem'], 3),
            'agua': ConfiguracaoAtividade('Recursos hídricos', instrucoes, ['agua','qualidade','consumo'], 3),
        }

    def listar_configuracoes(self):
        return {nome: asdict(self.clonar(nome)) for nome in self._prototipos}

    def clonar(self, nome):
        if nome not in self._prototipos:
            raise ValueError('Protótipo desconhecido.')
        return self._prototipos[nome].clonar()

class GestorAtividades:
    def __init__(self, registo):
        self._registo = registo
        self._instancias = {}
        self._lock = RLock()

    def criar(self, activity_id, parametros):
        with self._lock:
            if activity_id in self._instancias:
                return self._instancias[activity_id]
            nome = parametros.get('prototipo', 'geral')
            if not isinstance(nome, str):
                raise ValueError('Protótipo inválido.')
            config = self._registo.clonar(nome)
            for campo in ('tema', 'instrucoes'):
                if campo in parametros:
                    valor = parametros[campo]
                    if not isinstance(valor, str) or not valor.strip():
                        raise ValueError(f'{campo}: texto não vazio obrigatório.')
                    setattr(config, campo, valor.strip())
            if 'categorias' in parametros:
                valor = parametros['categorias']
                if isinstance(valor, str):
                    valor = valor.split(',')
                if not isinstance(valor, list) or not all(isinstance(v, str) and v.strip() for v in valor) or not valor:
                    raise ValueError('Categorias inválidas.')
                config.categorias = [v.strip() for v in valor]
            if 'minimo_observacoes' in parametros:
                valor = parametros['minimo_observacoes']
                if isinstance(valor, bool) or not isinstance(valor, (int,str)):
                    raise ValueError('Número mínimo inválido.')
                try:
                    valor = int(valor)
                except ValueError:
                    raise ValueError('Número mínimo inválido.') from None
                if valor < 1:
                    raise ValueError('Número mínimo deve ser positivo.')
                config.minimo_observacoes = valor
            instancia = InstanciaAtividade(activity_id, config)
            self._instancias[activity_id] = instancia
            return instancia
