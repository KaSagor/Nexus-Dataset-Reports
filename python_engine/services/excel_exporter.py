import xlsxwriter

def generate_excel_report(report_data: dict, output_path: str) -> str:
    """
    Generates a professional multi-sheet Excel report using XlsxWriter.
    """
    workbook = xlsxwriter.Workbook(output_path)
    
    # Custom Formats
    header_fmt = workbook.add_format({
        'bold': True,
        'font_color': '#FFFFFF',
        'bg_color': '#0D1B2A',
        'border': 1,
        'align': 'left',
        'valign': 'vcenter'
    })
    
    title_fmt = workbook.add_format({
        'bold': True,
        'font_size': 16,
        'font_color': '#00C9A7'
    })

    bold_fmt = workbook.add_format({'bold': True})
    pct_fmt = workbook.add_format({'num_format': '0.0%'})
    warning_fmt = workbook.add_format({'bg_color': '#FFD1D1', 'font_color': '#9C0006'})
    
    # ---------------------------------------------------------
    # Sheet 1: Executive Summary
    # ---------------------------------------------------------
    ws_summary = workbook.add_worksheet('Executive Summary')
    ws_summary.write('A1', 'Nexus Dataset Reports — Executive Summary', title_fmt)
    
    ws_summary.write('A3', 'Dataset Filename:', bold_fmt)
    ws_summary.write('B3', report_data.get('filename', 'N/A'))
    
    ws_summary.write('A4', 'Total Records:', bold_fmt)
    ws_summary.write('B4', report_data.get('row_count', 0))
    
    ws_summary.write('A5', 'Total Attributes:', bold_fmt)
    ws_summary.write('B5', report_data.get('col_count', 0))
    
    ws_summary.write('A6', 'Report Category:', bold_fmt)
    ws_summary.write('B6', str(report_data.get('report_type', 'N/A')).title())
    
    ws_summary.write('A7', 'Creation Date:', bold_fmt)
    ws_summary.write('B7', str(report_data.get('created_at', 'N/A')))
    
    ws_summary.set_column('A:A', 22)
    ws_summary.set_column('B:B', 40)

    # ---------------------------------------------------------
    # Sheet 2: AI Narrative
    # ---------------------------------------------------------
    ws_narrative = workbook.add_worksheet('AI Narrative')
    ws_narrative.write('A1', 'AI Intelligence Narrative', title_fmt)
    
    narrative_text = report_data.get('ai_narrative', '')
    lines = narrative_text.split('\n')
    row_idx = 2
    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            continue
        if line_clean.startswith('#'):
            ws_narrative.write(row_idx, 0, line_clean.replace('#', '').strip(), bold_fmt)
        else:
            ws_narrative.write(row_idx, 0, line_clean)
        row_idx += 1
    ws_narrative.set_column('A:A', 100)

    # ---------------------------------------------------------
    # Sheet 3: Column Statistics
    # ---------------------------------------------------------
    ws_stats = workbook.add_worksheet('Column Statistics')
    headers = ['Column Name', 'Data Type', 'Null Count', 'Null Percentage', 'Unique Count']
    for col_idx, h in enumerate(headers):
        ws_stats.write(0, col_idx, h, header_fmt)
        
    stats_list = report_data.get('statistics', [])
    for row_idx, stat in enumerate(stats_list, start=1):
        ws_stats.write(row_idx, 0, stat.get('name', ''))
        ws_stats.write(row_idx, 1, stat.get('dtype', ''))
        ws_stats.write(row_idx, 2, stat.get('null_count', 0))
        ws_stats.write(row_idx, 3, stat.get('null_pct', 0) / 100.0, pct_fmt)
        ws_stats.write(row_idx, 4, stat.get('unique_count', 0))
        
    ws_stats.set_column('A:E', 20)

    # ---------------------------------------------------------
    # Sheet 4: Anomalies
    # ---------------------------------------------------------
    ws_anom = workbook.add_worksheet('Detected Anomalies')
    anom_headers = ['Attribute Column', 'Outlier Value', 'Z-Score Metric']
    for col_idx, h in enumerate(anom_headers):
        ws_anom.write(0, col_idx, h, header_fmt)
        
    anom_list = report_data.get('anomalies', [])
    for row_idx, a in enumerate(anom_list, start=1):
        ws_anom.write(row_idx, 0, a.get('column', ''))
        ws_anom.write(row_idx, 1, a.get('value', ''))
        ws_anom.write(row_idx, 2, a.get('z_score', 0))
        
    ws_anom.set_column('A:C', 25)

    workbook.close()
    return output_path
