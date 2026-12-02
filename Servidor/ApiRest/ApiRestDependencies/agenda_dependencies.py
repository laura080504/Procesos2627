from fastapi import Depends

from Servidor.ApiRest.ApiRestDependencies.repositorio_dependencies import (
    obtener_cliente_horarios_esiiab,
    obtener_repositorio_asignaturas,
    obtener_repositorio_avisos_secretaria,
    obtener_repositorio_docencia,
    obtener_repositorio_eventos,
    obtener_repositorio_matriculas,
    obtener_repositorio_tutorias,
)
from Servidor.Dominio.DominioUseCases.crear_aviso_secretaria_use_case import CrearAvisoSecretariaUseCase
from Servidor.Dominio.DominioUseCases.eliminar_aviso_secretaria_use_case import EliminarAvisoSecretariaUseCase
from Servidor.Infraestructura.InfraestructuraRepositories.repositorio_avisos_secretaria import (
    RepositorioAvisosSecretaria,
)
from Servidor.Dominio.DominioUseCases.actualizar_evento_use_case import ActualizarEventoUseCase
from Servidor.Dominio.DominioUseCases.crear_evento_use_case import CrearEventoUseCase
from Servidor.Dominio.DominioUseCases.eliminar_evento_use_case import EliminarEventoUseCase
from Servidor.Dominio.DominioUseCases.guardar_expediente_use_case import GuardarExpedienteUseCase
from Servidor.Dominio.DominioUseCases.guardar_matricula_use_case import GuardarMatriculaUseCase
from Servidor.Dominio.DominioUseCases.listar_asignaturas_use_case import ListarAsignaturasUseCase
from Servidor.Dominio.DominioUseCases.listar_avisos_secretaria_use_case import ListarAvisosSecretariaUseCase
from Servidor.Dominio.DominioUseCases.obtener_destinatarios_aviso_use_case import (
    ObtenerDestinatariosAvisoUseCase,
)
from Servidor.Dominio.DominioUseCases.obtener_expediente_use_case import ObtenerExpedienteUseCase
from Servidor.Dominio.DominioUseCases.obtener_marcas_calendario_use_case import ObtenerMarcasCalendarioUseCase
from Servidor.Dominio.DominioUseCases.obtener_matricula_use_case import ObtenerMatriculaUseCase
from Servidor.Infraestructura.InfraestructuraRepositories.repositorio_asignaturas import RepositorioAsignaturas
from Servidor.Infraestructura.InfraestructuraRepositories.repositorio_docencia import RepositorioDocencia
from Servidor.Infraestructura.InfraestructuraRepositories.repositorio_eventos import RepositorioEventos
from Servidor.Infraestructura.InfraestructuraRepositories.repositorio_matriculas import RepositorioMatriculas

# Singletons: las cachés en proceso solo sirven si sobreviven entre peticiones.
_listar_asignaturas = ListarAsignaturasUseCase(obtener_repositorio_asignaturas())
_obtener_marcas = ObtenerMarcasCalendarioUseCase(
    obtener_repositorio_eventos(),
    obtener_repositorio_asignaturas(),
    obtener_cliente_horarios_esiiab(),
    obtener_repositorio_avisos_secretaria(),
)
_obtener_matricula = ObtenerMatriculaUseCase(
    obtener_repositorio_matriculas(),
    obtener_repositorio_asignaturas(),
    obtener_cliente_horarios_esiiab(),
    obtener_repositorio_docencia(),
    obtener_repositorio_tutorias(),
)
_guardar_matricula = GuardarMatriculaUseCase(
    obtener_repositorio_matriculas(),
    obtener_repositorio_asignaturas(),
    _obtener_matricula,
)
_obtener_expediente = ObtenerExpedienteUseCase(
    obtener_repositorio_matriculas(),
    obtener_repositorio_asignaturas(),
)
_guardar_expediente = GuardarExpedienteUseCase(
    obtener_repositorio_matriculas(),
    obtener_repositorio_asignaturas(),
    _obtener_expediente,
    _obtener_matricula.invalidar_cache,
)


def crear_listar_asignaturas_use_case() -> ListarAsignaturasUseCase:
    return _listar_asignaturas


def crear_obtener_marcas_calendario_use_case() -> ObtenerMarcasCalendarioUseCase:
    return _obtener_marcas


def crear_obtener_matricula_use_case() -> ObtenerMatriculaUseCase:
    return _obtener_matricula


def crear_guardar_matricula_use_case() -> GuardarMatriculaUseCase:
    return _guardar_matricula


def crear_obtener_expediente_use_case() -> ObtenerExpedienteUseCase:
    return _obtener_expediente


def crear_guardar_expediente_use_case() -> GuardarExpedienteUseCase:
    return _guardar_expediente


def crear_crear_evento_use_case(
    repositorio_eventos: RepositorioEventos = Depends(obtener_repositorio_eventos),
    repositorio_asignaturas: RepositorioAsignaturas = Depends(obtener_repositorio_asignaturas),
    repositorio_docencia: RepositorioDocencia = Depends(obtener_repositorio_docencia),
) -> CrearEventoUseCase:
    return CrearEventoUseCase(
        repositorio_eventos,
        repositorio_asignaturas,
        repositorio_docencia,
    )


def crear_actualizar_evento_use_case(
    repositorio_eventos: RepositorioEventos = Depends(obtener_repositorio_eventos),
    repositorio_asignaturas: RepositorioAsignaturas = Depends(obtener_repositorio_asignaturas),
    repositorio_docencia: RepositorioDocencia = Depends(obtener_repositorio_docencia),
) -> ActualizarEventoUseCase:
    return ActualizarEventoUseCase(
        repositorio_eventos,
        repositorio_asignaturas,
        repositorio_docencia,
    )


def crear_eliminar_evento_use_case(
    repositorio_eventos: RepositorioEventos = Depends(obtener_repositorio_eventos),
    repositorio_docencia: RepositorioDocencia = Depends(obtener_repositorio_docencia),
) -> EliminarEventoUseCase:
    return EliminarEventoUseCase(repositorio_eventos, repositorio_docencia)


def crear_obtener_destinatarios_aviso_use_case(
    repositorio_matriculas: RepositorioMatriculas = Depends(obtener_repositorio_matriculas),
) -> ObtenerDestinatariosAvisoUseCase:
    return ObtenerDestinatariosAvisoUseCase(repositorio_matriculas)


def crear_listar_avisos_secretaria_use_case(
    repositorio: RepositorioAvisosSecretaria = Depends(obtener_repositorio_avisos_secretaria),
) -> ListarAvisosSecretariaUseCase:
    return ListarAvisosSecretariaUseCase(repositorio)


def crear_crear_aviso_secretaria_use_case(
    repositorio: RepositorioAvisosSecretaria = Depends(obtener_repositorio_avisos_secretaria),
) -> CrearAvisoSecretariaUseCase:
    return CrearAvisoSecretariaUseCase(repositorio)


def crear_eliminar_aviso_secretaria_use_case(
    repositorio: RepositorioAvisosSecretaria = Depends(obtener_repositorio_avisos_secretaria),
) -> EliminarAvisoSecretariaUseCase:
    return EliminarAvisoSecretariaUseCase(repositorio)


def invalidar_cache_marcas() -> None:
    _obtener_marcas.invalidar_cache()
