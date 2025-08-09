# 🏆 SME Scoring Backend - Multi-Agent System para Scoring Crediticio Alternativo

Un sofisticado **sistema backend multi-agente** construido con **CrewAI** y **GitHub Models (GPT-4o)** para analizar y calificar la solvencia crediticia de PyMEs en Ecuador usando fuentes de datos alternativos.

## 🎯 Visión General

Este sistema democratiza el acceso al crédito evaluando PyMEs usando fuentes de datos alternativos más allá de los estados financieros tradicionales:

- **Análisis de reputación digital** desde redes sociales y reseñas online
- **Evaluación de salud financiera** usando métricas avanzadas  
- **Análisis de estabilidad empresarial** basado en factores operacionales
- **Simulaciones what-if** para planificación de mejoras
- **Q&A en lenguaje natural** para explicar resultados

## 🏗️ Arquitectura Real del Sistema

### 📊 Diagrama de Arquitectura

```
┌─────────────────────────────────────────────────────────────────┐
│                    FRONTEND / API CLIENT                        │
│                     (Postman, Browser)                         │
└─────────────────────┬───────────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────────┐
│                    FASTAPI SERVER                              │
│                  (Puerto 8000)                                 │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌───────────┐ │
│  │Health Routes│ │Scoring Routes│ │Simulation   │ │Q&A Routes │ │
│  │             │ │             │ │Routes       │ │           │ │
│  └─────────────┘ └─────────────┘ └─────────────┘ └───────────┘ │
└─────────────────────┬───────────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────────┐
│                MULTI-AGENT LAYER (CrewAI)                      │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌───────────┐ │
│  │DataIngest   │ │Financial    │ │Reputation   │ │Scoring    │ │
│  │Agent        │ │Analysis     │ │Agent        │ │Agent      │ │
│  │             │ │Agent        │ │             │ │(Orquesta) │ │
│  └─────────────┘ └─────────────┘ └─────────────┘ └───────────┘ │
└─────────────────────┬───────────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────────┐
│                 INTELIGENCIA ARTIFICIAL                        │
│            GitHub Models API (GPT-4o)                          │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │  LLM Service + CrewAI Config Service                        │ │
│  │  ├── Configuración GitHub Models                           │ │
│  │  ├── Eliminación dependencias OpenAI                       │ │
│  │  ├── LiteLLM + LangChain integration                       │ │
│  │  └── Fallback Demo Mode                                    │ │
│  └─────────────────────────────────────────────────────────────┘ │
└─────────────────────┬───────────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────────┐
│                 MACHINE LEARNING LAYER                         │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │  ML Service (Random Forest)                                │ │
│  │  ├── 12 Features (Financial + Digital)                     │ │
│  │  ├── 1000 PyMEs sintéticas ecuatorianas                    │ │
│  │  ├── Clasificación binaria/ternaria                        │ │
│  │  └── StandardScaler + Feature Engineering                  │ │
│  └─────────────────────────────────────────────────────────────┘ │
└─────────────────────┬───────────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────────┐
│                     DATA LAYER                                 │
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────────┐ │
│  │   SQLite DB     │ │  Pickle Models  │ │   Web Scraping      │ │
│  │  ┌───────────┐  │ │  ┌───────────┐  │ │  ┌───────────────┐  │ │
│  │  │Companies  │  │ │  │ML Model   │  │ │  │ScrapingService│  │ │
│  │  │Financial  │  │ │  │Scaler     │  │ │  │NLP Service    │  │ │
│  │  │Reputation │  │ │  │Features   │  │ │  │(Simulado)     │  │ │
│  │  └───────────┘  │ │  └───────────┘  │ │  └───────────────┘  │ │
│  └─────────────────┘ └─────────────────┘ └─────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

### 🤖 Sistema Multi-Agente (4 Agentes Especializados)

1. **DataIngestAgent** - Recolecta y normaliza datos de múltiples fuentes
   - Validación de información empresarial
   - Recolección de datos de reputación digital
   - Normalización y control de calidad de datos

2. **FinancialAnalysisAgent** - Procesa estados financieros y calcula métricas clave
   - Cálculo de ratios financieros (liquidez, rentabilidad, apalancamiento)
   - Análisis de salud financiera
   - Identificación de indicadores de riesgo

3. **ReputationAgent** - Analiza presencia online y sentimiento de clientes
   - Web scraping simulado de reseñas y redes sociales
   - Análisis de sentimiento en español
   - Score de presencia digital

4. **ScoringAgent** - Genera scores de riesgo usando modelos ML + análisis LLM
   - Coordinación de todos los agentes
   - Fusión inteligente ML + IA
   - Explicaciones detalladas en español
   - Recomendaciones personalizadas

### 🛠️ Stack Tecnológico Real

- **Backend API**: FastAPI + Uvicorn
- **Multi-agent Framework**: CrewAI 
- **LLM Provider**: GitHub Models API (GPT-4o)
- **LLM Orchestration**: LangChain + LiteLLM
- **Database**: SQLite (desarrollo)
- **ML Models**: scikit-learn (Random Forest)
- **Feature Engineering**: Pandas + NumPy
- **Web Scraping**: Simulado (BeautifulSoup4 para producción)
- **NLP**: Análisis de sentimiento personalizado
- **Configuración**: Pydantic Settings

## 🚀 Inicio Rápido

### Prerrequisitos

- Python 3.13+
- GitHub API Token (para acceso a GitHub Models)
- Git Bash / PowerShell (Windows)

### Configuración e Instalación

1. **Clonar y configurar**:
```bash
git clone <repository-url>
cd backend
```

2. **Ejecutar setup automático**:
```bash
# Windows
setup.bat

# Linux/Mac
chmod +x setup.sh
./setup.sh
```

3. **Configurar token de GitHub Models**:
```bash
# Crear archivo .env
cp .env.example .env

# Editar .env y agregar:
GITHUB_TOKEN=tu_token_de_github_aqui
DEMO_MODE=false  # true para modo demo sin API
```

4. **Iniciar la aplicación**:
```bash
# Windows
start.bat

# Linux/Mac
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Puntos de Acceso

- **Documentación API**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/api/v1/health
- **API Interactiva**: http://localhost:8000/redoc

## 📊 Endpoints de la API

### Endpoints Principales (15+ Operativos)

| Endpoint | Método | Descripción | Estado |
|----------|--------|-------------|--------|
| `/api/v1/health` | GET | Verificación de salud del sistema | ✅ |
| `/api/v1/scoring/score` | POST | Generar score de riesgo para PyME | ✅ |
| `/api/v1/scoring/factors` | POST | Desglose de factores de riesgo | ✅ |
| `/api/v1/scoring/batch` | POST | Scoring de múltiples empresas | ✅ |
| `/api/v1/simulation/simulate` | POST | Ejecutar escenarios what-if | ✅ |
| `/api/v1/simulation/scenarios` | GET | Obtener escenarios predefinidos | ✅ |
| `/api/v1/qa/ask` | POST | Preguntas sobre resultados de scoring | ✅ |
| `/api/v1/qa/explain` | POST | Explicaciones detalladas | ✅ |
| `/api/v1/companies/profile` | POST | Crear perfil de empresa | ✅ |
| `/api/v1/companies/{id}` | GET | Obtener información de empresa | ✅ |

### Ejemplos de Uso de la API

#### 1. Generar Score de Riesgo

```bash
curl -X POST "http://localhost:8000/api/v1/scoring/score" \
  -H "Content-Type: application/json" \
  -d '{
    "company_info": {
      "name": "TechStart Ecuador",
      "ruc": "1234567890001",
      "industry": "technology",
      "years_in_business": 3,
      "employee_count": 15,
      "location": "Quito",
      "website": "www.techstart.com.ec",
      "social_media": ["@techstart_ec"]
    },
    "financial_data": {
      "revenue": 500000.0,
      "expenses": 400000.0,
      "assets": 600000.0,
      "liabilities": 300000.0,
      "cash_flow": 100000.0,
      "payment_history_score": 85.0
    }
  }'
```

**Respuesta Esperada:**
```json
{
  "status": "success",
  "data": {
    "score": 73.5,
    "risk_level": "MODERATE",
    "confidence": 0.89,
    "recommended_credit_amount": 45000.0,
    "factors": {
      "financial_health": 45.2,
      "digital_reputation": 30.1,
      "business_stability": 24.7
    },
    "explanation": "La empresa muestra estabilidad financiera moderada con buena presencia digital...",
    "detailed_analysis": "Análisis completo de CrewAI...",
    "ml_insights": {
      "feature_importance": {
        "profit_margin": 0.25,
        "debt_ratio": 0.20,
        "web_presence_score": 0.15
      }
    }
  },
  "metadata": {
    "run_id": "uuid-here",
    "execution_time": 3.245,
    "timestamp": "2025-08-09T02:00:00Z"
  }
}
```

#### 2. Ejecutar Simulación What-If

```bash
curl -X POST "http://localhost:8000/api/v1/simulation/simulate" \
  -H "Content-Type: application/json" \
  -d '{
    "base_request": {
      "company_info": { /* mismos datos de arriba */ },
      "financial_data": { /* mismos datos de arriba */ }
    },
    "scenarios": {
      "revenue_growth_20": {
        "financial_data.revenue": {"percentage_change": 20}
      },
      "cost_reduction_10": {
        "financial_data.expenses": {"percentage_change": -10}
      },
      "combined_improvement": {
        "financial_data.revenue": {"percentage_change": 15},
        "financial_data.expenses": {"percentage_change": -5}
      }
    }
  }'
```

#### 3. Hacer Preguntas sobre Resultados

```bash
curl -X POST "http://localhost:8000/api/v1/qa/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "¿Por qué recibí una calificación de riesgo moderado y cómo puedo mejorarlo?",
    "scoring_result": { /* resultado del scoring anterior */ },
    "context": {
      "company_name": "TechStart Ecuador",
      "focus_area": "improvement_strategies"
    }
  }'
```

## 🎮 Modo Demo Completo

La aplicación incluye un modo demo comprensivo con datos sintéticos para hackathons:

```bash
# Habilitar modo demo (en .env)
DEMO_MODE=true
GITHUB_TOKEN=optional  # No requerido en modo demo
```

**Características del Demo**:
- ✅ Generación de datos sintéticos de empresas ecuatorianas
- ✅ Resultados de web scraping simulados
- ✅ Tiempos de respuesta rápidos (<2 segundos)
- ✅ Escenarios pre-configurados de ejemplo
- ✅ Llamadas a servicios externos simuladas
- ✅ 4 agentes funcionando completamente
- ✅ ML + IA sin dependencias externas

### 🧪 Datos de Prueba Incluidos

El sistema incluye perfiles de PyMEs ecuatorianas pre-configurados:

```json
{
  "tech_startup": {
    "name": "InnovaTech Quito",
    "industry": "technology",
    "years_in_business": 2,
    "expected_score": "65-75 (MODERATE)"
  },
  "manufacturing_sme": {
    "name": "Textiles Andes",
    "industry": "manufacturing", 
    "years_in_business": 8,
    "expected_score": "70-85 (LOW-MODERATE)"
  },
  "agriculture_coop": {
    "name": "CoopCacao Ecuador",
    "industry": "agriculture",
    "years_in_business": 12,
    "expected_score": "60-75 (MODERATE)"
  }
}
```

## 🔧 Configuración Detallada

### Variables de Entorno

| Variable | Descripción | Default | Requerido |
|----------|-------------|---------|-----------|
| `DEMO_MODE` | Habilita modo demo con datos sintéticos | `true` | No |
| `GITHUB_TOKEN` | Token de GitHub para API de Models | - | Sí (producción) |
| `ENVIRONMENT` | Entorno de ejecución | `development` | No |
| `LOG_LEVEL` | Nivel de logging | `INFO` | No |
| `LLM_MODEL` | Modelo de IA a usar | `gpt-4o` | No |
| `LLM_TEMPERATURE` | Temperatura del modelo | `0.1` | No |
| `DATABASE_URL` | URL de conexión a base de datos | SQLite local | No |

### Configuración de GitHub Models

1. **Obtener token de GitHub**:
   - Ve a GitHub Settings → Developer settings → Personal access tokens
   - Crea un token con permisos de "repo" y "user"

2. **Configurar en el entorno**:
```bash
# En .env
GITHUB_TOKEN="ghp_tu_token_aqui"
DEMO_MODE=false

# En variables de entorno
export GITHUB_TOKEN="ghp_tu_token_aqui"
```

3. **Verificar conexión**:
```bash
# Ejecutar test de conectividad
python test_github_models_connection.py
```

### 🏗️ Arquitectura de Datos

#### Modelo de Datos ML (12 Features)

```python
features = {
    # FINANCIERAS (60% peso)
    "revenue": float,              # Ingresos anuales
    "profit_margin": float,        # (ingresos - gastos) / ingresos
    "debt_ratio": float,           # pasivos / activos  
    "current_ratio": float,        # activos / pasivos
    "cash_flow_ratio": float,      # flujo_caja / ingresos
    "payment_history_score": float, # 0-100 historial pagos
    
    # REPUTACIÓN DIGITAL (25% peso)
    "web_presence_score": float,   # 0-100 presencia web
    "sentiment_score": float,      # -1 a 1 sentimiento
    "online_reviews_count": int,   # cantidad reseñas
    "average_rating": float,       # 1-5 rating promedio
    
    # ESTABILIDAD EMPRESARIAL (15% peso)
    "years_in_business": int,      # años operando
    "employee_count": int          # número empleados
}
```

#### Esquema de Base de Datos

```sql
-- Empresas
CREATE TABLE companies (
    id UUID PRIMARY KEY,
    name VARCHAR(255),
    ruc VARCHAR(13),
    industry VARCHAR(100),
    created_at TIMESTAMP
);

-- Datos Financieros
CREATE TABLE financial_records (
    id UUID PRIMARY KEY,
    company_id UUID REFERENCES companies(id),
    revenue DECIMAL(15,2),
    expenses DECIMAL(15,2),
    assets DECIMAL(15,2),
    liabilities DECIMAL(15,2),
    record_date DATE
);

-- Resultados de Scoring
CREATE TABLE scoring_results (
    id UUID PRIMARY KEY,
    company_id UUID REFERENCES companies(id),
    score DECIMAL(5,2),
    risk_level VARCHAR(20),
    confidence DECIMAL(4,3),
    created_at TIMESTAMP
);
```

## 🧪 Testing y Validación

### Ejecutar Pruebas

```bash
# Activar entorno virtual
source venv/bin/activate  # Linux/Mac
# o
.\venv\Scripts\activate   # Windows

# Ejecutar todas las pruebas
pytest app/tests/ -v

# Pruebas específicas
python test_ml_service.py              # Probar ML Service
python test_crewai_github_models.py    # Probar agentes CrewAI
python test_github_models_connection.py # Probar conexión GitHub Models

# Pruebas con cobertura
pytest --cov=app app/tests/
```

### Scripts de Validación Incluidos

1. **test_ml_service.py** - Valida el motor de ML
   - Entrenamiento del modelo Random Forest
   - Predicciones con datos sintéticos
   - Manejo de clasificación binaria/ternaria

2. **test_crewai_github_models.py** - Valida agentes IA
   - Configuración de GitHub Models
   - Inicialización de 4 agentes
   - Ejecución de tareas simples

3. **test_github_models_connection.py** - Valida conectividad
   - Autenticación con GitHub API
   - Llamadas a GPT-4o
   - Manejo de errores y fallbacks

### Health Checks del Sistema

- **API Health**: `GET /api/v1/health`
- **Agents Status**: `GET /api/v1/agents/status`
- **ML Model Status**: Incluido en health check
- **GitHub Models**: Validación automática al inicio

```bash
# Verificar salud completa del sistema
curl http://localhost:8000/api/v1/health
```

Respuesta esperada:
```json
{
  "status": "healthy",
  "timestamp": "2025-08-09T02:00:00Z",
  "components": {
    "api": "ok",
    "database": "ok", 
    "ml_model": "ok",
    "github_models": "ok",
    "agents": "ok"
  },
  "version": "1.0.0"
}
```

## 📈 Monitoreo y Observabilidad

### Logging Estructurado

El sistema utiliza logging JSON estructurado para facilitar el monitoreo:

```json
{
  "event": "Risk scoring completed successfully",
  "logger": "app.agents.scoring_agent", 
  "level": "info",
  "timestamp": "2025-08-09T02:00:00Z",
  "company": "TechStart Ecuador",
  "score": 73.5,
  "risk_level": "MODERATE",
  "run_id": "uuid-here",
  "execution_time": 3.245
}
```

### Métricas de Performance

| Métrica | Valor Típico | Descripción |
|---------|--------------|-------------|
| Scoring Latency | 2-5 segundos | Tiempo total de scoring |
| ML Prediction | <100ms | Predicción del modelo |
| LLM Analysis | 1-3 segundos | Análisis de GPT-4o |
| Agent Coordination | <500ms | Orquestación de agentes |
| Memory Usage | <512MB | Uso de memoria promedio |

### Trazabilidad de Requests

Cada request tiene un `run_id` único que permite rastrear:
- Flujo completo de procesamiento
- Tiempo de ejecución por componente  
- Errores y warnings específicos
- Resultados intermedios de agentes

```python
# Ejemplo de trazabilidad
{
  "run_id": "88b43847-d3cb-4832-87b8-051723865b52",
  "execution_flow": [
    "data_ingest_agent → 1.2s",
    "financial_analysis_agent → 0.8s", 
    "reputation_agent → 0.9s",
    "ml_service → 0.1s",
    "scoring_agent → 2.1s"
  ],
  "total_time": "5.1s"
}
```

## � Despliegue y Escalamiento

### Despliegue Local para Hackathon

```bash
# Setup completo en un comando
git clone <repo> && cd backend && setup.bat && start.bat
```

### Configuración de Producción

```bash
# Variables de entorno para producción
DEMO_MODE=false
GITHUB_TOKEN=tu_token_real
ENVIRONMENT=production
LOG_LEVEL=INFO
DATABASE_URL=postgresql://user:pass@host:5432/sme_scoring
```

### Escalamiento Horizontal

El sistema está diseñado para escalar:

- **API Layer**: Múltiples instancias de FastAPI detrás de load balancer
- **Agents**: Cada agente puede ejecutarse independientemente  
- **ML Models**: Cacheable y paralelizable
- **Database**: Soporte para read replicas
- **LLM Calls**: Rate limiting y pooling de conexiones

### Consideraciones de Performance

```python
# Optimizaciones implementadas
- Async/await en todos los endpoints
- Lazy loading de modelos ML
- Pooling de conexiones LLM
- Caching de resultados frecuentes
- Configuración de timeouts apropiados
- Fallbacks para servicios externos
```

## 📚 Documentación de la API

### Documentación Interactiva

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Formato de Respuestas

Todas las respuestas siguen una estructura JSON consistente:

```json
{
  "status": "success|error",
  "data": {
    "score": 73.5,
    "risk_level": "MODERATE",
    "confidence": 0.89,
    "explanation": "...",
    "factors": {...}
  },
  "metadata": {
    "run_id": "uuid-único",
    "execution_time": 3.245,
    "timestamp": "2025-08-09T02:00:00Z",
    "agent_name": "scoring_agent"
  }
}
```

### Códigos de Error

| Código | Significado | Descripción |
|--------|------------|-------------|
| 200 | Success | Operación exitosa |
| 400 | Bad Request | Datos de entrada inválidos |
| 422 | Validation Error | Error de validación Pydantic |
| 500 | Internal Error | Error interno del servidor |
| 503 | Service Unavailable | GitHub Models no disponible |

## 🤝 Contribución

### Estructura del Código

```
app/
├── agents/                 # Agentes CrewAI
│   ├── data_ingest_agent.py
│   ├── financial_analysis_agent.py  
│   ├── reputation_agent.py
│   └── scoring_agent.py
├── api/                   # Endpoints de la API
│   ├── health_routes.py
│   ├── scoring_routes.py
│   ├── simulation_routes.py
│   └── qa_routes.py
├── core/                  # Configuración central
│   ├── config.py
│   ├── logger.py
│   └── exceptions.py
├── models/                # Esquemas de datos
│   └── schemas.py
├── services/              # Servicios core
│   ├── llm_service.py
│   ├── ml_service.py
│   ├── crewai_config.py
│   └── scraping_service.py
└── main.py               # Aplicación principal
```

### Estándares de Código

- **Python**: Black formatting, type hints obligatorios
- **API**: OpenAPI 3.0 compliant
- **Testing**: Pytest con cobertura >80%
- **Documentation**: Docstrings detallados en español
- **Logging**: Structured JSON logging

## 🆘 Soporte y Troubleshooting

### Problemas Comunes

1. **Error de GitHub Token**:
   ```bash
   # Verificar token
   echo $GITHUB_TOKEN
   # Probar conexión
   python test_github_models_connection.py
   ```

2. **Puerto 8000 ocupado**:
   ```bash
   # Matar procesos en puerto 8000
   taskkill /F /IM python.exe
   # O cambiar puerto en start.bat
   ```

3. **Error "index out of bounds"**:
   ```bash
   # Regenerar modelo ML
   rm -f models/risk_model.pkl
   python test_ml_service.py
   ```

4. **Error de importación**:
   ```bash
   # Reinstalar dependencias
   pip install -r requirements.txt
   ```

### Obtener Ayuda

- **Health Check**: `/api/v1/health` para estado del sistema
- **Logs**: Revisar logs en consola para errores detallados  
- **Demo Mode**: Usar `DEMO_MODE=true` para testing sin APIs
- **GitHub Issues**: Reportar problemas en el repositorio

### Debug Mode

```bash
# Habilitar debug detallado
export LOG_LEVEL=DEBUG
export CREWAI_VERBOSE=true

# Ejecutar con debug
python -m uvicorn app.main:app --reload --log-level debug
```

## 🏆 Listo para Hackathon

Este backend está diseñado para despliegue rápido y demostración:

### ✅ Características para Demo

- **🚀 Setup rápido**: Un comando de instalación  
- **🎮 Modo demo**: Sin dependencias externas requeridas
- **📖 Documentación rica**: API docs interactiva
- **🧪 Datos de ejemplo**: Escenarios pre-configurados
- **⚡ Respuestas en tiempo real**: Optimizado para demos en vivo
- **🤖 IA explicable**: GPT-4o explica decisiones en español
- **📊 Visualización**: Desglose detallado de factores

### 🎯 Valor de Negocio Demostrable

1. **Inclusión Financiera**: Evalúa PyMEs sin historial crediticio tradicional
2. **Datos Alternativos**: Usa presencia digital y reputación online  
3. **IA Explicable**: No es caja negra, explica decisiones
4. **Contexto Local**: Entrenado específicamente para Ecuador
5. **Escalabilidad**: Arquitectura preparada para producción

### 🚀 Demo en 3 Minutos

```bash
# 1. Setup (30 segundos)
git clone <repo> && cd backend && setup.bat

# 2. Start (10 segundos)  
start.bat

# 3. Demo (2 minutos)
# - Abrir http://localhost:8000/docs
# - Probar endpoint /api/v1/scoring/score
# - Mostrar explicaciones de IA
# - Ejecutar simulaciones what-if
```

**¡Perfecto para mostrar capacidades de scoring crediticio alternativo en hackathons y demostraciones técnicas!**

---

💡 *Construido con ❤️ para democratizar el acceso al crédito en Ecuador y más allá.*
