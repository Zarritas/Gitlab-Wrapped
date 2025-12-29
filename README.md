# GitLab Wrapped 🎁

> Tu año en GitLab visualizado como nunca antes. Genera tu GitLab Wrapped personal o de equipo.

![GitLab Wrapped](https://img.shields.io/badge/GitLab-Wrapped-FC6D26?style=for-the-badge&logo=gitlab)

## ✨ Features

- **🧑 Modo Personal**: Cualquier usuario puede generar su Wrapped personal
- **👥 Modo Team**: Estadísticas de todo el equipo (con aliases para privacidad)
- **📊 Dashboard Interactivo**: Visualiza métricas detalladas con gráficos
- **🎬 Experiencia Wrapped**: Slides animados estilo Spotify Wrapped
- **🔒 Seguro**: Tu token nunca se guarda, solo se usa para la extracción
- **🚀 CI/CD Ready**: Pipeline de GitLab CI incluido

## 🚀 Quick Start

### Uso Personal (Web)

1. Abre `web/index.html` en tu navegador
2. Ingresa tu GitLab URL y Personal Access Token
3. ¡Disfruta tu Wrapped!

### Uso con Python (Local)

```bash
# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
export GITLAB_URL="https://gitlab.com"
export GITLAB_TOKEN="glpat-xxxxxxxxxxxx"
export RECAP_YEAR="2025"
export MODE="personal"  # o "team"

# Ejecutar pipeline completo
python src/extract/run.py
python src/transform/run.py
python src/metrics/run.py
python src/storytelling/run.py
```

### Uso con GitLab CI

1. Configura las variables en CI/CD Settings:
   - `GITLAB_URL`: URL de tu instancia de GitLab
   - `GITLAB_TOKEN`: Token con scope `read_api`
   - `RECAP_YEAR`: Año a analizar (default: 2025)
   - `MODE`: `personal` o `team`

2. Ejecuta el pipeline manualmente o configura un schedule anual

## 📁 Estructura

```
gitlab-wrapped/
├── data/                    # Datos extraídos (gitignored)
│   ├── raw/                 # JSON crudo de la API
│   ├── processed/           # Datos normalizados
│   └── metrics/             # Métricas calculadas
├── src/
│   ├── config.py            # Configuración central
│   ├── extract/             # Extracción de API
│   ├── transform/           # Normalización de datos
│   ├── metrics/             # Cálculo de métricas
│   └── storytelling/        # Generación de narrativa
├── web/
│   ├── index.html           # Landing page
│   ├── wrapped/             # Experiencia Wrapped
│   └── dashboard/           # Dashboard de métricas
├── .gitlab-ci.yml           # Pipeline CI/CD
└── requirements.txt         # Dependencias Python
```

## 🔑 Crear un Personal Access Token

1. Ve a tu GitLab → **Preferences** → **Access Tokens**
2. Clic en **Add new token**
3. Nombre: `GitLab Wrapped`
4. Expiration: 7 días es suficiente
5. Scopes: Marca solo `read_api`
6. Copia el token generado

> ⚠️ El token solo tiene permisos de lectura. No puede modificar nada.

## 📊 Métricas Calculadas

### Base
- Total de commits, líneas añadidas/eliminadas
- Merge Requests creados/merged
- Issues creadas/cerradas
- Pipelines ejecutados

### Avanzadas
- Actividad por día de la semana y hora
- Racha de commits más larga
- Tiempo promedio de review
- Proyectos más activos

### Achievements 🏆
- **Top Committer** - Más commits
- **Merge Hero** - Más MRs merged
- **Bug Slayer** - Más issues cerradas
- **Night Owl** - Commits nocturnos (22:00-06:00)
- **Friday Pusher** - Commits en viernes

## 🎨 Personalización

### Colores
Edita las variables CSS en `web/styles.css`:

```css
:root {
    --primary: #FC6D26;
    --secondary: #FCA326;
    --accent: #6B4FBB;
}
```

### Idioma
Los textos están en español por defecto. Edita `src/storytelling/generator.py` para cambiar el idioma.

## 🛡️ Privacidad

- **Modo Personal**: Tus datos nunca salen de tu navegador
- **Modo Team**: Los aliases (dev-xxxx) reemplazan nombres reales
- **Sin tracking**: No hay analytics ni datos enviados a terceros
- **Token seguro**: Se usa solo para la extracción y se descarta

## 📝 License

MIT License - Usa, modifica y comparte libremente.

---

Hecho con 💜 para desarrolladores
