"""
Excel Exporter
Exporta datos financieros a formato Excel con formatos profesionales
"""

import pandas as pd
import os
from datetime import datetime
from typing import List, Dict
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


class ExcelExporter:
    """Exporta datos financieros a archivos Excel profesionales"""
    
    def __init__(self, output_dir: str = "exports"):
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # Estilos
        self.header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        self.header_font = Font(bold=True, color="FFFFFF", size=12)
        self.summary_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
        self.summary_font = Font(bold=True, size=11)
        self.positive_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
        self.negative_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
        self.border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
    
    def exportar_mes(self, df: pd.DataFrame, mes: int, año: int, 
                    resumen: Dict = None) -> str:
        """Exporta datos de un mes a Excel"""
        nombre_mes = self._nombre_mes(mes)
        filename = f"{self.output_dir}/Finanzas_{nombre_mes}_{año}.xlsx"
        
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Hoja 1: Movimientos del mes
            df.to_excel(writer, sheet_name="Movimientos", index=False)
            
            # Hoja 2: Resumen del mes
            if resumen:
                self._crear_hoja_resumen(writer, resumen, mes, año)
            
            # Formatear hojas
            workbook = writer.book
            self._aplicar_formatos(workbook, "Movimientos")
            if resumen:
                self._aplicar_formatos(workbook, f"{nombre_mes} {año}")
        
        return filename
    
    def exportar_año(self, financial_service, año: int) -> str:
        """Exporta resumen de todo el año"""
        filename = f"{self.output_dir}/Finanzas_Anual_{año}.xlsx"
        
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Hoja 1: Resumen anual
            resumen_anual = financial_service.obtener_resumen_anual(año)
            self._crear_hoja_anual(writer, resumen_anual)
            
            # Hoja 2: Comparativa mensual
            self._crear_hoja_comparativa_mensual(writer, resumen_anual)
            
            # Hoja 3: Análisis por categoría
            self._crear_hoja_categorias(writer, resumen_anual)
        
        return filename
    
    def exportar_presupuesto_plantilla(self, año: int, categorias: List[str] = None) -> str:
        """Exporta plantilla de presupuesto para el año"""
        if categorias is None:
            categorias = [
                "Alimentación",
                "Transporte",
                "Utilidades",
                "Entretenimiento",
                "Salud",
                "Educación",
                "Otros"
            ]
        
        filename = f"{self.output_dir}/Presupuesto_Anual_{año}.xlsx"
        
        workbook = Workbook()
        workbook.remove(workbook.active)
        
        # Crear una hoja por mes
        meses = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
                "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
        
        for mes in meses:
            ws = workbook.create_sheet(title=mes)
            self._crear_plantilla_mes(ws, mes, categorias)
        
        # Hoja resumen anual
        ws_resumen = workbook.create_sheet(title="Resumen Anual", index=0)
        self._crear_hoja_resumen_presupuesto(ws_resumen, meses, categorias)
        
        workbook.save(filename)
        return filename
    
    # ========== MÉTODOS PRIVADOS ==========
    
    def _crear_hoja_resumen(self, writer, resumen: Dict, mes: int, año: int):
        """Crea hoja de resumen del mes"""
        nombre_mes = self._nombre_mes(mes)
        
        datos_resumen = {
            "Métrica": [
                "Total Ingresos",
                "Total Gastos",
                "Balance",
                "% de Gastos",
                "% de Ahorro"
            ],
            "Monto": [
                f"${resumen['total_ingresos']:.2f}",
                f"${resumen['total_gastos']:.2f}",
                f"${resumen['balance']:.2f}",
                f"{resumen['porcentaje_gastos']:.1f}%",
                f"{resumen['porcentaje_ahorro']:.1f}%"
            ]
        }
        
        df_resumen = pd.DataFrame(datos_resumen)
        df_resumen.to_excel(writer, sheet_name=f"{nombre_mes} {año}", index=False)
        
        # Agregar detalles por categoría
        row = len(df_resumen) + 3
        
        # Gastos por categoría
        ws = writer.sheets[f"{nombre_mes} {año}"]
        ws[f"A{row}"] = "Gastos por Categoría"
        ws[f"A{row}"].font = Font(bold=True, size=11)
        
        row += 1
        for categoria, monto in resumen["gastos_por_categoria"].items():
            ws[f"A{row}"] = categoria
            ws[f"B{row}"] = f"${monto:.2f}"
            row += 1
    
    def _crear_hoja_anual(self, writer, resumen_anual: Dict):
        """Crea hoja de resumen anual"""
        datos = []
        for mes, datos_mes in resumen_anual["meses"].items():
            datos.append({
                "Mes": mes,
                "Ingresos": datos_mes["total_ingresos"],
                "Gastos": datos_mes["total_gastos"],
                "Balance": datos_mes["balance"],
                "Ahorro %": datos_mes["porcentaje_ahorro"]
            })
        
        df = pd.DataFrame(datos)
        df.to_excel(writer, sheet_name="Resumen Anual", index=False)
    
    def _crear_hoja_comparativa_mensual(self, writer, resumen_anual: Dict):
        """Crea hoja de comparativa mes a mes"""
        datos_meses = resumen_anual["meses"]
        meses = list(datos_meses.keys())
        
        datos = {
            "Categoría": ["Ingresos", "Gastos", "Balance"],
        }
        
        for mes in meses:
            datos[mes] = [
                datos_meses[mes]["total_ingresos"],
                datos_meses[mes]["total_gastos"],
                datos_meses[mes]["balance"]
            ]
        
        df = pd.DataFrame(datos)
        df.to_excel(writer, sheet_name="Comparativa Mensual", index=False)
    
    def _crear_hoja_categorias(self, writer, resumen_anual: Dict):
        """Crea hoja de análisis por categoría"""
        categorias_gastos = resumen_anual["gastos_por_categoria_anual"]["gastos"]
        categorias_ingresos = resumen_anual["gastos_por_categoria_anual"]["ingresos"]
        
        # Gastos
        datos_gastos = {
            "Categoría": list(categorias_gastos.keys()),
            "Monto": list(categorias_gastos.values()),
            "% del Total": [
                (v / sum(categorias_gastos.values()) * 100) 
                for v in categorias_gastos.values()
            ]
        }
        
        df_gastos = pd.DataFrame(datos_gastos)
        df_gastos.to_excel(writer, sheet_name="Análisis Categorías", index=False, startrow=0)
        
        # Ingresos (debajo)
        startrow = len(df_gastos) + 3
        datos_ingresos = {
            "Categoría": list(categorias_ingresos.keys()),
            "Monto": list(categorias_ingresos.values()),
            "% del Total": [
                (v / sum(categorias_ingresos.values()) * 100) 
                for v in categorias_ingresos.values()
            ] if categorias_ingresos else []
        }
        
        df_ingresos = pd.DataFrame(datos_ingresos)
        df_ingresos.to_excel(writer, sheet_name="Análisis Categorías", 
                            index=False, startrow=startrow)
    
    def _crear_plantilla_mes(self, ws, mes: str, categorias: List[str]):
        """Crea plantilla de presupuesto para un mes"""
        # Encabezado
        ws["A1"] = f"Presupuesto - {mes}"
        ws["A1"].font = Font(bold=True, size=14)
        
        # Encabezados de columna
        ws["A3"] = "Categoría"
        ws["B3"] = "Presupuesto Planeado"
        ws["C3"] = "Gasto Real"
        ws["D3"] = "Diferencia"
        ws["E3"] = "% Utilizado"
        
        for col in ["A", "B", "C", "D", "E"]:
            ws[f"{col}3"].fill = self.header_fill
            ws[f"{col}3"].font = self.header_font
            ws[f"{col}3"].border = self.border
        
        # Filas de categorías
        row = 4
        for categoria in categorias:
            ws[f"A{row}"] = categoria
            ws[f"B{row}"] = 0  # Presupuesto planeado
            ws[f"C{row}"] = 0  # Gasto real
            ws[f"D{row}"] = f"=B{row}-C{row}"  # Diferencia
            ws[f"E{row}"] = f"=IF(B{row}=0,0,C{row}/B{row}*100)"  # % Utilizado
            
            for col in ["A", "B", "C", "D", "E"]:
                ws[f"{col}{row}"].border = self.border
                ws[f"{col}{row}"].alignment = Alignment(horizontal="center")
            
            row += 1
        
        # Fila total
        total_row = row + 1
        ws[f"A{total_row}"] = "TOTAL"
        ws[f"A{total_row}"].font = Font(bold=True)
        ws[f"B{total_row}"] = f"=SUM(B4:B{row-1})"
        ws[f"C{total_row}"] = f"=SUM(C4:C{row-1})"
        ws[f"D{total_row}"] = f"=B{total_row}-C{total_row}"
        ws[f"E{total_row}"] = f"=IF(B{total_row}=0,0,C{total_row}/B{total_row}*100)"
        
        for col in ["A", "B", "C", "D", "E"]:
            ws[f"{col}{total_row}"].fill = self.summary_fill
            ws[f"{col}{total_row}"].font = self.summary_font
            ws[f"{col}{total_row}"].border = self.border
        
        # Ajustar ancho de columnas
        ws.column_dimensions["A"].width = 25
        ws.column_dimensions["B"].width = 18
        ws.column_dimensions["C"].width = 15
        ws.column_dimensions["D"].width = 15
        ws.column_dimensions["E"].width = 15
    
    def _crear_hoja_resumen_presupuesto(self, ws, meses: List[str], categorias: List[str]):
        """Crea hoja de resumen del presupuesto anual"""
        ws["A1"] = "Resumen Presupuesto Anual"
        ws["A1"].font = Font(bold=True, size=14)
        
        # Encabezados
        ws["A3"] = "Categoría"
        for idx, mes in enumerate(meses):
            ws.cell(row=3, column=idx+2).value = mes
            ws.cell(row=3, column=idx+2).fill = self.header_fill
            ws.cell(row=3, column=idx+2).font = self.header_font
        
        # Filas de categorías
        for cat_idx, categoria in enumerate(categorias):
            ws.cell(row=4+cat_idx, column=1).value = categoria
        
        # Ajustar ancho
        ws.column_dimensions["A"].width = 25
    
    def _aplicar_formatos(self, workbook, sheet_name: str):
        """Aplica formatos a una hoja"""
        ws = workbook[sheet_name]
        
        # Ajustar anchos de columna
        for column in ws.columns:
            max_length = 0
            column_letter = get_column_letter(column[0].column)
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
        
        # Formatear moneda en columnas numéricas
        for row in ws.iter_rows():
            for cell in row:
                if cell.column in [2, 3]:  # Columnas B, C
                    if isinstance(cell.value, (int, float)):
                        cell.number_format = '$#,##0.00'
    
    def _nombre_mes(self, mes: int) -> str:
        """Convierte número de mes a nombre"""
        meses = ["", "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
                 "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
        return meses[mes] if 1 <= mes <= 12 else ""
