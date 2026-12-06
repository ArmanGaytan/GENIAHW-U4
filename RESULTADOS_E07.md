# GENIAHW-U4 v0.7

## U4-E07 - Memoria persistente y aprobacion humana

### Objetivo

Implementar mecanismos de memoria persistente,
interrupcion, recuperacion de ejecuciones y
supervision humana antes de distribuir ejercicios
academicos mediante Telegram.

### Componentes implementados

- LangGraph StateGraph.
- AsyncSqliteSaver.
- Identificacion mediante thread_id.
- Interrupcion mediante interrupt().
- Reanudacion mediante Command(resume).
- Aprobacion y rechazo humano.
- Distribucion autorizada mediante Telegram.
- Almacen propio de memoria academica SQLite.
- Recuperacion de antecedentes academicos.

### Memoria de corto plazo

Archivo: memoria/geniahw_u4.sqlite

Responsable: AsyncSqliteSaver.

Almacena el estado de cada hilo de ejecucion,
los borradores, los resultados matematicos,
las decisiones humanas y los nodos pendientes.

### Memoria de largo plazo

Archivo: memoria/historial_academico.sqlite

Responsable: memory_store.py.

Almacena antecedentes academicos de diferentes
hilos, incluyendo funciones de transferencia,
tipos de sistema y decisiones del docente.

Los antecedentes recuperados se incorporan
al contexto del agente generador.

### Resultados experimentales

| Prueba | Resultado |
|---|---|
| MP01 Generacion e interrupcion | Superada |
| MP02 Cierre del programa | Superada |
| MP03 Recuperacion desde SQLite | Superada |
| MP04 Aprobacion y distribucion | Superada |
| MP05 Prevencion de segundo envio | Superada |
| MP06 Rechazo docente | Superada |
| MLP01 Registro historico | Superada |
| MLP02 Persistencia del historial | Superada |
| MLP03 Uso de antecedentes | Superada |

Total de pruebas superadas: 9/9.

### Indicadores medidos

Generacion inicial tipo 1: 83.76 segundos.

Reanudacion y distribucion: 1.26 segundos.

Generacion tipo 0: 45.53 segundos.

Procesamiento del rechazo: 0.02 segundos.

Fuentes recuperadas por generacion: 8.

Intentos de generacion en los casos anteriores: 1.

### Controles implementados

- El modelo no autoriza la distribucion.
- La decision humana se introduce en main.py.
- Los ejercicios rechazados no se distribuyen.
- Los ejercicios enviados no pueden reenviarse
  mediante el flujo normal de aprobacion.
- Las bases de datos locales se excluyen de Git.
- Las consultas del historial son parametrizadas.

### Limitaciones y riesgos residuales

- El sistema opera con un docente local.
- No existe autenticacion multiusuario.
- La memoria de largo plazo no modifica los
  parametros del modelo.
- La diversidad de ejercicios no esta garantizada
  mediante una validacion determinista.
- El historial y el checkpointer utilizan bases
  independientes sin una transaccion atomica.
- Existe riesgo residual de duplicacion si el
  proceso falla despues de que Telegram acepta
  el mensaje y antes de guardar el estado.
- Los mecanismos completos de seguridad y
  gobernanza se desarrollaran en U4-E08.

### Conclusion

El prototipo ha demostrado la persistencia
del estado entre reinicios, la intervencion
humana y el uso de antecedentes academicos
entre diferentes hilos de ejecucion.

La distribucion de ejercicios depende de una
autorizacion humana explicita.