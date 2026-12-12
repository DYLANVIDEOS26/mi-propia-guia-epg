from django.db import models


class CanalEPG(models.Model):
    PLATAFORMA_CHOICES = [
        ("dtv", "DirecTV"),
        ("mvstr", "Movistar"),
        ("clarovideo", "Claro video"),
        ("pluto", "Pluto TV"),
        ("plex", "Plex"),
        ("otro", "GatoTV / mi.tv / TCC"),
    ]

    plataforma = models.CharField(max_length=20, choices=PLATAFORMA_CHOICES)
    pais = models.CharField(max_length=10, blank=True, help_text="Ej: pe, co, ar, ec, cl, uy")
    numero = models.CharField(max_length=20, blank=True, help_text="Número de canal si aplica")
    external_id = models.CharField(
        max_length=200,
        blank=True,
        help_text="Ej: 5dcb62e63d4d8f0009f36881 (Pluto) o ID de Plex",
    )
    xml_id_override = models.CharField(
        max_length=220,
        blank=True,
        help_text="Opcional: fuerza un ID exacto en el XML",
    )
    nombre = models.CharField(max_length=150)
    logo_url = models.URLField(blank=True)
    activo = models.BooleanField(default=True)

    def get_xml_id(self) -> str:
        if self.xml_id_override:
            return self.xml_id_override.strip()
        if self.plataforma in ("dtv", "mvstr", "clarovideo") and self.numero and self.pais:
            return f"{self.numero.strip()}{self.plataforma}.{self.pais.strip().lower()}"
        return self.external_id.strip() or f"{self.id}epg"

    def __str__(self):
        return f"{self.nombre} ({self.get_xml_id()})"
