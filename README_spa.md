<!-- =============================================================================
URTC-UPDATER
Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/URTC_UPDATER_BANNER.svg" alt="URTC-UPDATER banner" width="100%">
</p>

# 🛠️ URTC-UPDATER

<p align="center"><a href="README.md">🇺🇸 English</a> | 🇪🇸 <b>Español</b> | <a href="README_fra.md">🇫🇷 Français</a> | <a href="README_ita.md">🇮🇹 Italiano</a> | <a href="README_deu.md">🇩🇪 Deutsch</a> | <a href="README_zho.md">🇨🇳 简体中文</a> | <a href="README_jpn.md">🇯🇵 日本語</a> | <a href="README_por.md">🇵🇹 Português</a></p>

### 📦 Detecta, instala y actualiza a mano todo el ecosistema URTC

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Language-Python%203.10%2B-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/Core-stdlib%20only-brightgreen.svg" alt="stdlib-only CLI core">
  <img src="https://img.shields.io/badge/Desktop-PySide6%20%7C%20Qt%20Quick-367BF5.svg" alt="PySide6 Qt Quick desktop GUI">
</p>

> **Modo visual de escritorio:** la interfaz de escritorio por defecto usa
> **Qt Quick / QML** mediante el entorno de ejecución gráfico opcional `PySide6`. El núcleo del
> updater y el modo `--cli` siguen siendo solo biblioteca estándar para una máquina sin pantalla.
>
> **Inicio en Windows y evidencia de actualización:** abre `run-gui.vbs` (o usa
> `run.bat` sin argumentos) para el cliente gráfico sin consola. El panel de
> actualización muestra puntos de control reales de precomprobación, origen,
> manifiesto, build-test y finalización con evidencia capturada; `run.bat --cli ...`
> conserva la terminal para diagnósticos.
> Instalar solo se activa si falta la copia local y Actualizar solo si GitHub es
> superior. Durante una acción aprobada, los puntos de control sustituyen los
> controles del proyecto seleccionado; otra selección los restaura.
> **Instalar todos los faltantes** y **Actualizar todos los desfasados** son
> acciones de lote secuenciales, confirmadas por separado y basadas en el mismo
> estado real y flujo de seguridad.

---

**Aviso de honestidad: lo que realmente funciona hoy:** **Madurez: establecido (una ejecución completa documentada, no un uso sostenido).** Este proyecto adapta el diseño ya probado de HYDRA-UMC-UPDATER (el mismo descubrimiento por manifiesto, la instalación/actualización con clon temporal verificado de forma atómica y el registro de evidencias) solo a los repositorios del ecosistema URTC. Se ejecutó de extremo a extremo contra GitHub en un espacio de trabajo aislado: una instalación limpia y una actualización posterior de un repositorio real se clonaron, compilaron y promovieron correctamente, conservando la copia anterior como respaldo. La lógica de descubrimiento y de versiones (`registry.py`, `project_manifest.py`, `version_parse.py`, `detect.py`), el cliente del contenido sin procesar (raw) de GitHub con reintentos y espera creciente y listado de repositorios en caché (`github_client.py`), la comparación por commit (`commits.py`) y el flujo de clonar, preparar, verificar y promover (`install.py`) están cubiertos por pruebas (`python -m pytest`), incluido un servidor HTTP local de pruebas y repositorios git temporales reales con un remoto local sin árbol de trabajo (bare). La lógica propia del puente Qt se ejecuta sin pantalla en los tests, y la ventana con sus diálogos se carga sin pantalla para comprobar que se abre y responde; su aspecto se revisa a ojo, no con un test. La cobertura de 8 idiomas de `i18n.py` se comprueba por test en cuanto a claves y marcadores, no en cuanto a calidad de la traducción. Consulta `CHANGELOG.md` para ver exactamente qué se ha entregado hasta ahora.

---

> **Estado de seguridad física y de ciberseguridad:** este ecosistema no es un sistema de seguridad certificado y todavía no existe ninguna placa URTC poblada. El bootloader principal comprueba las imágenes de firmware con CRC32 y un registro Ed25519 frente a una tabla de claves públicas, y no guarda ningún secreto; las versiones oficiales se firman con la clave de firma de imágenes de la versión, mientras que las compilaciones de banco confían en una clave pública de desarrollo (`signing_key_kind: dev`), así que cualquiera puede producir una imagen que un bootloader de banco acepte; no se ha transmitido nada a una placa real. Lee la [línea base de seguridad](https://github.com/JuanenRac/URTC-DOCS/blob/main/docs/SECURITY_BASELINE.md) y el [modelo de amenazas](https://github.com/JuanenRac/URTC-DOCS/blob/main/docs/THREAT_MODEL.md) antes de fiarte de cualquier afirmación de este repositorio sobre la seguridad de una persona.

## 📋 De un vistazo

| | |
|---|---|
| Versión | `0.4.2` |
| Madurez | Establecido |
| Tests | 1034 (`python -m pytest`) |
| Tecnología | Python 3.10+ / PySide6 / Qt Quick (QML) / Git / GitHub raw content |
| Destino | El PC de quien lo usa |
| En hardware real | No aplica: nada de esto se ejecuta en hardware |

**Ir a:** [Resumen](#-resumen) · [Arquitectura](#-arquitectura) · [Seguridad](#-seguridad-y-protección) · [Interfaces](#-interfaces) · [Inicio rápido](#-inicio-rápido) · [Pruebas](#-pruebas) · [Problemas](#-resolución-de-problemas) · [Estructura](#-estructura-del-repositorio) · [Relacionados](#-proyectos-relacionados)

<!-- urtc-section:status_updater -->
## 🚦 Estado del proyecto

🟢 hecho y verificado · 🟡 funciona, con límites conocidos · 🟠 a medias o sin verificar · 🔴 sin hacer o sin funcionar. Nada es verde si nunca corrió en hardware real.

| Parte | Estado | Lo que el repositorio puede demostrar |
| --- | :---: | --- |
| Software | 🟡 | Funciona en un PC y contra el simulador; nunca se ha usado con una placa real. |
| Interfaz | 🟡 | La ventana funciona y se comprueba contra una placa simulada; no se ha probado con un adaptador real. |
| Pruebas | 🟢 | La batería de pruebas pasa en la CI en cada subida. |
| Actualizaciones | 🟡 | Instala desde paquetes firmados con vuelta atrás; probado solo en un PC. |
| Seguridad | 🟡 | Las versiones se firman con Ed25519 y se comprueban antes de usarlas; el manejo de las claves no lo ha revisado nadie más. |
| Idiomas y accesibilidad | 🟡 | La interfaz y su ayuda están en ocho idiomas; el uso con teclado y lector de pantalla no se ha probado |
| Documentación | 🟡 | README en ocho idiomas y documentos de referencia; las traducciones no las ha revisado ningún hablante nativo. |

<!-- /urtc-section:status_updater -->

## 🎯 Resumen

URTC-UPDATER es una herramienta pequeña: GUI con ventana por defecto y CLI
completa con `--cli`. Está pensada para ejecutarse en la propia máquina
Windows/Linux/macOS de un desarrollador (cualquier espacio de trabajo obtenido
del mismo modo) y responde a tres preguntas sobre cada otro proyecto real que
descubre a través del `urtc.project.json` de cada copia vecina. El número de
proyectos nunca se fija aquí, porque crece con el propio ecosistema:

1. **¿Qué hay instalado aquí de verdad, y en qué versión?**
2. **¿Cuál es la última versión publicada en GitHub?**
3. **Si GitHub tiene una versión más nueva, déjame elegir un proyecto o un lote secuencial confirmado.**

Ese último punto es deliberado y no negociable: esta herramienta nunca cambia
un proyecto por iniciativa propia. Una acción sobre un proyecto seleccionado
siempre exige confirmación explícita. La GUI también puede ofrecer **Instalar
todos los faltantes** o **Actualizar todos los desfasados**; ambos son lotes
secuenciales confirmados por separado y sujetos a las mismas puertas de
manifiesto, versión y seguridad. Nunca existe actualización automática nocturna
sin una persona aprobando la acción exacta.

Todo repositorio URTC real declara `deployment_target: "user-pc"` - en este
ecosistema no existe un rol de CM5/servidor, a diferencia del de HYDRA-UMC. Los
repos de firmware (URTC, URTC-SMART-RACK, URTC-VISION-TOOL) se siguen compilando
y grabando DESDE un puesto de trabajo, solo que luego no se ejecutan allí; el
propio campo `deploy` de `registry.py` lo registra (ver sección 3), y el filtro
de la tabla de proyectos de la GUI siempre empieza en «mostrar todo», ya que no
hay ningún subconjunto específico de plataforma que valga la pena como valor
por defecto.

Ejemplo ilustrativo (el número exacto de proyectos y cada número de
versión de abajo están inventados para mostrar la forma de la salida,
no son una ejecución realmente capturada - el número real es siempre
el que `registry.py` descubre hoy, nunca una cifra fija en este
documento):

```
$ urtc-updater --cli status
Workspace root: /home/user/GitHub
PROJECT       MATURITY     ROLE      STACK           LOCAL     GITHUB    STATE
-------------------------------------------------------------------------------
URTC          functional   firmware  firmware-c      0.3.0     0.3.1     OUTDATED
URTC-FLASHER  functional   tool      python-qtquick  0.2.1     0.2.1     up to date
URTC-TESTER   functional   tool      python-qtquick  0.2.2     0.2.2     NEW COMMITS

3/3 installed, 1 outdated, 1 with new commits at the same version
Run `urtc-updater update <project>` to update one by hand - never automatic, see this tool's own README.

$ urtc-updater --cli update URTC
Updating URTC into /home/user/GitHub ...
OK  Updated /home/user/GitHub/URTC to v0.3.1 (commit 1a2b3c4d5e6f) after a verified build; previous installation kept at /home/user/GitHub/URTC.backup-1a2b3c4d
```

Ejecutar `urtc-updater` sin argumentos (o hacer doble clic) abre en cambio
la misma información en una superficie de control de escritorio oscura: un
panel **Ecosistema local** con métricas de detección/instalación/actualización
en vivo, un árbol **Registro de proyectos** guiado por manifiestos y un panel
**Actualización segura** para el proyecto seleccionado. La disposición hace visibles
las protecciones reales: detección por manifiesto, una única acción explícita
sobre un proyecto, confirmación manual, compilación opcional y un registro de
actividad en pantalla; el registro completo también se escribe en un archivo
bajo `~/.urtc_updater/logs` (se conservan los 20 más recientes).

## 🧩 Papel en URTC

URTC-UPDATER es el programa que mantiene al día un PC con los repositorios de URTC. Encuentra cada proyecto junto a él por el manifiesto que lleva cada repositorio, dice qué versión está instalada y cuál tiene GitHub, e instala o actualiza un proyecto a la vez tras una confirmación explícita, ejecutando el script `build-test` de ese proyecto y sin compilar nada por sí mismo. No cambia nada por iniciativa propia: una celda de control de robots nunca debe actualizarse de madrugada sin que una persona apruebe la acción exacta. También instala los programas de escritorio (el flasher, el tester y él mismo) desde el paquete firmado de su release, y puede entregar a URTC-FLASHER, que es quien graba, una imagen de firmware cuya firma de release ha comprobado.

## 🏛️ Arquitectura

<p align="center">
  <img src="images/architecture.svg" alt="Arquitectura de URTC-UPDATER: quién lo usa, qué contiene y de qué depende" width="100%">
</p>

Cómo encajan las partes de este repositorio: quién lo usa, qué contiene y de qué depende. La imagen se dibuja desde `docs/architecture.json` y se comprueba contra el código.

### Cómo funciona realmente una comprobación o una actualización

- **Fuente de la versión**: la versión de un proyecto vive en un archivo de código de ese proyecto (`pyproject.toml`, `Cargo.toml`, `version.go`, `package.json`, `version.properties`, `pubspec.yaml` o un `#define` de firmware, según su tecnología) que escribe su propio paso `bump.py`, y ese paso nunca ha creado una etiqueta de git ni una Release de GitHub. Por eso esta herramienta lee ese mismo archivo directamente de la rama principal del repositorio por el servidor de contenido sin procesar (raw) de GitHub, no por la API de Releases, que indicaría que ningún proyecto tiene releases.
- **Detección local**: para cada proyecto descubierto,
  comprueba si existe un directorio con ese nombre exacto bajo la raíz
  del espacio de trabajo (la disposición estándar del ecosistema - cada proyecto
  como directorio hermano, exactamente lo que ya asumen los propios scripts
  de build de URTC-FLASHER/URTC-TESTER), y si existe, lee su propia
  copia local de ese mismo archivo de versión.
- **Una sola implementación del análisis de versiones** (`version_parse.py`) se comparte
  entre la lectura local y la descarga de GitHub, así que una copia
  local y una descarga de GitHub nunca se interpretan con dos expresiones regulares que
  puedan desincronizarse de forma independiente.
- **Instalar/actualizar**: `git clone` (instalar) compila después como
  un paso aparte. Actualizar una copia YA EXISTENTE es atómico por
  verificación en su lugar: el candidato se clona, se fusiona con
  fast-forward (nunca un reset forzado, así que los cambios locales
  reales fallan de forma visible en vez de descartarse), y se compila/
  verifica en un clon de preparación completamente independiente PRIMERO -
  la instalación real solo se toca (mediante dos renombrados de
  directorio consecutivos, conservando la instalación anterior en
  `<nombre>.backup-xxxxxxxx`, sin borrarla) si esa compilación de preparación
  realmente tiene éxito. Un fallo de compilación, una copia divergente o
  con cambios, una caída del proceso o un disco lleno en cualquier momento antes de
  esa promoción final dejan la instalación anterior completamente
  intacta y operativa - ver el propio docstring de `clone_or_pull` en
  `install.py`. El propio remoto git del clon de preparación se restaura al
  origen real de GitHub justo después de crearse (un clon local simple
  lo dejaría apuntando a la ruta de instalación antigua, terminando en
  silencio con todas las actualizaciones futuras una vez promovido), y
  los datos locales reales de la copia instalada (todo lo que git
  considera sin seguimiento o ignorado - `data/settings.json` y
  similares, excluyendo artefactos de build regenerables) se trasladan
  al clon de preparación antes de compilar, de modo que el estado operativo
  real de un proyecto sobrevive a una actualización en vez de quedar
  varado en la copia `.backup-xxxxxxxx` conservada. Después se ejecuta el `build-test.sh`/
  `build-test.bat` propio de ese proyecto (la comprobación que no sube la versión
  - ver sección 3) si lo tiene. Esta herramienta nunca reimplementa los
  pasos de build propios de un proyecto.

### Arquitectura y decisiones de diseño

- **GUI Qt Quick por defecto, `--cli` sin pantalla.** `main.py` comprueba
  `--cli` antes de importar el entorno de ejecución opcional PySide6, así que el modo CLI funciona
  en una máquina realmente sin pantalla y sin dependencias de escritorio. Sin
  argumentos inicia el cliente QML donde el entorno de ejecución está instalado; la antigua
  ventana Tkinter queda solo como alternativa temporal de compatibilidad.
- **La GUI con ventana es real y habla 8 idiomas (`i18n.py`) - `--cli` a propósito no.** Cada widget, y el texto de cada punto de control y de cada fallo de una instalación o actualización, se muestra en el idioma elegido en un selector (en/es/fr/it/de/zh/ja/pt, portugués de Portugal para pt), tomado de una preferencia guardada o de la configuración regional del sistema. Los pasos de instalación y actualización viajan como códigos de mensaje más parámetros y solo la ventana los convierte en texto, así que un cambio de idioma los vuelve a dibujar. Los nombres de proyecto y de familia y los textos `notes`/`tech` de cada proyecto no se traducen: el manifiesto es su única fuente de verdad. La salida de `--cli` se queda en inglés a propósito, porque está pensada para scripts y tuberías.
- **`deploy` es una clasificación, no una restricción.** Una primera versión de
  esta adaptación copió tal cual el valor por defecto de la propia GUI de
  HYDRA-UMC-UPDATER - filtro de despliegue en `"cm5"` en Linux - sin comprobar que
  ningún repositorio URTC real declara ese destino de despliegue (todos son
  `"user-pc"`: el firmware se compila y se graba DESDE un puesto de trabajo,
  nunca se ejecuta allí después). La GUI se habría abierto con una tabla vacía en
  Linux. Corregido: el filtro siempre empieza en «mostrar todo», ya que en este
  ecosistema no hay ningún rol de CM5/servidor que tratar aparte. El campo
  `deploy` de `registry.py` («cm5» / «user-pc» / «mobile» / «wearable» /
  «dev-server») sigue registrando la clasificación por manifiesto de repositorio -
  solo que nunca se usa como valor de arranque.
- **Sin lógica de compilación por tecnología en esta herramienta.** El ecosistema abarca varias cadenas de herramientas (Python, Rust, Go, Node/TS, Android/Kotlin, Flutter, firmware ARM). Reimplementar aquí la compilación de cada proyecto crearía un segundo lugar que dice saber compilarlo, condenado a desviarse del script del propio proyecto. `install.py` ejecuta en su lugar el `build-test.sh` sin versionado del propio proyecto (`build-test.bat` en Windows) y falla de forma segura si una copia no lo tiene. Los scripts de compilación que suben la versión (`build.sh` y similares) esta herramienta nunca los ejecuta.
- **Contenido sin procesar (raw) de GitHub, no la API de Releases.** Ver sección 2 - la
  convención de versionado de este ecosistema nunca crea un tag/release,
  así que la API de Releases sería activamente incorrecta aquí, no solo
  menos conveniente.
- **Un fallo de red transitorio se reintenta; una respuesta
  definitiva nunca.** Cada petición real a GitHub (`_urlopen_with_retries`
  de `github_client.py`) reintenta hasta 3 veces con espera creciente, pero solo
  cuando la conexión nunca llegó a obtener respuesta alguna (DNS/tiempo de espera/ reset) y para un 403 o 429 con `Retry-After` de como mucho 60 segundos (el límite secundario, que se espera). Un estado HTTP real que GitHub sí devolvió - 404, 500, un `Retry-After` más largo, el límite por hora -
  nunca se reintenta: GitHub ya respondió, y volver a golpearlo solo
  gastaría más límite de peticiones para el mismo resultado.
- **Un catálogo remoto malformado falla de forma explícita; un proyecto
  malformado no.** Si el propio listado de repositorios de GitHub es
  inalcanzable o no se puede analizar, `discover_remote_projects()` lanza
  una excepción y el puente de escritorio recurre a la lista de proyectos
  descubierta localmente en vez de mostrar un escaneo roto o vacío. El manifiesto
  malformado de un solo repositorio, en cambio, se aísla en la propia lista
  `errors` de ese escaneo y nunca aborta el descubrimiento del resto - una prueba
  real con servidor de pruebas (`tests/test_github_client.py`) demuestra ambos
  caminos.
- **La CLI es explícita; los lotes de la GUI se confirman.** Los comandos
  `install`/`update` de CLI reciben un nombre de proyecto. La GUI puede ejecutar
  **Instalar todos los faltantes** o **Actualizar todos los desfasados**, pero
  solo tras una confirmación independiente y de forma secuencial a través de
  las mismas puertas de seguridad. No existe actualización automática sin
  supervisión.
- **Solo biblioteca estándar.** `urllib` para las descargas de GitHub
  (`github_client.py`), `subprocess` para las llamadas a git/scripts de
  build (`install.py`), nada más - que una herramienta responsable de
  mantener sanas las dependencias de TODOS los demás proyectos se quede
  sin dependencias propias es deliberado.
- **Simplificación conocida:** un repositorio formado por varios binarios con versión independiente (URTC tiene cuatro: principal y esclavo, aplicación y bootloader) se sigue con UNA sola versión, la que su propio `urtc.project.json` declara en `native_version`. Eso responde a «¿está este repositorio más o menos al día?», no sustituye la comprobación de versión por componente de una grabación.

<!-- urtc-section:updates -->
### Cómo se actualiza

Este programa puede buscar una versión más nueva de sí mismo: el botón «Buscar actualización» pregunta una vez a GitHub y ofrece un paquete firmado solo si es para tu sistema y más nuevo. Nada se comprueba ni se instala por su cuenta salvo que actives la comprobación, y una actualización necesita tu confirmación. El paquete debe coincidir con su SHA-256 y con la firma de la clave de las releases fijada en el programa; la versión anterior se conserva y se restaura sola si la nueva no arranca. `urtc-updater --cli package list|check|install|rollback` hace lo mismo desde la línea de órdenes para el flasher y el tester, y `install --file` funciona sin red.
<!-- /urtc-section:updates -->

<!-- urtc-section:screenshots -->
## 🖼️ Capturas de pantalla

Capturadas en un banco de pruebas con datos de ejemplo inventados y sin ninguna instalación real detrás.

<p align="center">
  <img src="images/screenshots/deck.png" alt="Ventana principal" width="100%">
</p>

<p align="center"><em>La ventana sobre un espacio de trabajo con la familia: cada proyecto con su madurez, pila y versión local, y las acciones de actualización segura.</em></p>

<p align="center">
  <img src="images/screenshots/packages.png" alt="Paquetes" width="100%">
</p>

<p align="center"><em>La ventana de Paquetes: los programas de la familia que una versión publica como paquete firmado, cada uno comprobando su propia versión.</em></p>

<p align="center">
  <img src="images/screenshots/history.png" alt="Historial" width="100%">
</p>

<p align="center"><em>La ventana del historial: todos los registros que los programas escribieron de cada placa, el más reciente primero, cada uno comprobado por separado, con una columna Firma que dice si está firmado, con cuál de tus claves, o si no es válido.</em></p>

<p align="center">
  <img src="images/screenshots/updates.png" alt="Buscar actualizaciones" width="100%">
</p>

<p align="center"><em>La ventana de actualizaciones: un paquete firmado más reciente solo se instala después de que lo confirmes.</em></p>
<!-- /urtc-section:screenshots -->

## 🔒 Seguridad y protección

| Amenaza | Defensa |
|---|---|
| Una actualización que nadie aprobó, por ejemplo de madrugada en una celda de robots | Nada cambia por sí solo: una acción sobre un proyecto necesita confirmación explícita y un lote se confirma aparte y se ejecuta de uno en uno |
| Una actualización rota o a medias deja inutilizable una instalación que funcionaba | El candidato se clona, se fusiona en avance rápido (nunca un reinicio forzado, de modo que las ediciones locales fallan a la vista) y se compila primero en un clon de preparación; la instalación en uso solo se sustituye, con dos renombrados de carpeta, si esa compilación pasa, y la anterior se conserva como `<nombre>.backup-xxxxxxxx` |
| Una comprobación que aquí no puede ejecutarse | Un build-test que responde 75 significa que la validación no está disponible: la actualización se rechaza salvo que la persona la acepte en los ajustes |
| Un commit que nadie firmó | Una revisión sin firma válida se rechaza por defecto; con `"signature_policy": "warn"` se instala con un aviso |
| Un paquete manipulado | Un paquete solo se acepta si coinciden su tamaño, su SHA-256 y su firma Ed25519 y, cuando se descarga, viene de los servidores de descarga de GitHub (un paquete en disco se comprueba con su `.sha256` y su `.sig`); se instala solo tras una confirmación, nunca mientras otra instalación corre, y se puede restaurar la versión anterior |
| Se pierde el rastro de lo que se hizo | Cada instalación, actualización y restauración se anota, con hora, equipo y usuario, en un registro encadenado por hashes |

El resto de la política sigue, con las palabras del programa.

**Lo que puede responder el build-test:** el código de salida 0 significa validado y cualquier otro significa fallo, salvo el 75, que significa que la validación *no está disponible* (falta una herramienta que necesita). Así se informa y la actualización se rechaza, a no ser que la aceptes con el ajuste `validation_unavailable` en `accept` (o `URTC_UPDATER_ACCEPT_UNAVAILABLE_VALIDATION=1`). Un build-test debe dejar el árbol como lo encontró: si cambia un archivo que git sigue, el archivo vuelve al contenido confirmado antes de la promoción y los pasos dicen cuál.

**Commits firmados (se exigen por defecto; volver a un simple aviso es una decisión explícita):** una revisión sin firma válida (`git verify-commit`: llavero GPG, o SSH con `"allowed_signers_file"` / `URTC_UPDATER_ALLOWED_SIGNERS`) se rechaza. Con `"signature_policy": "warn"` en `~/.urtc_updater_settings.json` (o `URTC_UPDATER_REQUIRE_SIGNED=0`, o `--no-require-signed` para una ejecución; el antiguo `"require_signed_commits": false` significa lo mismo) se instala igualmente y los pasos de la ventana y de la línea de comandos dicen que no está firmada. Con el valor por defecto (`"signature_policy": "require"`, o `URTC_UPDATER_REQUIRE_SIGNED=1`; el antiguo `"require_signed_commits": true` significa lo mismo) el candidato - el `HEAD` de un clon nuevo o el `FETCH_HEAD` descargado de una actualización - debe pasar `git verify-commit` antes de leer su manifiesto o compilar nada, y un candidato rechazado deja intacta la copia instalada. Por defecto solo cuenta la clave SSH del mantenedor (su parte pública va incluida en el actualizador, no hay que configurar nada). Para confiar en otras claves (opcional), pon sus huellas (GPG, o SSH `SHA256:...`) en `"trusted_signers"` / `URTC_UPDATER_TRUSTED_SIGNERS`, o indica tu propio `allowed_signers_file`; una lista vacía (`[]`) acepta cualquier firma que git dé por buena.

**Opciones de seguridad (las dos activadas por defecto; se cambian con el botón Seguridad de la ventana, el comando `security`, el archivo de ajustes, el entorno y la línea de comandos):** además de exigir commits firmados, el updater puede *preguntar antes de ejecutar la comprobación de compilación* de un candidato (`"confirm_before_build": true`, el valor por defecto; `URTC_UPDATER_CONFIRM_BUILD=1`, `--confirm-build`). Descarga y valida el candidato, muestra el proyecto, el commit, su autor, su firma y los scripts de compilación o de herramientas que cambiaron, y no ejecuta nada hasta que respondas; si no hay ventana ni terminal a quien preguntar, falla en modo seguro: no ejecuta ni instala nada y dice cómo responder. Las ejecuciones sin supervisión responden sí de forma explícita con `--yes`, `URTC_UPDATER_ASSUME_YES=1` o el ajuste «assume_yes_without_asking»: true (desactivado por defecto). Con `"signature_policy": "warn"` y `"confirm_before_build": false` se vuelve al comportamiento anterior. `--require-signed` / `--no-require-signed` y `--confirm-build` / `--no-confirm-build` valen para una sola ejecución, y una ejecución que desactiva una protección que los ajustes guardados tienen activada lo avisa; la ventana, y `urtc-updater --cli security --require-signed off`, piden confirmación antes de guardar un nivel más bajo. Un archivo de ajustes que existe pero no se puede leer cuenta como «firmas exigidas» hasta que se arregle o se quite. A la comprobación de compilación también se le indica `URTC_PYTHON`, el intérprete que ejecuta el updater, de modo que el proyecto prueba con ese Python y no con el primero que encuentre el sistema.

Releases firmadas y tu trabajo local: cuando el commit más reciente no está firmado por una clave de confianza, basta la etiqueta firmada de la última release y se instala esa release. Una actualización conserva dist/, tus ajustes y hooks de git y lo que haya cambiado mientras se comprobaba la copia nueva; se rechaza cuando la copia de trabajo tiene stashes, commits que nunca se han subido o copias de trabajo enlazadas, o mientras un programa se está ejecutando desde ella. Un intercambio cortado a la mitad se deshace en el siguiente arranque, y la limpieza de copias nunca elimina la única que queda de un proyecto.

**Límites, cancelación y lo que nunca se sobrescribe:** una orden de git que tarda más de 15 minutos, o una comprobación de compilación que tarda más de una hora, se detiene (`git_timeout_seconds` y `build_timeout_seconds` en `~/.urtc_updater_settings.json`), el botón Cancelar de la ventana detiene la operación en curso y git nunca se queda esperando una contraseña. Una primera instalación que se rechaza o no pasa su comprobación no queda instalada. Una actualización se rechaza cuando la versión nueva trae un archivo donde tienes uno tuyo ignorado, y una carpeta que sustituiste por un enlace o una unión (junction) sigue siendo un enlace después.

## 🔌 Interfaces

El programa abre la ventana Qt Quick cuando se ejecuta sin argumentos y tiene una línea de comandos completa con `--cli` (no necesita pantalla ni PySide6): `status [--offline]`, `install PROYECTO`, `update PROYECTO [--preview]`, `restore-backup PROYECTO [--list]`, `clean-backups [--keep N] [--dry-run]`, `check [--notify] [--quiet]` (código de salida 10 cuando algo se puede actualizar), `package list|check|install|rollback`, `evidence [--export FILE]` y `security`. Cada comando, opción y código de salida, con salida real, está en [docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md); la ventana se describe en [docs/QML_DESKTOP_GUI.md](docs/QML_DESKTOP_GUI.md). Qué hacen los comandos de mantenimiento y de puesto:

- **Instalaciones anteriores conservadas.** Cada actualización conserva la instalación que reemplazó en `<nombre>.backup-xxxxxxxx`. Se guardan las 2 más recientes por proyecto (`"backups_to_keep"` en `~/.urtc_updater_settings.json` cambia el número) y las más antiguas se eliminan tras una actualización correcta. `urtc-updater --cli clean-backups [--keep N] [--dry-run]` las elimina a demanda, junto con cualquier carpeta temporal oculta que haya dejado una ejecución interrumpida.
- **Opcionalmente, instalación desde el paquete firmado de una release.** `urtc-updater --cli package list|check|install|rollback` instala un programa (el flasher, el tester o este updater) desde el `.zip` / `.tar.gz` de su release, en vez de un clon y una compilación. Solo se ofrece una versión estrictamente mayor, solo desde los servidores de descarga de GitHub, y el paquete debe coincidir con el tamaño y el SHA-256 anunciados y con la firma Ed25519 de la clave de las releases fijada en el programa; un paquete que falla una comprobación se borra. Pregunta antes de instalar (`--yes` responde para scripts), conserva las dos últimas releases y `rollback` vuelve a la anterior. `install --file PAQUETE` funciona desde un archivo en disco con su `.sha256` y su `.sig` al lado, sin red. La ventana tiene un botón «Buscar actualización» para el propio updater con las mismas reglas; la comprobación automática al arrancar es una opción, apagada por defecto. Probado con paquetes generados en un ordenador, todavía no con una release publicada.
- **Una ventana de Paquetes y una de Ayuda.** El botón «Paquetes» lista los paquetes firmados del flasher, el tester y este updater: cada fila comprueba su versión cuando pulsas «Buscar actualización», descarga y verifica el paquete, pregunta antes de instalar y vuelve a la versión anterior, con las mismas reglas y opciones de seguridad que el comando `package`; no se instala nada mientras se instala o actualiza un proyecto. El botón «Ayuda» abre una guía de cinco pasos en el idioma de la ventana.
- **Restaurar una.** `urtc-updater --cli restore-backup <PROYECTO> [--backup CARPETA] [--list]` devuelve una instalación conservada a su sitio. La instalación que se reemplaza también se conserva, así que el cambio se puede deshacer. La ventana ofrece las mismas dos acciones junto a Actualizar seleccionado: Vista previa de la actualización (lo que traería, sin cambiar nada) y Restaurar versión anterior.
- **Misma versión, commits nuevos.** La versión solo cambia en un build de publicación, así que `status` también compara el commit de cada proyecto instalado con el remoto (`git ls-remote`) y muestra `NEW COMMITS` cuando GitHub tiene trabajo que la copia no tiene. La ventana muestra el mismo estado y ofrece Actualizar.
- **Mirar antes de aprobar.** `urtc-updater --cli update <PROYECTO> --preview` descarga el candidato y muestra su commit, autor, versión, estado de firma y los archivos de build o de herramientas que cambia, sin tocar la copia.
- **Solo avisar.** `urtc-updater --cli check [--notify] [--quiet]` lista lo que se podría actualizar y no cambia nada. Termina con código 10 cuando hay algo que actualizar, para que una tarea programada avise a una persona; `--notify` además muestra una notificación de escritorio. Sale con el código 11 cuando algo no se ha podido comprobar (GitHub no respondió, no se pudieron comparar los commits, un manifiesto no se puede leer) y no hay nada más pendiente.
- **Evidencias.** Cada instalación, actualización y restauración se registra con hora, equipo y usuario en `.urtc-updater/evidence.jsonl`, con cada línea encadenada a la anterior por hash. `urtc-updater --cli evidence [--export ARCHIVO]` verifica la cadena y puede exportarla como un único documento JSON.
- **Perfiles de estación.** `"profiles"` en el archivo de ajustes nombra los proyectos con los que trabaja una máquina y si se permiten lotes; `--profile NOMBRE` (o `"profile"` en los ajustes) limita `status`, `check`, `install` y `update` a él, y la ventana sigue el mismo perfil.

- **Historial de intentos.** El botón **Historial** de la barra superior muestra los intentos de instalación y de actualización del espacio de trabajo como registros de evidencia (`urtc-evidence/1`); el archivo de evidencia con su cadena de hashes no cambia y la ventana trabaja sobre una segunda vista en `.urtc-updater/common`. Cada fila muestra el tipo, el resultado, la herramienta, la placa y las versiones, de la más reciente a la más antigua; un registro editado después de escribirse, un archivo que no es JSON o un registro de otro formato se muestra como no válido, con lo que falla. La lista se puede filtrar por resultado y por texto o reducir a los registros que fallan; lee la carpeta cada vez que se abre, muestra como máximo 500 filas (e indica cuántas hay) y no cambia nada en el disco. Es la misma ventana en URTC-FLASHER, URTC-TESTER y URTC-UPDATER, compartida desde URTC-COMMON, en los ocho idiomas. Por línea de comandos, `urtc-updater --cli evidence --history FOLDER [--json]` lista los registros de una carpeta, comprueba cada uno y sale con estado 1 si alguno no es válido; solo lee.

- **Una ventana Firmware y `firmware sync`.** El botón **Firmware** pide una imagen de firmware (un cuadro y un selector de archivos), comprueba su firma de versión cuando se pide y abre el Flasher instalado con la imagen seleccionada, con las mismas reglas que `firmware check` y `firmware open`: una firma ausente o incorrecta se rechaza, el motivo se dice en el idioma de la ventana y desde aquí no se escribe nada en ninguna placa. Opcionalmente, `urtc-updater --cli firmware sync [--dry-run] [--yes]` copia la imagen más reciente de cada tipo de `URTC/firmware` a `URTC-FLASHER/firmware` tras comprobar cada una con la firma de versión, muestra lo que hará y pregunta antes (sin terminal no copia nada); las imágenes que reemplaza se mueven al espacio de trabajo, nunca se borran. `--option on` hace que `update URTC` termine con la misma pregunta; la opción está desactivada por defecto. Si una de ellas se rechaza, no se copia nada.

## 🚀 Inicio rápido

```bash
chmod +x build.sh   # una sola vez
./build.sh          # crea .venv, pip install -e ., compile-check de todo
./run.sh                                # GUI con ventana (por defecto)
./run.sh --cli status                   # qué está instalado, versión local vs. GitHub
./run.sh --cli status --offline         # lo mismo, sin comprobar GitHub
./run.sh --cli install <NOMBRE-PROYECTO> # clona + compila un proyecto aún no instalado
./run.sh --cli update  <NOMBRE-PROYECTO> # actualiza + recompila un proyecto ya instalado
```

En Windows: `build.bat`, y luego `run.bat` (GUI) / `run.bat --cli status`
/ `run.bat --cli install <nombre>` / `run.bat --cli update <nombre>`.

La GUI preferida necesita el entorno de ejecución Qt opcional (`pip install -e ".[gui]"`;
`build.bat`/`build.sh` ya lo instalan). `--cli` no tiene dependencia gráfica y
es la entrada correcta para una máquina sin pantalla. Si Qt no está disponible,
la antigua ventana Tkinter es solo una alternativa de compatibilidad.

<!-- urtc-section:compatibility -->
### Requisitos y compatibilidad

Qué versiones de los programas de URTC funcionan juntas, y qué versión del protocolo habla cada una, figura en la tabla de compatibilidad que genera URTC-COMMON: [docs/COMPATIBILITY.md](https://github.com/JuanenRac/URTC/blob/main/docs/COMPATIBILITY.md). Las notas de una versión de los repositorios que llevan `tools/changelog_section.py` (el firmware, el flasher, el tester y el updater) son la sección del CHANGELOG de esa versión seguida de esta tabla: `python tools/changelog_section.py VERSION --compat`.
<!-- /urtc-section:compatibility -->

## 🧪 Pruebas

La suite tiene 1034 pruebas (`QT_QPA_PLATFORM=offscreen python -m pytest tests -q`; algunas se omiten si falta una dependencia opcional): el descubrimiento y los manifiestos, el analizador de versiones único, el cliente de GitHub contra un servidor local (reintentos, errores, un catálogo mal formado), instalación y actualización sobre repositorios git locales reales (preparación, promoción, copia de seguridad, rechazos, un build-test que responde 75, seguridad del espacio de trabajo), restaurar y limpiar copias, la política de commits firmados, las opciones de seguridad, los paquetes firmados y su reversión, la cadena de evidencias, los ajustes y perfiles, los textos de la ventana en los ocho idiomas y el puente de Qt, y las imágenes de la guía de la ventana, dibujadas sin pantalla. `python -m mypy` y `ruff check .` se ejecutan en la CI.

### Operación y herramientas

* **Primer arranque de un programa actualizado:** El lanzador (`src/urtc_updater/urtc_pkg/launcher.py`) ejecuta la versión a la que apunta `current.txt` y vuelve por sí solo a la anterior si el primer arranque falla (termina con error antes de que el programa avise con `mark_started`). Si se pone `URTC_UPDATE_FIRST_START_MIN_S` a un número de segundos mayor que cero, también se da por fallido un primer arranque que termina con código 0 antes de ese tiempo; sin definir, con 0 o con un valor negativo no cambia nada, así que un programa de línea de órdenes que termina pronto a propósito no se ve afectado.

## 🏗️ Compilación y publicación

`build.sh` / `build.bat` crean el `.venv`, instalan el paquete (`pip install -e .`, con el entorno de Qt para la ventana) y comprueban la compilación de todo; `build-test.sh` / `build-test.bat` comprueban sin instalar; `run.sh` / `run.bat` abren la ventana, o la línea de comandos con `--cli`; `run-gui.vbs` la abre en Windows sin ventana de consola. Todavía no se construye un ejecutable independiente.

## 🩺 Resolución de problemas

- `status` muestra `?` en la versión de GitHub de un proyecto: no se pudo leer GitHub para él. La columna STATE dice por qué (por ejemplo `installed, GitHub unknown (HTTP 404)` o un aviso de límite de peticiones).
- `status` muestra `-` en GitHub sin ningún error: ejecuta `status` (sin
  `--offline`) - `-` solo aparece cuando la comprobación de GitHub se
  omitió por completo.
- `install`/`update` falla con «No non-versioning build-test.sh/.bat found»: esa copia no tiene `build-test.sh` (`build-test.bat` en Windows). Actualiza el propio proyecto o verifícalo a mano; esta herramienta nunca ejecuta en su lugar un script de compilación que suba la versión.
- `update` se rechaza por trabajo local (cambios sin confirmar, stashes, commits nunca subidos, un historial divergente o un archivo local donde la versión nueva trae uno): el mensaje dice cuál. Resuélvelo en el directorio del propio proyecto (`git status`) antes de reintentar. Esta herramienta nunca fuerza el reinicio de una copia.

## 📂 Estructura del repositorio

<p align="center">
  <img src="images/repository-structure.svg" alt="Estructura del repositorio URTC-UPDATER" width="100%">
</p>

<details>
<summary>Versión en texto del árbol</summary>

```text
URTC-UPDATER/
├── src/urtc_updater/                                  el programa: descubrimiento, versiones, instalación y actualización, seguridad, paquetes firmados, la ventana Qt Quick y sus textos en ocho idiomas
├── tests/                                             pruebas reales de cada módulo
├── docs/                                              referencia de comandos, interfaz y guía de la ventana
├── tools/                                             comprobación de compilación, capturas, icono, paquetes de la release y herramientas compartidas
├── images/                                            banner e imágenes de este README
├── .github/                                           flujos de CI y de paquetes, plantillas de issues y PR
├── build.sh build.bat                                 scripts de compilación
├── build-test.sh build-test.bat                       scripts de compilación y pruebas que no cambian nada en el repositorio
├── test.sh test.bat                                   ejecutan las pruebas
├── run.sh run.bat                                     arrancan el programa
├── urtc.project.json                                  manifiesto: versión, papel, madurez y comando de compilación
├── CHANGELOG.md                                       qué cambió en cada versión
├── SECURITY.md SUPPORT.md LICENSE                     política de seguridad, soporte y licencia
├── NOTICE                                             licencias de las partes de terceros que incluye
├── CONTRIBUTING.md CODE_OF_CONDUCT.md                 cómo contribuir y código de conducta
├── .gitattributes .gitignore                          ajustes de Git
├── run-gui.vbs                                        lanzador de Windows sin ventana de consola
├── bump.py bump_version.py bump_manifest_version.py   scripts que suben la versión
├── urtc_i18n.lock.json                                bloqueo de los textos de la ventana
├── LICENSE.md .env.example                            licencia de la documentación y variables
└── pyproject.toml requirements-dev.lock ruff.toml     paquete, herramientas fijadas, ajustes de lint y el bloqueo de los textos
```

</details>

La lista anotada de cada archivo de código, una línea por archivo, está en [docs/SOURCE_MAP.md](docs/SOURCE_MAP.md).

## 🗺️ Hoja de ruta y límites conocidos

- Un ejecutable de GUI independiente empaquetado (PyInstaller, siguiendo
  la propia convención `build_exe.bat`/`.sh` de URTC-FLASHER/URTC-TESTER) para una
  instalación con doble clic sin ningún paso de `pip`/venv - hoy la GUI
  todavía necesita `./build.sh` primero, igual que la CLI.
- Comprobación previa opcional de dependencias por proyecto (avisar de que falta
  una cadena de herramientas arm-none-eabi-gcc/Node antes de que un `install` falle a mitad
  de camino).
- Seguimiento por componente del firmware multibinario propio de URTC
  (ver la «simplificación conocida» de la sección 3), en cuanto haya una
  necesidad real más allá del único componente representativo que se sigue hoy.

## 🌍 Idiomas

El README y los textos existen en inglés, español, francés, italiano, alemán, chino, japonés y portugués de Portugal.

## 🔗 Proyectos relacionados

URTC se compone de repositorios independientes, cada uno con su versión, sus pruebas y su README. Esta es la familia, por grupos:

* **URTC Tool Platform:**
  * [URTC](https://github.com/JuanenRac/URTC) - firmware de la placa del cabezal de herramienta (25 perfiles de herramienta, bootloader CAN) y la referencia del protocolo CAN.
  * [URTC-COMMON](https://github.com/JuanenRac/URTC-COMMON) - el protocolo CAN escrito una sola vez como datos (especificación, tablas generadas, vectores de conformidad) y el código que comparten los programas.
  * [URTC-FLASHER](https://github.com/JuanenRac/URTC-FLASHER) - herramienta de escritorio que actualiza el firmware de la placa por CAN o por SWD/JTAG.
  * [URTC-GATEWAY](https://github.com/JuanenRac/URTC-GATEWAY) - pasarela delante del bus CAN: solo deja pasar los identificadores de una lista, limita su frecuencia y pide una clave de sesión.
  * [URTC-SMART-RACK](https://github.com/JuanenRac/URTC-SMART-RACK) - lógica en C independiente del hardware y protocolo de órdenes para un soporte de herramientas con precalentamiento y seguimiento del ciclo de vida.
  * [URTC-TESTER](https://github.com/JuanenRac/URTC-TESTER) - tester de escritorio del bus CAN en vivo que muestra los controles y la telemetría del perfil de herramienta que informa una placa.
  * [URTC-VISION-TOOL](https://github.com/JuanenRac/URTC-VISION-TOOL) - protocolo de tramas de sensor en C y un acompañante en Python térmico/RGB para un cabezal de inspección.
  * [URTC-WEB-STUDIO](https://github.com/JuanenRac/URTC-WEB-STUDIO) - aplicación de navegador que graba y prueba la placa por Web Serial y SLCAN, sin instalar nada.
* **Ecosystem Operations:**
  * [URTC-DEVTOOLS](https://github.com/JuanenRac/URTC-DEVTOOLS) - las herramientas de repositorio compartidas de la familia como un conjunto con versión y un archivo de bloqueo que distingue una copia editada de una desfasada.
  * [URTC-DOCS](https://github.com/JuanenRac/URTC-DOCS) - arquitectura, interfaces, línea base de seguridad y catálogo generado del ecosistema, más las herramientas que comparan todos los repositorios.
  * **URTC-UPDATER** (este repositorio) - herramienta de escritorio que detecta, instala y actualiza los repositorios de la familia URTC, una acción explícita cada vez.

**Proyectos hermanos (independientes, con la misma base y herramientas):**

* **[HYDRA-UMC-DOCS](https://github.com/JuanenRac/HYDRA-UMC-DOCS)** - proyecto hermano: el centro de documentación de HYDRA-UMC, un ecosistema independiente que comparte base y herramientas con este
* **[ARMOR-DOCS](https://github.com/JuanenRac/ARMOR-DOCS)** - proyecto hermano: el centro de documentación de A.R.M.O.R., el ecosistema de seguridad, también independiente y sobre la misma base
* **[JuanenRac](https://github.com/JuanenRac/JuanenRac)** - el perfil y el panel de estado de todos los ecosistemas

## 📚 Documentación

- **[docs/WINDOW_GUIDE.md](docs/WINDOW_GUIDE.md)** — una guía de la ventana con imágenes: la pantalla principal, la ayuda y la ventana de actualización.
- **[docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md)** — cada subcomando de `--cli`, salida real capturada de una ejecución instalada, y el contrato de códigos de salida.
- **[docs/QML_DESKTOP_GUI.md](docs/QML_DESKTOP_GUI.md)** — cómo está estructurado el cliente de escritorio Qt Quick/QML, y cómo sigue siendo una superficie de control real sobre el mismo backend que usa `--cli`, no una segunda implementación.
- **[Historial de cambios de este repositorio](CHANGELOG.md)**
- Preguntas, ideas e informes: electrohobby3d@gmail.com

## 🤝 Contribuir y comunidad

* Antes de abrir una pull request, ejecuta `URTC_CI=1 python tools/ci_validate.py`: debe pasar. Consulta [CONTRIBUTING.md](CONTRIBUTING.md) y el [código de conducta](CODE_OF_CONDUCT.md).
* El README existe en ocho idiomas: un cambio en el texto se hace en los ocho archivos, y las secciones compartidas con otros repositorios las escribe `tools/readme_sections.py` de URTC-COMMON.
* Un cambio en el protocolo CAN empieza en URTC-COMMON (`spec/can_protocol.json`) y llega a este repositorio mediante la copia comprobada.
* No describas como funcionando en una placa lo que solo se ha compilado.
* Informa de una vulnerabilidad en privado: [SECURITY.md](SECURITY.md). Preguntas, ideas e informes: electrohobby3d@gmail.com ([SUPPORT.md](SUPPORT.md)).

## 👤 AUTOR

**JuanenRac** (Electro Hobby 3D)
📧 electrohobby3d@gmail.com
📺 [youtube.com/@electrohobby3d](https://youtube.com/@electrohobby3d)

## 📜 LICENCIA

GPL-3.0-or-later - ver [LICENSE](LICENSE).
