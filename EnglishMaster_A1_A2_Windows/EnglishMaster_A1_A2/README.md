# English Master Academy (A1 → A2) — Software de Escritorio para Windows

Programa interactivo de inglés diseñado desde cero (**MCER A1 Breakthrough → A2 Waystage**) con rigor académico basado en la progresión de universidades y editoriales de referencia (Cambridge English, Oxford University Press). La interfaz se ejecuta en una **ventana nativa de escritorio**, no en Chrome ni Edge como página web. Una vez instalado WebView2, el contenido académico funciona localmente sin internet.

## ¿Qué incluye el programa?
- **12 Módulos Completos (6 de nivel A1 + 6 de nivel A2)** con teoría profunda, fórmulas codificadas, tablas gramaticales, alertas de errores frecuentes de hispanohablantes, lecturas graduadas y vocabulario con fonética IPA.
- **Ventana nativa integrada con Microsoft WebView2 (PyWebView)**, sin barras ni pestañas de navegador. El instalador incorpora el bootstrapper oficial de Microsoft e instala WebView2 solo si falta.
- **120 ejercicios interactivos** con corrección explicativa inmediata: opción múltiple, completar espacios, constructor de oraciones (orden sintáctico), detección de errores y comprensión auditiva.
- **Flashcards interactivas** con 144 palabras/expresiones clave y un sistema real de **repetición espaciada adaptativa**: calificaciones Otra vez / Difícil / Bien / Fácil, intervalos automáticos, repaso diario y límite de 5 palabras nuevas al día.
- **Laboratorio de Fonética IPA** y **Tabla Maestra de 65 Verbos Irregulares** con audio en las 3 columnas.
- **Speaking Studio**: escucha frases modelo, graba tu pronunciación con el micrófono y reproduce tu audio para compararlo. La grabación se procesa localmente y no se envía a servidores.
- **Examen Diagnóstico** + **Examen Final Integrador estilo Cambridge A2 Key (30 preguntas)** con reporte y certificado de finalización.

---

## Nuevo sistema de aprendizaje adaptativo
- **Repaso Inteligente** en el menú principal y en el panel de inicio.
- Las palabras vencidas aparecen antes que las nuevas; al calificarlas, el programa calcula el siguiente intervalo según la dificultad.
- El botón **Otra vez** programa un nuevo intento en 15 minutos; **Difícil**, **Bien** y **Fácil** aplican intervalos progresivos.
- Se incorporan un objetivo inicial de 5 repasos diarios, racha de estudio y seguimiento de actividad.
- El progreso anterior se conserva: las palabras que ya estaban marcadas como dominadas se migran al nuevo plan sin borrar los datos existentes.
- Todo el sistema utiliza almacenamiento local y funciona sin depender de servicios externos.

---
## 3 formas de usarlo o generar tu `.exe`

### Opción 1: Usar el programa HOY en 2 segundos (sin compilar)
1. Descomprime el proyecto en cualquier carpeta de Windows.
2. Haz doble clic en **`iniciar_sin_compilar.bat`**. Si falta PyWebView, el script instalará sus dependencias; si falta WebView2, intentará instalar el Runtime oficial de Microsoft.
3. Se abrirá una ventana de escritorio independiente. El programa no abrirá Chrome, Edge ni `index.html` en el navegador.

### Opción 2: Generar el `.exe` y el Instalador `Setup.exe` gratis en GitHub (sin instalar nada en tu PC)
1. Crea un repositorio nuevo en GitHub (puede ser público para que sea 100% gratis).
2. Sube todos los archivos y carpetas descomprimidos (incluyendo la carpeta oculta `.github`).
3. Ve a la pestaña **Actions** en GitHub y espera ~2 minutos a que termine el flujo **Compilar Windows EXE e Instalador**.
4. Al final de la ejecución verás dos archivos listos para descargar en **Artifacts**:
   - **`EnglishMaster_A1_A2_Portable_EXE`**: el `.exe` listo para abrir con doble clic.
   - **`EnglishMaster_A1_A2_Installer`**: el `Setup.exe` con asistente de instalación, icono en el escritorio y el Runtime WebView2 cuando sea necesario.

### Opción 3: Compilar el `.exe` directamente en tu PC con Windows
1. Instala Python 3 desde [python.org](https://www.python.org/downloads/) (marcando *"Add Python to PATH"*).
2. Haz doble clic en **`compilar_exe_local.bat`**.
3. Al finalizar se abrirá la carpeta `dist\` con tu archivo **`EnglishMaster_A1_A2.exe`**.


## Ventana de escritorio y WebView2
- English Master utiliza **PyWebView + Microsoft Edge WebView2** para mostrar su interfaz dentro de una ventana nativa.
- No hay fallback que abra la interfaz en el navegador. Si faltan dependencias, se muestra un aviso del sistema con instrucciones.
- El instalador comprueba si WebView2 Evergreen Runtime ya está instalado. Si no lo encuentra, ejecuta el bootstrapper oficial de Microsoft de forma silenciosa.
- La versión portable incluye el mismo bootstrapper y puede instalar WebView2 si falta y el equipo tiene conexión a internet.
- Referencia oficial: [Distribuir aplicaciones WebView2](https://learn.microsoft.com/microsoft-edge/webview2/concepts/distribution).
