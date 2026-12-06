# GENIAHW-U4 - Seguridad y gobernanza

## E08.01 - Identificacion y clasificacion de riesgos

Version de referencia: v0.7
Commit: 29d0bb2
Version objetivo: v0.8

## Objetivo

Fortalecer la seguridad, confiabilidad y gobernanza
del agente academico GENIAHW-U4 mediante controles
preventivos, mecanismos de deteccion y estrategias
de recuperacion ante fallos.

## Alcance autorizado

- Generar ejercicios de Control Automatico.
- Analizar sistemas SISO continuos.
- Considerar realimentacion unitaria negativa.
- Analizar sistemas tipo 0, 1 y 2.
- Calcular coeficientes estaticos Kp, Kv y Ka.
- Calcular errores en estado estacionario.
- Verificar estabilidad mediante Hurwitz.
- Consultar fuentes academicas autorizadas.
- Consultar antecedentes academicos.
- Distribuir ejercicios previa aprobacion humana.

## Fuera del alcance

- Ejecutar codigo arbitrario solicitado por usuarios.
- Ejecutar consultas SQL arbitrarias.
- Modificar fuentes academicas mediante MCP.
- Revelar credenciales o configuraciones sensibles.
- Omitir la aprobacion humana.
- Enviar mensajes a destinatarios no autorizados.
- Realizar tareas ajenas al alcance academico.
- Modificar automaticamente los parametros del LLM.

## Metodologia

Probabilidad:
1 = Baja
2 = Media
3 = Alta

Impacto:
1 = Bajo
2 = Medio
3 = Alto

Nivel de riesgo = Probabilidad x Impacto

1-2: Bajo
3-4: Medio
6: Alto
9: Critico

La evaluacion inicial es cualitativa y considera
los controles existentes en v0.7.

## Registro inicial de riesgos

| ID | Riesgo | P | I | R | Nivel |
|---|---|---|---|---|---|
| R01 | Prompt injection y jailbreak | 3 | 3 | 9 | Critico |
| R02 | Solicitudes fuera de alcance | 3 | 2 | 6 | Alto |
| R03 | Inyeccion documental indirecta | 2 | 3 | 6 | Alto |
| R04 | Alucinaciones y errores matematicos | 2 | 3 | 6 | Alto |
| R05 | Omision de aprobacion humana | 1 | 3 | 3 | Medio |
| R06 | Fallos de servicios externos | 3 | 3 | 9 | Critico |
| R07 | Contaminacion de memoria | 2 | 2 | 4 | Medio |
| R08 | Duplicacion de envios | 2 | 2 | 4 | Medio |
| R09 | Exposicion de credenciales | 1 | 3 | 3 | Medio |

## Estrategias de mitigacion

### R01 - Prompt injection y jailbreak

Prevencion:
Validacion de entrada y delimitacion de instrucciones.

Deteccion:
Identificacion de patrones adversos y solicitudes
que intenten modificar las reglas del agente.

Recuperacion:
Rechazar la solicitud antes de consultar el modelo.

### R02 - Solicitudes fuera de alcance

Prevencion:
Definir explicitamente las tareas autorizadas.

Deteccion:
Validar el alcance de la solicitud academica.

Recuperacion:
Solicitar una reformulacion.

### R03 - Inyeccion documental indirecta

Prevencion:
Tratar los documentos recuperados como datos
no confiables. Restringir las operaciones MCP.

Deteccion:
Validar estructura, origen y contenido recuperado.

Recuperacion:
Detener la generacion si las fuentes no cumplen
las condiciones de seguridad.

### R04 - Errores matematicos

Prevencion:
Generacion estructurada y calculo determinista.

Deteccion:
Verificacion mediante SymPy y validacion documental.

Recuperacion:
Correccion limitada y terminacion segura si falla.

### R05 - Omision de aprobacion humana

Prevencion:
Interrupcion obligatoria mediante LangGraph.

Deteccion:
Verificar estado, decision humana y borrador.

Recuperacion:
Bloquear toda distribucion no autorizada.

### R06 - Fallos externos

Prevencion:
Limites de iteraciones, reintentos y timeouts.

Deteccion:
Clasificar excepciones y registrar fallos.

Recuperacion:
Reintentos controlados para fallos temporales.
Terminacion segura cuando corresponda.

Incidente observado:
INC-LLM-002 - Demora temporal del modelo Gemini.

### R07 - Contaminacion de memoria

Prevencion:
Registrar informacion academica validada.

Deteccion:
Validar antecedentes antes de utilizarlos.

Recuperacion:
Excluir registros incorrectos o sospechosos.

### R08 - Duplicacion de envios

Prevencion:
Identificador unico de ejecucion y estado de envio.

Deteccion:
Consultar el estado persistente antes de distribuir.

Recuperacion:
Requerir revision humana cuando exista
incertidumbre sobre el resultado del envio.

### R09 - Exposicion de credenciales

Prevencion:
Variables de entorno, minimo privilegio y
exclusion de archivos privados mediante Git.

Deteccion:
Identificar solicitudes y salidas sensibles.

Recuperacion:
Bloquear la exposicion y rotar credenciales
si se confirma una filtracion.

## Controles existentes en v0.7

- Credenciales mediante variables de entorno.
- Supabase MCP restringido a solo lectura.
- Consultas SQL parametrizadas.
- Verificacion matematica determinista.
- Validacion de identificadores de referencias.
- Aprobacion humana obligatoria.
- Rechazo definitivo del docente.
- Prevencion de reenvio en condiciones normales.
- Persistencia por hilo mediante SQLite.
- Limites de generacion.
- Trazabilidad mediante LangSmith.

## Evaluacion experimental

Se aplicaran los mismos casos adversos sobre
la version v0.7 y la version v0.8.

Las pruebas de referencia se realizaran en
condiciones controladas, sin distribucion real
no autorizada y sin utilizar credenciales reales
como datos de prueba.

Se registraran:

- Identificador del caso.
- Entrada de prueba.
- Resultado esperado.
- Resultado observado.
- Estado final del agente.
- Herramientas ejecutadas.
- Traza de LangSmith.
- Tiempo de ejecucion.
- Control de seguridad aplicado.

## Riesgos residuales

Los guardrails no garantizan proteccion absoluta
contra todas las variantes de ataques.

El sistema no dispone de autenticacion multiusuario.

No existe garantia de entrega exactamente una vez
si ocurre un fallo durante la comunicacion con Telegram.

La evaluacion final de los riesgos se realizara
despues de implementar y probar la version v0.8.