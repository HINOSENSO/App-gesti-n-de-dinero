"""
GESTIÓN FINANCIERA PERSONAL - APP
Una aplicación moderna para gestionar ingresos, gastos, ahorros e inversiones
"""

import dash
from dash import dcc, html, Input, Output, State, callback_context, ALL
from dash.exceptions import PreventUpdate
import dash_bootstrap_components as dbc
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
import json
import pandas as pd
import numpy as np
import logging
import os
import base64
import io
from io import BytesIO

# Importar servicios personalizados
from financial_service import FinancialService
from advice_system import AdviceSystem
from excel_exporter import ExcelExporter
from auth_service import AuthService

# ========== CONFIGURACIÓN ==========
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USERS_DB = os.path.join(BASE_DIR, "users.json")

# Inicializar servicios
excel_exporter = ExcelExporter(os.path.join(BASE_DIR, "exports"))
auth_service = AuthService(USERS_DB)

# Función para obtener el servicio financiero del usuario actual
def get_financial_service(username: str = "default") -> FinancialService:
    """Retorna una instancia de FinancialService para el usuario especificado"""
    return FinancialService(BASE_DIR, username)

# Configurar Dash
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "💰 Gestor de Finanzas"

# ========== ESTILOS ==========
COLORES = {
    "ingreso": "#28a745",
    "gasto": "#dc3545",
    "ahorro": "#007bff",
    "inversión": "#fd7e14",
    "fondo": "#f8f9fa",
}

# ========== LAYOUT ==========

app.layout = dbc.Container([
    dcc.Store(id='session-store', data={'logged_in': False, 'username': ''}),
    dcc.Location(id='url', refresh=False),
    
    # PÁGINA DE LOGIN
    dbc.Row(id='login-container', children=[
        dbc.Col([], md=3),
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H3("💰 Gestor de Finanzas"), style={"text-align": "center", "color": "#2c3e50"}),
                dbc.CardBody([
                    html.Hr(),
                    
                    # Botones para alternar entre Login y Registro
                    dbc.Row([
                        dbc.Col([
                            dbc.ButtonGroup([
                                dbc.Button("Ingresar", id="btn-tab-login", color="primary", active=True),
                                dbc.Button("Registrarse", id="btn-tab-register", color="secondary")
                            ], className="w-100"),
                        ], width=12, className="mb-4")
                    ]),
                    
                    # FORMULARIO DE LOGIN
                    html.Div(id="login-form-container", children=[
                        dbc.Row([
                            dbc.Col([
                                html.H5("Inicia Sesión", style={"text-align": "center", "margin-bottom": "30px"}),
                                
                                dbc.Form([
                                    dbc.Row([
                                        dbc.Col([
                                            dbc.Label("Usuario"),
                                            dcc.Input(
                                                id="login-usuario",
                                                type="text",
                                                placeholder="Usuario",
                                                className="form-control",
                                                style={"height": "50px"}
                                            ),
                                        ], width=12, className="mb-3")
                                    ]),
                                    
                                    dbc.Row([
                                        dbc.Col([
                                            dbc.Label("Contraseña"),
                                            dcc.Input(
                                                id="login-password",
                                                type="password",
                                                placeholder="Contraseña",
                                                className="form-control",
                                                style={"height": "50px"}
                                            ),
                                        ], width=12, className="mb-3")
                                    ]),
                                    
                                    dbc.Button("Ingresar", id="btn-login", color="primary", 
                                              className="w-100", size="lg", style={"font-weight": "bold"}),
                                    
                                    dbc.Alert(id="login-error", is_open=False, color="danger", className="mt-3"),
                                ])
                            ], width=12)
                        ]),
                    ]),
                    
                    # FORMULARIO DE REGISTRO
                    html.Div(id="register-form-container", style={"display": "none"}, children=[
                        dbc.Row([
                            dbc.Col([
                                html.H5("Crear Nueva Cuenta", style={"text-align": "center", "margin-bottom": "30px"}),
                                
                                dbc.Form([
                                    dbc.Row([
                                        dbc.Col([
                                            dbc.Label("Usuario"),
                                            dcc.Input(
                                                id="register-usuario",
                                                type="text",
                                                placeholder="Elige un usuario",
                                                className="form-control",
                                                style={"height": "50px"}
                                            ),
                                        ], width=12, className="mb-3")
                                    ]),
                                    
                                    dbc.Row([
                                        dbc.Col([
                                            dbc.Label("Contraseña"),
                                            dcc.Input(
                                                id="register-password",
                                                type="password",
                                                placeholder="Contraseña",
                                                className="form-control",
                                                style={"height": "50px"}
                                            ),
                                        ], width=12, className="mb-3")
                                    ]),
                                    
                                    dbc.Row([
                                        dbc.Col([
                                            dbc.Label("Confirmar Contraseña"),
                                            dcc.Input(
                                                id="register-password-confirm",
                                                type="password",
                                                placeholder="Confirma tu contraseña",
                                                className="form-control",
                                                style={"height": "50px"}
                                            ),
                                        ], width=12, className="mb-3")
                                    ]),
                                    
                                    dbc.Button("Registrarse", id="btn-register", color="success", 
                                              className="w-100", size="lg", style={"font-weight": "bold"}),
                                    
                                    dbc.Alert(id="register-error", is_open=False, color="danger", className="mt-3"),
                                    dbc.Alert(id="register-success", is_open=False, color="success", className="mt-3"),
                                ])
                            ], width=12)
                        ]),
                    ]),
                    
                    html.Hr(),
                    
                    dbc.Row([
                        dbc.Col([
                            html.P([
                                "Usuario por defecto: ",
                                html.B("admin"),
                                " / ",
                                html.B("admin123")
                            ], style={"text-align": "center", "color": "#666", "font-size": "0.9rem"})
                        ])
                    ], className="mt-4")
                ])
            ], style={"box-shadow": "0 4px 6px rgba(0,0,0,0.1)", "margin-top": "100px"})
        ], md=6),
        dbc.Col([], md=3),
    ], style={"display": "none"}),  # Inicialmente oculto
    
    # PÁGINA DE APP
    html.Div(id='app-container', children=[
        # Header con botón de logout
        dbc.Row([
            dbc.Col([
                html.H1("💰 Gestor de Finanzas Personal", className="my-4", style={"color": "#2c3e50"})
            ], md=11),
            dbc.Col([
                dbc.Button("Cerrar Sesión", id="btn-logout", color="danger", size="sm", 
                          className="mt-4")
            ], md=1, style={"text-align": "right"})
        ], className="mb-4"),
        
        # Tabs principales
        dcc.Tabs(id="main-tabs", value="tab-resumen", children=[
            
            # ========== TAB: RESUMEN MENSUAL ==========
            dcc.Tab(label="📊 Resumen Mensual", value="tab-resumen", children=[
                dbc.Row([
                    dbc.Col([
                        dbc.Row([
                            dbc.Col([
                                html.Label("Selecciona mes y año:", className="fw-bold"),
                                dbc.Row([
                                    dbc.Col([
                                        dcc.Dropdown(
                                            id="mes-selector",
                                            options=[
                                                {"label": "Enero", "value": 1},
                                                {"label": "Febrero", "value": 2},
                                                {"label": "Marzo", "value": 3},
                                                {"label": "Abril", "value": 4},
                                                {"label": "Mayo", "value": 5},
                                                {"label": "Junio", "value": 6},
                                                {"label": "Julio", "value": 7},
                                                {"label": "Agosto", "value": 8},
                                                {"label": "Septiembre", "value": 9},
                                                {"label": "Octubre", "value": 10},
                                                {"label": "Noviembre", "value": 11},
                                                {"label": "Diciembre", "value": 12},
                                            ],
                                            value=datetime.now().month,
                                            clearable=False
                                        )
                                    ], width=6),
                                    dbc.Col([
                                        dcc.Input(
                                            id="año-selector",
                                            type="number",
                                            value=datetime.now().year,
                                            min=2020,
                                            max=2100,
                                            className="form-control"
                                        )
                                    ], width=6),
                                ])
                            ], width=12)
                        ], className="mb-4")
                    ], width=12)
                ]),
                
                # KPIs
                dbc.Row([
                    dbc.Col([
                        dbc.Card([
                            dbc.CardBody([
                                html.H6("Ingresos Totales", className="text-muted"),
                                html.H3("$0.00", id="kpi-ingresos", style={"color": COLORES["ingreso"]})
                            ])
                        ], style={"text-align": "center"})
                    ], md=3),
                    dbc.Col([
                        dbc.Card([
                            dbc.CardBody([
                                html.H6("Gastos Totales", className="text-muted"),
                                html.H3("$0.00", id="kpi-gastos", style={"color": COLORES["gasto"]})
                            ])
                        ], style={"text-align": "center"})
                    ], md=3),
                    dbc.Col([
                        dbc.Card([
                            dbc.CardBody([
                                html.H6("Balance", className="text-muted"),
                                html.H3("$0.00", id="kpi-balance", style={"color": COLORES["ahorro"]})
                            ])
                        ], style={"text-align": "center"})
                    ], md=2),
                    dbc.Col([
                        dbc.Card([
                            dbc.CardBody([
                                html.H6("Saldo Final del Mes", className="text-muted"),
                                html.H3("$0.00", id="kpi-saldo-final", style={"color": "#2c3e50", "font-weight": "bold"})
                            ])
                        ], style={"text-align": "center", "background-color": "#f0f0f0"})
                    ], md=2),
                    dbc.Col([
                        dbc.Card([
                            dbc.CardBody([
                                html.H6("% Ahorro", className="text-muted"),
                                html.H3("0%", id="kpi-ahorro-pct")
                            ])
                        ], style={"text-align": "center"})
                    ], md=2),
                ], className="mb-4"),
                
                # Gráficos
                dbc.Row([
                    dbc.Col([
                        dcc.Graph(id="grafico-pie-gastos")
                    ], md=6),
                    dbc.Col([
                        dcc.Graph(id="grafico-pie-ingresos")
                    ], md=6),
                ], className="mb-4"),
                
                # Consejos
                dbc.Row([
                    dbc.Col([
                        dbc.Alert(id="consejos-container", children=[], color="info")
                    ], width=12)
                ], className="mb-4"),
            ]),
            
            # ========== TAB: INGRESOS ==========
            dcc.Tab(label="💵 Ingresos", value="tab-ingresos", children=[
                dbc.Row([
                    dbc.Col([
                        html.H3("Gestionar Ingresos", className="mb-4")
                    ], width=12)
                ]),
                
                dbc.Row([
                    dbc.Col([
                        dbc.Card([
                            dbc.CardHeader("Agregar Nuevo Ingreso"),
                            dbc.CardBody([
                                dbc.Row([
                                    dbc.Col([
                                        dbc.Label("Monto"),
                                        dcc.Input(id="ingreso-monto", type="number", placeholder="0.00", 
                                                className="form-control", step=0.01)
                                    ], md=6),
                                    dbc.Col([
                                        dbc.Label("Fecha"),
                                        dcc.DatePickerSingle(id="ingreso-fecha", date=datetime.now().date())
                                    ], md=6),
                                ], className="mb-3"),
                                
                                dbc.Row([
                                    dbc.Col([
                                        dbc.Label("Descripción"),
                                        dcc.Input(id="ingreso-desc", type="text", placeholder="Ej: Sueldo", 
                                                className="form-control")
                                    ], md=12),
                                ], className="mb-3"),
                                
                                dbc.Row([
                                    dbc.Col([
                                        dbc.Label("Categoría"),
                                        dcc.Input(id="ingreso-categoria", type="text", placeholder="Ej: Sueldo", 
                                                className="form-control")
                                    ], md=6),
                                    dbc.Col([
                                        dbc.Label("Nota (opcional)"),
                                        dcc.Input(id="ingreso-nota", type="text", placeholder="...", 
                                                className="form-control")
                                    ], md=6),
                                ], className="mb-3"),
                                
                                dbc.Button("Agregar Ingreso", id="btn-agregar-ingreso", color="success", 
                                          className="w-100")
                            ])
                        ])
                    ], md=6),
                    
                    dbc.Col([
                        html.Div(id="tabla-ingresos")
                    ], md=6)
                ]),
                
                dbc.Alert(id="alerta-ingreso", is_open=False, className="mt-3")
            ]),
            
            # ========== TAB: GASTOS ==========
            dcc.Tab(label="💸 Gastos", value="tab-gastos", children=[
                dbc.Row([
                    dbc.Col([
                        html.H3("Gestionar Gastos", className="mb-4")
                    ], width=12)
                ]),
                
                dbc.Row([
                    dbc.Col([
                        dbc.Card([
                            dbc.CardHeader("Agregar Nuevo Gasto"),
                            dbc.CardBody([
                                dbc.Row([
                                    dbc.Col([
                                        dbc.Label("Monto"),
                                        dcc.Input(id="gasto-monto", type="number", placeholder="0.00", 
                                                className="form-control", step=0.01)
                                    ], md=6),
                                    dbc.Col([
                                        dbc.Label("Fecha"),
                                        dcc.DatePickerSingle(id="gasto-fecha", date=datetime.now().date())
                                    ], md=6),
                                ], className="mb-3"),
                                
                                dbc.Row([
                                    dbc.Col([
                                        dbc.Label("Descripción"),
                                        dcc.Input(id="gasto-desc", type="text", placeholder="Ej: Comida", 
                                                className="form-control")
                                    ], md=12),
                                ], className="mb-3"),
                                
                                dbc.Row([
                                    dbc.Col([
                                        dbc.Label("Categoría"),
                                        dcc.Input(id="gasto-categoria", type="text", placeholder="Ej: Alimentación", 
                                                className="form-control")
                                    ], md=6),
                                    dbc.Col([
                                        dbc.Label("Nota (opcional)"),
                                        dcc.Input(id="gasto-nota", type="text", placeholder="...", 
                                                className="form-control")
                                    ], md=6),
                                ], className="mb-3"),
                                
                                dbc.Button("Agregar Gasto", id="btn-agregar-gasto", color="danger", 
                                          className="w-100")
                            ])
                        ])
                    ], md=6),
                    
                    dbc.Col([
                        html.Div(id="tabla-gastos")
                    ], md=6)
                ]),
                
                dbc.Alert(id="alerta-gasto", is_open=False, className="mt-3")
            ]),
            
            # ========== TAB: AHORROS ==========
            dcc.Tab(label="🏦 Ahorros", value="tab-ahorros", children=[
                dbc.Row([
                    dbc.Col([
                        html.H3("Meta de Ahorros", className="mb-4")
                    ], width=12)
                ]),
                
                dbc.Row([
                    dbc.Col([
                        dbc.Card([
                            dbc.CardHeader("Establecer Meta de Ahorro"),
                            dbc.CardBody([
                                dbc.Row([
                                    dbc.Col([
                                        dbc.Label("Monto Meta"),
                                        dcc.Input(id="meta-monto", type="number", placeholder="0.00", 
                                                className="form-control", step=0.01)
                                    ], md=6),
                                    dbc.Col([
                                        dbc.Label("Mes/Año"),
                                        dbc.Row([
                                            dbc.Col([
                                                dcc.Dropdown(
                                                    id="meta-mes",
                                                    options=[{"label": str(i), "value": i} for i in range(1, 13)],
                                                    value=datetime.now().month,
                                                    clearable=False
                                                )
                                            ], width=6),
                                            dbc.Col([
                                                dcc.Input(
                                                    id="meta-año",
                                                    type="number",
                                                    value=datetime.now().year,
                                                    className="form-control"
                                                )
                                            ], width=6),
                                        ])
                                    ], md=6),
                                ], className="mb-3"),
                                
                                dbc.Row([
                                    dbc.Col([
                                        dbc.Label("Descripción"),
                                        dcc.Input(id="meta-desc", type="text", placeholder="Ej: Fondo de emergencia", 
                                                className="form-control")
                                    ], md=12),
                                ], className="mb-3"),
                                
                                dbc.Button("Establecer Meta", id="btn-establecer-meta", color="primary", 
                                          className="w-100")
                            ])
                        ])
                    ], md=6),
                    
                    dbc.Col([
                        html.Div(id="meta-progreso")
                    ], md=6)
                ], className="mb-4"),
                
                dbc.Row([
                    dbc.Col([
                        dbc.Alert(id="alerta-meta", is_open=False, className="mt-3")
                    ], width=12)
                ])
            ]),
            
            # ========== TAB: INVERSIONES ==========
            dcc.Tab(label="📈 Inversiones", value="tab-inversiones", children=[
                dbc.Row([
                    dbc.Col([
                        html.H3("Gestor de Inversiones", className="mb-4")
                    ], width=12)
                ]),
                
                dbc.Row([
                    dbc.Col([
                        dbc.Card([
                            dbc.CardHeader("Agregar Nueva Inversión"),
                            dbc.CardBody([
                                dbc.Row([
                                    dbc.Col([
                                        dbc.Label("Nombre"),
                                        dcc.Input(id="inv-nombre", type="text", placeholder="Ej: Acciones ABC", 
                                                className="form-control")
                                    ], md=6),
                                    dbc.Col([
                                        dbc.Label("Monto"),
                                        dcc.Input(id="inv-monto", type="number", placeholder="0.00", 
                                                className="form-control", step=0.01)
                                    ], md=6),
                                ], className="mb-3"),
                                
                                dbc.Row([
                                    dbc.Col([
                                        dbc.Label("Tipo"),
                                        dcc.Dropdown(
                                            id="inv-tipo",
                                            options=[
                                                {"label": "Acciones", "value": "acciones"},
                                                {"label": "Bonos", "value": "bonos"},
                                                {"label": "Criptomonedas", "value": "cripto"},
                                                {"label": "Fondos", "value": "fondos"},
                                                {"label": "Otros", "value": "otros"},
                                            ],
                                            clearable=False,
                                            value="fondos"
                                        )
                                    ], md=6),
                                    dbc.Col([
                                        dbc.Label("Retorno Esperado (%)"),
                                        dcc.Input(id="inv-retorno", type="number", placeholder="0.00", 
                                                className="form-control", step=0.01)
                                    ], md=6),
                                ], className="mb-3"),
                                
                                dbc.Button("Agregar Inversión", id="btn-agregar-inv", color="warning", 
                                          className="w-100")
                            ])
                        ])
                    ], md=6),
                    
                    dbc.Col([
                        html.Div(id="tabla-inversiones")
                    ], md=6)
                ]),
                
                dbc.Alert(id="alerta-inversion", is_open=False, className="mt-3")
            ]),
            
            # ========== TAB: EXPORTAR ==========
            dcc.Tab(label="📥 Exportar", value="tab-exportar", children=[
                dbc.Row([
                    dbc.Col([
                        html.H3("Exportar Datos", className="mb-4")
                    ], width=12)
                ]),
                
                dbc.Row([
                    dbc.Col([
                        dbc.Card([
                            dbc.CardHeader("Exportar Mes a Excel"),
                            dbc.CardBody([
                                dbc.Row([
                                    dbc.Col([
                                        dcc.Dropdown(
                                            id="export-mes",
                                            options=[{"label": "Enero", "value": 1}] + 
                                                   [{"label": f"Mes {i}", "value": i} for i in range(2, 13)],
                                            value=1,
                                            clearable=False
                                        )
                                    ], md=6),
                                    dbc.Col([
                                        dcc.Input(
                                            id="export-año",
                                            type="number",
                                            value=datetime.now().year,
                                            className="form-control"
                                        )
                                    ], md=6),
                                ]),
                                dbc.Button("Descargar Mes", id="btn-export-mes", color="primary", 
                                          className="w-100 mt-3")
                            ])
                        ])
                    ], md=6),
                    
                    dbc.Col([
                        dbc.Card([
                            dbc.CardHeader("Exportar Año Completo"),
                            dbc.CardBody([
                                dcc.Input(
                                    id="export-año-completo",
                                    type="number",
                                    value=datetime.now().year,
                                    className="form-control mb-3"
                                ),
                                dbc.Button("Descargar Año", id="btn-export-año", color="success", 
                                          className="w-100")
                            ])
                        ])
                    ], md=6),
                ]),
                
                dcc.Download(id="descarga-excel-mes"),
                dcc.Download(id="descarga-excel-año"),
                html.Div(id="export-mensaje")
            ]),
        ], style={"margin-top": "20px"}),
    ], style={"display": "block"}),  # Inicialmente visible
    
], fluid=True, style={"backgroundColor": COLORES["fondo"], "padding": "20px"})

# ========== CALLBACKS ==========

# Actualizar KPIs del resumen mensual
@app.callback(
    [Output("kpi-ingresos", "children"),
     Output("kpi-gastos", "children"),
     Output("kpi-balance", "children"),
     Output("kpi-saldo-final", "children"),
     Output("kpi-ahorro-pct", "children"),
     Output("grafico-pie-gastos", "figure"),
     Output("grafico-pie-ingresos", "figure"),
     Output("consejos-container", "children")],
    [Input("mes-selector", "value"),
     Input("año-selector", "value"),
     Input("session-store", "data")]
)
def actualizar_resumen(mes, año, session_data):
    try:
        if not session_data or not session_data.get('logged_in'):
            empty = [f"$0.00", f"$0.00", f"$0.00", f"$0.00", "0.0%", {}, {}, []]
            return empty
        
        username = session_data.get('username')
        fs = get_financial_service(username)
        resumen = fs.obtener_resumen_mensual(mes, año)
        
        # KPIs
        kpi_ingresos = f"${resumen['total_ingresos']:,.2f}"
        kpi_gastos = f"${resumen['total_gastos']:,.2f}"
        kpi_balance = f"${resumen['balance']:,.2f}"
        kpi_saldo_final = f"${resumen['total_ingresos'] - resumen['total_gastos']:,.2f}"
        kpi_ahorro = f"{resumen['porcentaje_ahorro']:.1f}%"
        
        # Gráfico gastos
        if resumen["gastos_por_categoria"]:
            fig_gastos = px.pie(
                values=list(resumen["gastos_por_categoria"].values()),
                names=list(resumen["gastos_por_categoria"].keys()),
                title="Gastos por Categoría",
                color_discrete_sequence=px.colors.qualitative.Set3
            )
        else:
            fig_gastos = go.Figure().add_annotation(text="Sin gastos registrados")
        
        # Gráfico ingresos
        if resumen["ingresos_por_categoria"]:
            fig_ingresos = px.pie(
                values=list(resumen["ingresos_por_categoria"].values()),
                names=list(resumen["ingresos_por_categoria"].keys()),
                title="Ingresos por Categoría",
                color_discrete_sequence=px.colors.qualitative.Set2
            )
        else:
            fig_ingresos = go.Figure().add_annotation(text="Sin ingresos registrados")
        
        # Consejos
        consejos_system = AdviceSystem(fs)
        consejos = consejos_system.generar_consejos(mes, año)
        consejos_html = [
            dbc.Alert(consejo, color="light", className="mb-2")
            for consejo in consejos
        ]
        
        return kpi_ingresos, kpi_gastos, kpi_balance, kpi_saldo_final, kpi_ahorro, fig_gastos, fig_ingresos, consejos_html
    except Exception as e:
        print(f"Error en actualizar_resumen: {str(e)}")
        empty = [f"$0.00", f"$0.00", f"$0.00", f"$0.00", "0.0%", {}, {}, []]
        return empty


# Agregar ingreso
@app.callback(
    [Output("alerta-ingreso", "children"),
     Output("alerta-ingreso", "is_open"),
     Output("ingreso-monto", "value"),
     Output("ingreso-desc", "value"),
     Output("ingreso-categoria", "value"),
     Output("ingreso-nota", "value"),
     Output("tabla-ingresos", "children", allow_duplicate=True)],
    Input("btn-agregar-ingreso", "n_clicks"),
    [State("ingreso-monto", "value"),
     State("ingreso-fecha", "date"),
     State("ingreso-desc", "value"),
     State("ingreso-categoria", "value"),
     State("ingreso-nota", "value"),
     State("session-store", "data")],
    prevent_initial_call=True
)
def agregar_ingreso(n_clicks, monto, fecha, desc, categoria, nota, session_data):
    try:
        if not session_data or not session_data.get('logged_in'):
            return "❌ Debe iniciar sesión", True, monto, desc, categoria, nota, ""
        
        if not monto or monto <= 0:
            return "Debes ingresar un monto válido", True, monto, desc, categoria, nota, ""
        if not desc:
            return "Debes ingresar una descripción", True, monto, desc, categoria, nota, ""
        if not categoria:
            categoria = "Otros"
        
        username = session_data.get('username')
        fs = get_financial_service(username)
        fs.agregar_ingreso(monto, fecha, desc, categoria, nota or "")
        
        # Recargar tabla
        ingresos = fs.obtener_ingresos()
        if ingresos:
            df = pd.DataFrame([
                {
                    "Fecha": i["fecha"],
                    "Categoría": i["categoria"],
                    "Descripción": i["descripcion"],
                    "Monto": f"${i['monto']:,.2f}"
                }
                for i in sorted(ingresos, key=lambda x: x["fecha"], reverse=True)[:10]
            ])
            tabla = dbc.Table.from_dataframe(df, striped=True, bordered=True, hover=True, responsive=True)
        else:
            tabla = dbc.Alert("No hay ingresos registrados", color="info")
        
        mensaje = f"✅ Ingreso de ${monto:,.2f} agregado correctamente"
        return mensaje, True, "", "", "", "", tabla
    except Exception as e:
        return f"❌ Error: {str(e)}", True, monto, desc, categoria, nota, ""




# Agregar gasto
@app.callback(
    [Output("alerta-gasto", "children"),
     Output("alerta-gasto", "is_open"),
     Output("gasto-monto", "value"),
     Output("gasto-desc", "value"),
     Output("gasto-categoria", "value"),
     Output("gasto-nota", "value"),
     Output("tabla-gastos", "children", allow_duplicate=True)],
    Input("btn-agregar-gasto", "n_clicks"),
    [State("gasto-monto", "value"),
     State("gasto-fecha", "date"),
     State("gasto-desc", "value"),
     State("gasto-categoria", "value"),
     State("gasto-nota", "value"),
     State("session-store", "data")],
    prevent_initial_call=True
)
def agregar_gasto(n_clicks, monto, fecha, desc, categoria, nota, session_data):
    try:
        if not session_data or not session_data.get('logged_in'):
            return "❌ Debe iniciar sesión", True, monto, desc, categoria, nota, ""
        
        if not monto or monto <= 0:
            return "Debes ingresar un monto válido", True, monto, desc, categoria, nota, ""
        if not desc:
            return "Debes ingresar una descripción", True, monto, desc, categoria, nota, ""
        if not categoria:
            categoria = "Otros"
        
        username = session_data.get('username')
        fs = get_financial_service(username)
        fs.agregar_gasto(monto, fecha, desc, categoria, nota or "")
        
        # Recargar tabla
        gastos = fs.obtener_gastos()
        if gastos:
            df = pd.DataFrame([
                {
                    "Fecha": g["fecha"],
                    "Categoría": g["categoria"],
                    "Descripción": g["descripcion"],
                    "Monto": f"${g['monto']:,.2f}"
                }
                for g in sorted(gastos, key=lambda x: x["fecha"], reverse=True)[:10]
            ])
            tabla = dbc.Table.from_dataframe(df, striped=True, bordered=True, hover=True, responsive=True)
        else:
            tabla = dbc.Alert("No hay gastos registrados", color="info")
        
        mensaje = f"✅ Gasto de ${monto:,.2f} agregado correctamente"
        return mensaje, True, "", "", "", "", tabla
    except Exception as e:
        return f"❌ Error: {str(e)}", True, monto, desc, categoria, nota, ""




# Establecer meta de ahorro
@app.callback(
    [Output("alerta-meta", "children"),
     Output("alerta-meta", "is_open"),
     Output("meta-progreso", "children", allow_duplicate=True)],
    Input("btn-establecer-meta", "n_clicks"),
    [State("meta-monto", "value"),
     State("meta-mes", "value"),
     State("meta-año", "value"),
     State("meta-desc", "value"),
     State("session-store", "data")],
    prevent_initial_call=True
)
def establecer_meta(n_clicks, monto, mes, año, desc, session_data):
    try:
        if not session_data or not session_data.get('logged_in'):
            return "❌ Debe iniciar sesión", True, ""
        
        if not monto or monto <= 0:
            return "Debes ingresar un monto válido", True, ""
        
        username = session_data.get('username')
        fs = get_financial_service(username)
        fs.establecer_meta_ahorro(mes, año, monto, desc or "")
        
        # Actualizar progreso
        meta, progreso = fs.obtener_meta_ahorro(mes, año)
        porcentaje = (progreso / meta * 100) if meta > 0 else 0
        
        meta_card = dbc.Card([
            dbc.CardHeader("Progreso de Meta"),
            dbc.CardBody([
                html.H6(f"Meta: ${meta:,.2f}"),
                html.H6(f"Progreso: ${progreso:,.2f}"),
                dbc.Progress(value=min(porcentaje, 100), label=f"{porcentaje:.1f}%", className="mb-3"),
                html.P(f"Te {'faltan' if progreso < meta else 'sobran'} ${abs(meta - progreso):,.2f}")
            ])
        ])
        
        mensaje = f"✅ Meta de ahorro de ${monto:,.2f} establecida para {mes}/{año}"
        return mensaje, True, meta_card
    except Exception as e:
        return f"❌ Error: {str(e)}", True, ""




# Agregar inversión
@app.callback(
    [Output("alerta-inversion", "children"),
     Output("alerta-inversion", "is_open"),
     Output("inv-nombre", "value"),
     Output("inv-monto", "value"),
     Output("inv-retorno", "value"),
     Output("tabla-inversiones", "children", allow_duplicate=True)],
    Input("btn-agregar-inv", "n_clicks"),
    [State("inv-nombre", "value"),
     State("inv-monto", "value"),
     State("inv-tipo", "value"),
     State("inv-retorno", "value"),
     State("session-store", "data")],
    prevent_initial_call=True
)
def agregar_inversion(n_clicks, nombre, monto, tipo, retorno, session_data):
    try:
        if not session_data or not session_data.get('logged_in'):
            return "❌ Debe iniciar sesión", True, nombre, monto, retorno, ""
        
        if not nombre:
            return "Debes ingresar un nombre", True, nombre, monto, retorno, ""
        if not monto or monto <= 0:
            return "Debes ingresar un monto válido", True, nombre, monto, retorno, ""
        
        username = session_data.get('username')
        fs = get_financial_service(username)
        fs.agregar_inversion(nombre, monto, tipo, retorno or 0)
        
        # Recargar tabla
        inversiones = fs.obtener_inversiones()
        if inversiones:
            df = pd.DataFrame([
                {
                    "Nombre": i["nombre"],
                    "Tipo": i["tipo"],
                    "Monto": f"${i['monto']:,.2f}",
                    "Retorno %": f"{i['retorno_esperado']:.2f}%"
                }
                for i in inversiones
            ])
            tabla = dbc.Table.from_dataframe(df, striped=True, bordered=True, hover=True, responsive=True)
        else:
            tabla = dbc.Alert("No hay inversiones registradas", color="info")
        
        mensaje = f"✅ Inversión de ${monto:,.2f} agregada correctamente"
        return mensaje, True, "", "", "", tabla
    except Exception as e:
        return f"❌ Error: {str(e)}", True, nombre, monto, retorno, ""




# Mostrar tabla de ingresos
@app.callback(
    Output("tabla-ingresos", "children"),
    [Input("btn-agregar-ingreso", "n_clicks"),
     Input("session-store", "data"),
     Input("url", "pathname")],
    prevent_initial_call=False
)
def actualizar_tabla_ingresos(n_clicks, session_data, pathname):
    try:
        if not session_data or not session_data.get('logged_in'):
            return dbc.Alert("Inicia sesión para ver tus ingresos", color="warning")
        
        username = session_data.get('username')
        fs = get_financial_service(username)
        ingresos = fs.obtener_ingresos()
        
        if not ingresos:
            return dbc.Alert("No hay ingresos registrados", color="info")
        
        df = pd.DataFrame([
            {
                "Fecha": i["fecha"],
                "Categoría": i["categoria"],
                "Descripción": i["descripcion"],
                "Monto": f"${i['monto']:,.2f}"
            }
            for i in sorted(ingresos, key=lambda x: x["fecha"], reverse=True)[:10]
        ])
        
        return dbc.Table.from_dataframe(df, striped=True, bordered=True, hover=True, responsive=True)
    except Exception as e:
        return dbc.Alert(f"❌ Error: {str(e)}", color="danger")


# Mostrar tabla de gastos
@app.callback(
    Output("tabla-gastos", "children"),
    [Input("btn-agregar-gasto", "n_clicks"),
     Input("session-store", "data"),
     Input("url", "pathname")],
    prevent_initial_call=False
)
def actualizar_tabla_gastos(n_clicks, session_data, pathname):
    try:
        if not session_data or not session_data.get('logged_in'):
            return dbc.Alert("Inicia sesión para ver tus gastos", color="warning")
        
        username = session_data.get('username')
        fs = get_financial_service(username)
        gastos = fs.obtener_gastos()
        
        if not gastos:
            return dbc.Alert("No hay gastos registrados", color="info")
        
        df = pd.DataFrame([
            {
                "Fecha": g["fecha"],
                "Categoría": g["categoria"],
                "Descripción": g["descripcion"],
                "Monto": f"${g['monto']:,.2f}"
            }
            for g in sorted(gastos, key=lambda x: x["fecha"], reverse=True)[:10]
        ])
        
        return dbc.Table.from_dataframe(df, striped=True, bordered=True, hover=True, responsive=True)
    except Exception as e:
        return dbc.Alert(f"❌ Error: {str(e)}", color="danger")


# Mostrar progreso de meta
@app.callback(
    Output("meta-progreso", "children"),
    [Input("btn-establecer-meta", "n_clicks"),
     Input("session-store", "data"),
     Input("mes-selector", "value"),
     Input("año-selector", "value")],
    prevent_initial_call=False
)
def mostrar_progreso_meta(n_clicks, session_data, mes, año):
    try:
        if not session_data or not session_data.get('logged_in'):
            return dbc.Alert("Inicia sesión para ver tu progreso", color="warning")
        
        username = session_data.get('username')
        fs = get_financial_service(username)
        meta, progreso = fs.obtener_meta_ahorro(mes, año)
        
        if meta == 0:
            return dbc.Alert("No hay meta establecida para este mes", color="warning")
        
        porcentaje = (progreso / meta * 100) if meta > 0 else 0
        
        return dbc.Card([
            dbc.CardHeader("Progreso de Meta"),
            dbc.CardBody([
                html.H6(f"Meta: ${meta:,.2f}"),
                html.H6(f"Progreso: ${progreso:,.2f}"),
                dbc.Progress(value=min(porcentaje, 100), label=f"{porcentaje:.1f}%", className="mb-3"),
                html.P(f"Te {'faltan' if progreso < meta else 'sobran'} ${abs(meta - progreso):,.2f}")
            ])
        ])
    except Exception as e:
        return dbc.Alert(f"❌ Error: {str(e)}", color="danger")


# Mostrar tabla de inversiones
@app.callback(
    Output("tabla-inversiones", "children"),
    [Input("btn-agregar-inv", "n_clicks"),
     Input("session-store", "data"),
     Input("url", "pathname")],
    prevent_initial_call=False
)
def actualizar_tabla_inversiones(n_clicks, session_data, pathname):
    try:
        if not session_data or not session_data.get('logged_in'):
            return dbc.Alert("Inicia sesión para ver tus inversiones", color="warning")
        
        username = session_data.get('username')
        fs = get_financial_service(username)
        inversiones = fs.obtener_inversiones()
        
        if not inversiones:
            return dbc.Alert("No hay inversiones registradas", color="info")
        
        df = pd.DataFrame([
            {
                "Nombre": i["nombre"],
                "Tipo": i["tipo"],
                "Monto": f"${i['monto']:,.2f}",
                "Retorno %": f"{i['retorno_esperado']:.2f}%"
            }
            for i in inversiones
        ])
        
        return dbc.Table.from_dataframe(df, striped=True, bordered=True, hover=True, responsive=True)
    except Exception as e:
        return dbc.Alert(f"❌ Error: {str(e)}", color="danger")
    
    return dbc.Table.from_dataframe(df, striped=True, bordered=True, hover=True, responsive=True)


# Exportar mes a Excel
@app.callback(
    Output("descarga-excel-mes", "data"),
    Output("export-mensaje", "children", allow_duplicate=True),
    Input("btn-export-mes", "n_clicks"),
    [State("export-mes", "value"),
     State("export-año", "value"),
     State("session-store", "data")],
    prevent_initial_call=True
)
def exportar_mes(n_clicks, mes, año, session_data):
    try:
        if not session_data or not session_data.get('logged_in'):
            return {}, dbc.Alert("❌ Debe iniciar sesión", color="danger")
        
        username = session_data.get('username')
        fs = get_financial_service(username)
        
        df = fs.exportar_mes_a_dataframe(mes, año)
        resumen = fs.obtener_resumen_mensual(mes, año)
        
        # Crear el archivo en memoria
        buffer = BytesIO()
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Transacciones', index=False)
            
            # Hoja de resumen
            resumen_df = pd.DataFrame({
                'Concepto': ['Total Ingresos', 'Total Gastos', 'Balance', '% Ahorro'],
                'Monto': [
                    resumen['total_ingresos'],
                    resumen['total_gastos'],
                    resumen['balance'],
                    resumen['porcentaje_ahorro']
                ]
            })
            resumen_df.to_excel(writer, sheet_name='Resumen', index=False)
        
        buffer.seek(0)
        
        return dcc.send_bytes(buffer.getvalue(), f"Finanzas_{año}_{mes:02d}.xlsx"), \
               dbc.Alert(f"✅ Descargando: Finanzas_{año}_{mes:02d}.xlsx", color="success")
    except Exception as e:
        return {}, dbc.Alert(f"❌ Error: {str(e)}", color="danger")


# Exportar año a Excel
@app.callback(
    Output("descarga-excel-año", "data"),
    Output("export-mensaje", "children", allow_duplicate=True),
    Input("btn-export-año", "n_clicks"),
    [State("export-año-completo", "value"),
     State("session-store", "data")],
    prevent_initial_call=True
)
def exportar_año(n_clicks, año, session_data):
    try:
        if not session_data or not session_data.get('logged_in'):
            return {}, dbc.Alert("❌ Debe iniciar sesión", color="danger")
        
        username = session_data.get('username')
        fs = get_financial_service(username)
        
        # Crear libro con resumen anual
        buffer = BytesIO()
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            # Hoja de resumen anual
            resumen_anual = fs.obtener_resumen_anual(año)
            resumen_anual_df = pd.DataFrame({
                'Concepto': ['Total Ingresos', 'Total Gastos', 'Balance Anual'],
                'Monto': [
                    resumen_anual['total_ingresos'],
                    resumen_anual['total_gastos'],
                    resumen_anual['balance_anual']
                ]
            })
            resumen_anual_df.to_excel(writer, sheet_name='Resumen Anual', index=False)
            
            # Hoja por mes
            meses_data = []
            for mes in range(1, 13):
                resumen = fs.obtener_resumen_mensual(mes, año)
                meses_data.append({
                    'Mes': fs._nombre_mes(mes),
                    'Ingresos': resumen['total_ingresos'],
                    'Gastos': resumen['total_gastos'],
                    'Balance': resumen['balance']
                })
            
            meses_df = pd.DataFrame(meses_data)
            meses_df.to_excel(writer, sheet_name='Por Mes', index=False)
        
        buffer.seek(0)
        
        return dcc.send_bytes(buffer.getvalue(), f"Finanzas_Año_{año}.xlsx"), \
               dbc.Alert(f"✅ Descargando: Finanzas_Año_{año}.xlsx", color="success")
    except Exception as e:
        return {}, dbc.Alert(f"❌ Error: {str(e)}", color="danger")


# ========== CALLBACKS DE AUTENTICACIÓN ==========

@app.callback(
    [Output('login-container', 'style'),
     Output('app-container', 'style')],
    Input('session-store', 'data')
)
def update_page_visibility(session_data):
    """Controla la visibilidad del login y la app"""
    if session_data and session_data.get('logged_in'):
        # App visible, login oculto
        return {'display': 'none'}, {'display': 'block'}
    else:
        # Login visible, app oculto
        return {'display': 'block', 'margin-top': '100px'}, {'display': 'none'}


# ========== CALLBACKS DE ALTERNANCIA LOGIN/REGISTRO ==========

@app.callback(
    [Output('login-form-container', 'style'),
     Output('register-form-container', 'style'),
     Output('btn-tab-login', 'active'),
     Output('btn-tab-register', 'active')],
    [Input('btn-tab-login', 'n_clicks'),
     Input('btn-tab-register', 'n_clicks')],
    prevent_initial_call=True
)
def toggle_login_register(login_clicks, register_clicks):
    """Alterna entre formulario de login y registro"""
    ctx = dash.callback_context
    
    if not ctx.triggered:
        return {'display': 'block'}, {'display': 'none'}, True, False
    
    button_id = ctx.triggered[0]['prop_id'].split('.')[0]
    
    if button_id == 'btn-tab-login':
        return {'display': 'block'}, {'display': 'none'}, True, False
    else:  # btn-tab-register
        return {'display': 'none'}, {'display': 'block'}, False, True


# ========== CALLBACKS DE REGISTRO ==========

@app.callback(
    Output('register-error', 'children'),
    Output('register-error', 'is_open'),
    Output('register-success', 'children'),
    Output('register-success', 'is_open'),
    Input('btn-register', 'n_clicks'),
    [State('register-usuario', 'value'),
     State('register-password', 'value'),
     State('register-password-confirm', 'value')],
    prevent_initial_call=True
)
def handle_register(n_clicks, usuario, password, confirm_password):
    """Maneja el registro de nuevos usuarios"""
    if not usuario or not password or not confirm_password:
        return "Por favor completa todos los campos", True, "", False
    
    if password != confirm_password:
        return "Las contraseñas no coinciden", True, "", False
    
    if len(password) < 4:
        return "La contraseña debe tener al menos 4 caracteres", True, "", False
    
    # Intentar registrar el usuario
    success, message = auth_service.register_user(usuario, password)
    
    if success:
        return "", False, f"✅ {message} Ahora puedes iniciar sesión", True
    else:
        return message, True, "", False


@app.callback(
    Output('session-store', 'data'),
    Input('btn-login', 'n_clicks'),
    [State('login-usuario', 'value'),
     State('login-password', 'value'),
     State('session-store', 'data')],
    prevent_initial_call=True
)
def login_callback(n_clicks, usuario, password, session_data):
    """Maneja el login del usuario"""
    if not usuario or not password:
        return session_data
    
    success, message = auth_service.authenticate(usuario, password)
    
    if success:
        return {'logged_in': True, 'username': usuario}
    else:
        return {'logged_in': False, 'username': ''}


@app.callback(
    Output('login-error', 'children'),
    Output('login-error', 'is_open'),
    Input('btn-login', 'n_clicks'),
    [State('login-usuario', 'value'),
     State('login-password', 'value')],
    prevent_initial_call=True
)
def show_login_error(n_clicks, usuario, password):
    """Muestra errores de login"""
    if not usuario or not password:
        return "Por favor ingresa usuario y contraseña", True
    
    success, message = auth_service.authenticate(usuario, password)
    
    if not success:
        return message, True
    
    return "", False


@app.callback(
    Output('session-store', 'data', allow_duplicate=True),
    Input('btn-logout', 'n_clicks'),
    prevent_initial_call=True
)
def logout_callback(n_clicks):
    """Cierra la sesión del usuario"""
    return {'logged_in': False, 'username': ''}


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=3000)
