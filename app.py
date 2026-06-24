from flask import Flask, render_template, jsonify, request, session, redirect
import sqlite3, hashlib, json, os

app = Flask(__name__)
app.secret_key = 'feronis_secret_2025'
app.config['PERMANENT_SESSION_LIFETIME'] = 86400
DB = 'feronis.db'

# ─── DB ──────────────────────────────────────────────
def get_db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = get_db()
    cur = con.cursor()

    cur.execute('''CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        rol TEXT NOT NULL DEFAULT 'cliente'
    )''')

    cur.execute('''CREATE TABLE IF NOT EXISTS productos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        categoria TEXT NOT NULL,
        precio REAL NOT NULL,
        precio_original REAL,
        imagen TEXT NOT NULL,
        tallas TEXT DEFAULT 'S,M,L,XL',
        colores TEXT DEFAULT '#111111,#e74c3c,#3498db',
        descripcion TEXT DEFAULT 'Producto FERONIS',
        stock INTEGER DEFAULT 20
    )''')

    cur.execute('''CREATE TABLE IF NOT EXISTS carrito (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario_id INTEGER NOT NULL,
        producto_id INTEGER NOT NULL,
        cantidad INTEGER DEFAULT 1,
        talla TEXT,
        color TEXT
    )''')

    cur.execute('''CREATE TABLE IF NOT EXISTS pedidos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario_id INTEGER,
        items TEXT NOT NULL,
        total REAL NOT NULL,
        direccion TEXT,
        estado TEXT DEFAULT 'pendiente',
        fecha TEXT DEFAULT (datetime('now','localtime'))
    )''')

    # Admin por defecto
    cur.execute("SELECT COUNT(*) FROM usuarios WHERE rol='admin'")
    if cur.fetchone()[0] == 0:
        pw = hashlib.sha256('admin123'.encode()).hexdigest()
        cur.execute("INSERT INTO usuarios (nombre,email,password,rol) VALUES (?,?,?,?)",
                    ('Administrador','admin@feronis.com',pw,'admin'))

    # Productos
    cur.execute('SELECT COUNT(*) FROM productos')
    if cur.fetchone()[0] == 0:
        prods = [
            (1,'Polo Lumi','POLO',89,120,'1.png'),
            (2,'Polo Aura','POLO',79,110,'2.png'),
            (3,'Polo Sage','POLO',85,115,'3.png'),
            (4,'Polo Cocoa','POLO',75,100,'4.png'),
            (5,'Polo Latte','POLO',82,112,'5.png'),
            (6,'Polo Beige Glow','POLO',78,105,'6.png'),
            (7,'Polo Drift','POLO',76,99,'7.png'),
            (8,'Polo Nova','POLO',88,118,'8.png'),
            (9,'Polo Echo','POLO',80,108,'9.png'),
            (10,'Legging Stone','LEGGINS',95,130,'10.png'),
            (11,'Legging Night','LEGGINS',90,120,'11.png'),
            (12,'Legging Terra','LEGGINS',98,135,'12.png'),
            (13,'Legging Frost','LEGGINS',92,125,'13.png'),
            (14,'Legging Blush','LEGGINS',88,118,'14.png'),
            (15,'Legging Slate','LEGGINS',96,128,'15.png'),
            (16,'Legging Dune','LEGGINS',93,122,'16.png'),
            (17,'Legging Ember','LEGGINS',99,138,'17.png'),
            (18,'Casaca Onyx','CASACA',159,210,'18.png'),
            (19,'Casaca Blizzard','CASACA',149,200,'19.png'),
            (20,'Casaca Mocha','CASACA',165,220,'20.png'),
            (21,'Casaca Steel','CASACA',155,205,'21.png'),
            (22,'Casaca Bone','CASACA',145,195,'22.png'),
            (23,'Casaca Forest','CASACA',169,225,'23.png'),
            (24,'Casaca Nude','CASACA',152,202,'24.png'),
            (25,'Casaca Pitch','CASACA',162,215,'25.png'),
            (101,'Conjunto Elegancia','CONJUNTO',199,279,'mo1.png'),
            (102,'Conjunto Dulce Rosa','CONJUNTO',179,249,'mo2.png'),
            (103,'Conjunto Cacao Chic','CONJUNTO',189,259,'mo3.png'),
            (104,'Conjunto Ivory','CONJUNTO',169,239,'mo4.png'),
            (105,'Conjunto Mint','CONJUNTO',185,255,'mo5.png'),
            (106,'Conjunto Urbano','CONJUNTO',159,229,'mo6.png'),
            (107,'Conjunto Cinnamon','CONJUNTO',195,269,'mo7.png'),
            (108,'Conjunto Gris Luxe','CONJUNTO',175,245,'mo8.png'),
            (109,'Conjunto Forest','CONJUNTO',199,279,'mo9.png'),
            (110,'Conjunto Olive','CONJUNTO',189,259,'mo10.png'),
            (111,'Enterizo Blossom','OFERTA',129,199,'of1.png'),
            (112,'Enterizo Noir','OFERTA',119,189,'of2.png'),
            (113,'Enterizo Pearl','OFERTA',139,209,'of3.png'),
            (114,'Enterizo Eclipse','OFERTA',125,195,'of4.png'),
            (115,'Enterizo Sandstone','OFERTA',115,185,'of5.png'),
            (116,'Enterizo Safari','OFERTA',135,205,'of6.png'),
        ]
        cur.executemany(
            'INSERT INTO productos (id,nombre,categoria,precio,precio_original,imagen) VALUES (?,?,?,?,?,?)',
            prods)

    # Pedidos demo
    cur.execute('SELECT COUNT(*) FROM pedidos')
    if cur.fetchone()[0] == 0:
        demo = [
            (1,json.dumps([{'categoria':'POLO','nombre':'Polo Lumi','precio':89,'cantidad':1}]),89,'Demo Lima'),
            (1,json.dumps([{'categoria':'POLO','nombre':'Polo Aura','precio':79,'cantidad':1}]),79,'Demo Lima'),
            (1,json.dumps([{'categoria':'LEGGINS','nombre':'Legging Stone','precio':95,'cantidad':1}]),95,'Demo Miraflores'),
            (1,json.dumps([{'categoria':'CASACA','nombre':'Casaca Onyx','precio':159,'cantidad':1}]),159,'Demo Surco'),
            (1,json.dumps([{'categoria':'POLO','nombre':'Polo Sage','precio':85,'cantidad':1}]),85,'Demo Lima'),
            (1,json.dumps([{'categoria':'LEGGINS','nombre':'Legging Night','precio':90,'cantidad':1}]),90,'Demo Lima'),
            (1,json.dumps([{'categoria':'CASACA','nombre':'Casaca Blizzard','precio':149,'cantidad':1}]),149,'Demo San Isidro'),
            (1,json.dumps([{'categoria':'POLO','nombre':'Polo Cocoa','precio':75,'cantidad':1}]),75,'Demo Lima'),
            (1,json.dumps([{'categoria':'LEGGINS','nombre':'Legging Terra','precio':98,'cantidad':1}]),98,'Demo Barranco'),
            (1,json.dumps([{'categoria':'CASACA','nombre':'Casaca Mocha','precio':165,'cantidad':1}]),165,'Demo Lima'),
        ]
        cur.executemany('INSERT INTO pedidos (usuario_id,items,total,direccion) VALUES (?,?,?,?)', demo)

    con.commit()
    con.close()

# ─── Helpers ──────────────────────────────────────────
def usuario_actual():
    uid = session.get('usuario_id')
    if not uid: return None
    con = get_db()
    u = con.execute('SELECT * FROM usuarios WHERE id=?',(uid,)).fetchone()
    con.close()
    return dict(u) if u else None

def requiere_rol(*roles):
    u = usuario_actual()
    if not u or u['rol'] not in roles:
        return jsonify({'error':'Acceso denegado'}),403
    return None

# ─── Páginas ──────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    u = usuario_actual()
    if not u or u['rol'] not in ('admin','vendedor'):
        return redirect('/')
    return render_template('dashboard.html')

# ─── Auth ─────────────────────────────────────────────
@app.route('/api/register', methods=['POST'])
def register():
    d = request.json
    pw = hashlib.sha256(d['password'].encode()).hexdigest()
    try:
        con = get_db()
        con.execute('INSERT INTO usuarios (nombre,email,password,rol) VALUES (?,?,?,?)',
                    (d['nombre'],d['email'],pw,'cliente'))
        con.commit(); con.close()
        return jsonify({'ok':True})
    except sqlite3.IntegrityError:
        return jsonify({'error':'El correo ya esta registrado'}),400

@app.route('/api/login', methods=['POST'])
def login():
    d = request.json
    pw = hashlib.sha256(d['password'].encode()).hexdigest()
    con = get_db()
    u = con.execute('SELECT * FROM usuarios WHERE email=? AND password=?',(d['email'],pw)).fetchone()
    con.close()
    if u:
        session.permanent = True
        session['usuario_id'] = u['id']
        return jsonify({'ok':True,'user':{'id':u['id'],'nombre':u['nombre'],'email':u['email'],'rol':u['rol']}})
    return jsonify({'error':'Correo o contrasena incorrectos'}),401

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'ok':True})

@app.route('/api/me')
def me():
    u = usuario_actual()
    if not u: return jsonify({'error':'No autenticado'}),401
    return jsonify({'user':{'id':u['id'],'nombre':u['nombre'],'email':u['email'],'rol':u['rol']}})

# ─── Usuarios ─────────────────────────────────────────
@app.route('/api/usuarios')
def get_usuarios():
    e = requiere_rol('admin')
    if e: return e
    con = get_db()
    rows = con.execute('SELECT id,nombre,email,rol FROM usuarios ORDER BY id').fetchall()
    con.close()
    return jsonify([dict(r) for r in rows])

@app.route('/api/usuarios/<int:uid>/rol', methods=['PUT'])
def cambiar_rol(uid):
    e = requiere_rol('admin')
    if e: return e
    rol = request.json.get('rol')
    if rol not in ('admin','vendedor','cliente'):
        return jsonify({'error':'Rol invalido'}),400
    con = get_db()
    con.execute('UPDATE usuarios SET rol=? WHERE id=?',(rol,uid))
    con.commit(); con.close()
    return jsonify({'ok':True})

@app.route('/api/usuarios/<int:uid>', methods=['DELETE'])
def eliminar_usuario(uid):
    e = requiere_rol('admin')
    if e: return e
    con = get_db()
    con.execute('DELETE FROM usuarios WHERE id=?',(uid,))
    con.commit(); con.close()
    return jsonify({'ok':True})

# ─── Productos ────────────────────────────────────────
@app.route('/api/productos')
def get_productos():
    cat = request.args.get('categoria','TODOS')
    con = get_db()
    if cat == 'TODOS':
        rows = con.execute(
            "SELECT * FROM productos WHERE categoria IN ('POLO','LEGGINS','CASACA') ORDER BY id"
        ).fetchall()
    else:
        rows = con.execute('SELECT * FROM productos WHERE categoria=? ORDER BY id',(cat,)).fetchall()
    con.close()
    return jsonify([dict(r) for r in rows])

@app.route('/api/productos/<int:pid>', methods=['GET'])
def get_producto(pid):
    con = get_db()
    p = con.execute('SELECT * FROM productos WHERE id=?',(pid,)).fetchone()
    con.close()
    return jsonify(dict(p)) if p else (jsonify({'error':'No encontrado'}),404)

@app.route('/api/productos/<int:pid>', methods=['PUT'])
def editar_producto(pid):
    e = requiere_rol('admin')
    if e: return e
    d = request.json
    campos, valores = [], []
    for c in ('nombre','categoria','precio','precio_original','imagen','tallas','colores','descripcion','stock'):
        if c in d:
            campos.append(f'{c}=?')
            valores.append(d[c])
    if not campos: return jsonify({'error':'Nada que actualizar'}),400
    valores.append(pid)
    con = get_db()
    con.execute(f"UPDATE productos SET {','.join(campos)} WHERE id=?", valores)
    con.commit()
    p = con.execute('SELECT * FROM productos WHERE id=?',(pid,)).fetchone()
    con.close()
    return jsonify(dict(p))

@app.route('/api/vendedor/productos/<int:pid>', methods=['PUT'])
def vendedor_editar_producto(pid):
    e = requiere_rol('vendedor','admin')
    if e: return e
    d = request.json
    campos, valores = [], []
    for c in ('precio','precio_original','stock','tallas','colores','descripcion'):
        if c in d:
            campos.append(f'{c}=?')
            valores.append(d[c])
    if not campos: return jsonify({'error':'Nada que actualizar'}),400
    valores.append(pid)
    con = get_db()
    con.execute(f"UPDATE productos SET {','.join(campos)} WHERE id=?", valores)
    con.commit()
    p = con.execute('SELECT * FROM productos WHERE id=?',(pid,)).fetchone()
    con.close()
    return jsonify(dict(p))

# ─── Carrusel y Ofertas ───────────────────────────────
@app.route('/api/carrusel')
def get_carrusel():
    con = get_db()
    rows = con.execute(
        "SELECT id,nombre,precio,imagen FROM productos WHERE categoria='CONJUNTO' ORDER BY id"
    ).fetchall()
    con.close()
    return jsonify([dict(r) for r in rows])

@app.route('/api/ofertas')
def get_ofertas():
    con = get_db()
    rows = con.execute(
        "SELECT id,nombre,precio,precio_original,imagen FROM productos WHERE categoria='OFERTA' ORDER BY id"
    ).fetchall()
    con.close()
    return jsonify([dict(r) for r in rows])

# ─── Carrito ──────────────────────────────────────────
@app.route('/api/carrito', methods=['GET'])
def get_carrito():
    uid = session.get('usuario_id')
    if not uid: return jsonify([])
    con = get_db()
    rows = con.execute(
        'SELECT c.id,c.cantidad,c.talla,c.color,p.nombre,p.precio,p.imagen FROM carrito c JOIN productos p ON c.producto_id=p.id WHERE c.usuario_id=?',
        (uid,)).fetchall()
    con.close()
    return jsonify([dict(r) for r in rows])

@app.route('/api/carrito', methods=['POST'])
def add_carrito():
    uid = session.get('usuario_id')
    if not uid: return jsonify({'error':'Debes iniciar sesion'}),401
    d = request.json
    con = get_db()
    con.execute('INSERT INTO carrito (usuario_id,producto_id,cantidad,talla,color) VALUES (?,?,?,?,?)',
                (uid,d['producto_id'],d.get('cantidad',1),d.get('talla','M'),d.get('color','#111111')))
    con.commit(); con.close()
    return jsonify({'ok':True})

@app.route('/api/carrito/<int:cid>', methods=['DELETE'])
def del_carrito(cid):
    uid = session.get('usuario_id')
    if not uid: return jsonify({'error':'No autorizado'}),401
    con = get_db()
    con.execute('DELETE FROM carrito WHERE id=? AND usuario_id=?',(cid,uid))
    con.commit(); con.close()
    return jsonify({'ok':True})

@app.route('/api/carrito/vaciar', methods=['DELETE'])
def vaciar_carrito():
    uid = session.get('usuario_id')
    if not uid: return jsonify({'error':'No autorizado'}),401
    con = get_db()
    con.execute('DELETE FROM carrito WHERE usuario_id=?',(uid,))
    con.commit(); con.close()
    return jsonify({'ok':True})

# ─── Pedidos ──────────────────────────────────────────
@app.route('/api/pedidos', methods=['GET'])
def get_pedidos():
    uid = session.get('usuario_id')
    if not uid: return jsonify([])
    con = get_db()
    rows = con.execute('SELECT * FROM pedidos WHERE usuario_id=? ORDER BY fecha DESC',(uid,)).fetchall()
    con.close()
    return jsonify([dict(r) for r in rows])

@app.route('/api/pedidos', methods=['POST'])
def crear_pedido():
    uid = session.get('usuario_id')
    if not uid: return jsonify({'error':'Debes iniciar sesion'}),401
    d = request.json
    con = get_db()
    con.execute('INSERT INTO pedidos (usuario_id,items,total,direccion) VALUES (?,?,?,?)',
                (uid,json.dumps(d['items']),d['total'],d.get('direccion','')))
    con.execute('DELETE FROM carrito WHERE usuario_id=?',(uid,))
    con.commit(); con.close()
    return jsonify({'ok':True})

# ─── Contacto ─────────────────────────────────────────
@app.route('/api/contacto', methods=['POST'])
def contacto():
    d = request.json
    print(f"[CONTACTO] {d.get('nombre')} | {d.get('email')}: {d.get('mensaje')}")
    return jsonify({'ok':True})

# ─── Dashboard Stats ──────────────────────────────────
@app.route('/api/dashboard/resumen')
def resumen():
    e = requiere_rol('admin','vendedor')
    if e: return e
    con = get_db()
    ventas   = con.execute("SELECT COALESCE(SUM(total),0) FROM pedidos WHERE estado!='eliminado'").fetchone()[0]
    pedidos  = con.execute("SELECT COUNT(*) FROM pedidos WHERE estado!='eliminado'").fetchone()[0]
    usuarios = con.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]
    prods    = con.execute("SELECT COUNT(*) FROM productos").fetchone()[0]
    con.close()
    return jsonify({'ventas':round(float(ventas),2),'pedidos':pedidos,'usuarios':usuarios,'productos':prods})

@app.route('/api/dashboard/ventas-hoy')
def ventas_hoy():
    e = requiere_rol('admin','vendedor')
    if e: return e
    con = get_db()
    hoy    = con.execute("SELECT COALESCE(SUM(total),0) as t, COUNT(*) as c FROM pedidos WHERE date(fecha)=date('now','localtime') AND estado!='eliminado'").fetchone()
    semana = con.execute("SELECT COALESCE(SUM(total),0) as t, COUNT(*) as c FROM pedidos WHERE fecha>=datetime('now','-7 days','localtime') AND estado!='eliminado'").fetchone()
    mes    = con.execute("SELECT COALESCE(SUM(total),0) as t, COUNT(*) as c FROM pedidos WHERE strftime('%Y-%m',fecha)=strftime('%Y-%m','now','localtime') AND estado!='eliminado'").fetchone()
    pordia = con.execute("SELECT date(fecha) as dia, COALESCE(SUM(total),0) as total, COUNT(*) as cant FROM pedidos WHERE fecha>=datetime('now','-7 days','localtime') AND estado!='eliminado' GROUP BY date(fecha) ORDER BY dia").fetchall()
    con.close()
    return jsonify({
        'hoy':    {'total':round(float(hoy['t']),2),'cant':hoy['c']},
        'semana': {'total':round(float(semana['t']),2),'cant':semana['c']},
        'mes':    {'total':round(float(mes['t']),2),'cant':mes['c']},
        'por_dia':[dict(r) for r in pordia]
    })

@app.route('/api/dashboard/ventas-categoria')
def ventas_categoria():
    e = requiere_rol('admin','vendedor')
    if e: return e
    con = get_db()
    peds = con.execute("SELECT items,total FROM pedidos WHERE estado!='eliminado'").fetchall()
    con.close()
    cats   = {'POLO':0,'LEGGINS':0,'CASACA':0,'CONJUNTO':0,'OFERTA':0}
    montos = {'POLO':0.0,'LEGGINS':0.0,'CASACA':0.0,'CONJUNTO':0.0,'OFERTA':0.0}
    for p in peds:
        try:
            items = json.loads(p['items'])
            for it in items:
                cat = it.get('categoria','POLO')
                if cat not in cats: cat = 'POLO'
                cats[cat]   += it.get('cantidad',1)
                montos[cat] += float(p['total']) / max(len(items),1)
        except: pass
    return jsonify({'categorias':list(cats.keys()),'unidades':list(cats.values()),'montos':[round(v,2) for v in montos.values()]})

@app.route('/api/dashboard/historial-ventas')
def historial_ventas():
    e = requiere_rol('admin','vendedor')
    if e: return e
    con = get_db()
    rows = con.execute(
        'SELECT p.*, u.nombre as usuario_nombre FROM pedidos p LEFT JOIN usuarios u ON p.usuario_id=u.id ORDER BY p.fecha DESC'
    ).fetchall()
    con.close()
    return jsonify([dict(r) for r in rows])

@app.route('/api/dashboard/pedidos/<int:pid>/estado', methods=['PUT'])
def cambiar_estado_pedido(pid):
    e = requiere_rol('admin','vendedor')
    if e: return e
    estado = request.json.get('estado')
    if estado not in ('pendiente','enviado','entregado','cancelado'):
        return jsonify({'error':'Estado invalido'}),400
    con = get_db()
    con.execute('UPDATE pedidos SET estado=? WHERE id=?',(estado,pid))
    con.commit(); con.close()
    return jsonify({'ok':True})

@app.route('/api/dashboard/pedidos/<int:pid>/eliminar', methods=['PUT'])
def eliminar_venta(pid):
    e = requiere_rol('admin','vendedor')
    if e: return e
    con = get_db()
    con.execute("UPDATE pedidos SET estado='eliminado' WHERE id=?",(pid,))
    con.commit(); con.close()
    return jsonify({'ok':True})

@app.route('/api/dashboard/todos-productos')
def todos_productos():
    e = requiere_rol('admin','vendedor')
    if e: return e
    con = get_db()
    rows = con.execute('SELECT * FROM productos ORDER BY categoria,id').fetchall()
    con.close()
    return jsonify([dict(r) for r in rows])

@app.route('/api/dashboard/inventario')
def inventario():
    e = requiere_rol('admin','vendedor')
    if e: return e
    con = get_db()
    rows = con.execute('SELECT id,nombre,categoria,precio,stock,imagen FROM productos ORDER BY categoria,stock ASC').fetchall()
    con.close()
    return jsonify([dict(r) for r in rows])

# ─── Admin Config ─────────────────────────────────────
@app.route('/api/admin/config', methods=['GET'])
def get_config():
    e = requiere_rol('admin')
    if e: return e
    if os.path.exists('config.json'):
        with open('config.json') as f:
            return jsonify(json.load(f))
    return jsonify({
        'tienda_nombre':'FERONIS',
        'envio_gratis_desde':199,
        'costo_envio':15,
        'whatsapp':'51965482625',
        'email_contacto':'ventas@feronis.com',
        'pasarelas':'Yape,Plin,Visa,Mastercard,Efectivo',
        'metodos_envio':'Olva Courier,Shalom,Entrega en tienda'
    })

@app.route('/api/admin/config', methods=['PUT'])
def set_config():
    e = requiere_rol('admin')
    if e: return e
    with open('config.json','w') as f:
        json.dump(request.json, f, indent=2)
    return jsonify({'ok':True})

# ─── Perfil cliente ───────────────────────────────────
@app.route('/api/perfil', methods=['GET'])
def get_perfil():
    u = usuario_actual()
    if not u: return jsonify({'error':'No autenticado'}),401
    con = get_db()
    peds = con.execute('SELECT * FROM pedidos WHERE usuario_id=? ORDER BY fecha DESC',(u['id'],)).fetchall()
    con.close()
    return jsonify({'user':{'id':u['id'],'nombre':u['nombre'],'email':u['email'],'rol':u['rol']},
                    'pedidos':[dict(p) for p in peds]})

@app.route('/api/perfil', methods=['PUT'])
def update_perfil():
    u = usuario_actual()
    if not u: return jsonify({'error':'No autenticado'}),401
    d = request.json
    con = get_db()
    if 'nombre' in d:
        con.execute('UPDATE usuarios SET nombre=? WHERE id=?',(d['nombre'],u['id']))
    if d.get('password'):
        pw = hashlib.sha256(d['password'].encode()).hexdigest()
        con.execute('UPDATE usuarios SET password=? WHERE id=?',(pw,u['id']))
    con.commit()
    u2 = con.execute('SELECT id,nombre,email,rol FROM usuarios WHERE id=?',(u['id'],)).fetchone()
    con.close()
    return jsonify({'ok':True,'user':dict(u2)})

# ─────────────────────────────────────────────────────
# Iniciar DB siempre (necesario para Render/Gunicorn)
init_db()

if __name__ == '__main__':
    print("=" * 45)
    print("  FERONIS corriendo!")
    print("  Tienda:    http://localhost:5000")
    print("  Dashboard: http://localhost:5000/dashboard")
    print("  Admin:     admin@feronis.com / admin123")
    print("=" * 45)
    app.run(debug=True, port=5000)
