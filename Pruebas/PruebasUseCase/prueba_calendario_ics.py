from datetime import date, datetime
from types import SimpleNamespace

from Servidor.Dominio.DominioServices.calendario_ics import citas_de_simbolos, texto_ics


def _simbolo(**datos):
    base = {
        "tipo": "estrella",
        "codigo": "42300",
        "nombre": "Auditoría",
        "fecha": "2026-01-15",
        "hora": "09:00",
        "lugar": "Aula 1",
        "evento_id": None,
    }
    base.update(datos)
    return SimpleNamespace(**base)


def prueba_solo_entran_examenes_y_entregas_de_la_matricula():
    simbolos = [
        _simbolo(),
        _simbolo(tipo="punto", codigo="42304", nombre="Procesos", hora="23:59", lugar=None),
        _simbolo(tipo="festivo", codigo="42300", nombre="Puente"),
        _simbolo(codigo="99999", nombre="Otra"),
    ]
    citas = citas_de_simbolos(simbolos, {"42300", "42304"})
    assert [cita.codigo for cita in citas] == ["42300", "42304"]
    assert citas_de_simbolos(simbolos, {"11111"}) == []


def prueba_la_hora_de_madrid_queda_en_utc_y_el_dia_completo_no_lleva_hora():
    citas = citas_de_simbolos(
        [
            _simbolo(),
            _simbolo(codigo="42301", fecha="2026-06-15", hora="09:00"),
            _simbolo(tipo="punto", codigo="42304", fecha="2026-06-02", hora="00:00", lugar=None),
        ],
        {"42300", "42301", "42304"},
    )
    texto = texto_ics(citas, datetime(2026, 12, 2, 16, 0))
    assert "DTSTART:20260115T080000Z" in texto
    assert "DTEND:20260115T100000Z" in texto
    assert "DTSTART:20260615T070000Z" in texto
    assert "DTSTART;VALUE=DATE:20260602" in texto
    assert "DTEND;VALUE=DATE:20260603" in texto
    assert "TZID" not in texto


def prueba_el_identificador_es_estable_y_el_texto_se_escapa():
    simbolo = _simbolo(nombre="A, B;\nC", lugar="Sala\\1", evento_id=None)
    citas = citas_de_simbolos([simbolo], {"42300"})
    texto = texto_ics(citas, datetime(2026, 12, 2, 16, 0, tzinfo=None))
    assert "UID:2026-01-15|42300|examen|09:00@agenda" in texto
    assert "SUMMARY:Examen: A\\, B\\;\\nC" in texto
    assert "LOCATION:Sala\\\\1" in texto
    assert "contrasena" not in texto.lower()
    assert date(2026, 1, 15).isoformat() in citas[0].identidad
