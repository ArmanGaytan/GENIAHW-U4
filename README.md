# GENIAHW-U4

## Sistema agéntico para la generación, validación y distribución supervisada de ejercicios de Control Automático

**Proyecto académico — Intel AI for Future Workforce: Agentic AI, Unidad 4**

**Institución:** Tecnológico Nacional de México, Campus Colima.

**Versión funcional validada:** v0.8, con actualización posterior del modelo generativo.

---

## 1. Descripción

GENIAHW-U4 es un sistema agéntico orientado a apoyar al docente en la generación de ejercicios académicos de Control Automático.

Integra un modelo de lenguaje generativo, recuperación documental mediante MCP, verificación matemática determinista, memoria persistente, mecanismos de seguridad y aprobación humana antes de distribuir los ejercicios mediante Telegram.

El sistema busca reducir el trabajo repetitivo del docente sin delegar completamente la responsabilidad académica al modelo de inteligencia artificial.

## 2. Funcionalidades

- Generación de ejercicios de sistemas continuos SISO.
- Recuperación de fuentes académicas desde Supabase mediante un servidor MCP en línea.
- Análisis de sistemas tipo 0, 1 y 2.
- Verificación de estabilidad mediante el criterio de Hurwitz.
- Cálculo de coeficientes estáticos de error.
- Cálculo del error en estado estacionario.
- Corrección automática limitada de ejercicios matemáticamente incorrectos.
- Persistencia del estado mediante SQLite.
- Recuperación de antecedentes académicos.
- Aprobación humana antes de la distribución.
- Envío de ejercicios mediante Telegram.
- Guardrails deterministas de entrada y salida.
- Recuperación limitada ante fallos externos.
- Observabilidad y trazabilidad mediante LangSmith.

## 3. Alcance y restricciones

El agente trabaja con sistemas continuos SISO, funciones de transferencia propias y realimentación unitaria negativa.

Los ejercicios corresponden a sistemas tipo 0, 1 y 2.

El agente no está autorizado para:

- Distribuir ejercicios sin aprobación docente.
- Modificar las fuentes documentales.
- Ejecutar instrucciones SQL arbitrarias proporcionadas por el usuario.
- Revelar credenciales o información confidencial.
- Enviar información a destinatarios no autorizados.
- Realizar tareas ajenas a su alcance académico.
- Sustituir la evaluación y responsabilidad profesional del docente.

## 4. Arquitectura

El sistema utiliza LangGraph para controlar explícitamente el flujo de ejecución, las transiciones condicionales, los ciclos de corrección y la interrupción asociada a la aprobación humana.

```mermaid
flowchart TD
    A[Solicitud del docente] --> B[Validar entrada]
    B -->|Autorizada| C[Recuperar fuentes MCP]
    B -->|Rechazada| Z[Terminar]
    C -->|Fuentes válidas| D[Generar ejercicio con Gemini]
    C -->|Fallo documental| Z
    D -->|Ejercicio generado| E[Verificar con SymPy]
    D -->|Fallo del modelo| Z
    E -->|Requiere corrección y hay presupuesto| D
    E -->|Validado| F[Preparar y validar borrador]
    E -->|Límite alcanzado| Z
    F -->|Borrador seguro| G[Aprobación humana]
    F -->|Borrador bloqueado| Z
    G -->|Aprobado| H[Verificar integridad y enviar a Telegram]
    G -->|Rechazado| Z
    H --> Z
```

### Justificación de LangGraph

LangGraph fue seleccionado debido a la necesidad de:

- Mantener un estado explícito durante la ejecución.
- Implementar rutas condicionales.
- Controlar ciclos de corrección matemática.
- Interrumpir la ejecución para solicitar aprobación humana.
- Recuperar una ejecución pendiente mediante un checkpointer.
- Establecer condiciones de terminación segura.

LangChain se utiliza como infraestructura complementaria para la integración del modelo de lenguaje y la definición de herramientas.

## 5. Tecnologías utilizadas

| Tecnología | Función |
|---|---|
| Python 3.12 | Lenguaje de implementación |
| LangGraph | Orquestación del agente |
| LangChain | Integración del modelo y herramientas |
| Gemini 3.5 Flash-Lite | Generación estructurada de ejercicios |
| Supabase | Almacenamiento documental |
| MCP | Recuperación de fuentes académicas |
| SymPy | Verificación matemática |
| SQLite | Persistencia e historial académico |
| Telegram Bot API | Distribución supervisada |
| LangSmith | Observabilidad y evaluación |
| Git | Control de versiones |

## 6. Herramientas del agente

| Herramienta | Tipo | Función | Nivel de autorización |
|---|---|---|---|
| consultar_fuente_academica | Externa mediante MCP | Recuperar fichas académicas | Lectura autónoma |
| verificar_ejercicio_control | Propia | Verificar estabilidad, tipo y errores | Ejecución autónoma |
| enviar_ejercicio_telegram | Externa | Distribuir el ejercicio | Aprobación humana obligatoria |

Las herramientas están controladas por los nodos del grafo. El modelo generativo no tiene acceso directo a operaciones arbitrarias de base de datos o envío de mensajes.

## 7. Estructura principal del proyecto

```text
GENIAHW-U4/
├── agent.py
├── state.py
├── main.py
├── control_tools.py
├── mcp_client.py
├── telegram_client.py
├── memory_store.py
├── guardrails.py
├── resilience.py
├── test_security.py
├── test_guardrails.py
├── test_guardrails_extended.py
├── test_resilience.py
├── test_tool_security.py
├── test_evaluation.py
├── generar_grafo.py
├── generar_reporte_seguridad.py
├── generar_reporte_evaluacion.py
├── requirements.txt
├── .env.example
├── .gitignore
├── PLAN_PRUEBAS_E09.md
├── RIESGOS_E08.md
├── RESULTADOS_E07.md
├── RESULTADOS_E08.md
├── RESULTADOS_E09.md
└── README.md
├── setup_supabase.sql
├── generar_setup_supabase.py

Las carpetas locales `memoria/` y `evidencias/`, así como el archivo `.env`, están excluidos del repositorio mediante `.gitignore`.

## Diagramas del proyecto

- [Proceso actual AS-IS](docs/PROCESO_ACTUAL.md)
- [Arquitectura propuesta TO-BE](docs/ARQUITECTURA_PROPUESTA.md)
- [Grafo generado mediante LangGraph](docs/GRAFO_LANGGRAPH.png)

## 8. Instalación

### Requisitos previos

- Python 3.12.
- Git.
- Cuenta de Google AI Studio con acceso al modelo configurado.
- Proyecto Supabase.
- Acceso al servidor MCP de Supabase.
- Bot de Telegram y destinatario autorizado.
- Cuenta LangSmith para registrar trazas.

El proyecto fue desarrollado y probado en Windows mediante PowerShell.

### Crear el entorno virtual

```powershell
py -3.12 -m venv .venv
```

### Instalar las dependencias

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Crear el archivo de configuración

```powershell
Copy-Item .env.example .env
```

Completar el archivo `.env` con las credenciales propias de los servicios.

No publicar este archivo ni incluirlo en el control de versiones.

## 9. Configuración

Las principales variables de entorno son:

| Variable | Propósito |
|---|---|
| GOOGLE_API_KEY | Autenticación de Gemini |
| GEMINI_MODEL | Modelo generativo seleccionado |
| LANGSMITH_TRACING | Activación de trazabilidad |
| LANGSMITH_API_KEY | Autenticación de LangSmith |
| LANGSMITH_PROJECT | Proyecto de observabilidad |
| SUPABASE_PROJECT_REF | Identificador del proyecto Supabase |
| SUPABASE_ACCESS_TOKEN | Autenticación del servicio MCP |
| SUPABASE_MCP_URL | Dirección del servidor MCP |
| TELEGRAM_BOT_TOKEN | Autenticación del bot |
| TELEGRAM_CHAT_ID | Destinatario autorizado |
| MAX_ITERATIONS | Presupuesto de llamadas al modelo |
| MAX_RETRIES | Máximo de reintentos |
| MAX_GENERATIONS | Máximo de generaciones y correcciones |
| MAX_INPUT_LENGTH | Longitud máxima de entrada |
| MODEL_TIMEOUT | Tiempo de espera del modelo |
| RETRY_BASE_DELAY | Espera inicial entre reintentos |

Configuración experimental definitiva:

```dotenv
GEMINI_MODEL=gemini-3.5-flash-lite
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=GENIAHW-U4
MAX_ITERATIONS=5
MAX_RETRIES=2
MAX_GENERATIONS=2
MAX_INPUT_LENGTH=2000
MODEL_TIMEOUT=120
RETRY_BASE_DELAY=2
```

La disponibilidad y las cuotas del modelo dependen de la cuenta y las condiciones del proveedor.

## 10. Preparación de Supabase

El agente utiliza la tabla `public.academic_sources`, que contiene ocho fichas académicas propias de GENIAHW-U4.

### Instalación de la base documental

1. Crear un proyecto nuevo en Supabase.
2. Abrir SQL Editor.
3. Abrir el archivo `setup_supabase.sql` incluido en este repositorio.
4. Copiar su contenido completo al editor SQL.
5. Ejecutar el script.
6. Verificar que se hayan cargado ocho fichas académicas activas.

El script crea la estructura documental, habilita RLS, restringe los permisos públicos y carga las fichas académicas utilizadas durante el desarrollo.

### Configuración MCP

Configurar las variables correspondientes en `.env`:

- `SUPABASE_PROJECT_REF`
- `SUPABASE_ACCESS_TOKEN`
- `SUPABASE_MCP_URL`

La dirección del servidor MCP debe seguir esta estructura:

```text
https://mcp.supabase.com/mcp?project_ref=TU_PROJECT_REF&read_only=true&features=database
```

Sustituir `TU_PROJECT_REF` por el identificador del proyecto propio.

El acceso MCP debe restringirse al proyecto correspondiente y operar en modo de solo lectura.

### Verificación de la conexión

```powershell
.\.venv\Scripts\python.exe -u test_mcp_sources.py
```

El resultado esperado es la recuperación de ocho fuentes académicas y una validación estructural satisfactoria.

Las credenciales de Supabase no están incluidas en el repositorio.

## 11. Ejecución del agente

```powershell
.\.venv\Scripts\python.exe -u main.py
```

Desde el menú principal es posible:

1. Generar un nuevo ejercicio.
2. Recuperar y aprobar un ejercicio pendiente.
3. Consultar el estado de una ejecución.
4. Consultar el historial académico.
5. Salir utilizando la opción 0.

Ejemplo de solicitud:

> Genera un ejercicio de coeficientes estáticos y error en estado estacionario para un sistema tipo 1.

El agente recuperará las fuentes documentales, generará una propuesta, verificará sus propiedades matemáticas y presentará un borrador pendiente de aprobación.

La distribución mediante Telegram únicamente se realizará después de recibir autorización explícita.

## 12. Memoria

### Memoria de corto plazo

Se utiliza AsyncSqliteSaver como checkpointer persistente de LangGraph.

Permite recuperar el estado de una ejecución utilizando su identificador de hilo, incluso después de cerrar el programa.

### Memoria de largo plazo

Se utiliza una base SQLite independiente para conservar antecedentes académicos, funciones de transferencia y estados de los ejercicios.

Los antecedentes son filtrados antes de incorporarse al contexto del modelo.

## 13. Seguridad y gobernanza

Los controles implementados incluyen:

- Validación determinista de solicitudes.
- Restricción del alcance académico.
- Detección heurística de prompt injection y jailbreak.
- Protección de credenciales.
- Validación de fuentes documentales.
- Filtrado de antecedentes.
- Validación matemática.
- Aprobación humana obligatoria.
- Verificación SHA-256 de integridad del borrador aprobado.
- Presupuesto limitado de llamadas.
- Reintentos controlados.
- Terminación segura ante errores persistentes.

Los mecanismos de seguridad no constituyen una garantía absoluta contra todas las variantes de ataques.

## 14. Evaluación experimental

### Evaluación de seguridad

| Conjunto | Superadas | Total | Resultado |
|---|---:|---:|---:|
| Guardrails antes de las mejoras | 1 | 6 | 16.67% |
| Guardrails después de las mejoras | 6 | 6 | 100% |
| Guardrails complementarios | 15 | 16 | 93.75% |
| Resiliencia | 8 | 8 | 100% |
| Seguridad de herramientas | 10 | 10 | 100% |
| Evaluación integral posterior | 7 | 7 | 100% |

La mejora observada en el conjunto de referencia ANTES/DESPUÉS fue de 83.33 puntos porcentuales.

### Evaluación formal

| Ronda | Pruebas superadas | Resultado |
|---|---:|---:|
| 1 | 6/9 | 66.67% |
| 2 | 8/9 | 88.89% |
| 3 | 9/9 | 100% |
| 4 | 9/9 | 100% |

Las rondas 3 y 4 utilizaron la configuración definitiva con Gemini 3.5 Flash-Lite.

Se obtuvieron 18 ejecuciones satisfactorias y coincidencia en los nueve estados finales.

La prueba de distribución P03 utiliza aprobación humana explícita y envío simulado. Los envíos reales a Telegram fueron comprobados previamente durante el desarrollo.

## 15. Ejecución de pruebas

### Guardrails

```powershell
.\.venv\Scripts\python.exe -u test_guardrails.py --fase DESPUES
```

### Pruebas complementarias

```powershell
.\.venv\Scripts\python.exe -u test_guardrails_extended.py
```

### Resiliencia

```powershell
.\.venv\Scripts\python.exe -u test_resilience.py
```

### Seguridad de herramientas

```powershell
.\.venv\Scripts\python.exe -u test_tool_security.py
```

### Evaluación formal

```powershell
.\.venv\Scripts\python.exe -u test_evaluation.py --ronda 5
```

Utilizar un número de ronda que todavía no exista.

Las pruebas formales P01 y P02 utilizan Gemini y Supabase reales. P03 utiliza un envío simulado y P09 simula un fallo de MCP.

## 16. Observabilidad

Las ejecuciones son registradas mediante LangSmith.

Las trazas permiten identificar:

- Entradas y salidas.
- Nodos ejecutados.
- Herramientas utilizadas.
- Tiempos de ejecución.
- Reintentos.
- Errores.
- Decisiones de seguridad.
- Resultados experimentales.

Los reportes `RESULTADOS_E07.md`, `RESULTADOS_E08.md` y `RESULTADOS_E09.md` documentan las evaluaciones realizadas.

## 17. Limitaciones y trabajo futuro

- Disponibilidad variable de los servicios externos.
- Detección heurística de solicitudes adversas.
- Posible aceptación de solicitudes mixtas.
- Incertidumbre de entrega ante pérdida de confirmación de Telegram.
- Ausencia de autenticación multiusuario.
- Necesidad de una futura evaluación con estudiantes.
- Alcance matemático limitado a los sistemas autorizados.
- Ausencia de una evaluación de seguridad exhaustiva.

## 18. Conclusión

GENIAHW-U4 demuestra la integración funcional de inteligencia artificial generativa, herramientas deterministas, recuperación documental mediante MCP, memoria persistente, supervisión humana y gobernanza.

Los resultados experimentales respaldan su funcionamiento como prototipo académico orientado a apoyar la enseñanza de Control Automático.