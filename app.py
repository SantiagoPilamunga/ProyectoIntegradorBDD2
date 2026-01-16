# app.py - aplicación Flask completa y corregida
from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime
import logging

# importa tus helpers y modelos
import config
from db_helpers import get_next_val, Session, engine  # Session viene de sqlalchemy.orm.sessionmaker
from models import Catequizando, Parroquia, Nivel, Catequista, Usuario, Rol, Inscripcion, Asistencia, Certificado, Sacramento, Evaluacion, Base

# app
app = Flask(__name__)
app.config.from_object('config')
app.logger.setLevel(logging.DEBUG)

# bind metadata (no crea tablas si ya existen)
Base.metadata.bind = engine

# ---------- RUTAS ----------
# =========================
# PARROQUIA
# =========================

@app.route('/parroquia')
def lista_parroquias():
    session = Session()
    try:
        rows = session.query(Parroquia).order_by(Parroquia.nombreParro).all()
        return render_template('parroquia_list.html', parroquias=rows)
    finally:
        session.close()


@app.route('/parroquia/nuevo', methods=['GET', 'POST'])
def nueva_parroquia():
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        direccion = request.form.get('direccion')
        telefono = request.form.get('telefono')
        email = request.form.get('email')

        if not nombre:
            flash('Nombre obligatorio', 'warning')
            return redirect(url_for('nueva_parroquia'))

        new_id = get_next_val('dbo.seq_Parroquia')

        session = Session()
        try:
            p = Parroquia(
                parroquiaID=new_id,
                nombreParro=nombre,
                direccionParro=direccion,
                telefonoParro=int(telefono) if telefono else None,
                emailParro=email
            )
            session.add(p)
            session.commit()
            flash('Parroquia creada', 'success')
            return redirect(url_for('lista_parroquias'))
        except Exception as e:
            session.rollback()
            flash(str(e), 'danger')
        finally:
            session.close()

    return render_template('parroquia_form.html', p=None)

@app.route('/parroquia/editar/<int:id>', methods=['GET', 'POST'])
def editar_parroquia(id):
    session = Session()
    try:
        p = session.query(Parroquia).get(id)
        if not p:
            flash('Parroquia no encontrada', 'warning')
            return redirect(url_for('lista_parroquias'))

        if request.method == 'POST':
            p.nombreParro = request.form.get('nombre')
            p.direccionParro = request.form.get('direccion')
            telefono = request.form.get('telefono')
            p.telefonoParro = int(telefono) if telefono else None
            p.emailParro = request.form.get('email')

            session.commit()
            flash('Parroquia actualizada', 'success')
            return redirect(url_for('lista_parroquias'))

        return render_template('parroquia_form.html', p=p)

    except Exception as e:
        session.rollback()
        flash(str(e), 'danger')
    finally:
        session.close()

@app.route('/parroquia/eliminar/<int:id>', methods=['POST'])
def eliminar_parroquia(id):
    session = Session()
    try:
        p = session.query(Parroquia).get(id)
        if not p:
            flash('Parroquia no encontrada', 'warning')
        else:
            session.delete(p)
            session.commit()
            flash('Parroquia eliminada', 'success')
    except Exception as e:
        session.rollback()
        flash(str(e), 'danger')
    finally:
        session.close()

    return redirect(url_for('lista_parroquias'))


# =========================
# NIVEL
# =========================

@app.route('/nivel')
def lista_niveles():
    session = Session()
    try:
        niveles = session.query(Nivel).order_by(Nivel.nombreNivel).all()
        return render_template('nivel_list.html', niveles=niveles)
    except Exception as e:
        flash('Error al listar niveles: ' + str(e), 'danger')
        return render_template('nivel_list.html', niveles=[])
    finally:
        session.close()


@app.route('/nivel/nuevo', methods=['GET', 'POST'])
def nuevo_nivel():
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        descripcion = request.form.get('descripcion')

        if not nombre:
            flash('El nombre del nivel es obligatorio', 'warning')
            return redirect(url_for('nuevo_nivel'))

        try:
            new_id = get_next_val('dbo.seq_Nivel')
        except Exception as e:
            flash('Error obteniendo secuencia: ' + str(e), 'danger')
            return redirect(url_for('nuevo_nivel'))

        session = Session()
        try:
            nivel = Nivel(
                nivelId=new_id,
                nombreNivel=nombre,
                descripcion=descripcion
            )
            session.add(nivel)
            session.commit()
            flash('Nivel creado correctamente', 'success')
            return redirect(url_for('lista_niveles'))
        except Exception as e:
            session.rollback()
            flash('Error al guardar: ' + str(e), 'danger')
            return redirect(url_for('nuevo_nivel'))
        finally:
            session.close()

    return render_template('nivel_form.html', n=None)
@app.route('/nivel/editar/<int:id>', methods=['GET', 'POST'])
def editar_nivel(id):
    session = Session()
    try:
        nivel = session.query(Nivel).get(id)
        if not nivel:
            flash('Nivel no encontrado', 'warning')
            return redirect(url_for('lista_niveles'))

        if request.method == 'POST':
            nombre = request.form.get('nombre')
            descripcion = request.form.get('descripcion')

            if not nombre:
                flash('El nombre es obligatorio', 'warning')
                return redirect(url_for('editar_nivel', id=id))

            nivel.nombreNivel = nombre
            nivel.descripcion = descripcion
            session.commit()

            flash('Nivel actualizado correctamente', 'success')
            return redirect(url_for('lista_niveles'))

        return render_template('nivel_form.html', n=nivel)

    except Exception as e:
        session.rollback()
        flash('Error al editar: ' + str(e), 'danger')
        return redirect(url_for('lista_niveles'))
    finally:
        session.close()
@app.route('/nivel/borrar/<int:id>', methods=['POST'])
def borrar_nivel(id):
    session = Session()
    try:
        nivel = session.query(Nivel).get(id)
        if not nivel:
            flash('Nivel no encontrado', 'warning')
        else:
            session.delete(nivel)
            session.commit()
            flash('Nivel eliminado correctamente', 'success')
    except Exception as e:
        session.rollback()
        flash('No se puede eliminar el nivel: ' + str(e), 'danger')
    finally:
        session.close()

    return redirect(url_for('lista_niveles'))
# =========================
# Catequista
# =========================

@app.route('/catequista')
def lista_catequistas():
    session = Session()
    try:
        rows = session.query(Catequista).order_by(Catequista.catequistaId).all()
        return render_template('catequista_list.html', catequistas=rows)
    finally:
        session.close()
@app.route('/catequista/nuevo', methods=['GET', 'POST'])
def nuevo_catequista():
    if request.method == 'POST':
        telefono = request.form.get('telefono')
        usuario_id = request.form.get('usuario_id')

        new_id = get_next_val('dbo.seq_Catequista')

        session = Session()
        try:
            c = Catequista(
                catequistaId=new_id,
                telefonoCatequista=int(telefono) if telefono else None,
                Usuario_usuarioId=int(usuario_id) if usuario_id else None
            )
            session.add(c)
            session.commit()
            flash('Catequista creado', 'success')
            return redirect(url_for('lista_catequistas'))
        except Exception as e:
            session.rollback()
            flash(str(e), 'danger')
        finally:
            session.close()

    return render_template('catequista_form.html', c=None)
@app.route('/catequista/editar/<int:id>', methods=['GET', 'POST'])
def editar_catequista(id):
    session = Session()
    try:
        c = session.query(Catequista).get(id)
        if not c:
            flash('Catequista no encontrado', 'warning')
            return redirect(url_for('lista_catequistas'))

        if request.method == 'POST':
            telefono = request.form.get('telefono')
            c.telefonoCatequista = int(telefono) if telefono else None
            c.Usuario_usuarioId = int(request.form.get('usuario_id'))

            session.commit()
            flash('Catequista actualizado', 'success')
            return redirect(url_for('lista_catequistas'))

        return render_template('catequista_form.html', c=c)

    except Exception as e:
        session.rollback()
        flash(str(e), 'danger')
    finally:
        session.close()
@app.route('/catequista/eliminar/<int:id>', methods=['POST'])
def eliminar_catequista(id):
    session = Session()
    try:
        c = session.query(Catequista).get(id)
        if c:
            session.delete(c)
            session.commit()
            flash('Catequista eliminado', 'success')
    except Exception as e:
        session.rollback()
        flash(str(e), 'danger')
    finally:
        session.close()

    return redirect(url_for('lista_catequistas'))

# =========================
# Usuario
# =========================
@app.route('/usuario')
def lista_usuarios():
    session = Session()
    try:
        rows = session.query(Usuario).order_by(Usuario.nombreUsu).all()
        return render_template('usuario_list.html', usuarios=rows)
    finally:
        session.close()
@app.route('/usuario/nuevo', methods=['GET', 'POST'])
def nuevo_usuario():
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        apellido = request.form.get('apellido')
        email = request.form.get('email')
        parroquia_id = request.form.get('parroquia_id')
        rol_id = request.form.get('rol_id')

        if not nombre or not apellido or not email:
            flash('Nombre, apellido y email son obligatorios', 'warning')
            return redirect(url_for('nuevo_usuario'))

        new_id = get_next_val('dbo.seq_Usuario')

        session = Session()
        try:
            u = Usuario(
                usuarioId=new_id,
                nombreUsu=nombre,
                apellidoUsu=apellido,
                emailUsu=email,
                Parroquia_parroquiaID=int(parroquia_id) if parroquia_id else None,
                Rol_rolId=int(rol_id) if rol_id else None
            )
            session.add(u)
            session.commit()
            flash('Usuario creado', 'success')
            return redirect(url_for('lista_usuarios'))
        except Exception as e:
            session.rollback()
            flash(str(e), 'danger')
        finally:
            session.close()

    return render_template('usuario_form.html', u=None)
@app.route('/usuario/editar/<int:id>', methods=['GET', 'POST'])
def editar_usuario(id):
    session = Session()
    try:
        u = session.query(Usuario).get(id)
        if not u:
            flash('Usuario no encontrado', 'warning')
            return redirect(url_for('lista_usuarios'))

        if request.method == 'POST':
            u.nombreUsu = request.form.get('nombre')
            u.apellidoUsu = request.form.get('apellido')
            u.emailUsu = request.form.get('email')
            u.Parroquia_parroquiaID = int(request.form.get('parroquia_id'))
            u.Rol_rolId = int(request.form.get('rol_id'))

            session.commit()
            flash('Usuario actualizado', 'success')
            return redirect(url_for('lista_usuarios'))

        return render_template('usuario_form.html', u=u)

    except Exception as e:
        session.rollback()
        flash(str(e), 'danger')
    finally:
        session.close()
@app.route('/usuario/eliminar/<int:id>', methods=['POST'])
def eliminar_usuario(id):
    session = Session()
    try:
        u = session.query(Usuario).get(id)
        if u:
            session.delete(u)
            session.commit()
            flash('Usuario eliminado', 'success')
    except Exception as e:
        session.rollback()
        flash(str(e), 'danger')
    finally:
        session.close()

    return redirect(url_for('lista_usuarios'))

# =========================
# Rol
# =========================
@app.route('/rol')
def lista_roles():
    session = Session()
    try:
        rows = session.query(Rol).order_by(Rol.nombreRol).all()
        return render_template('rol_list.html', roles=rows)
    finally:
        session.close()
@app.route('/rol/nuevo', methods=['GET', 'POST'])
def nuevo_rol():
    if request.method == 'POST':
        nombre = request.form.get('nombre')

        if not nombre:
            flash('Nombre obligatorio', 'warning')
            return redirect(url_for('nuevo_rol'))

        new_id = get_next_val('dbo.seq_Rol')

        session = Session()
        try:
            r = Rol(
                rolId=new_id,
                nombreRol=nombre
            )
            session.add(r)
            session.commit()
            flash('Rol creado', 'success')
            return redirect(url_for('lista_roles'))
        except Exception as e:
            session.rollback()
            flash(str(e), 'danger')
        finally:
            session.close()

    return render_template('rol_form.html', r=None)
@app.route('/rol/editar/<int:id>', methods=['GET', 'POST'])
def editar_rol(id):
    session = Session()
    try:
        r = session.query(Rol).get(id)
        if not r:
            flash('Rol no encontrado', 'warning')
            return redirect(url_for('lista_roles'))

        if request.method == 'POST':
            r.nombreRol = request.form.get('nombre')
            session.commit()
            flash('Rol actualizado', 'success')
            return redirect(url_for('lista_roles'))

        return render_template('rol_form.html', r=r)

    except Exception as e:
        session.rollback()
        flash(str(e), 'danger')
    finally:
        session.close()
@app.route('/rol/eliminar/<int:id>', methods=['POST'])
def eliminar_rol(id):
    session = Session()
    try:
        r = session.query(Rol).get(id)
        if r:
            session.delete(r)
            session.commit()
            flash('Rol eliminado', 'success')
    except Exception as e:
        session.rollback()
        flash('No se puede eliminar: el rol está en uso', 'danger')
    finally:
        session.close()

    return redirect(url_for('lista_roles'))

# =========================
# Inscripcion
# =========================
@app.route('/inscripcion')
def lista_inscripciones():
    session = Session()
    try:
        data = session.query(
            Inscripcion,
            Catequizando,
            Parroquia,
            Nivel,
            Catequista
        ).join(
            Catequizando,
            Catequizando.catequizandoId == Inscripcion.Catequizando_catequizandoId
        ).join(
            Parroquia,
            Parroquia.parroquiaID == Inscripcion.Parroquia_parroquiaID
        ).join(
            Nivel,
            Nivel.nivelId == Inscripcion.Nivel_nivelId
        ).join(
            Catequista,
            Catequista.catequistaId == Inscripcion.Catequista_catequistaId
        ).all()

        return render_template('inscripcion_list.html', data=data)
    finally:
        session.close()
@app.route('/inscripcion/nuevo', methods=['GET', 'POST'])
def nueva_inscripcion():
    session = Session()
    try:
        catequizandos = session.query(Catequizando).all()
        parroquias = session.query(Parroquia).all()
        niveles = session.query(Nivel).all()
        catequistas = session.query(Catequista).all()

        if request.method == 'POST':
            new_id = get_next_val('dbo.seq_Inscripcion')

            ins = Inscripcion(
                inscripcionId=new_id,
                cicloInicio=datetime.fromisoformat(request.form.get('cicloInicio')),
                cicloFin=datetime.fromisoformat(request.form.get('cicloFin')),
                fechaInscripcion=request.form.get('fechaInscripcion'),
                certificadoGenerado=True if request.form.get('certificado') == 'on' else False,
                Catequizando_catequizandoId=request.form.get('catequizando'),
                Parroquia_parroquiaID=request.form.get('parroquia'),
                Nivel_nivelId=request.form.get('nivel'),
                Catequista_catequistaId=request.form.get('catequista')
            )

            session.add(ins)
            session.commit()

            flash('Inscripción creada correctamente', 'success')
            return redirect(url_for('lista_inscripciones'))

        return render_template(
            'inscripcion_form.html',
            ins=None,
            catequizandos=catequizandos,
            parroquias=parroquias,
            niveles=niveles,
            catequistas=catequistas
        )

    except Exception as e:
        session.rollback()
        flash(str(e), 'danger')
        return redirect(url_for('lista_inscripciones'))

    finally:
        session.close()

@app.route('/inscripcion/editar/<int:id>', methods=['GET', 'POST'])
def editar_inscripcion(id):
    session = Session()

    ins = session.query(Inscripcion).get(id)

    catequizandos = session.query(Catequizando).all()
    parroquias = session.query(Parroquia).all()
    niveles = session.query(Nivel).all()
    catequistas = session.query(Catequista).all()

    if request.method == 'POST':
        ins.cicloInicio = request.form.get('cicloInicio')
        ins.cicloFin = request.form.get('cicloFin')
        ins.fechaInscripcion = request.form.get('fechaInscripcion')
        ins.certificadoGenerado = True if request.form.get('certificado') == 'on' else False
        ins.Catequizando_catequizandoId = request.form.get('catequizando')
        ins.Parroquia_parroquiaID = request.form.get('parroquia')
        ins.Nivel_nivelId = request.form.get('nivel')
        ins.Catequista_catequistaId = request.form.get('catequista')

        try:
            session.commit()
            flash('Inscripción actualizada', 'success')
            return redirect(url_for('lista_inscripciones'))
        except Exception as e:
            session.rollback()
            flash(str(e), 'danger')
        finally:
            session.close()

    return render_template(
        'inscripcion_form.html',
        ins=ins,
        catequizandos=catequizandos,
        parroquias=parroquias,
        niveles=niveles,
        catequistas=catequistas
    )
@app.route('/inscripcion/eliminar/<int:id>', methods=['POST'])
def eliminar_inscripcion(id):
    session = Session()
    try:
        ins = session.query(Inscripcion).get(id)
        session.delete(ins)
        session.commit()
        flash('Inscripción eliminada', 'success')
    except Exception as e:
        session.rollback()
        flash(str(e), 'danger')
    finally:
        session.close()

    return redirect(url_for('lista_inscripciones'))

# =========================
# ASISTENCIA
# =========================
@app.route('/asistencia')
def lista_asistencias():
    session = Session()
    try:
        data = session.query(
            Asistencia,
            Inscripcion,
            Catequizando
        ).join(
            Inscripcion,
            Inscripcion.inscripcionId == Asistencia.Inscripcion_inscripcionId
        ).join(
            Catequizando,
            Catequizando.catequizandoId == Inscripcion.Catequizando_catequizandoId
        ).order_by(Asistencia.fecha.desc()).all()

        return render_template('asistencia_list.html', data=data)
    finally:
        session.close()
@app.route('/asistencia/nuevo', methods=['GET', 'POST'])
def nueva_asistencia():
    session = Session()
    try:
        inscripciones = session.query(
            Inscripcion,
            Catequizando
        ).join(
            Catequizando,
            Catequizando.catequizandoId == Inscripcion.Catequizando_catequizandoId
        ).all()

        if request.method == 'POST':
            new_id = get_next_val('dbo.seq_Asistencia')

            a = Asistencia(
                asistenciaId=new_id,
                fecha=datetime.fromisoformat(request.form.get('fecha')).date(),
                estado=request.form.get('estado'),
                observacion=request.form.get('observacion'),
                Inscripcion_inscripcionId=request.form.get('inscripcion')
            )

            session.add(a)
            session.commit()
            flash('Asistencia registrada', 'success')
            return redirect(url_for('lista_asistencias'))

        return render_template(
            'asistencia_form.html',
            a=None,
            inscripciones=inscripciones
        )
    except Exception as e:
        session.rollback()
        flash(str(e), 'danger')
        return redirect(url_for('lista_asistencias'))
    finally:
        session.close()
@app.route('/asistencia/editar/<int:id>', methods=['GET', 'POST'])
def editar_asistencia(id):
    session = Session()
    try:
        a = session.query(Asistencia).get(id)

        inscripciones = session.query(
            Inscripcion,
            Catequizando
        ).join(
            Catequizando,
            Catequizando.catequizandoId == Inscripcion.Catequizando_catequizandoId
        ).all()

        if request.method == 'POST':
            a.fecha = datetime.fromisoformat(request.form.get('fecha')).date()
            a.estado = request.form.get('estado')
            a.observacion = request.form.get('observacion')
            a.Inscripcion_inscripcionId = request.form.get('inscripcion')

            session.commit()
            flash('Asistencia actualizada', 'success')
            return redirect(url_for('lista_asistencias'))

        return render_template(
            'asistencia_form.html',
            a=a,
            inscripciones=inscripciones
        )
    except Exception as e:
        session.rollback()
        flash(str(e), 'danger')
        return redirect(url_for('lista_asistencias'))
    finally:
        session.close()
@app.route('/asistencia/eliminar/<int:id>', methods=['POST'])
def eliminar_asistencia(id):
    session = Session()
    try:
        a = session.query(Asistencia).get(id)
        session.delete(a)
        session.commit()
        flash('Asistencia eliminada', 'success')
    except Exception as e:
        session.rollback()
        flash(str(e), 'danger')
    finally:
        session.close()

    return redirect(url_for('lista_asistencias'))

# =========================
# Certificado
# =========================
@app.route('/certificado')
def lista_certificados():
    session = Session()
    try:
        data = session.query(
            Certificado,
            Inscripcion,
            Catequizando
        ).join(
            Inscripcion,
            Inscripcion.inscripcionId == Certificado.Inscripcion_inscripcionId
        ).join(
            Catequizando,
            Catequizando.catequizandoId == Inscripcion.Catequizando_catequizandoId
        ).order_by(Certificado.fechaEmision.desc()).all()

        return render_template('certificado_list.html', data=data)
    finally:
        session.close()
@app.route('/certificado/nuevo', methods=['GET', 'POST'])
def nuevo_certificado():
    session = Session()
    try:
        inscripciones = session.query(
            Inscripcion,
            Catequizando
        ).join(
            Catequizando,
            Catequizando.catequizandoId == Inscripcion.Catequizando_catequizandoId
        ).all()

        if request.method == 'POST':
            new_id = get_next_val('dbo.seq_Certificado')

            c = Certificado(
                certificadoId=new_id,
                fechaEmision=datetime.fromisoformat(request.form.get('fechaEmision')).date(),
                numeroCertificado=request.form.get('numeroCertificado'),
                Inscripcion_inscripcionId=request.form.get('inscripcion')
            )

            session.add(c)
            session.commit()
            flash('Certificado creado', 'success')
            return redirect(url_for('lista_certificados'))

        return render_template(
            'certificado_form.html',
            c=None,
            inscripciones=inscripciones
        )
    except Exception as e:
        session.rollback()
        flash(str(e), 'danger')
        return redirect(url_for('lista_certificados'))
    finally:
        session.close()
@app.route('/certificado/editar/<int:id>', methods=['GET', 'POST'])
def editar_certificado(id):
    session = Session()
    try:
        c = session.query(Certificado).get(id)

        inscripciones = session.query(
            Inscripcion,
            Catequizando
        ).join(
            Catequizando,
            Catequizando.catequizandoId == Inscripcion.Catequizando_catequizandoId
        ).all()

        if request.method == 'POST':
            c.fechaEmision = datetime.fromisoformat(request.form.get('fechaEmision')).date()
            c.numeroCertificado = request.form.get('numeroCertificado')
            c.Inscripcion_inscripcionId = request.form.get('inscripcion')

            session.commit()
            flash('Certificado actualizado', 'success')
            return redirect(url_for('lista_certificados'))

        return render_template(
            'certificado_form.html',
            c=c,
            inscripciones=inscripciones
        )
    except Exception as e:
        session.rollback()
        flash(str(e), 'danger')
        return redirect(url_for('lista_certificados'))
    finally:
        session.close()
@app.route('/certificado/eliminar/<int:id>', methods=['POST'])
def eliminar_certificado(id):
    session = Session()
    try:
        c = session.query(Certificado).get(id)
        session.delete(c)
        session.commit()
        flash('Certificado eliminado', 'success')
    except Exception as e:
        session.rollback()
        flash(str(e), 'danger')
    finally:
        session.close()

    return redirect(url_for('lista_certificados'))
# =========================
# Sacramento
# =========================
@app.route('/sacramento')
def lista_sacramentos():
    session = Session()
    try:
        data = session.query(
            Sacramento,
            Catequizando
        ).join(
            Catequizando,
            Catequizando.catequizandoId == Sacramento.Catequizando_catequizandoId
        ).order_by(Sacramento.fechaSacramento.desc()).all()

        return render_template('sacramento_list.html', data=data)
    finally:
        session.close()
@app.route('/sacramento/nuevo', methods=['GET', 'POST'])
def nuevo_sacramento():
    session = Session()
    try:
        catequizandos = session.query(Catequizando).all()

        if request.method == 'POST':
            new_id = get_next_val('dbo.seq_Sacramento')

            s = Sacramento(
                sacramentoId=new_id,
                tipo=request.form.get('tipo'),
                fechaSacramento=datetime.fromisoformat(request.form.get('fechaSacramento')).date(),
                lugarSacramento=request.form.get('lugarSacramento'),
                padrinos=request.form.get('padrinos'),
                Catequizando_catequizandoId=request.form.get('catequizando')
            )

            session.add(s)
            session.commit()
            flash('Sacramento registrado', 'success')
            return redirect(url_for('lista_sacramentos'))

        return render_template(
            'sacramento_form.html',
            s=None,
            catequizandos=catequizandos
        )
    except Exception as e:
        session.rollback()
        flash(str(e), 'danger')
        return redirect(url_for('lista_sacramentos'))
    finally:
        session.close()
@app.route('/sacramento/editar/<int:id>', methods=['GET', 'POST'])
def editar_sacramento(id):
    session = Session()
    try:
        s = session.query(Sacramento).get(id)
        catequizandos = session.query(Catequizando).all()

        if request.method == 'POST':
            s.tipo = request.form.get('tipo')
            s.fechaSacramento = datetime.fromisoformat(request.form.get('fechaSacramento')).date()
            s.lugarSacramento = request.form.get('lugarSacramento')
            s.padrinos = request.form.get('padrinos')
            s.Catequizando_catequizandoId = request.form.get('catequizando')

            session.commit()
            flash('Sacramento actualizado', 'success')
            return redirect(url_for('lista_sacramentos'))

        return render_template(
            'sacramento_form.html',
            s=s,
            catequizandos=catequizandos
        )
    except Exception as e:
        session.rollback()
        flash(str(e), 'danger')
        return redirect(url_for('lista_sacramentos'))
    finally:
        session.close()
@app.route('/sacramento/eliminar/<int:id>', methods=['POST'])
def eliminar_sacramento(id):
    session = Session()
    try:
        s = session.query(Sacramento).get(id)
        session.delete(s)
        session.commit()
        flash('Sacramento eliminado', 'success')
    except Exception as e:
        session.rollback()
        flash(str(e), 'danger')
    finally:
        session.close()

    return redirect(url_for('lista_sacramentos'))
# =========================
# EVALUACION
# =========================
@app.route('/evaluacion')
def lista_evaluaciones():
    session = Session()
    try:
        data = session.query(
            Evaluacion,
            Inscripcion,
            Catequizando
        ).join(
            Inscripcion,
            Inscripcion.inscripcionId == Evaluacion.Inscripcion_inscripcionId
        ).join(
            Catequizando,
            Catequizando.catequizandoId == Inscripcion.Catequizando_catequizandoId
        ).order_by(Evaluacion.fechaEvaluacion.desc()).all()

        return render_template('evaluacion_list.html', data=data)
    finally:
        session.close()
@app.route('/evaluacion/nuevo', methods=['GET', 'POST'])
def nueva_evaluacion():
    session = Session()
    try:
        inscripciones = session.query(
            Inscripcion,
            Catequizando
        ).join(
            Catequizando,
            Catequizando.catequizandoId == Inscripcion.Catequizando_catequizandoId
        ).all()

        if request.method == 'POST':
            new_id = get_next_val('dbo.seq_Evaluacion')

            e = Evaluacion(
                evaluacionId=new_id,
                fechaEvaluacion=datetime.fromisoformat(request.form.get('fechaEvaluacion')).date(),
                notaEvaluacion=float(request.form.get('notaEvaluacion')),
                estadoEvaluacion=request.form.get('estadoEvaluacion'),
                observacionEvaluacion=request.form.get('observacionEvaluacion'),
                Inscripcion_inscripcionId=request.form.get('inscripcion')
            )

            session.add(e)
            session.commit()
            flash('Evaluación registrada', 'success')
            return redirect(url_for('lista_evaluaciones'))

        return render_template(
            'evaluacion_form.html',
            e=None,
            inscripciones=inscripciones
        )
    except Exception as ex:
        session.rollback()
        flash(str(ex), 'danger')
        return redirect(url_for('lista_evaluaciones'))
    finally:
        session.close()
@app.route('/evaluacion/editar/<int:id>', methods=['GET', 'POST'])
def editar_evaluacion(id):
    session = Session()
    try:
        e = session.query(Evaluacion).get(id)
        inscripciones = session.query(
            Inscripcion,
            Catequizando
        ).join(
            Catequizando,
            Catequizando.catequizandoId == Inscripcion.Catequizando_catequizandoId
        ).all()

        if request.method == 'POST':
            e.fechaEvaluacion = datetime.fromisoformat(request.form.get('fechaEvaluacion')).date()
            e.notaEvaluacion = float(request.form.get('notaEvaluacion'))
            e.estadoEvaluacion = request.form.get('estadoEvaluacion')
            e.observacionEvaluacion = request.form.get('observacionEvaluacion')
            e.Inscripcion_inscripcionId = request.form.get('inscripcion')

            session.commit()
            flash('Evaluación actualizada', 'success')
            return redirect(url_for('lista_evaluaciones'))

        return render_template(
            'evaluacion_form.html',
            e=e,
            inscripciones=inscripciones
        )
    except Exception as ex:
        session.rollback()
        flash(str(ex), 'danger')
        return redirect(url_for('lista_evaluaciones'))
    finally:
        session.close()
@app.route('/evaluacion/eliminar/<int:id>', methods=['POST'])
def eliminar_evaluacion(id):
    session = Session()
    try:
        e = session.query(Evaluacion).get(id)
        session.delete(e)
        session.commit()
        flash('Evaluación eliminada', 'success')
    except Exception as ex:
        session.rollback()
        flash(str(ex), 'danger')
    finally:
        session.close()

    return redirect(url_for('lista_evaluaciones'))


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
