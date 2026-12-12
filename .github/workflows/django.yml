import datetime
import json
import os
import xml.etree.ElementTree as ET
from xml.dom import minidom
import requests

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
}


def fmt_xmltv_dt(dt: datetime.datetime) -> str:
    return dt.astimezone(datetime.timezone.utc).strftime("%Y%m%d%H%M%S +0000")


def agregar_canal(tv_root: ET.Element, channel_id: str, nombre: str, logo: str = ""):
    if tv_root.find(f"./channel[@id='{channel_id}']") is not None:
        return
    ch = ET.SubElement(tv_root, "channel", id=channel_id)
    dn = ET.SubElement(ch, "display-name")
    dn.text = nombre
    if logo:
        ET.SubElement(ch, "icon", src=logo)


def agregar_programa(
    tv_root: ET.Element,
    vistos: set,
    channel_id: str,
    inicio: datetime.datetime,
    fin: datetime.datetime,
    titulo: str,
    descripcion: str = "",
    categoria: str = "",
    imagen: str = "",
):
    if fin <= inicio or not titulo:
        return
    clave = (channel_id, inicio.isoformat(), titulo.strip())
    if clave in vistos:
        return
    vistos.add(clave)

    prog = ET.SubElement(
        tv_root,
        "programme",
        start=fmt_xmltv_dt(inicio),
        stop=fmt_xmltv_dt(fin),
        channel=channel_id,
    )
    t_el = ET.SubElement(prog, "title")
    t_el.text = titulo.strip()

    if descripcion:
        d_el = ET.SubElement(prog, "desc")
        d_el.text = descripcion.strip()

    if categoria:
        c_el = ET.SubElement(prog, "category")
        c_el.text = categoria.strip()

    if imagen:
        ET.SubElement(prog, "icon", src=imagen.strip())


def fetch_pluto(tv_root: ET.Element, vistos: set, config_pluto: list, dias: int = 1):
    """Ejemplo usando la API de Pluto TV para extraer canales, logos y grilla."""
    ahora = datetime.datetime.now(datetime.timezone.utc).replace(minute=0, second=0, microsecond=0)
    fin_ventana = ahora + datetime.timedelta(days=dias)
    url = (
        f"https://api.pluto.tv/v2/channels?"
        f"start={ahora.strftime('%Y-%m-%dT%H:%M:%SZ')}&stop={fin_ventana.strftime('%Y-%m-%dT%H:%M:%SZ')}"
    )
    try:
        resp = requests.get(url, headers=HEADERS, timeout=25)
        resp.raise_for_status()
        canales = resp.json()
    except Exception as exc:
        print(f"[AVISO] Pluto TV no disponible o bloqueado: {exc}")
        return

    filtro_ids = {item["id"]: item for item in config_pluto} if config_pluto else {}

    for ch in canales:
        cid = ch.get("_id", "")
        if filtro_ids and cid not in filtro_ids:
            continue
        xml_id = filtro_ids[cid].get("alias_id", cid) if cid in filtro_ids else cid
        nombre = ch.get("name", "Canal Pluto")
        logo = (
            ch.get("colorLogoPNG", {}).get("path")
            or ch.get("logo", {}).get("path")
            or ""
        )
        agregar_canal(tv_root, xml_id, nombre, logo)

        for item in ch.get("timelines", []):
            try:
                t_ini = datetime.datetime.fromisoformat(item["start"].replace("Z", "+00:00"))
                t_fin = datetime.datetime.fromisoformat(item["stop"].replace("Z", "+00:00"))
            except Exception:
                continue

            ep = item.get("episode", {})
            serie = ep.get("series", {})
            titulo = item.get("title") or serie.get("name") or "Programa"
            desc = ep.get("description") or serie.get("description") or ""
            cat = serie.get("genre") or ep.get("genre") or ""
            img = (
                (ep.get("poster169", {}) or {}).get("path")
                or (serie.get("tile", {}) or {}).get("path")
                or logo
            )
            agregar_programa(tv_root, vistos, xml_id, t_ini, t_fin, titulo, desc, cat, img)


def main():
    config_path = "config/canales.json"
    cfg = {}
    if os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)

    tv_root = ET.Element(
        "tv",
        attrib={
            "generator-info-name": "EPG-Auto-GitHub",
            "source-info-name": "Multi-Source EPG",
        },
    )
    vistos = set()

    # Registrar canales configurados con su formato de ID solicitado
    for item in cfg.get("directv", []):
        cid = f"{item['numero']}dtv.{item['pais']}"
        agregar_canal(tv_root, cid, item.get("nombre", cid), item.get("logo", ""))

    for item in cfg.get("movistar", []):
        cid = f"{item['numero']}mvstr.{item['pais']}"
        agregar_canal(tv_root, cid, item.get("nombre", cid), item.get("logo", ""))

    for item in cfg.get("clarovideo", []):
        cid = f"{item['numero']}clarovideo.{item['pais']}"
        agregar_canal(tv_root, cid, item.get("nombre", cid), item.get("logo", ""))

    # Fuentes con grilla automática
    fetch_pluto(tv_root, vistos, cfg.get("pluto", []), dias=1)

    # Aquí puedes añadir funciones similares para:
    # fetch_plex(...), fetch_gatotv(...), fetch_mitv(...),
    # fetch_directv(...), fetch_movistar(...), fetch_clarovideo(...), fetch_tcc(...)

    os.makedirs("output", exist_ok=True)
    raw_xml = ET.tostring(tv_root, encoding="utf-8")
    pretty_xml = minidom.parseString(raw_xml).toprettyxml(indent="  ", encoding="utf-8")

    with open("output/programacion.xml", "wb") as out:
        out.write(pretty_xml)

    print("Generado output/programacion.xml correctamente.")


if __name__ == "__main__":
    main()
