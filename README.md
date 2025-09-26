# EcoMarket – Taller 1 · IA Generativa (Fase 3 lista para correr localmente)

**Estudiante:** Carlos Vélez  
**Materia:** IA Generativa  

Este repositorio implementa la **Fase 3: Ingeniería de Prompts** del Taller 1.  
La solución está diseñada para ejecutarse **de manera local**, utilizando un **LLM vía OpenRouter** como proveedor de API.  

Se desarrollaron dos flujos principales de atención al cliente:  
1. **Estado de pedido** (`/order-status`) con *prompt mejorado*, usando una base ficticia de 10+ pedidos.  
2. **Política de devoluciones** (`/return-policy`) con *prompt de clasificación + respuesta empática* según reglas definidas.  

---

## 1) Arquitectura

- **FastAPI** expone endpoints REST.  
- **flows.py** compone prompts (*prompt engineering*) según la tarea.  
- **llm_client.py** se conecta al modelo vía **OpenRouter API**.  
- **data/** contiene la “base de datos” de pedidos (`orders.json`) y reglas de devolución (`policies.md`).  

```
ecomarket-taller1-llm/
├─ README.md
├─ requirements.txt
├─ .env.example
├─ data/
│  ├─ orders.json
│  └─ policies.md
├─ src/
│  ├─ config.py
│  ├─ llm_client.py
│  ├─ prompt_templates.py
│  └─ flows.py
├─ api/
│  └─ main.py
└─ tests/
   └─ test_flows.py
```

---

## 2) Instalación y ejecución local

1. **Clona este repositorio** y entra en la carpeta:  
   ```bash
   git clone <url-del-repo>
   cd ecomarket-taller1-llm
   ```

2. **Crea y activa un entorno virtual**:  
   ```bash
   python -m venv .venv
   .venv\Scripts\activate    # Windows
   source .venv/bin/activate # Mac/Linux
   ```

3. **Instala dependencias**:  
   ```bash
   pip install -r requirements.txt
   ```

4. **Configura las credenciales**:  
   - Crea un archivo `.env` basado en `.env.example`.  
   - Agrega tu clave gratuita de OpenRouter:  
     ```
     OPENROUTER_API_KEY=tu_api_key_aqui
     ```  
   - Puedes obtener la clave en [https://openrouter.ai/](https://openrouter.ai/).

5. **Ejecuta la API**:  
   ```bash
   uvicorn api.main:app --reload
   ```

6. Abre la documentación en:  
   👉 `http://127.0.0.1:8000/docs`

---

## 3) Endpoints disponibles

### 3.1 `/order-status` (POST)  
Consulta el estado de un pedido.  

**Body:**
```json
{
  "tracking_number": "1003"
}
```

**Respuesta esperada:**  
Texto generado por el LLM, con un rol amable. Incluye estado actual, fecha estimada de entrega, enlace de rastreo y disculpa si hay retraso.  

---

### 3.2 `/return-policy` (POST)  
Consulta sobre devoluciones.  

**Body:**
```json
{
  "product_name": "alimentos frescos"
}
```

**Respuesta esperada:**  
El LLM determina si el producto es retornable según `policies.md` y responde con empatía y opciones claras.  