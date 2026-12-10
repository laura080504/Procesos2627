from Servidor.Dominio.DominioEntities.tutoria_personal import TutoriaPersonal
from Servidor.Infraestructura.InfraestructuraRepositories.repositorio_tutorias_personales import (
    RepositorioTutoriasPersonales,
)
from Servidor.Infraestructura.base_datos_mongo import BaseDatosMongo


class RepositorioTutoriasPersonalesMongo(RepositorioTutoriasPersonales):
    def __init__(self, base_datos: BaseDatosMongo):
        self._coleccion = base_datos.coleccion("tutorias_personales")

    def de_alumno(self, email: str) -> list[TutoriaPersonal]:
        clave = email.strip().lower()
        return [
            self._desde_documento(documento)
            for documento in self._coleccion.find({"email_alumno": clave})
        ]

    def de_profesor(self, email: str) -> list[TutoriaPersonal]:
        clave = email.strip().lower()
        return [
            self._desde_documento(documento)
            for documento in self._coleccion.find({"email_profesor": clave})
        ]

    def obtener(self, tutoria_id: str) -> TutoriaPersonal | None:
        documento = self._coleccion.find_one({"_id": tutoria_id})
        if documento is None:
            return None
        return self._desde_documento(documento)

    def guardar(self, tutoria: TutoriaPersonal) -> TutoriaPersonal:
        con_id = tutoria.con_id()
        assert con_id.id is not None
        self._coleccion.replace_one({"_id": con_id.id}, self._documento(con_id), upsert=True)
        return con_id

    def eliminar(self, tutoria_id: str) -> bool:
        return self._coleccion.delete_one({"_id": tutoria_id}).deleted_count > 0

    def cambiar_email(self, email_actual: str, email_nuevo: str) -> None:
        actual = email_actual.strip().lower()
        nuevo = email_nuevo.strip().lower()
        self._coleccion.update_many({"email_alumno": actual}, {"$set": {"email_alumno": nuevo}})
        self._coleccion.update_many({"email_profesor": actual}, {"$set": {"email_profesor": nuevo}})

    def _documento(self, tutoria: TutoriaPersonal) -> dict:
        return {
            "_id": tutoria.id,
            "email_alumno": tutoria.email_alumno,
            "email_profesor": tutoria.email_profesor,
            "dia": tutoria.dia,
            "inicio": tutoria.inicio,
            "fin": tutoria.fin,
            "cuatrimestre": tutoria.cuatrimestre,
            "lugar": tutoria.lugar,
        }

    def _desde_documento(self, documento: dict) -> TutoriaPersonal:
        return TutoriaPersonal(
            email_alumno=documento["email_alumno"],
            email_profesor=documento["email_profesor"],
            dia=int(documento["dia"]),
            inicio=documento["inicio"],
            fin=documento["fin"],
            cuatrimestre=int(documento["cuatrimestre"]),
            lugar=documento.get("lugar") or "",
            id=documento["_id"],
        )
