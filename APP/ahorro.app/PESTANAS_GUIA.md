# 📋 GUÍA DE PESTAÑAS - Gestor de Finanzas Personal

## 🎯 Estructura Recomendada de Pestañas

Basándome en tu solicitud de una app de gestión de dinero con un único usuario, aquí está la estructura final de **6 pestañas principales**:

---

## 1. 📊 **RESUMEN MENSUAL** (Pestaña Principal)
**Propósito:** Vista general del mes actual

**Elementos:**
- Selector de mes y año
- **4 KPIs destacados:**
  - 💰 Ingresos Totales
  - 📉 Gastos Totales
  - 📈 Balance (Ingresos - Gastos)
  - 📊 % de Ahorro

- **2 Gráficos de pastel:**
  - Gastos por categoría (dónde se va el dinero)
  - Ingresos por categoría (de dónde viene el dinero)

- **Consejos automáticos:** Recomendaciones personalizadas basadas en tu desempeño
  - Si ahorras mucho: "¡Excelente! Sigue así"
  - Si gastas mucho: "Revisa estos gastos"
  - Alertas de categorías problemáticas

**Acciones:**
- Seleccionar mes/año
- Ver gráficos interactivos
- Leer consejos personalizados

---

## 2. 💵 **INGRESOS**
**Propósito:** Registrar y gestionar fuentes de dinero que entra

**Elementos:**
- **Formulario de entrada:**
  - Monto (obligatorio)
  - Fecha (hoy por defecto)
  - Descripción (ej: "Sueldo", "Venta freelance")
  - Categoría personalizable (ej: Sueldo, Freelance, Inversiones, Otros)
  - Nota opcional (recordatorios adicionales)

- **Tabla de historial:** Últimos 10 ingresos registrados
  - Mostrando: Fecha, Categoría, Descripción, Monto

**Acciones:**
- Agregar ingreso
- Ver historial
- Eliminar erróneamente registrados

**Categorías sugeridas:**
- Sueldo (ingresos fijos)
- Freelance (trabajos puntuales)
- Ventas (productos vendidos)
- Inversiones (ganancias de inversión)
- Devoluciones (reembolsos)
- Otros

---

## 3. 💸 **GASTOS**
**Propósito:** Registrar y analizar dónde se va el dinero

**Elementos:**
- **Formulario de entrada:**
  - Monto (obligatorio)
  - Fecha (hoy por defecto)
  - Descripción (ej: "Almuerzo", "Gasolina")
  - Categoría personalizable
  - Nota opcional

- **Tabla de historial:** Últimos 10 gastos registrados
  - Mostrando: Fecha, Categoría, Descripción, Monto

**Acciones:**
- Agregar gasto
- Ver historial
- Eliminar si hay error

**Categorías sugeridas:**
- 🏠 Vivienda (renta, servicios, mantenimiento)
- 🍔 Alimentación (comida, despensa)
- 🚗 Transporte (gasolina, transporte público)
- 🎮 Entretenimiento (cine, juegos, ocio)
- 💊 Salud (medicinas, médicos)
- 📚 Educación (cursos, libros)
- 📱 Servicios (internet, teléfono, suscripciones)
- 🛒 Compras (ropa, cosas)
- 💰 Otros

---

## 4. 🏦 **AHORROS**
**Propósito:** Establecer metas y dar seguimiento al progreso

**Elementos:**
- **Formulario para meta:**
  - Monto meta a ahorrar
  - Mes/Año (para el que aplica)
  - Descripción (ej: "Fondo de emergencia", "Vacaciones")

- **Tarjeta de progreso:**
  - Meta establecida
  - Balance actual del mes
  - Barra de progreso (%)
  - Diferencia (falta o excede)

**Ejemplo:**
```
Meta: $1,000
Progreso: $750
Barra: [████████░░] 75%
Te faltan: $250 para alcanzar tu meta
```

**Consejos según progreso:**
- Si alcanzas la meta: "¡Felicidades!"
- Si va bien: "Vas por buen camino"
- Si va lento: "Necesitas aumentar ahorro"

---

## 5. 📈 **INVERSIONES**
**Propósito:** Gestionar inversiones y calcular retornos

**Elementos:**
- **Formulario de inversión:**
  - Nombre (ej: "Acciones Tesla", "Fondo mutualista")
  - Monto invertido
  - Tipo de inversión:
    - Acciones
    - Bonos
    - Criptomonedas
    - Fondos de inversión
    - Otros
  - Retorno esperado (% anual)

- **Tabla de inversiones:**
  - Nombre, Tipo, Monto, Retorno %

- **Resumen de portafolio:**
  - Total invertido
  - Retorno esperado anual ($)
  - % de retorno
  - Desglose por tipo

**Ejemplo:**
```
Total invertido: $10,000
Retorno esperado: $800/año
% Retorno: 8%

Por tipo:
- Acciones: $6,000 (7.5% retorno)
- Bonos: $3,000 (5% retorno)
- Cripto: $1,000 (15% retorno)
```

---

## 6. 📥 **EXPORTAR**
**Propósito:** Descargar datos en formato Excel para análisis externo

**Elementos:**

### Opción 1: Exportar Mes
- Selector de mes y año
- Botón "Descargar Mes"
- Genera archivo: `Finanzas_Enero_2024.xlsx`

**Contenido del Excel:**
- **Hoja 1: Movimientos** - Tabla con todos los ingresos y gastos del mes
- **Hoja 2: Resumen** - KPIs y análisis del mes

### Opción 2: Exportar Año Completo
- Selector de año
- Botón "Descargar Año"
- Genera archivo: `Finanzas_Anual_2024.xlsx`

**Contenido del Excel:**
- **Hoja 1: Resumen Anual** - Totales anuales por mes
- **Hoja 2: Comparativa Mensual** - Tabla comparativa mes a mes
- **Hoja 3: Análisis de Categorías** - Desglose por categoría todo el año

---

## 📊 FLUJO DE USUARIOS

### Inicio de mes:
1. Ve RESUMEN MENSUAL
2. Establece METAS DE AHORROS en la pestaña Ahorros
3. Planifica categorías de gastos

### Durante el mes:
1. Agrega INGRESOS en pestaña Ingresos
2. Agrega GASTOS en pestaña Gastos
3. Revisa RESUMEN MENSUAL para ver progreso
4. Ve recomendaciones en CONSEJOS

### Fin de mes:
1. Revisa AHORROS (¿alcanzaste la meta?)
2. Analiza qué categorías gastaron más
3. Ve RESUMEN MENSUAL completo
4. EXPORTA datos a Excel

### Inicio de año:
1. Agrega o actualiza INVERSIONES
2. Ve resumen anual en EXPORTAR
3. Planifica metas del año

---

## 🎨 FLUJO VISUAL DE LA APP

```
┌─────────────────────────────────────────────────────────┐
│         💰 Gestor de Finanzas Personal                 │
├─────────────────────────────────────────────────────────┤
│ [📊 Resumen] [💵 Ingresos] [💸 Gastos]                │
│ [🏦 Ahorros] [📈 Inversiones] [📥 Exportar]          │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  PESTAÑA ACTIVA - Contenido específico                 │
│  Formularios, gráficos, tablas según la pestaña       │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## 📋 ORDEN RECOMENDADO DE USO

1. **Primero:** 📊 Resumen Mensual (ver estado)
2. **Luego:** 💵 Ingresos (si necesita agregar)
3. **Luego:** 💸 Gastos (si necesita agregar)
4. **Después:** 🏦 Ahorros (revisar metas)
5. **Ocasionalmente:** 📈 Inversiones (largo plazo)
6. **Mensual/Anual:** 📥 Exportar (respaldos y reportes)

---

## ✅ TABLA COMPARATIVA - ANTES vs DESPUÉS

| Aspecto | App MMA | App Finanzas |
|---------|---------|--------------|
| **Usuarios** | Luchador, Coach, Médico | Un único usuario |
| **Datos** | Sensores ECG/IMU | Ingresos/Gastos |
| **Objetivo** | Rendimiento deportivo | Control financiero |
| **Reportes** | Telemetría, Planes tácticos | Excel con análisis financiero |
| **Pestañas** | Entrenamientos, Lesiones, Planes | Ingresos, Gastos, Ahorros, Inversiones |
| **BD** | Sensores, Usuarios múltiples | Transacciones financieras |
| **Gráficos** | Señales ECG, IMU | Pie (categorías), Barras (comparativa) |

---

## 💾 ESTRUCTURA DE DATOS EN EXCEL

### Plantilla Mensual (Enero, Febrero, etc.):
```
Fecha       | Tipo    | Categoría     | Descripción    | Monto
------------|---------|---------------|----------------|-------
2024-01-05  | Ingreso | Sueldo        | Sueldo mensal  | 5000
2024-01-08  | Gasto   | Vivienda      | Renta          |-1200
2024-01-10  | Gasto   | Alimentación  | Despensa       | -300
```

### Resumen Anual:
```
Mes         | Ingresos | Gastos | Balance | % Ahorro
------------|----------|--------|---------|----------
Enero       | 5000     | 1600   | 3400    | 68%
Febrero     | 5200     | 1700   | 3500    | 67%
...
TOTAL ANUAL | 60000    | 19200  | 40800   | 68%
```

---

**Fecha de creación:** 30 de abril de 2026  
**Versión:** 1.0 - Gestión Financiera Personal
