from flask import Flask, render_template, request
import mysql.connector

app = Flask(__name__)

# Configuracion para hacer la conexion con MySQL
db_config = {
    'host': 'localhost',
    'user': 'root',       # El usuario por defecto root
    'password': '',       
    'database': 'biblio_horizonte_1'
}

#Abrir y retornar una conexion a la base de datos
def obtener_conexion():
    return mysql.connector.connect(**db_config)

#PAGINA DE INICIO
@app.route('/')
def inicio():
    return "<h1>Librería Conectada</h1><a href='/prestamos'>Ir a Préstamos</a> | <a href='/devoluciones'>Ir a Devoluciones</a>"


#MODULO PARA REALIZAR EL PRESTAMO DE LOS LIBROS
@app.route('/prestamos', methods=['GET', 'POST'])
def prestamos():
    #BUSCAR: verificar la existencia del libro y las copias disponibles
    #SOLICITAR: decrementar el stock del libro a solicitar
    estado = None
    titulo_buscado = None
    
    #Formulario para solicitar el libro
    if request.method == 'POST':
        accion = request.form.get('accion') #boton de solicitar
        titulo_ingresado = request.form.get('titulo').strip() #para eliminar espacios
        titulo_buscado = titulo_ingresado #Almacenar el titulo
        
        #conectar a la base de datos
        conexion = obtener_conexion()
        cursor = conexion.cursor(dictionary=True)
        
        # Buscar el libro en la base de datos
        query_buscar = "SELECT id_libro, disponibles FROM libros WHERE titulo = %s"
        cursor.execute(query_buscar, (titulo_ingresado,))
        libro = cursor.fetchone()
        
        #BUSCAR
        if accion == 'buscar':
            if not libro:
                estado = 'no_existe'    #El titulo del libro no existe
            elif libro['disponibles'] <= 0:
                estado = 'no_disponible'    #El libro existe pero no hay copias disponibles
            else:
                estado = 'existe' #El libro existe y hay copias disponibles

        #SOLICITAR EL PRESTAMO        
        elif accion == 'solicitar':
            #validacion del libro
            if libro and libro['disponibles'] > 0:
                nueva_cantidad = libro['disponibles'] - 1
                query_actualizar = "UPDATE libros SET disponibles = %s WHERE id_libro = %s"
                cursor.execute(query_actualizar, (nueva_cantidad, libro['id_libro']))
                conexion.commit()   #Se hace el prestamos y se actualiza el stock
                estado = 'prestado_con_exito'
            else:
                estado = 'no_disponible'

        #cerrar conexion        
        cursor.close()
        conexion.close()
        
    return render_template('Prestamos.html', estado=estado, titulo_buscado=titulo_buscado)


#MÓDULO PARA REALIZAR LA DEVOLUCION DEL LIBRO
@app.route('/devoluciones', methods=['GET', 'POST'])
def devoluciones():
    estado = None
    titulo_buscado = None
    
    if request.method == 'POST':
        accion = request.form.get('accion') #boton de buscar
        titulo_ingresado = request.form.get('titulo').strip()
        titulo_buscado = titulo_ingresado # Mantiene el texto en la caja de búsqueda
        
        conexion = obtener_conexion()
        cursor = conexion.cursor(dictionary=True)
        
        # Buscar el libro en la base de datos y ver el stock del libro
        query_buscar = "SELECT id_libro, disponibles, cantidad FROM libros WHERE titulo = %s"
        cursor.execute(query_buscar, (titulo_ingresado,))
        libro = cursor.fetchone()
        
        #Buscar el libro prestado
        if accion == 'buscar':
            if not libro:
                estado = 'no_existe'    # El libro no existe
            elif libro['disponibles'] >= libro['cantidad']:
                estado = 'completo' # El libro existe pero ya están todas las copias
            else:
                estado = 'apto' # Se registra la devolución

        #DEVOLVER EL LIBRO        
        elif accion == 'devolver':
            # Validar la cantidad del libro
            if libro and libro['disponibles'] < libro['cantidad']:
                nueva_cantidad = libro['disponibles'] + 1
                query_actualizar = "UPDATE libros SET disponibles = %s WHERE id_libro = %s"
                cursor.execute(query_actualizar, (nueva_cantidad, libro['id_libro']))
                conexion.commit() # Se hace la devolución y se actualiza el stock
                estado = 'devolucion_con_exito'
            else:
                estado = 'completo'
        #cerrar conexion        
        cursor.close()
        conexion.close()
        
    return render_template('Devoluciones.html', estado=estado, titulo_buscado=titulo_buscado)
# Ejecutar el punto de entrada
if __name__ == '__main__':
    app.run(debug=True)