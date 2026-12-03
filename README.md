# EcoRota — Observação Ambiental | Padrão Prototype

## Objetivo
Integrar um padrão de criação no Activity Provider da Inven!RA, mantendo os cinco serviços da semana 1. Prototype permite reutilizar configurações ambientais através de cópias profundas. O registo contém quatro configurações-base; a seleção opcional `prototipo` é agora exposta no formulário e em `/params`, como extensão do projeto cuja integração direta com a Inven!RA ainda está por validar. Sem seleção utiliza-se o protótipo geral. Os quatro parâmetros do formulário original continuam disponíveis.

## Executar em Windows (PowerShell)
```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000
```
Abrir http://127.0.0.1:8000/docs ou http://127.0.0.1:8000/.

## Serviços
GET /config; GET /params; POST ou GET /deploy; GET /analytics-list; POST /analytics. GET /registo é auxiliar. Provide activity não implementado. Analytics continuam fictícios.

## Exemplo PowerShell
```powershell
$body = @{activityID='eco-001'; tema='Observação do rio'; categorias='agua,fauna'; minimo_observacoes='5'} | ConvertTo-Json
Invoke-RestMethod -Uri 'http://127.0.0.1:8000/deploy' -Method Post -ContentType 'application/json' -Body $body
Invoke-RestMethod -Uri 'http://127.0.0.1:8000/analytics' -Method Post -ContentType 'application/json' -Body '{"activityID":"eco-001"}'
```

## Testar
```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
```
10 testes executados com sucesso no ambiente de preparação. Os diagramas de componentes e sequência encontram-se em `diagramas/` (PlantUML e Mermaid).

## Publicar no Render
Copiar os ficheiros para a raiz do repositório existente, rever alterações, commit e push. Build: `pip install -r requirements.txt`. Start: `uvicorn app:app --host 0.0.0.0 --port $PORT`. Confirmar deploy e repetir testes HTTP no endereço público.

## Decisões e limitações
- Configurações e instâncias em memória: reinícios eliminam o estado; múltiplos processos não partilham o registo. Usar um worker para a demonstração. Persistência, autenticação e limitação de pedidos ficam para uma fase posterior; não adequado a produção pública sem essas medidas.
- O mesmo activityID mantém a primeira configuração (deploy idempotente no processo); alterações posteriores são ignoradas.
- Os parâmetros personalizados são aceites como campos JSON de topo ou formulário/query. Não foi possível confirmar outros formatos de payload na especificação integral da Inven!RA, nem testar integração real com a plataforma.
- O código foi reconstruído a partir dos ficheiros públicos da semana 1, preservando os formatos de resposta observados. Não foi alterado o repositório remoto nem o Render.
- A URL devolvida aponta para o sexto serviço futuro, que ainda devolve 404 deliberadamente.

## Referência teórica
Gamma, E., Helm, R., Johnson, R., & Vlissides, J. (1995). Design Patterns: Elements of Reusable Object-Oriented Software. Addison-Wesley. Prototype.

## Configuração visual (0.2.1)
O seletor carrega os valores reais do registo de protótipos através do HTML gerado no servidor. Alterar a seleção substitui os campos atuais; depois podem ser personalizados. O formulário continua destinado à recolha pela Inven!RA, sem botão de submissão autónomo. O processo de deploy e os diagramas do padrão mantêm-se.
