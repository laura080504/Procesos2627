from Servidor.Dominio.DominioEntities.usuario import Usuario
from Servidor.Dominio.DominioEnums.rol import Rol
from Servidor.Dominio.DominioExceptions.estado_no_valido import EstadoNoValido
from Servidor.Dominio.DominioExceptions.permiso_insuficiente import PermisoInsuficiente
from Servidor.Dominio.DominioServices.horario_asignatura import FranjaHorario
from Servidor.Dominio.DominioUseCases.obtener_horario_alumno_use_case import ObtenerHorarioAlumnoUseCase
from Servidor.Dominio.DominioUseCases.tutoria_personal_use_case import (
    CrearTutoriaPersonalUseCase,
    EliminarTutoriaPersonalUseCase,
)
from Servidor.Infraestructura.InfraestructuraRepositories.repositorio_asignaturas_memoria import (
    RepositorioAsignaturasMemoria,
)
from Servidor.Infraestructura.InfraestructuraRepositories.repositorio_docencia_memoria import (
    RepositorioDocenciaMemoria,
)
from Servidor.Infraestructura.InfraestructuraRepositories.repositorio_matriculas_memoria import (
    RepositorioMatriculasMemoria,
)
from Servidor.Infraestructura.InfraestructuraRepositories.repositorio_tutorias_personales_memoria import (
    RepositorioTutoriasPersonalesMemoria,
)
import pytest


class _Agenda:
    def __init__(self, horario):
        self.horario = horario
        self.invalidaciones = 0

    def ejecutar(self, email, nombre=""):
        return self

    def invalidar_cache(self, email=None):
        self.invalidaciones += 1


def _escenario(repositorio_usuarios, horario):
    repositorio_usuarios.insertar(
        Usuario(email="profesor@ejemplo.com", nick="profesor", contrasena_hash="x", rol=Rol.PROFESOR)
    )
    repositorio_usuarios.insertar(Usuario(email="alumno@ejemplo.com", nick="alumno", contrasena_hash="x"))
    repositorio_usuarios.insertar(
        Usuario(email="ajeno@ejemplo.com", nick="ajeno", contrasena_hash="x", rol=Rol.PROFESOR)
    )
    docencia = RepositorioDocenciaMemoria()
    docencia.reemplazar("profesor@ejemplo.com", ["42330"])
    matriculas = RepositorioMatriculasMemoria()
    matriculas.reemplazar_alumno("alumno@ejemplo.com", ["42330"])
    agenda = _Agenda(horario)
    horario_alumno = ObtenerHorarioAlumnoUseCase(
        repositorio_usuarios,
        matriculas,
        docencia,
        RepositorioAsignaturasMemoria(),
        agenda,
    )
    tutorias = RepositorioTutoriasPersonalesMemoria()
    return agenda, tutorias, horario_alumno, matriculas


def _clase():
    return FranjaHorario("42330", "Procesos", "Processes", 0, "09:00", "11:00", "teoria", "A1", "A", 1)


def prueba_el_profesor_reserva_un_hueco_libre(repositorio_usuarios):
    agenda, tutorias, horario, _matriculas = _escenario(repositorio_usuarios, [_clase()])
    creada = CrearTutoriaPersonalUseCase(tutorias, horario, agenda).ejecutar(
        "profesor@ejemplo.com",
        Rol.PROFESOR,
        "alumno@ejemplo.com",
        0,
        "12:00",
        "13:00",
        1,
        "Despacho 2",
    )
    assert creada.id
    assert creada.lugar == "Despacho 2"
    assert agenda.invalidaciones == 1
    assert tutorias.de_alumno("alumno@ejemplo.com") == [creada]


def prueba_rechaza_una_tutoria_que_pisa_una_clase(repositorio_usuarios):
    agenda, tutorias, horario, _matriculas = _escenario(repositorio_usuarios, [_clase()])
    with pytest.raises(EstadoNoValido, match="clase del alumno"):
        CrearTutoriaPersonalUseCase(tutorias, horario, agenda).ejecutar(
            "profesor@ejemplo.com",
            Rol.PROFESOR,
            "alumno@ejemplo.com",
            0,
            "10:00",
            "11:30",
            1,
        )


def prueba_una_tutoria_seguida_no_cuenta_como_solape(repositorio_usuarios):
    agenda, tutorias, horario, _matriculas = _escenario(repositorio_usuarios, [_clase()])
    creada = CrearTutoriaPersonalUseCase(tutorias, horario, agenda).ejecutar(
        "profesor@ejemplo.com",
        Rol.PROFESOR,
        "alumno@ejemplo.com",
        0,
        "11:00",
        "12:00",
        1,
    )
    assert creada.inicio == "11:00"


def prueba_rechaza_una_segunda_tutoria_en_el_mismo_hueco(repositorio_usuarios):
    agenda, tutorias, horario, _matriculas = _escenario(repositorio_usuarios, [])
    CrearTutoriaPersonalUseCase(tutorias, horario, agenda).ejecutar(
        "profesor@ejemplo.com", Rol.PROFESOR, "alumno@ejemplo.com", 2, "16:00", "17:00", 1
    )
    agenda.horario = [
        FranjaHorario(
            "tutoria-personal:x",
            "Tutoría personal",
            "Personal tutorial",
            2,
            "16:00",
            "17:00",
            "tutoria_personal",
            "",
            "",
            1,
        )
    ]
    with pytest.raises(EstadoNoValido, match="otra tutoría personal"):
        CrearTutoriaPersonalUseCase(tutorias, horario, agenda).ejecutar(
            "profesor@ejemplo.com", Rol.PROFESOR, "alumno@ejemplo.com", 2, "16:30", "17:30", 1
        )


def prueba_rechaza_una_segunda_tutoria_del_profesor_con_otro_alumno(repositorio_usuarios):
    agenda, tutorias, horario, matriculas = _escenario(repositorio_usuarios, [])
    repositorio_usuarios.insertar(Usuario(email="otro@ejemplo.com", nick="otro", contrasena_hash="x"))
    matriculas.reemplazar_alumno("otro@ejemplo.com", ["42330"])
    crear = CrearTutoriaPersonalUseCase(tutorias, horario, agenda)
    crear.ejecutar(
        "profesor@ejemplo.com",
        Rol.PROFESOR,
        "alumno@ejemplo.com",
        1,
        "10:00",
        "11:00",
        1,
        "Despacho 2",
    )
    with pytest.raises(EstadoNoValido, match="otra tutoría tuya"):
        crear.ejecutar(
            "profesor@ejemplo.com",
            Rol.PROFESOR,
            "otro@ejemplo.com",
            1,
            "10:00",
            "11:00",
            1,
            "Despacho 2",
        )
    assert len(tutorias.de_profesor("profesor@ejemplo.com")) == 1
    otra = crear.ejecutar(
        "profesor@ejemplo.com",
        Rol.PROFESOR,
        "otro@ejemplo.com",
        1,
        "10:00",
        "11:00",
        2,
        "Despacho 2",
    )
    assert otra.cuatrimestre == 2


def prueba_un_profesor_que_no_lo_tiene_en_el_listado_no_puede(repositorio_usuarios):
    agenda, tutorias, horario, _matriculas = _escenario(repositorio_usuarios, [])
    with pytest.raises(PermisoInsuficiente):
        CrearTutoriaPersonalUseCase(tutorias, horario, agenda).ejecutar(
            "ajeno@ejemplo.com", Rol.PROFESOR, "alumno@ejemplo.com", 1, "12:00", "13:00", 1
        )


def prueba_el_profesor_quita_la_tutoria_que_creo(repositorio_usuarios):
    agenda, tutorias, horario, _matriculas = _escenario(repositorio_usuarios, [])
    crear = CrearTutoriaPersonalUseCase(tutorias, horario, agenda)
    creada = crear.ejecutar(
        "profesor@ejemplo.com", Rol.PROFESOR, "alumno@ejemplo.com", 3, "08:00", "09:00", 2
    )
    EliminarTutoriaPersonalUseCase(tutorias, horario, agenda).ejecutar(
        "profesor@ejemplo.com", Rol.PROFESOR, "alumno@ejemplo.com", creada.id
    )
    assert tutorias.de_alumno("alumno@ejemplo.com") == []
