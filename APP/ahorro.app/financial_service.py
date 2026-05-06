"""
Financial Management Service
Gestión centralizada de ingresos, gastos, ahorros e inversiones
"""

import json
import os
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
import statistics

class FinancialService:
    """Servicio central para gestión de finanzas personales"""
    
    def __init__(self, base_dir: str = ".", username: str = "default"):
        """
        Inicializa el servicio con datos independientes por usuario
        Args:
            base_dir: Directorio base donde se guardan los datos
            username: Nombre del usuario (para separar datos)
        """
        self.base_dir = base_dir
        self.username = username
        self.db_path = os.path.join(base_dir, f"financial_data_{username}.json")

        self.data = self._load_data()
        self._migrate_legacy_data()
        
    def _migrate_legacy_data(self):
        """Migra datos del archivo legacy shared a per-user si es necesario"""
        # Only admin user gets the legacy data migration
        # New users should start fresh
        if self.username != "admin":
            return
            
        legacy_path = os.path.join(self.base_dir, "financial_data.json")
        
        # Si ya hay datos en el archivo per-user, no migramos
        if self.data.get("ingresos") or self.data.get("gastos") or self.data.get("inversiones"):
            return
        
        # Si no existe el archivo legacy, nada que migrar
        if not os.path.exists(legacy_path):
            return
        
        # Cargar datos del legacy
        try:
            with open(legacy_path, 'r', encoding='utf-8') as f:
                legacy_data = json.load(f)
                
            # Migrar ingresos, gastos, inversiones
            if legacy_data.get("ingresos"):
                self.data["ingresos"] = legacy_data["ingresos"]
            
            if legacy_data.get("gastos"):
                self.data["gastos"] = legacy_data["gastos"]
            
            if legacy_data.get("inversiones"):
                self.data["inversiones"] = legacy_data["inversiones"]
            
            if legacy_data.get("metas"):
                self.data["metas"] = legacy_data["metas"]
            
            if legacy_data.get("presupuesto_anual"):
                self.data["presupuesto_anual"] = legacy_data["presupuesto_anual"]
            
            # Guardar los datos migrados
            self._save_data()
            
        except Exception as e:
            pass
        
    def _load_data(self) -> Dict:
        """Carga datos del archivo JSON"""
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return self._initialize_data()
        return self._initialize_data()
    
    def _initialize_data(self) -> Dict:
        """Inicializa estructura de datos"""
        return {
            "user": {"name": "Usuario", "created_at": datetime.now().isoformat()},
            "ingresos": [],
            "gastos": [],
            "inversiones": [],
            "metas": {},
            "presupuesto_anual": {}
        }
    
    def _save_data(self):
        """Guarda datos en JSON"""
        with open(self.db_path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
    
    # ========== INGRESOS ==========
    def agregar_ingreso(self, monto: float, fecha: str, descripcion: str, 
                       categoria: str = "Otros", nota: str = "") -> Dict:
        """Agrega un nuevo ingreso"""
        ingreso = {
            "id": len(self.data["ingresos"]) + 1,
            "monto": monto,
            "fecha": fecha,
            "descripcion": descripcion,
            "categoria": categoria,
            "nota": nota,
            "timestamp": datetime.now().isoformat()
        }
        self.data["ingresos"].append(ingreso)
        self._save_data()
        return ingreso
    
    def obtener_ingresos(self, mes: int = None, año: int = None) -> List[Dict]:
        """Obtiene ingresos, opcionalmente filtrados por mes/año"""
        ingresos = self.data["ingresos"]
        if mes and año:
            ingresos = [i for i in ingresos 
                       if self._es_en_mes(i["fecha"], mes, año)]
        return ingresos
    
    def eliminar_ingreso(self, ingreso_id: int):
        """Elimina un ingreso por ID"""
        self.data["ingresos"] = [i for i in self.data["ingresos"] if i["id"] != ingreso_id]
        self._save_data()
    
    # ========== GASTOS ==========
    def agregar_gasto(self, monto: float, fecha: str, descripcion: str,
                     categoria: str = "Otros", nota: str = "") -> Dict:
        """Agrega un nuevo gasto"""
        gasto = {
            "id": len(self.data["gastos"]) + 1,
            "monto": monto,
            "fecha": fecha,
            "descripcion": descripcion,
            "categoria": categoria,
            "nota": nota,
            "timestamp": datetime.now().isoformat()
        }
        self.data["gastos"].append(gasto)
        self._save_data()
        return gasto
    
    def obtener_gastos(self, mes: int = None, año: int = None) -> List[Dict]:
        """Obtiene gastos, opcionalmente filtrados por mes/año"""
        gastos = self.data["gastos"]
        if mes and año:
            gastos = [g for g in gastos 
                     if self._es_en_mes(g["fecha"], mes, año)]
        return gastos
    
    def eliminar_gasto(self, gasto_id: int):
        """Elimina un gasto por ID"""
        self.data["gastos"] = [g for g in self.data["gastos"] if g["id"] != gasto_id]
        self._save_data()
    
    # ========== ANÁLISIS ==========
    def obtener_resumen_mensual(self, mes: int, año: int) -> Dict:
        """Obtiene resumen completo del mes"""
        ingresos = self.obtener_ingresos(mes, año)
        gastos = self.obtener_gastos(mes, año)
        
        total_ingresos = sum(i["monto"] for i in ingresos)
        total_gastos = sum(g["monto"] for g in gastos)
        balance = total_ingresos - total_gastos
        
        # Por categoría
        gastos_por_categoria = self._agrupar_por_categoria(gastos)
        ingresos_por_categoria = self._agrupar_por_categoria(ingresos)
        
        return {
            "mes": mes,
            "año": año,
            "total_ingresos": total_ingresos,
            "total_gastos": total_gastos,
            "balance": balance,
            "ingresos_por_categoria": ingresos_por_categoria,
            "gastos_por_categoria": gastos_por_categoria,
            "porcentaje_gastos": (total_gastos / total_ingresos * 100) if total_ingresos > 0 else 0,
            "porcentaje_ahorro": (balance / total_ingresos * 100) if total_ingresos > 0 else 0
        }
    
    def obtener_resumen_anual(self, año: int) -> Dict:
        """Obtiene resumen de todo el año"""
        meses_data = {}
        total_ingresos_año = 0
        total_gastos_año = 0
        
        for mes in range(1, 13):
            resumen = self.obtener_resumen_mensual(mes, año)
            meses_data[self._nombre_mes(mes)] = resumen
            total_ingresos_año += resumen["total_ingresos"]
            total_gastos_año += resumen["total_gastos"]
        
        return {
            "año": año,
            "meses": meses_data,
            "total_ingresos": total_ingresos_año,
            "total_gastos": total_gastos_año,
            "balance_anual": total_ingresos_año - total_gastos_año,
            "gastos_por_categoria_anual": self._categorias_anuales(año)
        }
    
    def _categorias_anuales(self, año: int) -> Dict:
        """Agrupa gastos e ingresos por categoría para el año completo"""
        todos_gastos = [g for g in self.data["gastos"] 
                       if datetime.fromisoformat(g["fecha"]).year == año]
        todos_ingresos = [i for i in self.data["ingresos"] 
                         if datetime.fromisoformat(i["fecha"]).year == año]
        
        return {
            "gastos": self._agrupar_por_categoria(todos_gastos),
            "ingresos": self._agrupar_por_categoria(todos_ingresos)
        }
    
    # ========== UTILIDADES ==========
    def _agrupar_por_categoria(self, items: List[Dict]) -> Dict:
        """Agrupa items por categoría con totales"""
        categorias = {}
        for item in items:
            cat = item["categoria"]
            if cat not in categorias:
                categorias[cat] = 0
            categorias[cat] += item["monto"]
        return categorias
    
    def _es_en_mes(self, fecha_str: str, mes: int, año: int) -> bool:
        """Verifica si una fecha está en el mes/año especificado"""
        try:
            fecha = datetime.fromisoformat(fecha_str)
            return fecha.month == mes and fecha.year == año
        except:
            return False
    
    def _nombre_mes(self, mes: int) -> str:
        """Devuelve nombre del mes en español"""
        meses = ["", "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
                 "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
        return meses[mes] if 1 <= mes <= 12 else ""
    
    def _numero_mes(self, nombre_mes: str) -> int:
        """Convierte nombre de mes a número"""
        meses = {
            "enero": 1, "febrero": 2, "marzo": 3, "abril": 4,
            "mayo": 5, "junio": 6, "julio": 7, "agosto": 8,
            "septiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12
        }
        return meses.get(nombre_mes.lower(), 1)
    
    # ========== AHORROS ==========
    def establecer_meta_ahorro(self, mes: int, año: int, monto: float, descripcion: str = ""):
        """Establece una meta de ahorro para un mes"""
        key = f"{año}-{mes:02d}"
        self.data["metas"][key] = {
            "monto": monto,
            "descripcion": descripcion,
            "timestamp": datetime.now().isoformat()
        }
        self._save_data()
    
    def obtener_meta_ahorro(self, mes: int, año: int) -> Tuple[float, float]:
        """Obtiene meta de ahorro y progreso del mes
        Retorna: (meta_establecida, balance_actual)
        """
        key = f"{año}-{mes:02d}"
        resumen = self.obtener_resumen_mensual(mes, año)
        meta = self.data["metas"].get(key, {}).get("monto", 0)
        progreso = resumen["balance"]
        
        return meta, progreso
    
    # ========== INVERSIONES ==========
    def agregar_inversion(self, nombre: str, monto: float, tipo: str, 
                         retorno_esperado: float = 0, fecha: str = None) -> Dict:
        """Agrega una nueva inversión"""
        if fecha is None:
            fecha = datetime.now().isoformat()
        
        inversion = {
            "id": len(self.data["inversiones"]) + 1,
            "nombre": nombre,
            "monto": monto,
            "tipo": tipo,  # "acciones", "bonos", "criptomonedas", etc
            "retorno_esperado": retorno_esperado,
            "fecha": fecha,
            "timestamp": datetime.now().isoformat()
        }
        self.data["inversiones"].append(inversion)
        self._save_data()
        return inversion
    
    def obtener_inversiones(self) -> List[Dict]:
        """Obtiene todas las inversiones"""
        return self.data["inversiones"]
    
    def calcular_retorno_inversiones(self) -> Dict:
        """Calcula retorno total esperado de inversiones"""
        inversiones = self.obtener_inversiones()
        total_invertido = sum(i["monto"] for i in inversiones)
        retorno_total = sum(i["monto"] * (i["retorno_esperado"] / 100) for i in inversiones)
        
        return {
            "total_invertido": total_invertido,
            "retorno_esperado": retorno_total,
            "porcentaje_retorno": (retorno_total / total_invertido * 100) if total_invertido > 0 else 0,
            "por_tipo": self._agrupar_inversiones_por_tipo(inversiones)
        }
    
    def _agrupar_inversiones_por_tipo(self, inversiones: List[Dict]) -> Dict:
        """Agrupa inversiones por tipo"""
        tipos = {}
        for inv in inversiones:
            tipo = inv["tipo"]
            if tipo not in tipos:
                tipos[tipo] = {"monto": 0, "retorno": 0}
            tipos[tipo]["monto"] += inv["monto"]
            tipos[tipo]["retorno"] += inv["monto"] * (inv["retorno_esperado"] / 100)
        return tipos
    
    # ========== EXPORT ==========
    def exportar_mes_a_dataframe(self, mes: int, año: int) -> pd.DataFrame:
        """Exporta datos del mes a DataFrame"""
        ingresos = self.obtener_ingresos(mes, año)
        gastos = self.obtener_gastos(mes, año)
        
        # Combinar y crear DataFrame
        todos = []
        for i in ingresos:
            todos.append({
                "Fecha": i["fecha"],
                "Tipo": "Ingreso",
                "Categoría": i["categoria"],
                "Descripción": i["descripcion"],
                "Monto": i["monto"],
                "Nota": i["nota"]
            })
        for g in gastos:
            todos.append({
                "Fecha": g["fecha"],
                "Tipo": "Gasto",
                "Categoría": g["categoria"],
                "Descripción": g["descripcion"],
                "Monto": -g["monto"],
                "Nota": g["nota"]
            })
        
        df = pd.DataFrame(todos)
        return df.sort_values("Fecha") if not df.empty else df
