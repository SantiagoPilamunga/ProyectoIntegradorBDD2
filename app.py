# app.py - aplicación Flask completa y corregida
from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime
import logging

# importa tus helpers y modelos
import config
from db_helpers import get_next_val, Session, engine  # Session viene de sqlalchemy.orm.sessionmaker
from models import Catequizando, Base

# app
app = Flask(__name__)
app.config.from_object('config')
app.logger.setLevel(logging.DEBUG)

# bind metadata (no crea tablas si ya existen)
Base.metadata.bind = engine

# ---------- RUTAS ----------

@app.route('/')
def index():
    # pasa config al template para mostrar info rápida si lo deseas
    return render_template('index.html', config=config)

@app.route('/catequizando')
def lista_catequizados():
    session = Session()
    try:
        rows = session.query(Catequizando).order_by(Catequizando.apellidoCatequizando).all()
        return render_template('catequizando_list.html', catequizados=rows)
    except Exception as e:
        app.logger.exception("Error al listar catequizados")
        flash('Error al obtener lista: ' + str(e), 'danger')
        return render_template('catequizando_list.html', catequizados=[])
    finally:
        session.close()

@app.route('/catequizando/nuevo', methods=['GET', 'POST'])
def nuevo_catequizando():
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        apellido = request.form.get('apellido')
        fecha_nac = request.form.get('fechaNacimiento')
        genero = request.form.get('genero')
        direccion = request.form.get('direccion')
        telefono = request.form.get('telefono')
        email = request.form.get('email')
        padre = request.form.get('nombrePadre')
        madre = request.form.get('nombreMadre')
        estado = request.form.get('estado') or 'Activo'

        if not (nombre and apellido and fecha_nac and email):
            flash('Complete los campos obligatorios', 'warning')
            return redirect(url_for('nuevo_catequizando'))

        # Generar PK desde la secuencia (asegúrate de que existe dbo.seq_Usuario)
        try:
            new_id = get_next_val('dbo.seq_Usuario')
        except Exception as e:
            app.logger.exception("Error obteniendo NEXT VALUE FOR seq_Usuario")
            flash('Error al obtener nueva PK desde secuencia: ' + str(e), 'danger')
            return redirect(url_for('nuevo_catequizando'))

        session = Session()
        try:
            fecha_dt = datetime.strptime(fecha_nac, '%Y-%m-%d').date()
            nuevo = Catequizando(
                catequizandoId=new_id,
                nombreCatequizando=nombre,
                apellidoCatequizando=apellido,
                fechaNacimientoCatequizando=fecha_dt,
                genero=genero or '',
                direccionCatequizando=direccion or '',
                telefonoCatequizando=int(telefono) if telefono else None,
                emailCatequizando=email,
                nombrePadre=padre or '',
                nombreMadre=madre or '',
                estado=estado
            )
            session.add(nuevo)
            session.commit()
            flash('Catequizando registrado correctamente', 'success')
            return redirect(url_for('lista_catequizados'))
        except Exception as e:
            session.rollback()
            app.logger.exception("Error insertando Catequizando")
            flash('Error al guardar: ' + str(e), 'danger')
            return redirect(url_for('nuevo_catequizando'))
        finally:
            session.close()

    # GET
    return render_template('catequizando_form.html', c=None)

@app.route('/catequizando/editar/<int:id>', methods=['GET', 'POST'])
def editar_catequizando(id):
    session = Session()
    try:
        obj = session.query(Catequizando).get(id)
        if not obj:
            flash('Registro no encontrado', 'warning')
            return redirect(url_for('lista_catequizados'))

        if request.method == 'POST':
            obj.nombreCatequizando = request.form.get('nombre')
            obj.apellidoCatequizando = request.form.get('apellido')
            dt = request.form.get('fechaNacimiento')
            if dt:
                obj.fechaNacimientoCatequizando = datetime.strptime(dt, '%Y-%m-%d').date()
            obj.genero = request.form.get('genero') or obj.genero
            obj.direccionCatequizando = request.form.get('direccion') or obj.direccionCatequizando
            obj.telefonoCatequizando = int(request.form.get('telefono')) if request.form.get('telefono') else None
            obj.emailCatequizando = request.form.get('email') or obj.emailCatequizando
            obj.nombrePadre = request.form.get('nombrePadre') or obj.nombrePadre
            obj.nombreMadre = request.form.get('nombreMadre') or obj.nombreMadre
            obj.estado = request.form.get('estado') or obj.estado

            session.commit()
            flash('Actualizado correctamente', 'success')
            return redirect(url_for('lista_catequizados'))

        # GET -> render form con objeto
        return render_template('catequizando_form.html', c=obj)
    except Exception as e:
        session.rollback()
        app.logger.exception("Error en editar catequizando")
        flash('Error: ' + str(e), 'danger')
        return redirect(url_for('lista_catequizados'))
    finally:
        session.close()

@app.route('/catequizando/borrar/<int:id>', methods=['POST'])
def borrar_catequizando(id):
    session = Session()
    try:
        obj = session.query(Catequizando).get(id)
        if not obj:
            flash('No encontrado', 'warning')
            return redirect(url_for('lista_catequizados'))
        session.delete(obj)
        session.commit()
        flash('Eliminado correctamente', 'success')
    except Exception as e:
        session.rollback()
        app.logger.exception("Error eliminando catequizando")
        flash('Error al eliminar: ' + str(e), 'danger')
    finally:
        session.close()
    return redirect(url_for('lista_catequizados'))

# EJEMPLOS de llamadas a Stored Procedures (puedes adaptarlas a un formulario real)
@app.route('/inscripcion/nueva', methods=['POST'])
def nueva_inscripcion():
    try:
        cicloInicio = request.form.get('cicloInicio')
        cicloFin = request.form.get('cicloFin')
        fechaInscripcion = request.form.get('fechaInscripcion')
        certificadoGenerado = None
        catequizandoId = int(request.form.get('catequizandoId'))
        parroquiaId = int(request.form.get('parroquiaId'))
        nivelId = int(request.form.get('nivelId'))
        catequistaId = int(request.form.get('catequistaId'))

        new_id = None
        # llama a tu helper que ejecuta el SP y devuelve el id
        from db_helpers import insertar_inscripcion_validado
        new_id = insertar_inscripcion_validado(cicloInicio, cicloFin, fechaInscripcion, certificadoGenerado,
                                               catequizandoId, parroquiaId, nivelId, catequistaId)
        flash(f'Inscripción creada: {new_id}', 'success')
    except Exception as e:
        app.logger.exception("Error creando inscripcion")
        flash('No se pudo crear inscripción: ' + str(e), 'danger')
    return redirect(url_for('index'))

@app.route('/certificado/generar', methods=['POST'])
def generar_cert():
    try:
        inscripcionId = int(request.form.get('inscripcionId'))
        from db_helpers import generar_certificado
        resp = generar_certificado(inscripcionId)
        flash(f'Certificado generado: {resp["numero"]} (id: {resp["certId"]})', 'success')
    except Exception as e:
        app.logger.exception("Error generando certificado")
        flash('No se pudo generar certificado: ' + str(e), 'danger')
    return redirect(url_for('index'))

# ---------- RUN ----------
if __name__ == '__main__':
    # debug=True solo en desarrollo
    app.run(host='127.0.0.1', port=5000, debug=True)
