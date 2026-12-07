# GENIAHW-U4 — Arquitectura propuesta (TO-BE)

```mermaid
flowchart TD

    DOC[Docente] --> UI[Consola main.py]

    subgraph LG[Orquestacion LangGraph]
        A[Guardrail de entrada]
        B[Recuperar y validar fuentes]
        C[Generar ejercicio]
        D[Verificar matematicamente]
        E[Preparar y validar borrador]
        F{Aprobacion docente}
        G[Verificar integridad y enviar]
        Z[Terminacion segura]

        A -->|Permitida| B
        A -->|Rechazada| Z

        B -->|Fuentes validas| C
        B -->|Error documental| Z

        C -->|Generado| D
        C -->|Error del modelo| Z

        D -->|Corregir con presupuesto| C
        D -->|Validado| E
        D -->|Limite alcanzado| Z

        E -->|Seguro| F
        E -->|Bloqueado| Z

        F -->|Si| G
        F -->|No| Z

        G --> Z
    end

    UI --> A
    F -.->|Mostrar borrador| DOC
    DOC -.->|Decision explicita| F

    B <-->|MCP solo lectura| SB[(Supabase)]
    C <-->|Salida estructurada| GM[Gemini Flash-Lite]
    D <-->|Calculos deterministicos| SY[SymPy]

    C -.-> RES[Control de reintentos]
    B -.-> RES

    LG <-->|Checkpointer| CP[(SQLite estado)]
    C <-->|Antecedentes| ML[(SQLite historial)]

    G --> TG[Telegram Bot API]
    TG --> DEST[Destinatario autorizado]

    LG -.-> LS[LangSmith]

    classDef security fill:#fff2df,stroke:#c88929
    classDef external fill:#e8f5ed,stroke:#34865a
    classDef memory fill:#edf0f5,stroke:#64748b

    class A,E,F,G,Z security
    class SB,GM,TG,LS external
    class CP,ML memory
```

## Componentes

- LangGraph: control explicito del flujo.
- LangChain: integracion del modelo y herramientas.
- Gemini: generacion de propuestas estructuradas.
- Supabase MCP: recuperacion documental.
- SymPy: verificacion matematica.
- SQLite: persistencia de estado y antecedentes.
- Guardrails: seguridad de entrada y salida.
- Telegram: distribucion con aprobacion.
- LangSmith: observabilidad.
