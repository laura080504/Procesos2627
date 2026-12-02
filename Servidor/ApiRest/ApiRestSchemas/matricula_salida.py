from pydantic import BaseModel, ConfigDict

from Servidor.ApiRest.ApiRestSchemas.asignatura_salida import AsignaturaSalida
from Servidor.ApiRest.ApiRestSchemas.tutoria_personal_salida import TutoriaPersonalSalida
from Servidor.Dominio.DominioEnums.curso_asignatura import CursoAsignatura


class FranjaHorarioSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    codigo: str
    nombre: str
    nombre_ingles: str
    dia: int
    inicio: str
    fin: str
    tipo: str
    aula: str = ""
    grupo: str = ""
    cuatrimestre: int = 0


class TramoCursoSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    curso: CursoAsignatura
    cantidad: int
    porcentaje: int


class MatriculaSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    curso: CursoAsignatura | None
    tramos: list[TramoCursoSalida]
    asignaturas: list[AsignaturaSalida]
    creditos_aprobados: int
    creditos_convalidados: int
    media: float | None
    horario: list[FranjaHorarioSalida]
    intensificacion: str | None = None
    modo: str = "alumno"
    nombre_docente: str | None = None
    cuatrimestre_actual: int = 1
    inicio_segundo: str | None = None
    tutorias_personales: list[TutoriaPersonalSalida] = []
