import os, secrets
from flask import Flask, request, jsonify
from itsdangerous import URLSafeTimedSerializer, BadData

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 4096
password = os.environ['LOGIN_PASSWORD'].encode()
key = os.environ['SIGNING_KEY']
if min(len(password), len(key)) < 24:
    raise RuntimeError('Secretos insuficientes')
tokens = URLSafeTimedSerializer(key, salt='logixpay-v1')

@app.after_request
def headers(response):
    response.headers['Cache-Control'] = 'no-store'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    return response

@app.get('/health')
def health():
    return jsonify(status='ok', node=os.getenv('ZONE','local'))

@app.post('/api/v1/auth/login')
def login():
    data = request.get_json(silent=True)
    if not isinstance(data,dict) or not isinstance(data.get('password'),str):
        return jsonify(error='Formato inválido'),400
    if data.get('usuario') != 'demo' or not secrets.compare_digest(data['password'].encode('utf8','replace'),password):
        return jsonify(error='Acceso denegado'),401
    return jsonify(token=tokens.dumps('demo'),expires_in=900)

@app.get('/api/v1/liquidaciones')
def items():
    auth = request.headers.get('Authorization','')
    try:
        if auth.startswith('Bearer ') and tokens.loads(auth[7:],max_age=900)=='demo':
            return jsonify([dict(guia='GD-1001',ruta='Temuco → Valdivia',clp=185000,estado='Aprobada'),
                            dict(guia='GD-1002',ruta='Temuco → Osorno',clp=240000,estado='Pendiente')])
    except BadData:
        pass
    return jsonify(error='Sesión no válida'),401
