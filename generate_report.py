"""
Generador de reportes HTML para resultados de simulaciones YAFS

Crea un reporte interactivo con gráficos y tablas a partir de los
archivos CSV generados por las simulaciones.

Uso:
    python generate_report.py results_edge_fog_cloud
"""

import sys
import pandas as pd
from pathlib import Path
import base64


def read_image_base64(image_path):
    """Convierte imagen a base64 para embedding en HTML"""
    if not Path(image_path).exists():
        return None
    with open(image_path, 'rb') as f:
        return base64.b64encode(f.read()).decode()


def generate_html_report(results_dir):
    """Genera un reporte HTML completo"""
    
    results_path = Path(results_dir)
    if not results_path.exists():
        print(f"❌ Error: Directorio {results_dir} no existe")
        print(f"   Primero ejecuta una simulación")
        return False
    
    # Leer datos
    trace_file = results_path / "sim_trace.csv"
    link_file = results_path / "sim_trace_link.csv"
    
    if not trace_file.exists():
        print(f"❌ Error: No se encontró {trace_file}")
        return False
    
    df = pd.read_csv(trace_file)
    df_links = pd.read_csv(link_file) if link_file.exists() else pd.DataFrame()
    
    # Buscar imágenes
    images = list(results_path.glob("*.png"))
    
    # Generar HTML
    html = generate_html_content(df, df_links, images, results_dir)
    
    # Guardar
    output_file = results_path / "report.html"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"✅ Reporte generado: {output_file}")
    print(f"   Abre en navegador: file://{output_file.absolute()}")
    
    return True


def generate_html_content(df, df_links, images, results_dir):
    """Genera el contenido HTML del reporte"""
    
    # Calcular métricas
    total_messages = len(df)
    total_links = len(df_links)
    
    apps = df['app'].unique() if 'app' in df.columns else []
    
    # Estadísticas por aplicación
    app_stats = []
    for app_id in apps:
        app_df = df[df['app'] == app_id]
        if len(app_df) > 0:
            latency = (app_df['time_out'] - app_df['time_in']).mean()
            app_stats.append({
                'app': app_id,
                'messages': len(app_df),
                'latency': f"{latency:.2f}"
            })
    
    # Nodos más activos
    if 'TOPO.dst' in df.columns:
        top_nodes = df['TOPO.dst'].value_counts().head(10)
        top_nodes_html = "".join([
            f"<tr><td>Nodo {node}</td><td>{count}</td></tr>"
            for node, count in top_nodes.items()
        ])
    else:
        top_nodes_html = "<tr><td colspan='2'>No disponible</td></tr>"
    
    # App stats HTML
    app_stats_html = "".join([
        f"<tr><td>App {s['app']}</td><td>{s['messages']}</td><td>{s['latency']}</td></tr>"
        for s in app_stats
    ])
    
    # Imágenes
    images_html = ""
    for img_path in images:
        img_base64 = read_image_base64(img_path)
        if img_base64:
            images_html += f"""
            <div class="image-container">
                <h3>{img_path.stem.replace('_', ' ').title()}</h3>
                <img src="data:image/png;base64,{img_base64}" alt="{img_path.name}">
            </div>
            """
    
    # HTML completo
    html = f"""
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Reporte de Simulación YAFS - {results_dir}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            line-height: 1.6;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        
        .header p {{
            font-size: 1.2em;
            opacity: 0.9;
        }}
        
        .content {{
            padding: 40px;
        }}
        
        .metric-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }}
        
        .metric-card {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            transition: transform 0.3s;
        }}
        
        .metric-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 8px 20px rgba(0,0,0,0.15);
        }}
        
        .metric-card h3 {{
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
            opacity: 0.9;
            margin-bottom: 10px;
        }}
        
        .metric-card .value {{
            font-size: 2.5em;
            font-weight: bold;
        }}
        
        .section {{
            margin-bottom: 40px;
        }}
        
        .section h2 {{
            color: #667eea;
            border-bottom: 3px solid #667eea;
            padding-bottom: 10px;
            margin-bottom: 20px;
            font-size: 1.8em;
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        
        th {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px;
            text-align: left;
            font-weight: 600;
        }}
        
        td {{
            padding: 12px 15px;
            border-bottom: 1px solid #e0e0e0;
        }}
        
        tr:hover {{
            background-color: #f5f5f5;
        }}
        
        .image-container {{
            margin: 30px 0;
            text-align: center;
        }}
        
        .image-container h3 {{
            color: #667eea;
            margin-bottom: 15px;
            font-size: 1.3em;
        }}
        
        .image-container img {{
            max-width: 100%;
            height: auto;
            border-radius: 10px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.15);
        }}
        
        .footer {{
            background: #f5f5f5;
            padding: 30px;
            text-align: center;
            color: #666;
        }}
        
        .footer a {{
            color: #667eea;
            text-decoration: none;
        }}
        
        .footer a:hover {{
            text-decoration: underline;
        }}
        
        .badge {{
            display: inline-block;
            padding: 5px 12px;
            border-radius: 20px;
            background: #667eea;
            color: white;
            font-size: 0.85em;
            margin: 5px;
        }}
        
        @media print {{
            body {{
                background: white;
                padding: 0;
            }}
            
            .container {{
                box-shadow: none;
            }}
            
            .metric-card {{
                break-inside: avoid;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 Reporte de Simulación YAFS</h1>
            <p>{results_dir.replace('_', ' ').title()}</p>
        </div>
        
        <div class="content">
            <!-- Métricas principales -->
            <div class="metric-grid">
                <div class="metric-card">
                    <h3>Total de Mensajes</h3>
                    <div class="value">{total_messages:,}</div>
                </div>
                <div class="metric-card">
                    <h3>Transmisiones de Red</h3>
                    <div class="value">{total_links:,}</div>
                </div>
                <div class="metric-card">
                    <h3>Aplicaciones</h3>
                    <div class="value">{len(apps)}</div>
                </div>
                <div class="metric-card">
                    <h3>Nodos Activos</h3>
                    <div class="value">{df['TOPO.dst'].nunique() if 'TOPO.dst' in df.columns else 'N/A'}</div>
                </div>
            </div>
            
            <!-- Estadísticas por aplicación -->
            <div class="section">
                <h2>📱 Estadísticas por Aplicación</h2>
                <table>
                    <thead>
                        <tr>
                            <th>Aplicación</th>
                            <th>Mensajes Procesados</th>
                            <th>Latencia Promedio</th>
                        </tr>
                    </thead>
                    <tbody>
                        {app_stats_html if app_stats_html else '<tr><td colspan="3">No hay datos disponibles</td></tr>'}
                    </tbody>
                </table>
            </div>
            
            <!-- Top nodos -->
            <div class="section">
                <h2>🏆 Top 10 Nodos Más Activos</h2>
                <table>
                    <thead>
                        <tr>
                            <th>Nodo</th>
                            <th>Mensajes Procesados</th>
                        </tr>
                    </thead>
                    <tbody>
                        {top_nodes_html}
                    </tbody>
                </table>
            </div>
            
            <!-- Visualizaciones -->
            {f'<div class="section"><h2>🎨 Visualizaciones</h2>{images_html}</div>' if images_html else ''}
            
            <!-- Datos detallados -->
            <div class="section">
                <h2>📋 Datos Detallados</h2>
                <p>
                    <span class="badge">sim_trace.csv: {total_messages} registros</span>
                    <span class="badge">sim_trace_link.csv: {total_links} registros</span>
                </p>
                <p style="margin-top: 15px; color: #666;">
                    Para análisis personalizados, abre los archivos CSV con pandas, Excel o herramientas de análisis de datos.
                </p>
            </div>
        </div>
        
        <div class="footer">
            <p><strong>YAFS</strong> - Yet Another Fog Simulator</p>
            <p style="margin-top: 10px;">
                <a href="https://yafs.readthedocs.io" target="_blank">Documentación</a> | 
                <a href="https://github.com/acsicuib/YAFS" target="_blank">GitHub</a>
            </p>
            <p style="margin-top: 10px; font-size: 0.9em;">
                Generado por generate_report.py
            </p>
        </div>
    </div>
</body>
</html>
"""
    
    return html


def main():
    if len(sys.argv) < 2:
        print("Uso: python generate_report.py <directorio_resultados>")
        print("\nEjemplo:")
        print("  python generate_report.py results_edge_fog_cloud")
        print("\nDirectorios disponibles:")
        
        for path in Path('.').glob('results_*'):
            if path.is_dir():
                print(f"  - {path.name}")
        
        return 1
    
    results_dir = sys.argv[1]
    
    print("="*60)
    print("  Generador de Reportes HTML - YAFS")
    print("="*60)
    print()
    
    success = generate_html_report(results_dir)
    
    if success:
        print()
        print("="*60)
        print("✅ Reporte generado exitosamente")
        print("="*60)
        return 0
    else:
        print()
        print("="*60)
        print("❌ Error al generar reporte")
        print("="*60)
        return 1


if __name__ == '__main__':
    sys.exit(main())
