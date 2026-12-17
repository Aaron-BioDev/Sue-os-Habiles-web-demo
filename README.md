<div align="center">

<img src="assets/readme-banner.svg" alt="Armonía y Serenidad Spa" width="100%">

<br/>
<br/>

# Armonía y Serenidad Spa

**Sitio web + panel interno para gestión de clientes, fichas y citas**

<br/>

![Estado](https://img.shields.io/badge/estado-activo-6F855E?style=for-the-badge&labelColor=EFE8DD)
![Frontend](https://img.shields.io/badge/frontend-HTML%20%7C%20CSS%20%7C%20JS-7A8C67?style=for-the-badge&labelColor=F6F1EA)
![Backend](https://img.shields.io/badge/backend-Flask-556B4A?style=for-the-badge&labelColor=EFE8DD)
![Python](https://img.shields.io/badge/python-3.x-8A9A78?style=for-the-badge&labelColor=F6F1EA)

</div>

<br/>

> Un espacio digital cálido y profesional para presentar el spa y administrar la operación diaria con una experiencia visual en tonos **verde olivo** y **beige**.

---

## 🌿 Vista general

Este proyecto incluye dos partes:

- **Landing page** (`index.html`) para mostrar servicios, ubicación, contacto, marcas y métodos de pago.
- **Panel interno** (Flask + SQLite) para registrar clientes, fichas clínicas, citas y exportar datos a CSV.

## ✨ Características

- Diseño elegante en paleta **olivo / beige** (modo claro y oscuro).
- Hero con video de fondo y contenido encuadrado en pantalla.
- Carrusel de marcas de cuidado de la piel (logos a color).
- Sección de contacto con formulario y métodos de pago (MXN, transferencia, tarjeta).
- Footer legal con **PROFECO**, términos y aviso de privacidad.
- Metadatos Open Graph/Twitter para vista previa al compartir enlaces.
- Gestión interna: clientes, perfil, citas y exportación CSV.

## 🎨 Paleta

| Color | Hex | Uso |
|---|---|---|
| Verde olivo | `#70845D` | Acentos y marca |
| Verde profundo | `#4F6540` | Botones / énfasis |
| Beige base | `#F6F1EA` | Fondo principal |
| Beige cálido | `#EFE8DD` | Secciones suaves |
| Texto principal | `#2E332A` | Lectura |

## 🗂️ Estructura

```text
.
├── index.html                 # Landing page
├── contact.php                # Endpoint de contacto (PHP)
├── app.py                     # Panel interno (Flask)
├── requirements.txt           # Dependencias Python
├── assets/
│   ├── css/styles.css         # Estilos
│   ├── js/app.js              # Interacciones (tema, menú, modal legal)
│   ├── logos/                 # Logos del spa y marcas
│   └── Video/                 # Video de fondo
└── templates/                 # Vistas del panel Flask
```

## 🚀 Inicio rápido

### 1) Landing page (estática)

Abre `index.html` en el navegador, o sirve la carpeta localmente:

```bash
python3 -m http.server 8000
```

Luego visita: `http://localhost:8000`

### 2) Panel interno (Flask)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

Panel disponible en: `http://127.0.0.1:5000`

## 🧾 Módulos del panel

- **Dashboard**: resumen de clientes y citas.
- **Clientes**: alta y perfil.
- **Citas**: registro y seguimiento.
- **Exportación**: descarga CSV.

## 📎 Notas

- El formulario de la landing apunta a `contact.php` (requiere entorno con PHP para envío real).
- Los metadatos de vista previa social usan la imagen configurada en `index.html` (`og:image`).
- Los textos legales incluidos son una base inicial y deben revisarse/ajustarse con datos fiscales y validación legal.

## 📍 Contacto

**Armonía y Serenidad Spa**  
Av. Mariano Otero, Zapopan, Jalisco  
`hola@armoniayserenidadspa.com`

---

<div align="center">

Hecho con tonos <b>olivo</b> y <b>beige</b> para una experiencia cálida y serena.

</div>
