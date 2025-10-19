import streamlit as st
import folium
from streamlit_folium import st_folium
import pandas as pd
import json
import requests
from datetime import datetime, date
import uuid
import random
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
import base64

# Page configuration
st.set_page_config(
    page_title="Karnataka Coffee Farm Verification",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #2d5016 0%, #3e6b1f 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .info-card {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #28a745;
        margin-bottom: 1rem;
    }
    
    .warning-card {
        background: #fff3cd;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #ffc107;
        margin-bottom: 1rem;
    }
    
    .success-card {
        background: #d4edda;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #28a745;
        margin-bottom: 1rem;
    }
    
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        text-align: center;
    }
    
    .stButton > button {
        background: linear-gradient(90deg, #28a745 0%, #20c997 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 500;
    }
    
    .verification-pending {
        color: #6c757d;
        font-size: 1.2rem;
        text-align: center;
    }
    
    .verification-success {
        color: #28a745;
        font-size: 1.2rem;
        text-align: center;
    }
    
    .verification-warning {
        color: #dc3545;
        font-size: 1.2rem;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'current_farm' not in st.session_state:
    st.session_state.current_farm = None
if 'verification_result' not in st.session_state:
    st.session_state.verification_result = None
if 'farm_polygon' not in st.session_state:
    st.session_state.farm_polygon = None
if 'report_data' not in st.session_state:
    st.session_state.report_data = None

# Sample data for Karnataka coffee regions
KARNATAKA_REGIONS = {
    'kodagu': {
        'name': 'Kodagu',
        'center': [12.3375, 75.8069],
        'bounds': [[11.8, 75.2], [12.8, 76.4]],
        'farms': ['KDG001', 'KDG002', 'KDG003']
    },
    'chikkamagaluru': {
        'name': 'Chikkamagaluru', 
        'center': [13.3161, 75.7720],
        'bounds': [[13.0, 75.4], [13.6, 76.1]],
        'farms': ['CKM001', 'CKM002', 'CKM003']
    },
    'hassan': {
        'name': 'Hassan',
        'center': [13.0033, 76.0999],
        'bounds': [[12.7, 75.8], [13.3, 76.4]],
        'farms': ['HSN001', 'HSN002', 'HSN003']
    }
}

# Sample farm database
SAMPLE_FARMS = {
    'FARM001': {
        'id': 'FARM001',
        'name': 'Shankar Coffee Estate',
        'owner': 'Rajesh Kumar',
        'region': 'kodagu',
        'area': 3.5,
        'crop': 'Arabica Coffee',
        'polygon': [
            [75.7720, 13.3161],
            [75.7750, 13.3161],
            [75.7750, 13.3191],
            [75.7720, 13.3191],
            [75.7720, 13.3161]
        ],
        'contact': '+91 9876543210',
        'certification': 'Organic'
    },
    'KDG001': {
        'id': 'KDG001',
        'name': 'Coorg Hills Coffee',
        'owner': 'Priya Nayak',
        'region': 'kodagu',
        'area': 2.8,
        'crop': 'Robusta Coffee',
        'polygon': [
            [75.8000, 12.3300],
            [75.8030, 12.3300],
            [75.8030, 12.3330],
            [75.8000, 12.3330],
            [75.8000, 12.3300]
        ],
        'contact': '+91 9876543211',
        'certification': 'Fair Trade'
    },
    'CKM001': {
        'id': 'CKM001',
        'name': 'Baba Budan Hills Estate',
        'owner': 'Mohammed Ali',
        'region': 'chikkamagaluru',
        'area': 4.2,
        'crop': 'Arabica Coffee',
        'polygon': [
            [75.7650, 13.3100],
            [75.7680, 13.3100],
            [75.7680, 13.3130],
            [75.7650, 13.3130],
            [75.7650, 13.3100]
        ],
        'contact': '+91 9876543212',
        'certification': 'Rainforest Alliance'
    }
}

def create_map(center_lat=13.0, center_lon=75.5, zoom=8):
    """Create a folium map centered on Karnataka coffee regions"""
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=zoom,
        tiles=None
    )
    
    # Add different tile layers
    folium.TileLayer(
        tiles='OpenStreetMap',
        name='Current (OpenStreetMap)',
        overlay=False,
        control=True
    ).add_to(m)
    
    folium.TileLayer(
        tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
        attr='Esri',
        name='Satellite (2020 Baseline)',
        overlay=False,
        control=True
    ).add_to(m)
    
    # Add layer control
    folium.LayerControl().add_to(m)
    
    return m

def add_farm_to_map(map_obj, farm_data):
    """Add farm polygon to map"""
    if farm_data and 'polygon' in farm_data:
        # Convert coordinates (lon, lat) to (lat, lon) for folium
        polygon_coords = [[coord[1], coord[0]] for coord in farm_data['polygon']]
        
        folium.Polygon(
            locations=polygon_coords,
            color='#28a745',
            weight=3,
            fill=True,
            fillColor='#28a745',
            fillOpacity=0.2,
            popup=f"Farm: {farm_data['name']}<br>Owner: {farm_data['owner']}<br>Area: {farm_data['area']} ha"
        ).add_to(map_obj)
        
        # Add marker at center
        center_lat = sum(coord[0] for coord in polygon_coords) / len(polygon_coords)
        center_lon = sum(coord[1] for coord in polygon_coords) / len(polygon_coords)
        
        folium.Marker(
            [center_lat, center_lon],
            popup=f"{farm_data['name']}",
            icon=folium.Icon(color='green', icon='leaf', prefix='fa')
        ).add_to(map_obj)
    
    return map_obj

def simulate_forest_analysis(polygon_coords):
    """Simulate forest loss detection"""
    # For demo: 90% chance of no forest loss
    return random.random() < 0.1

def generate_pdf_report(farm_data, verification_result):
    """Generate PDF verification report"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title = Paragraph("EU Deforestation Compliance Report", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 12))
    
    # Farm details table
    farm_info = [
        ['Farm ID:', farm_data['id']],
        ['Farm Name:', farm_data['name']],
        ['Owner:', farm_data['owner']],
        ['Region:', farm_data['region'].title()],
        ['Area (hectares):', str(farm_data['area'])],
        ['Crop:', farm_data['crop']],
        ['Contact:', farm_data.get('contact', 'N/A')],
        ['Certification:', farm_data.get('certification', 'None')],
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
    status_color = colors.green if not verification_result['forest_loss_detected'] else colors.red
    
    verification_info = [
        ['Verification Date:', verification_result['verification_date']],
        ['Baseline Date:', 'December 1, 2020'],
        ['Forest Loss Detected:', 'No' if not verification_result['forest_loss_detected'] else 'Yes'],
        ['Compliance Status:', 'COMPLIANT' if not verification_result['forest_loss_detected'] else 'NON_COMPLIANT'],
        ['Analysis Method:', 'Satellite imagery comparison'],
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
    
    coords_text = ""
    for i, coord in enumerate(farm_data['polygon']):
        coords_text += f"{i+1}. Longitude: {coord[0]:.6f}, Latitude: {coord[1]:.6f}<br/>"
    
    story.append(Paragraph(coords_text, styles['Normal']))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    
    return buffer.getvalue()

# Main app layout
def main():
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🌿 Karnataka Coffee Farm Verification System</h1>
        <p>EU Deforestation Regulation Compliance Portal</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("🏞️ Farm Selection")
        
        # Region selection
        selected_region = st.selectbox(
            "Select Region",
            options=[''] + list(KARNATAKA_REGIONS.keys()),
            format_func=lambda x: x.title() if x else "Choose a region...",
            key="region_select"
        )
        
        # Farm ID input
        farm_id = st.text_input(
            "Farm ID",
            value="FARM001",
            help="Enter your unique farm identifier"
        )
        
        # Load farm button
        if st.button("🔍 Load Farm", use_container_width=True):
            if farm_id in SAMPLE_FARMS:
                st.session_state.current_farm = SAMPLE_FARMS[farm_id]
                st.session_state.verification_result = None
                st.success(f"Farm {farm_id} loaded successfully!")
            else:
                st.error(f"Farm {farm_id} not found in database")
        
        st.divider()
        
        # Farm information
        if st.session_state.current_farm:
            st.header("📋 Farm Information")
            farm = st.session_state.current_farm
            
            st.markdown(f"""
            <div class="info-card">
                <strong>Farm:</strong> {farm['name']}<br>
                <strong>Owner:</strong> {farm['owner']}<br>
                <strong>Region:</strong> {farm['region'].title()}<br>
                <strong>Area:</strong> {farm['area']} hectares<br>
                <strong>Crop:</strong> {farm['crop']}<br>
                <strong>Certification:</strong> {farm.get('certification', 'None')}
            </div>
            """, unsafe_allow_html=True)
            
            st.divider()
            
            # Verification section
            st.header("✅ Verification")
            
            if st.button("🛰️ Start Verification", use_container_width=True, type="primary"):
                with st.spinner("Analyzing satellite imagery..."):
                    import time
                    time.sleep(2)  # Simulate processing time
                    
                    forest_loss = simulate_forest_analysis(farm['polygon'])
                    st.session_state.verification_result = {
                        'farm_id': farm['id'],
                        'verification_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        'forest_loss_detected': forest_loss,
                        'compliance_status': 'NON_COMPLIANT' if forest_loss else 'COMPLIANT'
                    }
            
            # Verification results
            if st.session_state.verification_result:
                result = st.session_state.verification_result
                
                if result['forest_loss_detected']:
                    st.markdown("""
                    <div class="warning-card">
                        <h4>⚠️ Forest Loss Detected</h4>
                        <p>Forest cover loss detected since December 2020. This farm may not comply with EU deforestation regulations.</p>
                        <p><strong>Status:</strong> NON-COMPLIANT</p>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown("""
                    <div class="success-card">
                        <h4>✅ No Forest Loss Detected</h4>
                        <p>No forest loss detected since December 2020. This farm complies with EU deforestation regulations.</p>
                        <p><strong>Status:</strong> COMPLIANT</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                st.divider()
                
                # Action buttons
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.button("💾 Save Verification", use_container_width=True):
                        st.success("Verification saved to database!")
                
                with col2:
                    if st.button("📄 Generate Report", use_container_width=True):
                        pdf_data = generate_pdf_report(farm, result)
                        st.session_state.report_data = pdf_data
                        
                        b64_pdf = base64.b64encode(pdf_data).decode()
                        href = f'<a href="data:application/octet-stream;base64,{b64_pdf}" download="farm_verification_report.pdf">📥 Download PDF Report</a>'
                        st.markdown(href, unsafe_allow_html=True)
                        st.success("Report generated successfully!")
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("🗺️ Farm Location Map")
        
        # Create and display map
        if st.session_state.current_farm:
            farm = st.session_state.current_farm
            region_data = KARNATAKA_REGIONS.get(farm['region'])
            
            if region_data:
                m = create_map(
                    center_lat=region_data['center'][0],
                    center_lon=region_data['center'][1],
                    zoom=12
                )
                m = add_farm_to_map(m, farm)
            else:
                m = create_map()
        else:
            m = create_map()
        
        # Display map
        map_data = st_folium(m, width=700, height=500)
        
        # Map controls
        st.subheader("🎛️ Map Controls")
        col1_ctrl, col2_ctrl, col3_ctrl = st.columns(3)
        
        with col1_ctrl:
            if st.button("🔄 Switch Layer"):
                st.info("Use the layer control in the top-right corner of the map")
        
        with col2_ctrl:
            if st.button("📏 Measure Area"):
                st.info("Click and drag on the map to measure areas")
        
        with col3_ctrl:
            if st.button("🎯 Center Farm"):
                if st.session_state.current_farm:
                    st.success("Map centered on farm location")
                else:
                    st.warning("Please load a farm first")
    
    with col2:
        st.header("📊 System Status")
        
        # Statistics
        total_farms = len(SAMPLE_FARMS)
        verified_farms = random.randint(15, 25)
        compliant_farms = random.randint(12, 20)
        
        st.metric("Total Farms", total_farms)
        st.metric("Verified Farms", verified_farms)
        st.metric("Compliant Farms", compliant_farms, delta=f"{(compliant_farms/verified_farms*100):.1f}%")
        
        st.divider()
        
        # Recent activity
        st.subheader("📈 Recent Verifications")
        recent_data = pd.DataFrame({
            'Farm ID': ['KDG001', 'CKM002', 'HSN001', 'FARM001'],
            'Status': ['✅ Compliant', '✅ Compliant', '⚠️ Non-Compliant', '✅ Compliant'],
            'Date': ['2024-09-20', '2024-09-19', '2024-09-18', '2024-09-17']
        })
        st.dataframe(recent_data, use_container_width=True)
        
        st.divider()
        
        # Help section
        st.subheader("❓ Need Help?")
        st.markdown("""
        **Quick Guide:**
        1. Select your region from the dropdown
        2. Enter your Farm ID
        3. Click 'Load Farm' to view on map
        4. Click 'Start Verification' to check compliance
        5. Generate PDF report for EU documentation
        
        **Support:** +91 80-1234-5678
        """)
        
        # EU Regulation info
        with st.expander("ℹ️ EU Deforestation Regulation"):
            st.markdown("""
            **Effective:** January 1, 2026
            
            **Requirements:**
            - No deforestation after December 31, 2020
            - Geolocation data for all production areas
            - Due diligence documentation
            - Regular monitoring and verification
            
            **Penalties:** Products may be rejected at EU borders if non-compliant
            """)

if __name__ == "__main__":
    main()