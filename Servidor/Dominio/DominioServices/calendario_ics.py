from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone

def periodos_curso(hoy: date) -> list[tuple[int, int]]:
    anio = hoy.year if hoy.month >= 9 else hoy.year - 1
    mes = 9
    periodos: list[tuple[int, int]] = []
    for _ in range(11):
        periodos.append((anio, mes))
        mes += 1
        if mes > 12:
            mes = 1
            anio += 1
    return periodos

_TIPOS = {"estrella": "examen", "punto": "entrega"}


@dataclass(frozen=True)
class CitaCalendario:
    tipo: str
    codigo: str
    nombre: str
    fecha: date
    hora: str | None
    lugar: str | None
    identidad: str


def citas_de_simbolos(simbolos, codigos: set[str]) -> list[CitaCalendario]:
    citas: list[CitaCalendario] = []
    permitidos = {codigo for codigo in codigos if codigo}
    for simbolo in simbolos:
        tipo = _TIPOS.get(getattr(simbolo, "tipo", ""))
        codigo = getattr(simbolo, "codigo", "") or ""
        if tipo is None or codigo not in permitidos:
            continue
        fecha = _fecha(getattr(simbolo, "fecha", ""))
        if fecha is None:
            continue
        hora = (getattr(simbolo, "hora", "") or "").strip()
        identidad = getattr(simbolo, "evento_id", None) or f"{fecha.isoformat()}|{codigo}|{tipo}|{hora}"
        citas.append(
            CitaCalendario(
                tipo=tipo,
                codigo=codigo,
                nombre=getattr(simbolo, "nombre", "") or codigo,
                fecha=fecha,
                hora=hora,
                lugar=getattr(simbolo, "lugar", None),
                identidad=identidad,
            )
        )
    citas.sort(key=lambda cita: (cita.fecha, cita.hora or "", cita.codigo, cita.tipo))
    return citas


def texto_ics(citas: list[CitaCalendario], ahora: datetime) -> str:
    marca = _utc(ahora).strftime("%Y%m%dT%H%M%SZ")
    lineas = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Agenda ESIIAB//ES",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
    ]
    for cita in citas:
        lineas.extend(_evento(cita, marca))
    lineas.append("END:VCALENDAR")
    return "\r\n".join(lineas) + "\r\n"


def _evento(cita: CitaCalendario, marca: str) -> list[str]:
    titulo = "Examen" if cita.tipo == "examen" else "Entrega"
    lineas = [
        "BEGIN:VEVENT",
        f"UID:{_escapar(cita.identidad)}@agenda",
        f"DTSTAMP:{marca}",
    ]
    inicio = _hora(cita.hora)
    if inicio is None:
        fin = cita.fecha + timedelta(days=1)
        lineas.append(f"DTSTART;VALUE=DATE:{cita.fecha.strftime('%Y%m%d')}")
        lineas.append(f"DTEND;VALUE=DATE:{fin.strftime('%Y%m%d')}")
    else:
        momento = datetime.combine(cita.fecha, inicio)
        duracion = timedelta(hours=2 if cita.tipo == "examen" else 1)
        lineas.append(f"DTSTART:{_utc(momento).strftime('%Y%m%dT%H%M%SZ')}")
        lineas.append(f"DTEND:{_utc(momento + duracion).strftime('%Y%m%dT%H%M%SZ')}")
    lineas.append(f"SUMMARY:{_escapar(f'{titulo}: {cita.nombre}')}")
    if cita.lugar:
        lineas.append(f"LOCATION:{_escapar(cita.lugar)}")
    lineas.append("END:VEVENT")
    return lineas


def _fecha(valor) -> date | None:
    if isinstance(valor, date):
        return valor
    texto = str(valor or "")[:10]
    try:
        return date.fromisoformat(texto)
    except ValueError:
        return None


def _hora(valor: str | None) -> time | None:
    if not valor or valor == "00:00":
        return None
    partes = valor.split(":")
    if len(partes) < 2:
        return None
    try:
        return time(int(partes[0]), int(partes[1]))
    except ValueError:
        return None


def _utc(momento: datetime) -> datetime:
    if momento.tzinfo is not None:
        return momento.astimezone(timezone.utc).replace(tzinfo=None)
    return momento - timedelta(hours=2 if _horario_verano(momento) else 1)


def _horario_verano(momento: datetime) -> bool:
    inicio = datetime.combine(_ultimo_domingo(momento.year, 3), time(2, 0))
    fin = datetime.combine(_ultimo_domingo(momento.year, 10), time(3, 0))
    return inicio <= momento < fin


def _ultimo_domingo(anio: int, mes: int) -> date:
    if mes == 12:
        dia = date(anio + 1, 1, 1) - timedelta(days=1)
    else:
        dia = date(anio, mes + 1, 1) - timedelta(days=1)
    return dia - timedelta(days=(dia.weekday() + 1) % 7)


def _escapar(texto: str) -> str:
    return (
        str(texto)
        .replace("\\", "\\\\")
        .replace("\r\n", "\\n")
        .replace("\n", "\\n")
        .replace("\r", "")
        .replace(";", "\\;")
        .replace(",", "\\,")
    )
