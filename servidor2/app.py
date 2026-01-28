from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL
import os

app = Flask(__name__)
app.secret_key = 'clave_secreta_proyecto'

# Configuración de la base de datos MySQL
app.config['MYSQL_HOST'] = os.getenv("MYSQL_HOST", "maestro1")
app.config['MYSQL_USER'] = os.getenv("MYSQL_USER", "root")
app.config['MYSQL_PASSWORD'] = os.getenv("MYSQL_PASSWORD", "root")
app.config['MYSQL_DB'] = os.getenv("MYSQL_DB", "db_proyecto")
app.config['MYSQL_PORT'] = int(os.getenv("MYSQL_PORT", 3306))

# Inicializar MySQL
mysql = MySQL(app)

# Usuarios predefinidos (quemados)
USUARIOS = {
    'admin': 'admin123',
    'usuario1': 'pass123',
    'usuario2': 'pass456'
}

# Nombre del servidor (para identificar qué nodo responde)
SERVIDOR_NOMBRE = os.getenv("SERVIDOR_NOMBRE", "Servidor 2")

# Función para inicializar la base de datos
def inicializar_db():
    try:
        cur = mysql.connection.cursor()
        # Crear tabla de salas si no existe
        cur.execute('''
            CREATE TABLE IF NOT EXISTS salas (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(100) NOT NULL,
                codigo VARCHAR(50) NOT NULL UNIQUE,
                capacidad INT NOT NULL,
                disponible BOOLEAN DEFAULT TRUE,
                fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        mysql.connection.commit()
        cur.close()
    except Exception as e:
        print(f"Error al inicializar DB: {e}")

# Ruta principal - Login
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        usuario = request.form.get('usuario')
        password = request.form.get('password')
        
        # Validar usuario con los usuarios predefinidos
        if usuario in USUARIOS and USUARIOS[usuario] == password:
            session['usuario'] = usuario
            session['logueado'] = True
            flash('¡Inicio de sesión exitoso!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Usuario o contraseña incorrectos', 'error')
    
    return render_template('login.html', servidor=SERVIDOR_NOMBRE)

# Dashboard principal
@app.route('/dashboard')
def dashboard():
    if not session.get('logueado'):
        flash('Debes iniciar sesión primero', 'error')
        return redirect(url_for('login'))
    
    return render_template('dashboard.html', servidor=SERVIDOR_NOMBRE, usuario=session.get('usuario'))

# Registrar nueva sala
@app.route('/registrar_sala', methods=['GET', 'POST'])
def registrar_sala():
    if not session.get('logueado'):
        flash('Debes iniciar sesión primero', 'error')
        return redirect(url_for('login'))
    
    # Inicializar DB al acceder
    inicializar_db()
    
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        codigo = request.form.get('codigo')
        capacidad = request.form.get('capacidad')
        disponible = request.form.get('disponible') == 'on'
        
        try:
            cur = mysql.connection.cursor()
            
            # Verificar si el código ya existe (validación de código único)
            cur.execute("SELECT * FROM salas WHERE codigo = %s", (codigo,))
            sala_existente = cur.fetchone()
            
            if sala_existente:
                flash('¡Error! El código de sala ya existe. Use un código único.', 'error')
            else:
                # Insertar nueva sala
                cur.execute('''
                    INSERT INTO salas (nombre, codigo, capacidad, disponible) 
                    VALUES (%s, %s, %s, %s)
                ''', (nombre, codigo, capacidad, disponible))
                mysql.connection.commit()
                flash('¡Sala registrada exitosamente!', 'success')
            
            cur.close()
        except Exception as e:
            flash(f'Error al registrar sala: {str(e)}', 'error')
        
        return redirect(url_for('registrar_sala'))
    
    return render_template('registrar_sala.html', servidor=SERVIDOR_NOMBRE, usuario=session.get('usuario'))

# Consultar salas
@app.route('/consultar_salas')
def consultar_salas():
    if not session.get('logueado'):
        flash('Debes iniciar sesión primero', 'error')
        return redirect(url_for('login'))
    
    # Inicializar DB al acceder
    inicializar_db()
    
    salas = []
    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT id, nombre, codigo, capacidad, disponible, fecha_registro FROM salas ORDER BY id DESC")
        salas = cur.fetchall()
        cur.close()
    except Exception as e:
        flash(f'Error al consultar salas: {str(e)}', 'error')
    
    return render_template('consultar_salas.html', servidor=SERVIDOR_NOMBRE, usuario=session.get('usuario'), salas=salas)

# Cerrar sesión
@app.route('/logout')
def logout():
    session.clear()
    flash('Sesión cerrada correctamente', 'success')
    return redirect(url_for('login'))

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000)

