from dataclasses import dataclass
from copy import deepcopy

@dataclass
class ConfiguracaoAtividade:
    tema: str
    instrucoes: str
    categorias: list[str]
    minimo_observacoes: int

    def clonar(self):
        return deepcopy(self)

@dataclass
class InstanciaAtividade:
    activity_id: str
    configuracao: ConfiguracaoAtividade
