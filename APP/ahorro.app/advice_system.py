"""
Sistema de Consejos Automáticos
Genera recomendaciones basadas en metas y patrones de gasto
"""

from typing import List, Dict
import random


class AdviceSystem:
    """Genera consejos personalizados basados en análisis financiero"""
    
    # Banco de consejos por categoría
    CONSEJOS_GENERALES = [
        "📈 Recuerda: El ahorro consistente es la clave del éxito financiero.",
        "💡 Tip: Automatiza tus ahorros para no tentarte a gastar.",
        "🎯 Consejo: Establece objetivos SMART (Específicos, Medibles, Alcanzables, Relevantes, Temporales).",
        "⏰ Recordatorio: Revisa tus finanzas semanalmente para mantener el control.",
        "🚀 Motivación: Cada pequeño ahorro te acerca más a tu meta.",
    ]
    
    CONSEJOS_GASTOS_ALTOS = [
        "⚠️ Alerta: Tus gastos superaron el presupuesto. Revisa dónde puedes ahorrar.",
        "💳 Consejo: Considera usar una tarjeta de débito para limitar gastos impulsivos.",
        "🔍 Tip: Haz una auditoría de gastos hormiga (gastos pequeños que suman).",
        "📊 Análisis: Identifica categorías con mayor gasto y busca alternativas más económicas.",
        "✂️ Idea: Implementa el método del 50/30/20 (50% necesidades, 30% deseos, 20% ahorros).",
    ]
    
    CONSEJOS_INGRESOS_BAJOS = [
        "💼 Oportunidad: Considera fuentes de ingreso adicionales (freelance, venta, etc).",
        "📚 Tip: Invierte en capacitación para mejorar tus ingresos.",
        "🤝 Idea: Busca compartir gastos con compañeros/amigos cuando sea posible.",
        "🎯 Consejo: Define un objetivo de ingreso a alcanzar este año.",
        "💡 Motivación: Pequeños cambios en ingresos pueden tener gran impacto.",
    ]
    
    CONSEJOS_AHORRO_BAJO = [
        "🚨 Urgente: Tu ahorro este mes fue muy bajo. Aumenta tu enfoque.",
        "📉 Análisis: Revisa si los gastos impulsivos afectaron tu meta.",
        "🎯 Reto: Intenta ahorrar un 1% más que el mes anterior.",
        "💰 Idea: Crea una 'cuenta de sombra' donde trasladas dinero ahorrado.",
        "🏆 Motivación: Cada mes de ahorro es una victoria hacia tu independencia financiera.",
    ]
    
    CONSEJOS_EXCELENTE_AHORRO = [
        "🏆 ¡Excelente! Superaste tu meta de ahorro. ¡Mantén el ritmo!",
        "🎉 Felicidades: Tu disciplina financiera está dando resultados.",
        "💎 Consejo: Considera aumentar tu meta de ahorro para el próximo mes.",
        "🚀 Motivación: Estás en camino a lograr tu independencia financiera.",
        "🎯 Siguiente paso: Planifica cómo invertir tu ahorro adicional.",
    ]
    
    CONSEJOS_INVERSIÓN = [
        "📈 Tip de Inversión: Diversifica tu portafolio en diferentes tipos de activos.",
        "💹 Consejo: Considera invertir en fondos de índice para empezar.",
        "🏦 Idea: Abre una cuenta de ahorro con intereses compuestos.",
        "📊 Análisis: Revisa el rendimiento de tus inversiones mensualmente.",
        "🔮 Visión: Con disciplina, tu dinero trabajará para ti mientras duermes.",
    ]
    
    CATEGORIAS_PROBLEMATICAS = {
        "Entretenimiento": "🎮 Consejo: Limita gastos en entretenimiento a un presupuesto fijo semanal.",
        "Comida Rápida": "🍔 Idea: Cocina en casa para ahorrar (mejor para salud y finanzas).",
        "Compras Online": "🛍️ Tip: Espera 48 horas antes de comprar online. A menudo cambiarás de idea.",
        "Servicios": "📱 Consejo: Audita tus suscripciones (streaming, apps) y cancela las no usadas.",
        "Transporte": "🚗 Idea: Considera transporte público o compartir vehículo.",
    }
    
    def __init__(self, financial_service):
        self.fs = financial_service
    
    def generar_consejos(self, mes: int, año: int, meta_ahorro: float = None) -> List[str]:
        """Genera lista de consejos basados en el mes analizado"""
        resumen = self.fs.obtener_resumen_mensual(mes, año)
        consejos = []
        
        # Consejo 1: General
        consejos.append(random.choice(self.CONSEJOS_GENERALES))
        
        # Consejo 2: Basado en gastos
        porcentaje_gastos = resumen["porcentaje_gastos"]
        if porcentaje_gastos > 80:
            consejos.append(random.choice(self.CONSEJOS_GASTOS_ALTOS))
        
        # Consejo 3: Basado en ingresos
        if resumen["total_ingresos"] < 1000:  # Umbral bajo
            consejos.append(random.choice(self.CONSEJOS_INGRESOS_BAJOS))
        
        # Consejo 4: Basado en ahorro vs meta
        if meta_ahorro:
            balance = resumen["balance"]
            if balance < meta_ahorro * 0.5:
                consejos.append(random.choice(self.CONSEJOS_AHORRO_BAJO))
            elif balance >= meta_ahorro * 1.2:
                consejos.append(random.choice(self.CONSEJOS_EXCELENTE_AHORRO))
        
        # Consejo 5: Por categoría problemática
        gasto_max_categoria = max(resumen["gastos_por_categoria"].items(), 
                                 key=lambda x: x[1], default=("", 0))
        categoria_problema = gasto_max_categoria[0]
        if categoria_problema in self.CATEGORIAS_PROBLEMATICAS:
            consejos.append(self.CATEGORIAS_PROBLEMATICAS[categoria_problema])
        
        # Consejo 6: Sobre inversión
        inversiones = self.fs.obtener_inversiones()
        if inversiones:
            consejos.append(random.choice(self.CONSEJOS_INVERSIÓN))
        
        return consejos
    
    def generar_reporte_consejos(self, mes: int, año: int, meta_ahorro: float = None) -> Dict:
        """Genera reporte completo con análisis y consejos"""
        resumen = self.fs.obtener_resumen_mensual(mes, año)
        consejos = self.generar_consejos(mes, año, meta_ahorro)
        
        # Análisis de categorías
        categoria_max_gasto = max(resumen["gastos_por_categoria"].items(), 
                                 key=lambda x: x[1], default=("N/A", 0))
        
        reporte = {
            "mes": self.fs._nombre_mes(mes),
            "año": año,
            "resumen_financiero": {
                "ingresos": resumen["total_ingresos"],
                "gastos": resumen["total_gastos"],
                "balance": resumen["balance"],
                "ahorro_porcentaje": resumen["porcentaje_ahorro"]
            },
            "categoria_mayor_gasto": {
                "nombre": categoria_max_gasto[0],
                "monto": categoria_max_gasto[1]
            },
            "consejos": consejos,
            "mensaje_principal": self._generar_mensaje_principal(resumen, meta_ahorro)
        }
        
        return reporte
    
    def _generar_mensaje_principal(self, resumen: Dict, meta_ahorro: float = None) -> str:
        """Genera mensaje resumen principal"""
        porcentaje_ahorro = resumen["porcentaje_ahorro"]
        
        if porcentaje_ahorro >= 30:
            return f"🎉 ¡Excelente desempeño! Ahorraste el {porcentaje_ahorro:.1f}% de tus ingresos."
        elif porcentaje_ahorro >= 20:
            return f"✅ Buen trabajo. Ahorraste el {porcentaje_ahorro:.1f}% de tus ingresos."
        elif porcentaje_ahorro >= 10:
            return f"📊 Puedes mejorar. Ahorraste solo el {porcentaje_ahorro:.1f}%."
        else:
            return f"⚠️ Revisa tus gastos. Apenas ahorraste el {porcentaje_ahorro:.1f}%."
    
    def calcular_dias_para_meta(self, meta: float, ahorro_diario_promedio: float) -> int:
        """Calcula días estimados para alcanzar una meta"""
        if ahorro_diario_promedio <= 0:
            return -1
        return int(meta / ahorro_diario_promedio)
    
    def generar_consejo_alcanzar_meta(self, meta: float, balance_actual: float, 
                                     dias_restantes: int) -> str:
        """Genera consejo específico para alcanzar meta"""
        falta = meta - balance_actual
        
        if falta <= 0:
            return "🏆 ¡Meta alcanzada! Felicidades por tu disciplina."
        
        ahorro_diario_requerido = falta / dias_restantes if dias_restantes > 0 else 0
        
        if ahorro_diario_requerido < 5:
            return f"✅ Solo necesitas ahorrar ${ahorro_diario_requerido:.2f}/día. ¡Es muy alcanzable!"
        elif ahorro_diario_requerido < 20:
            return f"📈 Necesitas ahorrar ${ahorro_diario_requerido:.2f}/día. Es un reto moderado."
        else:
            return f"⚠️ Necesitas ahorrar ${ahorro_diario_requerido:.2f}/día. Requiere disciplina extra."
