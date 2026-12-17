"""EcoRota — cinco serviços Inven!RA; Adapter e Prototype no deploy."""
import os
import json
from pathlib import Path
from urllib.parse import quote
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse
from padroes.prototype import RegistoPrototipos, GestorAtividades
from padroes.adapter import InvenRAAdapter

app = FastAPI(title='EcoRota - Integração Inven!RA', version='0.3.0')
TEMPLATES = Path(__file__).resolve().parent
registo_prototipos = RegistoPrototipos()
gestor = GestorAtividades(registo_prototipos)
adapter = InvenRAAdapter(gestor)

def base_publica(request):
    dominio = os.environ.get('RENDER_EXTERNAL_HOSTNAME', '').strip()
    return 'https://' + dominio.rstrip('/') if dominio else str(request.base_url).rstrip('/')

async def ler_pedido(request):
    dados = dict(request.query_params)
    if request.method == 'POST':
        tipo = request.headers.get('content-type', '')
        if 'application/json' in tipo:
            corpo = await request.json()
            if not isinstance(corpo, dict):
                raise ValueError('Objeto JSON esperado.')
            dados.update(corpo)
        elif 'application/x-www-form-urlencoded' in tipo:
            dados.update(dict(await request.form()))
    identificador = dados.get('activityID')
    if not isinstance(identificador, str) or not identificador.strip() or len(identificador.strip()) > 128:
        raise ValueError('Indique um activityID válido (1 a 128 caracteres).')
    return identificador.strip(), dados

@app.get('/', response_class=HTMLResponse)
def inicio():
    return (TEMPLATES / 'index.html').read_text(encoding='utf-8')

@app.get('/config', response_class=HTMLResponse)
def config():
    dados = json.dumps(registo_prototipos.listar_configuracoes(), ensure_ascii=False).replace('<', '\\u003c')
    return (TEMPLATES / 'config.html').read_text(encoding='utf-8').replace('__PROTOTIPOS_JSON__', dados)

@app.get('/params')
def params():
    return [{'name': n, 'type': 'text/plain'} for n in ('tema','instrucoes','categorias','minimo_observacoes','prototipo')]

@app.api_route('/deploy', methods=['GET','POST'])
async def deploy(request: Request):
    try:
        activity_id, dados = await ler_pedido(request)
        adapter.criar(activity_id, dados)
    except ValueError as exc:
        return JSONResponse({'erro': str(exc)}, status_code=400)
    return PlainTextResponse(base_publica(request) + '/atividade/' + quote(activity_id, safe=''))

@app.get('/analytics-list')
def analytics_list():
    return {'qualAnalytics': [{'name':'reflexao_final','type':'text/plain'}], 'quantAnalytics': [
        {'name':'observacoes_registadas','type':'integer'}, {'name':'categorias_identificadas','type':'integer'}, {'name':'atividade_concluida','type':'boolean'}]}

@app.post('/analytics')
async def analytics(request: Request):
    try:
        await ler_pedido(request)
    except ValueError:
        return JSONResponse({'erro':'É obrigatório enviar activityID no POST.'}, status_code=400)
    return [{'inveniraStdID':'1001','quantAnalytics':[
        {'name':'observacoes_registadas','type':'integer','value':4},
        {'name':'categorias_identificadas','type':'integer','value':3},
        {'name':'atividade_concluida','type':'boolean','value':True}],
        'qualAnalytics':[{'name':'reflexao_final','type':'text/plain','value':'Observei pontos de reciclagem e zonas com resíduos.'}]}]

@app.get('/registo')
def registo(request: Request):
    base = base_publica(request)
    return {'name':'EcoRota - Observação Ambiental', 'config_url':base+'/config','json_params_url':base+'/params','user_url':base+'/deploy','analytics_url':base+'/analytics','analytics_list_url':base+'/analytics-list'}

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='127.0.0.1', port=5000)
