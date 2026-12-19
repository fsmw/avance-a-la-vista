"""Entrada opcional FastAPI para integrar el frontend de Francisco."""
from fastapi import FastAPI,Response,Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from instalacion import preparar,responder,MAX,transmitir
app=FastAPI(title='OdinIA · DEMO-01',version='0.2.0')
app.add_middleware(CORSMiddleware,allow_origins=['http://localhost:5173','http://127.0.0.1:5173'],allow_methods=['POST','GET'],allow_headers=['Content-Type'])
preparar()
def send(method,path,body=b''):
    code,mime,data,name=responder(method,path,body)
    headers={'Cache-Control':'no-store'}
    if name:headers['Content-Disposition']='attachment; filename="'+name+'"'
    return Response(data,media_type=mime,status_code=code,headers=headers)
@app.get('/api/promesas/ejemplos')
def ejemplos():return send('GET','/api/promesas/ejemplos')
@app.get('/api/gemelos')
def gemelos(request:Request):return send('GET','/api/gemelos?'+request.url.query)
@app.get('/api/proveedores')
def proveedores():return send('GET','/api/proveedores')
@app.post('/api/chat/eventos')
async def eventos(request:Request):
    body = await request.body()
    if len(body) > MAX:
        return Response(status_code=413)
    return StreamingResponse(transmitir(body), media_type='application/x-ndjson',
                             headers={'Cache-Control':'no-store', 'X-Accel-Buffering':'no'})
@app.post('/api/controller')
def consulta(datos:dict):
    import json
    return send('POST','/api/controller',json.dumps(datos).encode())
@app.get('/api/archivo')
def archivo():return send('GET','/api/archivo')
@app.get('/api/memoria')
def memoria():return send('GET','/api/memoria')
@app.get('/api/estado')
def estado():return send('GET','/api/estado')
@app.get('/api/tension')
def tension():return send('GET','/api/tension')
@app.get('/api/plantilla')
def plantilla(partida:str='todas',formato:str='xlsx'):
    from urllib.parse import urlencode
    return send('GET','/api/plantilla?'+urlencode(dict(partida=partida,formato=formato)))
@app.post('/api/chat/extraer')
def extraer(datos:dict):
    import json
    return send('POST','/api/chat/extraer',json.dumps(datos).encode())
@app.post('/api/chat/documentos')
@app.post('/api/previsualizar')
@app.post('/api/aplicar')
@app.post('/api/accion')
@app.post('/api/instalacion')
@app.post('/api/ficha')
async def actualizar(request:Request,datos:dict):
    return send('POST',request.url.path,await request.body())
@app.get('/{ruta:path}',include_in_schema=False)
def interfaz(ruta:str):return send('GET','/'+ruta)
