from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
from flask_login import login_required, current_user
from functools import wraps
import json
import os
from datetime import datetime
import uuid
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
import io
# Enable detailed error logging
import logging
logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
CORS(app)

# Sample data for Karnataka coffee regions
KARNATAKA_REGIONS = {
    'kodagu': {
        'name': 'Kodagu',
        'center': [12.3375, 75.8069],
        'bounds': [[11.8, 75.2], [12.8, 76.4]]
    },
    'chikkamagaluru': {
        'name': 'Chikkamagaluru', 
        'center': [13.3161, 75.7720],
        'bounds': [[13.0, 75.4], [13.6, 76.1]]
    },
    'hassan': {
        'name': 'Hassan',
        'center': [13.0033, 76.0999],
        'bounds': [[12.7, 75.8], [13.3, 76.4]]
    }
}

# In-memory storage for demo (use database in production)
farm_data = {}
verification_reports = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/regions')
def get_regions():
    return jsonify(KARNATAKA_REGIONS)

@app.route('/api/farm/<farm_id>')
def get_farm(farm_id):
    if farm_id in farm_data:
        return jsonify(farm_data[farm_id])
    else:
        # Return sample farm data
        sample_farm = {
            'id': farm_id,
            'name': f'Farm {farm_id}',
            'region': 'kodagu',
            'owner': 'Sample Farmer',
            'polygon': [
                [75.7720, 13.3161],
                [75.7750, 13.3161], 
                [75.7750, 13.3191],
                [75.7720, 13.3191],
                [75.7720, 13.3161]
            ],
            'area': 2.5,  # hectares
            'crop': 'Coffee',
            'verified_date': None,
            'forest_loss_detected': False
        }
        farm_data[farm_id] = sample_farm
        return jsonify(sample_farm)

@app.route('/api/farm/<farm_id>/polygon', methods=['POST'])
def update_farm_polygon(farm_id):
    data = request.get_json()
    if farm_id not in farm_data:
        return jsonify({'error': 'Farm not found'}), 404
    
    farm_data[farm_id]['polygon'] = data['polygon']
    farm_data[farm_id]['area'] = data.get('area', 0)
    
    return jsonify({'success': True})

@app.route('/api/farm/<farm_id>/verify', methods=['POST'])
def verify_farm(farm_id):
    if farm_id not in farm_data:
        return jsonify({'error': 'Farm not found'}), 404
    
    data = request.get_json()
    
    # Simulate forest loss detection algorithm
    # In real implementation, this would analyze satellite imagery
    forest_loss_detected = simulate_forest_analysis(farm_data[farm_id]['polygon'])
    
    verification_result = {
        'farm_id': farm_id,
        'verification_date': datetime.now().isoformat(),
        'forest_loss_detected': forest_loss_detected,
        'baseline_date': '2020-12-01',
        'analysis_method': 'Satellite imagery comparison',
        'compliance_status': 'COMPLIANT' if not forest_loss_detected else 'NON_COMPLIANT'
    }
    
    # Update farm data
    farm_data[farm_id]['verified_date'] = verification_result['verification_date']
    farm_data[farm_id]['forest_loss_detected'] = forest_loss_detected
    
    # Store verification report
    report_id = str(uuid.uuid4())
    verification_reports[report_id] = {
        **verification_result,
        'farm_data': farm_data[farm_id]
    }
    
    return jsonify({
        **verification_result,
        'report_id': report_id
    })

def simulate_forest_analysis(polygon):
    """Simulate forest loss detection - in reality this would use satellite data"""
    # For demo: randomly determine forest loss (90% chance of no loss)
    import random
    return random.random() < 0.1

@app.route('/api/report/<report_id>')
def get_report(report_id):
    if report_id not in verification_reports:
        return jsonify({'error': 'Report not found'}), 404
    
    return jsonify(verification_reports[report_id])

@app.route('/api/report/<report_id>/pdf')
def download_report_pdf(report_id):
    if report_id not in verification_reports:
        return jsonify({'error': 'Report not found'}), 404
    
    report = verification_reports[report_id]
    
    # Create PDF report
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title = Paragraph("EU Deforestation Compliance Report", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 12))
    
    # Farm details
    farm_info = [
        ['Farm ID:', report['farm_data']['id']],
        ['Farm Name:', report['farm_data']['name']],
        ['Owner:', report['farm_data']['owner']],
        ['Region:', report['farm_data']['region'].title()],
        ['Area (hectares):', str(report['farm_data']['area'])],
        ['Crop:', report['farm_data']['crop']],
    ]
    
    farm_table = Table(farm_info, colWidths=[2*inch, 3*inch])
    farm_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(farm_table)
    story.append(Spacer(1, 20))
    
    # Verification results
    status_color = colors.green if report['compliance_status'] == 'COMPLIANT' else colors.red
    
    verification_info = [
        ['Verification Date:', report['verification_date'][:10]],
        ['Baseline Date:', report['baseline_date']],
        ['Forest Loss Detected:', 'No' if not report['forest_loss_detected'] else 'Yes'],
        ['Compliance Status:', report['compliance_status']],
    ]
    
    verification_table = Table(verification_info, colWidths=[2*inch, 3*inch])
    verification_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TEXTCOLOR', (1, 3), (1, 3), status_color),
        ('FONTNAME', (1, 3), (1, 3), 'Helvetica-Bold'),
    ]))
    story.append(verification_table)
    
    # Polygon coordinates
    story.append(Spacer(1, 20))
    story.append(Paragraph("Farm Polygon Coordinates", styles['Heading2']))
    
    coords_text = "Coordinates (Longitude, Latitude):\n"
    for i, coord in enumerate(report['farm_data']['polygon']):
        coords_text += f"{i+1}. {coord[0]:.6f}, {coord[1]:.6f}\n"
    
    story.append(Paragraph(coords_text, styles['Normal']))
    
    doc.build(story)
    buffer.seek(0)
    
    return send_file(
        buffer, 
        as_attachment=True, 
        download_name=f'farm_verification_{report_id[:8]}.pdf',
        mimetype='application/pdf'
    )


def farmer_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.role == 'farmer':
            return jsonify({'error': 'Farmer access required'}), 403
        return f(*args, **kwargs)
    return decorated_function

@app.route('/api/farm/<farm_id>/verify', methods=['POST'])
@login_required
@farmer_required
def verify_farm(farm_id):
    # Ensure farmer can only verify their own farms
    if not current_user.owns_farm(farm_id):
        return jsonify({'error': 'Unauthorized'}), 403
    # ... verification logic


# Add error handling middleware
@app.errorhandler(500)
def internal_error(error):
    app.logger.error(f'Server Error: {error}')
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)