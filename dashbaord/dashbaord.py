#!/usr/bin/env python3
"""
Dashboard de Visualisation des Crashes Embarqués
Version optimisée avec gestion d'erreurs - 2026
"""

import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import os
from pathlib import Path
import numpy as np

# Configuration de la Page (doit être la première commande Streamlit)
st.set_page_config(
    page_title="Crash Investigator Dashboard",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Chemins
DB_PATH = Path(__file__).parent.parent / "data" / "crashes.db"
CSV_PATH = Path(__file__).parent / "crash_dump.csv"

# ─────────────────────────────────────────────────────────────
# Styles CSS personnalisés
# ─────────────────────────────────────────────────────────────

st.markdown("""
<style>
    /* Cartes métriques */
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
    }
    /* Badges de sévérité */
    .severity-critical {
        background-color: #dc3545;
        color: white;
        padding: 0.25rem 0.5rem;
        border-radius: 5px;
        font-weight: bold;
        display: inline-block;
    }
    .severity-high {
        background-color: #fd7e14;
        color: white;
        padding: 0.25rem 0.5rem;
        border-radius: 5px;
        font-weight: bold;
        display: inline-block;
    }
    .severity-medium {
        background-color: #ffc107;
        color: black;
        padding: 0.25rem 0.5rem;
        border-radius: 5px;
        font-weight: bold;
        display: inline-block;
    }
    .severity-low {
        background-color: #28a745;
        color: white;
        padding: 0.25rem 0.5rem;
        border-radius: 5px;
        font-weight: bold;
        display: inline-block;
    }
    /* En-têtes de section */
    .section-header {
        border-left: 4px solid #FF4B4B;
        padding-left: 1rem;
        margin: 1rem 0;
    }
    /* Footer */
    .footer {
        text-align: center;
        padding: 1rem;
        color: #666;
        font-size: 0.8rem;
    }
    /* Call stack styling */
    .stack-frame {
        font-family: 'Courier New', monospace;
        background-color: #1e1e1e;
        padding: 0.5rem;
        margin: 0.25rem 0;
        border-left: 3px solid #FF4B4B;
        border-radius: 3px;
    }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# Mapping des types de fautes
# ─────────────────────────────────────────────────────────────

FAULT_TYPES = {
    1: "SIGSEGV (Segmentation Fault)",
    2: "SIGABRT (Abort Signal)",
    3: "SIGFPE (Arithmetic Exception)",
    4: "SIGILL (Illegal Instruction)",
    5: "SIGBUS (Bus Error)",
    6: "SIGTRAP (Trace Trap)",
    7: "SIGSYS (Bad System Call)",
    8: "Stack Overflow",
    9: "Heap Corruption",
    10: "Double Free"
}

SEVERITY_COLORS = {
    "CRITICAL": "#dc3545",
    "HIGH": "#fd7e14",
    "MEDIUM": "#ffc107",
    "LOW": "#28a745"
}

def get_fault_type_name(fault_type):
    """Retourne le nom du type de défaut"""
    if pd.isna(fault_type):
        return "Unknown"
    return FAULT_TYPES.get(int(fault_type), f"Type {fault_type}")

def get_severity_color(severity):
    """Retourne la couleur associée à la sévérité"""
    return SEVERITY_COLORS.get(str(severity).upper(), "#6c757d")

# ─────────────────────────────────────────────────────────────
# Fonctions de chargement des données
# ─────────────────────────────────────────────────────────────

@st.cache_data(ttl=300)
def load_from_csv(csv_path):
    """Charge les données depuis le fichier CSV"""
    if not csv_path.exists():
        return pd.DataFrame()
    
    try:
        df = pd.read_csv(csv_path)
        
        # Standardiser les noms de colonnes
        df.columns = df.columns.str.lower().str.strip()
        
        # Convertir timestamp
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df['date'] = df['timestamp'].dt.date
            df['hour'] = df['timestamp'].dt.hour
            df['day_of_week'] = df['timestamp'].dt.day_name()
        
        # Ajouter le nom du type de défaut
        if 'fault_type' in df.columns:
            df['fault_name'] = df['fault_type'].apply(get_fault_type_name)
        
        # Convertir la mémoire de KB en MB pour meilleure lisibilité
        if 'memory_used_kb' in df.columns:
            df['memory_used_mb'] = df['memory_used_kb'] / 1024
        
        if 'memory_total_kb' in df.columns:
            df['memory_total_mb'] = df['memory_total_kb'] / 1024
            df['memory_usage_percent'] = (df['memory_used_kb'] / df['memory_total_kb'] * 100).round(1)
        
        return df
    except Exception as e:
        st.error(f"Erreur lors du chargement CSV: {e}")
        return pd.DataFrame()

def load_data():
    """Charge les données depuis la source disponible"""
    # Priorité au CSV s'il existe
    if CSV_PATH.exists():
        df = load_from_csv(CSV_PATH)
        if not df.empty:
            return df
    
    # Données de démonstration basées sur l'exemple fourni
    return create_demo_data()

def create_demo_data():
    """Crée des données de démonstration basées sur l'exemple"""
    demo_data = {
        'timestamp': pd.date_range(start='2026-03-27 00:00:00', end='2026-04-04 03:02:59', periods=20),
        'fault_type': [3, 1, 2, 3, 1, 2, 4, 5, 1, 3, 2, 1, 4, 3, 1, 2, 5, 1, 3, 1],
        'file': [
            r'C:\Users\hp\Desktop\appCpp\test_crash.cpp',
            r'C:\Users\hp\Desktop\appCpp\memory_manager.cpp',
            r'C:\Users\hp\Desktop\appCpp\thread_pool.cpp',
            r'C:\Users\hp\Desktop\appCpp\test_crash.cpp',
            r'C:\Users\hp\Desktop\appCpp\buffer_handler.cpp',
            r'C:\Users\hp\Desktop\appCpp\memory_manager.cpp',
            r'C:\Users\hp\Desktop\appCpp\instruction_parser.cpp',
            r'C:\Users\hp\Desktop\appCpp\memory_alignment.cpp',
            r'C:\Users\hp\Desktop\appCpp\socket_handler.cpp',
            r'C:\Users\hp\Desktop\appCpp\test_crash.cpp',
            r'C:\Users\hp\Desktop\appCpp\memory_manager.cpp',
            r'C:\Users\hp\Desktop\appCpp\data_processor.cpp',
            r'C:\Users\hp\Desktop\appCpp\instruction_parser.cpp',
            r'C:\Users\hp\Desktop\appCpp\test_crash.cpp',
            r'C:\Users\hp\Desktop\appCpp\network_handler.cpp',
            r'C:\Users\hp\Desktop\appCpp\memory_manager.cpp',
            r'C:\Users\hp\Desktop\appCpp\memory_alignment.cpp',
            r'C:\Users\hp\Desktop\appCpp\buffer_handler.cpp',
            r'C:\Users\hp\Desktop\appCpp\test_crash.cpp',
            r'C:\Users\hp\Desktop\appCpp\core_dump.cpp'
        ],
        'line': [48, 127, 89, 48, 234, 127, 56, 78, 345, 48, 127, 167, 56, 48, 234, 127, 78, 234, 48, 45],
        'function': ['', 'malloc_alloc', 'worker_thread', '', 'process_buffer', 
                     'free_memory', 'decode_instruction', 'align_memory', 'handle_request', 
                     '', 'allocate_block', 'transform_data', 'parse_opcode', '', 
                     'send_packet', 'deallocate', 'fix_alignment', 'clear_buffer', '', 'crash_handler'],
        'process_id': [17132, 17132, 17135, 17132, 17132, 17132, 17134, 17132, 17133, 17132, 17132, 17135, 17134, 17132, 17133, 17132, 17132, 17132, 17132, 17132],
        'thread_id': [23392, 23392, 23395, 23392, 23392, 23392, 23394, 23392, 23393, 23392, 23392, 23395, 23394, 23392, 23393, 23392, 23392, 23392, 23392, 23392],
        'stack_depth': [16, 12, 8, 16, 24, 12, 6, 4, 18, 16, 12, 20, 6, 16, 24, 12, 4, 24, 16, 10],
        'cpu_usage_percent': [37.45, 45.2, 52.3, 58.9, 67.1, 71.8, 15.2, 27.3, 34.6, 63.7, 29.0, 31.4, 18.5, 22.0, 23.9, 45.2, 35.0, 42.1, 38.5, 41.2],
        'memory_used_kb': [13478916, 12567890, 14567890, 15678901, 16789012, 17890123, 4567890, 5678901, 6789012, 7890123, 8901234, 9012345, 10123456, 11123456, 12123456, 13123456, 14123456, 15123456, 16123456, 17123456],
        'memory_total_kb': [16553776, 16553776, 16553776, 16553776, 16553776, 16553776, 16553776, 16553776, 16553776, 16553776, 16553776, 16553776, 16553776, 16553776, 16553776, 16553776, 16553776, 16553776, 16553776, 16553776],
        'thread_count': [4, 4, 5, 4, 4, 4, 3, 4, 5, 4, 4, 5, 3, 4, 5, 4, 4, 4, 4, 4],
        'process_name': ['CoreDumpApp.exe', 'CoreDumpApp.exe', 'WorkerPool.exe', 'CoreDumpApp.exe', 
                         'NetworkHandler.exe', 'CoreDumpApp.exe', 'Parser.exe', 'CoreDumpApp.exe',
                         'SocketServer.exe', 'CoreDumpApp.exe', 'CoreDumpApp.exe', 'DataProcessor.exe',
                         'Parser.exe', 'CoreDumpApp.exe', 'NetworkHandler.exe', 'CoreDumpApp.exe',
                         'CoreDumpApp.exe', 'CoreDumpApp.exe', 'CoreDumpApp.exe', 'CoreDumpApp.exe'],
        'probable_cause': [
            'Abort Signal - abnormal termination',
            'Segmentation fault - invalid memory access',
            'Double free corruption',
            'Division by zero',
            'Buffer overflow detected',
            'Memory leak leading to crash',
            'Illegal instruction',
            'Memory alignment error',
            'Stack buffer overflow',
            'Assertion failure',
            'Use after free',
            'Null pointer dereference',
            'Invalid opcode',
            'Arithmetic exception',
            'Race condition',
            'Memory corruption',
            'Bus error',
            'Heap overflow',
            'Signal abort',
            'Stack overflow'
        ],
        'severity': ['HIGH', 'CRITICAL', 'HIGH', 'MEDIUM', 'CRITICAL', 'CRITICAL', 'LOW', 'MEDIUM', 
                     'HIGH', 'HIGH', 'MEDIUM', 'MEDIUM', 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL', 
                     'MEDIUM', 'HIGH', 'HIGH', 'CRITICAL'],
        'recommendation': [
            'Check for unhandled exceptions or resource leaks',
            'Validate pointer access before dereferencing',
            'Ensure memory is freed only once',
            'Check for division by zero conditions',
            'Use safe string functions and bounds checking',
            'Implement proper memory cleanup',
            'Verify CPU compatibility',
            'Ensure proper memory alignment',
            'Increase stack size or reduce recursion',
            'Add error handling for assertions',
            'Reset pointers after freeing',
            'Add null pointer checks',
            'Validate instruction set',
            'Check arithmetic operations',
            'Add synchronization mechanisms',
            'Use memory debugging tools',
            'Check bus addressing',
            'Implement bounds checking',
            'Handle signals properly',
            'Reduce recursion depth'
        ],
        'confidence_score': [75, 85, 80, 70, 90, 88, 65, 72, 82, 78, 75, 73, 68, 70, 85, 82, 70, 78, 80, 88]
    }
    
    df = pd.DataFrame(demo_data)
    
    # Ajouter les colonnes dérivées
    if 'timestamp' in df.columns:
        df['date'] = df['timestamp'].dt.date
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.day_name()
    
    if 'fault_type' in df.columns:
        df['fault_name'] = df['fault_type'].apply(get_fault_type_name)
    
    if 'memory_used_kb' in df.columns:
        df['memory_used_mb'] = df['memory_used_kb'] / 1024
    
    if 'memory_total_kb' in df.columns:
        df['memory_total_mb'] = df['memory_total_kb'] / 1024
        df['memory_usage_percent'] = (df['memory_used_kb'] / df['memory_total_kb'] * 100).round(1)
    
    return df

# ─────────────────────────────────────────────────────────────
# Fonctions de visualisation
# ─────────────────────────────────────────────────────────────

def create_severity_pie(df):
    """Crée un diagramme circulaire des sévérités"""
    if df.empty or 'severity' not in df.columns:
        return None
    
    counts = df['severity'].value_counts().reset_index()
    counts.columns = ['Severity', 'Count']
    
    fig = px.pie(
        counts,
        values='Count',
        names='Severity',
        title="📊 Distribution des Sévérités",
        color='Severity',
        color_discrete_map=SEVERITY_COLORS,
        hole=0.3
    )
    fig.update_layout(height=450, showlegend=True)
    fig.update_traces(textposition='inside', textinfo='percent+label')
    return fig

def create_fault_type_pie(df):
    """Crée un diagramme circulaire des types de fautes"""
    if df.empty or 'fault_name' not in df.columns:
        return None
    
    counts = df['fault_name'].value_counts().reset_index()
    counts.columns = ['Fault Type', 'Count']
    
    fig = px.pie(
        counts,
        values='Count',
        names='Fault Type',
        title="🎯 Types de Fautes",
        color_discrete_sequence=px.colors.qualitative.Set3,
        hole=0.3
    )
    fig.update_layout(height=450, showlegend=True)
    fig.update_traces(textposition='inside', textinfo='percent+label')
    return fig

def create_timeline_chart(df):
    """Crée un graphique chronologique des crashes"""
    if df.empty or 'timestamp' not in df.columns:
        return None
    
    df_sorted = df.sort_values('timestamp')
    df_sorted['cumulative'] = range(1, len(df_sorted) + 1)
    
    fig = go.Figure()
    
    # Ligne des crashes
    fig.add_trace(go.Scatter(
        x=df_sorted['timestamp'],
        y=df_sorted['cumulative'],
        mode='lines+markers',
        name='Cumul des Crashes',
        line=dict(color='#FF4B4B', width=2),
        marker=dict(size=8, color='#FF4B4B', symbol='circle'),
        fill='tozeroy',
        fillcolor='rgba(255, 75, 75, 0.2)'
    ))
    
    # Points colorés par sévérité
    if 'severity' in df_sorted.columns:
        for severity in df_sorted['severity'].unique():
            mask = df_sorted['severity'] == severity
            fig.add_trace(go.Scatter(
                x=df_sorted[mask]['timestamp'],
                y=df_sorted[mask]['cumulative'],
                mode='markers',
                name=severity,
                marker=dict(size=10, color=SEVERITY_COLORS.get(severity, '#6c757d')),
                showlegend=True
            ))
    
    fig.update_layout(
        title="📅 Chronologie des Crashes",
        xaxis_title="Date et Heure",
        yaxis_title="Nombre Cumulé de Crashes",
        height=450,
        hovermode='x unified'
    )
    return fig

def create_causes_bar(df):
    """Crée un graphique à barres des causes probables"""
    if df.empty or 'probable_cause' not in df.columns:
        return None
    
    # Nettoyer et limiter les causes
    causes = df['probable_cause'].value_counts().head(10).reset_index()
    causes.columns = ['Cause', 'Count']
    
    fig = px.bar(
        causes,
        x='Count',
        y='Cause',
        title="🎯 Causes Probables les Plus Fréquentes",
        color='Count',
        color_continuous_scale='Reds',
        text='Count',
        orientation='h'
    )
    fig.update_layout(
        height=500,
        xaxis_title="Nombre d'Occurrences",
        yaxis_title="",
        showlegend=False
    )
    fig.update_traces(textposition='outside')
    return fig

def create_cpu_memory_scatter(df):
    """Crée un graphique de dispersion CPU vs Mémoire"""
    if df.empty:
        return None
    
    fig = px.scatter(
        df,
        x='cpu_usage_percent',
        y='memory_used_mb',
        color='severity' if 'severity' in df.columns else None,
        size='stack_depth' if 'stack_depth' in df.columns else None,
        hover_data=['fault_name', 'process_name', 'probable_cause'],
        title="💻 CPU vs Mémoire par Sévérité",
        labels={
            'cpu_usage_percent': 'Charge CPU (%)',
            'memory_used_mb': 'Mémoire Utilisée (MB)',
            'severity': 'Sévérité'
        },
        color_discrete_map=SEVERITY_COLORS if 'severity' in df.columns else None
    )
    fig.update_layout(height=450)
    return fig

def create_confidence_gauge(df):
    """Crée une jauge de confiance moyenne"""
    if df.empty or 'confidence_score' not in df.columns:
        return None
    
    avg_confidence = df['confidence_score'].mean()
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=avg_confidence,
        title={'text': "Score de Confiance Moyen"},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1},
            'bar': {'color': "#FF4B4B"},
            'steps': [
                {'range': [0, 33], 'color': "lightgreen"},
                {'range': [33, 66], 'color': "orange"},
                {'range': [66, 100], 'color': "red"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': avg_confidence
            }
        }
    ))
    fig.update_layout(height=300)
    return fig

def create_resource_usage_chart(df):
    """Crée un graphique des ressources utilisées"""
    if df.empty or 'fault_name' not in df.columns:
        return None
    
    # Agréger par type de défaut
    resource_df = df.groupby('fault_name').agg({
        'cpu_usage_percent': 'mean',
        'memory_used_mb': 'mean',
        'stack_depth': 'mean'
    }).reset_index()
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='CPU (%)',
        x=resource_df['fault_name'],
        y=resource_df['cpu_usage_percent'],
        marker_color='#FF6B6B'
    ))
    
    fig.add_trace(go.Bar(
        name='Mémoire (MB/10)',
        x=resource_df['fault_name'],
        y=resource_df['memory_used_mb'] / 10,
        marker_color='#4ECDC4'
    ))
    
    fig.update_layout(
        title="📊 Consommation de Ressources par Type de Défaut",
        xaxis_title="Type de Défaut",
        yaxis_title="Valeur Moyenne",
        height=450,
        barmode='group',
        xaxis_tickangle=-45
    )
    return fig

def create_heatmap_correlation(df):
    """Crée une heatmap de corrélation"""
    if df.empty:
        return None
    
    # Sélectionner les colonnes numériques
    numeric_cols = ['cpu_usage_percent', 'memory_used_mb', 'stack_depth', 
                    'thread_count', 'confidence_score']
    available_cols = [col for col in numeric_cols if col in df.columns]
    
    if len(available_cols) < 2:
        return None
    
    corr_matrix = df[available_cols].corr()
    
    fig = go.Figure(data=go.Heatmap(
        z=corr_matrix.values,
        x=corr_matrix.columns,
        y=corr_matrix.columns,
        colorscale='RdBu',
        zmin=-1,
        zmax=1,
        text=corr_matrix.round(2).values,
        texttemplate='%{text}',
        textfont={"size": 10}
    ))
    
    fig.update_layout(
        title="📈 Corrélation entre Métriques",
        height=450,
        width=500
    )
    return fig

def create_hourly_distribution(df):
    """Crée un graphique de distribution horaire"""
    if df.empty or 'hour' not in df.columns:
        return None
    
    hourly = df.groupby('hour').size().reset_index(name='count')
    
    fig = px.bar(
        hourly,
        x='hour',
        y='count',
        title="⏰ Distribution des Crashes par Heure",
        labels={'hour': 'Heure (24h)', 'count': 'Nombre de Crashes'},
        color='count',
        color_continuous_scale='Reds'
    )
    fig.update_layout(height=400)
    return fig

def safe_slider(df, column, label):
    """Crée un slider sécurisé qui gère les cas où min = max"""
    if column not in df.columns or df.empty:
        return None, None
    
    min_val = float(df[column].min())
    max_val = float(df[column].max())
    
    # Si min et max sont égaux, créer une petite plage
    if min_val == max_val:
        min_val = min_val - 1 if min_val > 0 else min_val
        max_val = max_val + 1
        default_value = (min_val, max_val)
    else:
        default_value = (min_val, max_val)
    
    return st.slider(
        label,
        min_value=min_val,
        max_value=max_val,
        value=default_value,
        help=f"Plage: {min_val:.2f} - {max_val:.2f}"
    )

# ─────────────────────────────────────────────────────────────
# Interface Principale
# ─────────────────────────────────────────────────────────────

def main():
    # Titre
    st.title("🔍 Crash Investigator Dashboard")
    st.markdown("*Analyse et Visualisation des Crashes Embarqués*")
    st.markdown("---")
    
    # Chargement des données
    with st.spinner("Chargement des données..."):
        df = load_data()
    
    if df.empty:
        st.error("❌ Aucune donnée disponible")
        st.info("💡 Placez le fichier `app.csv` dans le même répertoire")
        return
    
    # ─────────────────────────────────────────────────────────────
    # Sidebar - Filtres
    # ─────────────────────────────────────────────────────────────
    
    with st.sidebar:
        st.image("https://img.icons8.com/color/96/000000/crash-test.png", width=80)
        st.markdown("## 🎛️ Filtres")
        st.markdown("---")
        
        # Filtre par date
        if 'date' in df.columns:
            dates = sorted(df['date'].unique(), reverse=True)
            selected_dates = st.multiselect(
                "📅 Période",
                options=dates,
                default=dates[:7] if len(dates) > 7 else dates,
                help="Sélectionnez les dates à afficher"
            )
            if selected_dates:
                df = df[df['date'].isin(selected_dates)]
        
        # Filtre par sévérité
        if 'severity' in df.columns:
            severities = sorted(df['severity'].unique())
            selected_severities = st.multiselect(
                "⚠️ Sévérité",
                options=severities,
                default=severities,
                help="Filtrez par niveau de sévérité"
            )
            if selected_severities:
                df = df[df['severity'].isin(selected_severities)]
        
        # Filtre par type de défaut
        if 'fault_name' in df.columns:
            fault_types = sorted(df['fault_name'].unique())
            selected_faults = st.multiselect(
                "🎯 Type de Défaut",
                options=fault_types,
                default=fault_types,
                help="Filtrez par type de défaut"
            )
            if selected_faults:
                df = df[df['fault_name'].isin(selected_faults)]
        
        # Filtre par processus
        if 'process_name' in df.columns:
            processes = sorted(df['process_name'].unique())
            selected_processes = st.multiselect(
                "🔄 Processus",
                options=processes,
                default=processes,
                help="Filtrez par nom de processus"
            )
            if selected_processes:
                df = df[df['process_name'].isin(selected_processes)]
        
        # Filtre par plage CPU (avec gestion d'erreur)
        if 'cpu_usage_percent' in df.columns and not df.empty:
            cpu_range = safe_slider(df, 'cpu_usage_percent', "💻 Charge CPU (%)")
            if cpu_range:
                cpu_min, cpu_max = cpu_range
                df = df[(df['cpu_usage_percent'] >= cpu_min) & 
                        (df['cpu_usage_percent'] <= cpu_max)]
        
        # Filtre par plage mémoire
        if 'memory_used_mb' in df.columns and not df.empty:
            mem_range = safe_slider(df, 'memory_used_mb', "🧠 Mémoire Utilisée (MB)")
            if mem_range:
                mem_min, mem_max = mem_range
                df = df[(df['memory_used_mb'] >= mem_min) & 
                        (df['memory_used_mb'] <= mem_max)]
        
        st.markdown("---")
        st.caption(f"📊 {len(df)} crashes affichés")
    
    # Vérifier si le DataFrame filtré est vide
    if df.empty:
        st.warning("⚠️ Aucun crash ne correspond aux filtres sélectionnés")
        return
    
    # ─────────────────────────────────────────────────────────────
    # Métriques Principales
    # ─────────────────────────────────────────────────────────────
    
    st.markdown("## 📊 Vue d'Ensemble")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="📈 Total des Crashes",
            value=len(df),
            delta=None
        )
    
    with col2:
        if 'severity' in df.columns and not df.empty:
            critical_count = df[df['severity'] == 'CRITICAL'].shape[0]
            critical_pct = (critical_count / len(df) * 100) if len(df) > 0 else 0
            st.metric(
                label="🔥 Crashes Critiques",
                value=critical_count,
                delta=f"{critical_pct:.1f}%"
            )
        else:
            st.metric("🔥 Crashes Critiques", "N/A")
    
    with col3:
        if 'cpu_usage_percent' in df.columns and not df.empty:
            avg_cpu = df['cpu_usage_percent'].mean()
            st.metric(
                label="💻 CPU Moyenne",
                value=f"{avg_cpu:.1f}%",
                delta=None
            )
        else:
            st.metric("💻 CPU Moyenne", "N/A")
    
    with col4:
        if 'memory_used_mb' in df.columns and not df.empty:
            avg_mem = df['memory_used_mb'].mean()
            st.metric(
                label="🧠 Mémoire Moyenne",
                value=f"{avg_mem:.0f} MB",
                delta=None
            )
        else:
            st.metric("🧠 Mémoire Moyenne", "N/A")
    
    st.markdown("---")
    
    # ─────────────────────────────────────────────────────────────
    # Graphiques Principaux - Première ligne
    # ─────────────────────────────────────────────────────────────
    
    col1, col2 = st.columns(2)
    
    with col1:
        severity_pie = create_severity_pie(df)
        if severity_pie:
            st.plotly_chart(severity_pie, use_container_width=True)
    
    with col2:
        fault_pie = create_fault_type_pie(df)
        if fault_pie:
            st.plotly_chart(fault_pie, use_container_width=True)
    
    # Chronologie
    st.markdown("---")
    timeline = create_timeline_chart(df)
    if timeline:
        st.plotly_chart(timeline, use_container_width=True)
    
    # ─────────────────────────────────────────────────────────────
    # Graphiques - Deuxième ligne
    # ─────────────────────────────────────────────────────────────
    
    st.markdown("---")
    st.markdown("## 🎯 Analyse des Causes")
    
    causes_bar = create_causes_bar(df)
    if causes_bar:
        st.plotly_chart(causes_bar, use_container_width=True)
    
    # ─────────────────────────────────────────────────────────────
    # Graphiques - Troisième ligne (Analyses Avancées)
    # ─────────────────────────────────────────────────────────────
    
    st.markdown("---")
    st.markdown("## 📈 Analyses Avancées")
    
    col1, col2 = st.columns(2)
    
    with col1:
        scatter = create_cpu_memory_scatter(df)
        if scatter:
            st.plotly_chart(scatter, use_container_width=True)
    
    with col2:
        col2_1, col2_2 = st.columns(2)
        with col2_1:
            confidence_gauge = create_confidence_gauge(df)
            if confidence_gauge:
                st.plotly_chart(confidence_gauge, use_container_width=True)
        with col2_2:
            hourly_dist = create_hourly_distribution(df)
            if hourly_dist:
                st.plotly_chart(hourly_dist, use_container_width=True)
    
    # Quatrième ligne
    col1, col2 = st.columns(2)
    
    with col1:
        resource_chart = create_resource_usage_chart(df)
        if resource_chart:
            st.plotly_chart(resource_chart, use_container_width=True)
    
    with col2:
        heatmap = create_heatmap_correlation(df)
        if heatmap:
            st.plotly_chart(heatmap, use_container_width=True)
    
    # ─────────────────────────────────────────────────────────────
    # Tableau Détaillé
    # ─────────────────────────────────────────────────────────────
    
    st.markdown("---")
    st.markdown("## 📋 Historique Détaillé des Crashes")
    
    # Colonnes à afficher
    display_cols = ['timestamp', 'fault_name', 'severity', 'probable_cause', 
                    'cpu_usage_percent', 'memory_used_mb', 'stack_depth', 
                    'process_name', 'confidence_score']
    
    available_cols = [c for c in display_cols if c in df.columns]
    
    if available_cols and not df.empty:
        display_df = df[available_cols].copy()
        
        # Renommer les colonnes pour l'affichage
        column_names = {
            'timestamp': 'Date et Heure',
            'fault_name': 'Type de Défaut',
            'severity': 'Sévérité',
            'probable_cause': 'Cause Probable',
            'cpu_usage_percent': 'CPU (%)',
            'memory_used_mb': 'Mémoire (MB)',
            'stack_depth': 'Profondeur Pile',
            'process_name': 'Processus',
            'confidence_score': 'Confiance'
        }
        display_df = display_df.rename(columns=column_names)
        
        # Appliquer le style de sévérité
        def style_severity(val):
            if pd.isna(val):
                return ''
            colors = {
                'CRITICAL': 'background-color: #dc3545; color: white',
                'HIGH': 'background-color: #fd7e14; color: white',
                'MEDIUM': 'background-color: #ffc107; color: black',
                'LOW': 'background-color: #28a745; color: white'
            }
            return colors.get(str(val).upper(), '')
        
        styled_df = display_df.style.map(style_severity, subset=['Sévérité'])
        
        st.dataframe(
            styled_df,
            use_container_width=True,
            height=500,
            column_config={
                "Date et Heure": st.column_config.DatetimeColumn(format="YYYY-MM-DD HH:mm:ss"),
                "CPU (%)": st.column_config.NumberColumn(format="%.1f%%"),
                "Mémoire (MB)": st.column_config.NumberColumn(format="%.0f"),
                "Confiance": st.column_config.ProgressColumn(
                    format="%.0f",
                    min_value=0,
                    max_value=100
                )
            }
        )
        
        # Export CSV
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Exporter les données en CSV",
            data=csv,
            file_name=f"crashes_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    # ─────────────────────────────────────────────────────────────
    # Footer
    # ─────────────────────────────────────────────────────────────
    
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.caption(f"📊 Dernière mise à jour: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    with col2:
        st.caption("🔍 Crash Investigator v2.0 - ACTIA PFE 2026")
    with col3:
        if 'severity' in df.columns:
            critical_count = df[df['severity'] == 'CRITICAL'].shape[0]
            st.caption(f"⚠️ {critical_count} crashes critiques détectés")

# ─────────────────────────────────────────────────────────────
# Point d'entrée
# ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    main()