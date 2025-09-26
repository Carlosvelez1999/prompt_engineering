# Fase 1: Selección y justificación del modelo de IA

## 1.1. Modelo seleccionado
**`mistralai/mistral-7b-instruct:free` (vía OpenRouter)**

- **Tipo:** LLM instruccional (7B parámetros) optimizado para seguir prompts.
- **Acceso:** API REST (OpenRouter).
- **Uso en el taller:** Prototipado local de flujos de atención al cliente (estado de pedido y devoluciones).

## 1.2. Justificación de la elección

**Alineación con el problema:**
- El 80% de las consultas de EcoMarket son **repetitivas y estructurables** (estado de pedido, devoluciones). Un LLM **ligero y rápido** como Mistral 7B es suficiente si se acompaña de **prompts bien diseñados** y **contexto** (base de pedidos y políticas).
- Para el 20% de casos complejos, la estrategia es **“copiloto + escalamiento humano”** (no buscamos reemplazar al humano en esta fase).

**Criterios clave:**

1) **Costo y viabilidad para prototipo académico**  
   - El **tier gratuito** de OpenRouter permite experimentar sin costos iniciales en el curso.  
   - Un modelo 7B es **más económico y liviano** que modelos muy grandes, suficiente para **PoC** (prueba de concepto) de *prompt engineering*.

2) **Escalabilidad e integración**  
   - API HTTP estándar: fácil de integrar con **FastAPI**.  
   - Puede **migrarse** posteriormente a un modelo mayor (p. ej., Llama 3.x instruct) sin reescribir todo el backend.

3) **Calidad vs. tamaño**  
   - Mistral 7B Instruct ofrece **buen equilibrio** entre calidad de instrucciones y **latencia** (rápido para flujos sin generación muy larga).  
   - Para tareas de **formato controlado** (plantillas), su desempeño es competitivo si el **prompt** es claro.

4) **Privacidad y control de contexto**  
   - Para estado de pedidos y devoluciones, usamos **contexto acotado local** (JSON/Markdown), lo que **reduce alucinaciones** y protege PII (solo IDs).

**¿Por qué no uno más grande (p. ej., 70B o GPT-4/4o)?**
- Costos más altos y potencial **sobre-ingeniería** para el alcance del taller.
- Para tareas **estructuradas** y con **contexto controlado**, el **beneficio marginal** de un modelo mayor no justifica el incremento de costo/latencia en esta etapa.

**¿Por qué no herramientas puramente reglas (sin LLM)?**
- Las reglas sirven para **validación** (p. ej., “producto perecedero → no retornable”), pero el **tono empático** y la **reformulación flexible** ante variaciones del usuario se **benefician** de un LLM instruccional.

---

## 1.3. Arquitectura propuesta (PoC local con OpenRouter)

```
Cliente (web/docs) 
      │  POST /order-status   POST /return-policy
      ▼
FastAPI (api/main.py)
      │
      ├── Flujos y plantillas (src/flows.py, prompt_templates.py)
      │       ├─ Inyecta contexto controlado (data/orders.json, data/policies.md)
      │       └─ Aplica guardrails (longitud, formato, rol)
      │
      └── Cliente LLM (src/llm_client.py)
              └─ OpenRouter API (mistralai/mistral-7b-instruct:free)
```

**Puntos clave del diseño:**
- **Contexto local**: Orders y políticas viven en `data/`. Se insertan en el prompt como “base de conocimiento” temporal.  
- **Plantillas de prompt**: rol, estilo, estructura de respuesta (estado, ETA, link; o elegibilidad de devoluciones + empatía).  
- **Guardrails mínimos**: límite de tokens, formato esperado (JSON/markdown), desambiguación si faltan datos.  
- **Escalamiento humano**: si el caso es complejo/ambiguo, se devuelve un **mensaje de escalamiento**.

---

## 1.4. Plan de evaluación técnica (PoC)

**KPIs** (para pruebas internas sobre un set de 30–50 consultas sintéticas):
- **Exactitud de estado** (coincidencia con `orders.json`): ≥95%  
- **Cumplimiento de reglas de devolución** (vs. `policies.md`): ≥95%  
- **Tasa de escalamiento** (marcada cuando falta contexto o hay ambigüedad esperada): 10–20%  
- **Tiempo de respuesta**: < 2 s por consulta promedio en PoC (variable por red/modelo)  
- **Consistencia de formato** (campos presentes/orden): ≥95%

**Metodología:**
- *Golden set* de prompts ↔ respuestas esperadas.  
- Chequeos automáticos (tests) para **formato** y **campos obligatorios**.  
- Revisión manual de **tono/empatía** en una muestra (p. ej., 20 casos).

---

# Fase 2: Fortalezas, limitaciones y riesgos éticos

## 2.1. Fortalezas de la solución

1) **Cobertura de FAQs (≈80%)**  
   - Responde rápidamente consultas repetitivas (estado de pedido, elegibilidad de devolución, plazos), reduciendo TTR y carga del equipo.

2) **Consistencia y estilo**  
   - Prompts definen un **rol amable y claro**, mejorando la **experiencia del cliente** y reduciendo variabilidad entre agentes.

3) **Simplicidad de despliegue**  
   - API HTTP + archivo `.env` → fácil de correr local para el taller y de integrar en un backend real.

4) **Coste contenido**  
   - Uso de **mistral-7b-instruct:free** en OpenRouter para pruebas; coste controlado y suficiente para un **prototipo** académico.

5) **Privacidad por diseño (PoC)**  
   - **No** se envía PII; se usan **IDs anónimos** y contexto mínimo necesario.

---

## 2.2. Limitaciones

1) **Casos complejos (≈20%)**  
   - Quejas sensibles, reembolsos excepcionales, fraudes, problemas logísticos multi-actor requieren **empatía avanzada y criterio humano**.

2) **Dependencia de la calidad del contexto**  
   - Si `orders.json` o `policies.md` están desactualizados o incompletos, el LLM puede **errar**; por eso se requieren **validaciones**.

3) **Variabilidad del modelo gratuito**  
   - El *tier free* puede tener **límites de tasa** o **latencias** variables. Para producción se recomendaría **plan de pago** o despliegue dedicado.

4) **No es RAG completo**  
   - En este PoC, el contexto se inyecta desde archivos locales. Una solución empresa requeriría **RAG** (búsqueda semántica + fragmentación + *caching*).

---

## 2.3. Riesgos éticos y mitigaciones

### a) Alucinaciones / invención de datos  
- **Riesgo:** El modelo “invente” estados de pedidos o políticas inexistentes.  
- **Mitigación:**  
  - **Contexto controlado** (solo `orders.json`/`policies.md` “oficiales”).  
  - Restringir el prompt: “Si un dato no está en el contexto, dilo explícitamente y sugiere escalamiento.”  
  - Validar campos críticos en backend (p. ej., `tracking_number` debe existir).

### b) Sesgos y trato desigual  
- **Riesgo:** Respuestas con sesgos del preentrenamiento (lenguaje, trato).  
- **Mitigación:**  
  - Prompts con **política de lenguaje inclusivo/neutral**.  
  - **Revisión periódica** de outputs (red-teaming).  
  - **Plantillas** con tono consistente y **prohibiciones** explícitas (ej.: no usar calificativos o estereotipos).

### c) Privacidad y cumplimiento  
- **Riesgo:** Exposición de PII o incumplimiento (p. ej., GDPR/LGPD).  
- **Mitigación:**  
  - No enviar PII al LLM; usar **IDs** y **tokenización** de datos sensibles.  
  - Registrar y auditar solo metadatos necesarios.  
  - En producción, **evaluar Términos** del proveedor y **Data Processing Addendum**.

### d) Transparencia y expectativas del cliente  
- **Riesgo:** Confusión si el cliente no sabe que interactúa con un asistente IA.  
- **Mitigación:**  
  - Mensaje claro: “Asistente virtual de EcoMarket.”  
  - Ofrecer **ruta de escalamiento** a humano siempre disponible.

### e) Impacto laboral  
- **Riesgo:** Preocupación por reemplazo de agentes.  
- **Mitigación:**  
  - Enfoque **“copiloto”**: el sistema **filtra y prepara** respuestas de rutina; los agentes se enfocan en casos de alto valor.  
  - Capacitación y **KPIs de colaboración IA–humano**.

---

## 2.4. Salvaguardas técnicas (guardrails mínimos del PoC)

- **Validación de entrada**: `tracking_number` requerido y existente antes de consultar al LLM.  
- **Límites de prompt**: recorte de contexto y longitud máxima.  
- **Plantillas estrictas**: secciones explícitas (estado, ETA, link / elegibilidad, pasos, tono empático).  
- **Respuestas estructuradas**: pedir **JSON o Markdown** con campos fijos para facilitar validación downstream.  
- **Manejo de incertidumbre**: si falta información → “No encuentro el pedido con ese número. ¿Desea verificar el ID o escalar a un agente?”  
- **Logs de auditoría**: guardar solo lo necesario (sin PII).

---

## 2.5. Hoja de ruta a producción (alto nivel)

1) **RAG** (búsqueda semántica + fragmentación de políticas y pedidos reales).  
2) **Verificación de hechos** (post-procesado que compara la respuesta con la fuente).  
3) **Controles de seguridad** (filtros de salida, *rate limiting*, retención de datos).  
4) **Observabilidad** (telemetría de prompts/respuestas, *feedback* de agentes).  
5) **A/B testing** de modelos (Mistral 7B vs. variantes instruct) y **finetuning ligero** si fuese necesario.  

---

**Conclusión:**  
Para el alcance académico de EcoMarket, **`mistralai/mistral-7b-instruct:free`** ofrece **excelente relación costo–beneficio** y la **calidad suficiente** para cubrir el 80% de consultas repetitivas cuando se combina con **prompts diseñados** y **contexto controlado**. El diseño propuesto es **escalable**, respeta **privacidad por defecto**, y sienta bases para evolucionar hacia una solución **enterprise** (RAG, verificación de hechos, monitoreo y gobierno del modelo).
