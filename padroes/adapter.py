"""Adapter de objetos: contrato Inven!RA -> interface do GestorAtividades."""
from padroes.prototype import GestorAtividades


class InvenRAAdapter:
    CAMPOS = ('prototipo', 'tema', 'instrucoes', 'categorias', 'minimo_observacoes')

    def __init__(self, gestor: GestorAtividades):
        self._gestor = gestor

    def criar(self, activity_id: str, dados: dict):
        """Adapta o pedido externo e delega a criação ao objeto existente."""
        parametros = self.adaptar_parametros(dados)
        return self._gestor.criar(activity_id, parametros)

    @classmethod
    def adaptar_parametros(cls, dados: dict) -> dict:
        # Compatibilidade com campos de topo (0.2.1) e json_params (proposta).
        internos = dados.get('json_params', {})
        if not isinstance(internos, dict):
            raise ValueError('json_params deve ser um objeto JSON.')
        parametros = {}
        for campo in cls.CAMPOS:
            if campo in dados and campo in internos and dados[campo] != internos[campo]:
                raise ValueError(f'{campo}: valores contraditórios no pedido.')
            if campo in internos:
                parametros[campo] = internos[campo]
            elif campo in dados:
                parametros[campo] = dados[campo]
        if 'categorias' in parametros and isinstance(parametros['categorias'], str):
            parametros['categorias'] = parametros['categorias'].split(',')
        if 'minimo_observacoes' in parametros:
            valor = parametros['minimo_observacoes']
            if isinstance(valor, str):
                try:
                    parametros['minimo_observacoes'] = int(valor)
                except ValueError:
                    raise ValueError('Número mínimo inválido.') from None
        # Validação das regras de domínio permanece no gestor.
        return parametros
