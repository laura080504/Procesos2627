import re

from Servidor.Dominio.DominioEntities.tutoria_personal import TutoriaPersonal
from Servidor.Dominio.DominioEnums.rol import Rol
from Servidor.Dominio.DominioExceptions.estado_no_valido import EstadoNoValido
from Servidor.Dominio.DominioExceptions.permiso_insuficiente import PermisoInsuficiente
from Servidor.Dominio.DominioServices.horario_asignatura import FranjaHorario
from Servidor.Dominio.DominioUseCases.obtener_horario_alumno_use_case import ObtenerHorarioAlumnoUseCase
from Servidor.Dominio.DominioUseCases.obtener_matricula_use_case import ObtenerMatriculaUseCase
from Servidor.Infraestructura.InfraestructuraRepositories.repositorio_tutorias_personales import (
    RepositorioTutoriasPersonales,
)

_RE_HORA = re.compile(r"^([01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?$")
_MINUTO_INICIO = 8 * 60
_MINUTO_FIN = 20 * 60


class CrearTutoriaPersonalUseCase:
    """El profesor reserva un hueco semanal que no pisa las clases del alumno ni otra tutoría suya."""

    def __init__(
        self,
        repositorio_tutorias: RepositorioTutoriasPersonales,
        horario_alumno: ObtenerHorarioAlumnoUseCase,
        obtener_matricula: ObtenerMatriculaUseCase,
    ):
        self.repositorio_tutorias = repositorio_tutorias
        self.horario_alumno = horario_alumno
        self.obtener_matricula = obtener_matricula

    def ejecutar(
        self,
        email_profesor: str,
        rol: Rol,
        email_alumno: str,
        dia: int,
        inicio: str,
        fin: str,
        cuatrimestre: int,
        lugar: str = "",
    ) -> TutoriaPersonal:
        if rol != Rol.PROFESOR:
            raise PermisoInsuficiente()
        profesor = email_profesor.strip().lower()
        alumno = email_alumno.strip().lower()
        self.horario_alumno.ejecutar(profesor, rol, alumno)
        dia_valido, inicio_valido, fin_valido, cuatri, sitio = _datos_validos(
            dia, inicio, fin, cuatrimestre, lugar
        )
        agenda = self.obtener_matricula.ejecutar(alumno, "")
        _exigir_hueco_libre(
            agenda.horario,
            dia_valido,
            inicio_valido,
            fin_valido,
            cuatri,
        )
        _exigir_profesor_libre(
            self.repositorio_tutorias.de_profesor(profesor),
            dia_valido,
            inicio_valido,
            fin_valido,
            cuatri,
        )
        guardada = self.repositorio_tutorias.guardar(
            TutoriaPersonal(
                email_alumno=alumno,
                email_profesor=profesor,
                dia=dia_valido,
                inicio=inicio_valido,
                fin=fin_valido,
                cuatrimestre=cuatri,
                lugar=sitio,
            )
        )
        self.obtener_matricula.invalidar_cache(alumno)
        return guardada


class EliminarTutoriaPersonalUseCase:
    def __init__(
        self,
        repositorio_tutorias: RepositorioTutoriasPersonales,
        horario_alumno: ObtenerHorarioAlumnoUseCase,
        obtener_matricula: ObtenerMatriculaUseCase,
    ):
        self.repositorio_tutorias = repositorio_tutorias
        self.horario_alumno = horario_alumno
        self.obtener_matricula = obtener_matricula

    def ejecutar(self, email_profesor: str, rol: Rol, email_alumno: str, tutoria_id: str) -> None:
        if rol != Rol.PROFESOR:
            raise PermisoInsuficiente()
        alumno = email_alumno.strip().lower()
        self.horario_alumno.ejecutar(email_profesor, rol, alumno)
        tutoria = self.repositorio_tutorias.obtener(tutoria_id)
        if (
            tutoria is None
            or tutoria.email_alumno != alumno
            or tutoria.email_profesor != email_profesor.strip().lower()
        ):
            raise EstadoNoValido("No existe esa tutoría personal")
        self.repositorio_tutorias.eliminar(tutoria_id)
        self.obtener_matricula.invalidar_cache(alumno)


def _datos_validos(
    dia: int, inicio: str, fin: str, cuatrimestre: int, lugar: str
) -> tuple[int, str, str, int, str]:
    if dia not in range(5):
        raise EstadoNoValido("La tutoría tiene que ser de lunes a viernes")
    if cuatrimestre not in (1, 2):
        raise EstadoNoValido("El cuatrimestre de la tutoría no es válido")
    if not _RE_HORA.match(inicio or "") or not _RE_HORA.match(fin or ""):
        raise EstadoNoValido("La hora de la tutoría no es válida")
    minuto_inicio = _minutos(inicio)
    minuto_fin = _minutos(fin)
    if minuto_inicio >= minuto_fin:
        raise EstadoNoValido("La tutoría tiene que terminar después de empezar")
    if minuto_inicio < _MINUTO_INICIO or minuto_fin > _MINUTO_FIN:
        raise EstadoNoValido("La tutoría tiene que estar entre las 08:00 y las 20:00")
    sitio = (lugar or "").strip()
    if len(sitio) > 80:
        raise EstadoNoValido("El lugar de la tutoría es demasiado largo")
    return dia, inicio[:5], fin[:5], cuatrimestre, sitio


def _exigir_hueco_libre(
    horario: list[FranjaHorario],
    dia: int,
    inicio: str,
    fin: str,
    cuatrimestre: int,
) -> None:
    minuto_inicio = _minutos(inicio)
    minuto_fin = _minutos(fin)
    for franja in horario:
        if franja.dia != dia:
            continue
        if franja.cuatrimestre not in (0, cuatrimestre):
            continue
        if not _solapan(minuto_inicio, minuto_fin, _minutos(franja.inicio), _minutos(franja.fin)):
            continue
        if franja.tipo == "tutoria_personal":
            raise EstadoNoValido("Esa hora coincide con otra tutoría personal del alumno")
        raise EstadoNoValido("Esa hora coincide con una clase del alumno")


def _exigir_profesor_libre(
    tutorias: list[TutoriaPersonal],
    dia: int,
    inicio: str,
    fin: str,
    cuatrimestre: int,
) -> None:
    minuto_inicio = _minutos(inicio)
    minuto_fin = _minutos(fin)
    for tutoria in tutorias:
        if tutoria.dia != dia or tutoria.cuatrimestre != cuatrimestre:
            continue
        if _solapan(minuto_inicio, minuto_fin, _minutos(tutoria.inicio), _minutos(tutoria.fin)):
            raise EstadoNoValido("Esa hora coincide con otra tutoría tuya")


def _solapan(inicio_a: int, fin_a: int, inicio_b: int, fin_b: int) -> bool:
    return inicio_a < fin_b and inicio_b < fin_a


def _minutos(hora: str) -> int:
    horas, minutos = hora.split(":")
    return int(horas) * 60 + int(minutos)
