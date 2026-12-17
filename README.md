# EcoRota 0.3.0 — Padrões de estrutura: Adapter

MEIW · Arquitetura e Padrões de Software · Tópico 5 · Daniel Santos

## Objetivo e continuidade
Esta versão deriva diretamente do ZIP EcoRota 0.2.1 entregue no Tópico 4. Mantém o formulário, os quatro protótipos (geral, espacos_verdes, residuos, agua), o modelo de atividade, os cinco serviços Inven!RA e o serviço auxiliar /registo. O sexto serviço continua por implementar e as analíticas permanecem simuladas, tal como na versão anterior.

## Problema e solução
Na 0.2.1 o GestorAtividades acumulava a conversão de parâmetros externos com a criação de instâncias e as regras de domínio. O Adapter de objetos (`InvenRAAdapter`) envolve o gestor por composição, fornece à API uma interface que aceita pedidos externos e traduz os parâmetros para a interface interna do gestor. O gestor continua a clonar configurações, validar as regras internas e guardar as instâncias. A configuração mantém a cópia profunda do Prototype. Não se adicionou um padrão ao serviço de analíticas porque este ainda devolve dados fictícios.

- Cliente: endpoint /deploy em app.py.
- Adapter: InvenRAAdapter em padroes/adapter.py.
- Adaptee: GestorAtividades em padroes/prototype.py, cuja interface recebe parâmetros internos (lista e inteiro).
- Contrato externo: campos de topo ou objeto JSON `json_params`; GET e formulário continuam a aceitar campos de topo.
- `categorias`: texto separado por vírgulas → lista; `minimo_observacoes`: texto → inteiro. O gestor valida texto, categorias não vazias e mínimo positivo, bem como o nome do protótipo.
- Campos desconhecidos não são usados pelo gestor. Se um campo reconhecido aparece no topo e em `json_params` com valores diferentes, o pedido é rejeitado com 400. Esta é uma decisão desta implementação, não um requisito confirmado da Inven!RA.
- O mesmo activityID mantém a primeira instância em memória. A adaptação ocorre antes da consulta ao registo, pelo que um pedido repetido com formato inválido pode agora ser rejeitado antes dessa consulta.

## Executar em Windows (PowerShell)
```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000
```
Abrir http://127.0.0.1:8000/docs ou http://127.0.0.1:8000/.

## Serviços
GET /config; GET /params; POST ou GET /deploy; GET /analytics-list; POST /analytics. GET /registo é auxiliar. Mantém-se a resposta text/plain de /deploy.

## Exemplo PowerShell
```powershell
$body = @{activityID='eco-001'; json_params=@{prototipo='agua'; tema='Observação do rio'; categorias='agua,fauna'; minimo_observacoes='5'}} | ConvertTo-Json -Depth 4
Invoke-RestMethod -Uri 'http://127.0.0.1:8000/deploy' -Method Post -ContentType 'application/json' -Body $body
Invoke-RestMethod -Uri 'http://127.0.0.1:8000/analytics' -Method Post -ContentType 'application/json' -Body '{"activityID":"eco-001"}'
```
A resposta de deploy é uma URL, por exemplo `http://127.0.0.1:8000/atividade/eco-001`. O acesso a essa URL ainda devolve 404, intencionalmente, como na versão 0.2.1.

## Testar
```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
```
20 testes passaram no ambiente local de preparação (10 casos anteriores, com o teste de personalização interna atualizado para os tipos internos; 10 novos testes Adapter). Consultar `testes/resultados.txt`. Foram exercitados os serviços existentes, os quatro protótipos, a conversão, os pedidos JSON aninhados, GET, formulário, erros, conflitos, independência e idempotência.

## Diagramas
- `diagramas/componentes.png`: arquitetura efetivamente implementada e dependências entre componentes.
- `diagramas/sequencia_deploy.png`: sequência de criação e reutilização da instância com Adapter e Prototype.
- `diagramas/sequencia_erro.png`: exemplo de rejeição antes da criação da instância.
- `diagramas/sequencia_analytics.png`: fluxo preservado de analíticas simuladas, sem Adapter.
- PNG para consulta; SVG e PlantUML para edição. Os diagramas originais estão em `diagramas/anterior/` apenas para referência histórica.

## Limitações
- Não foi confirmada a integração real com a Inven!RA nem efetuada publicação no Render. O suporte de `json_params` aninhado segue os exemplos da documentação do projeto, não uma verificação da plataforma.
- A resposta de /analytics permanece fictícia; não foram implementados registos de alunos, observações, reflexões ou a página de atividade. O identificador Inven!RAstdID não é utilizado para persistência.
- Estado em memória; reinícios eliminam as instâncias, e múltiplos workers não partilham o registo. Sem autenticação; não adequado para utilização pública em produção.
- Não foram feitas alterações ao repositório remoto.

## Referência teórica
Gamma, E., Helm, R., Johnson, R., & Vlissides, J. (1995). *Design patterns: Elements of reusable object-oriented software*. Addison-Wesley. Adapter e Prototype.
