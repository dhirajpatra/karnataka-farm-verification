# 🌿 Karnataka Coffee Farm Verification System

<div align="center">

![Karnataka Coffee](https://img.shields.io/badge/Karnataka-Coffee-green?style=for-the-badge&logo=leaf&logoColor=white)
![EU Compliance](https://img.shields.io/badge/EU-Compliance-blue?style=for-the-badge&logo=european-union&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Ready-blue?style=for-the-badge&logo=docker&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Interactive-red?style=for-the-badge&logo=streamlit&logoColor=white)

**🎯 EU Deforestation Regulation Compliance System for Karnataka Coffee Farmers**

*Helping smallholder coffee farmers in Kodagu, Chikkamagaluru, and Hassan comply with EU deforestation regulations effective January 2026*

[🚀 Quick Start](#-quick-start) • 
[📖 Features](#-features) • 
[🛠️ Installation](#️-installation) • 
[📚 Documentation](#-documentation) • 
[💡 Demo](#-demo)

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Problem Statement](#-problem-statement)
- [Solution](#-solution)
- [Features](#-features)
- [Technology Stack](#-technology-stack)
- [Quick Start](#-quick-start)
- [Installation](#️-installation)
- [Usage Guide](#-usage-guide)
- [API Documentation](#-api-documentation)
- [Contributing](#-contributing)
- [License](#-license)
- [Support](#-support)

---

## 🌍 Overview

The **Karnataka Coffee Farm Verification System** is a comprehensive web application designed to help coffee farmers in Karnataka comply with the European Union's Deforestation Regulation (EUDR) that comes into effect on **January 1, 2026**.

This regulation requires that all coffee exported to the EU must be **deforestation-free**, with mandatory geolocation data and due diligence documentation for all production areas.

### 🎯 Mission
*Empowering Karnataka's 300,000+ smallholder coffee farmers to continue accessing European markets through technology-driven compliance solutions.*

---

## 🚨 Problem Statement

### The Challenge
- **EU Deforestation Regulation**: Coffee must be deforestation-free since December 31, 2020
- **Geolocation Requirements**: Precise coordinates needed for all farm boundaries  
- **Technical Barriers**: Many smallholder farmers lack GIS mapping expertise
- **Compliance Documentation**: Complex reporting requirements for EU authorities
- **Market Access Risk**: Non-compliant farms may lose access to European markets

### Impact on Karnataka
- **300,000+ farmers** across Kodagu, Chikkamagaluru, and Hassan districts
- **€1.2 billion** annual coffee export value at risk
- **Limited technical infrastructure** in rural coffee-growing regions
- **Language barriers** and complex regulatory requirements

---

## 💡 Solution

Our system provides:

✅ **Interactive Farm Mapping** - Draw boundaries directly on satellite imagery  
✅ **Automated Deforestation Detection** - AI-powered satellite analysis  
✅ **EU-Compliant Reporting** - Generate official documentation  
✅ **Multi-Language Support** - Kannada and English interfaces  
✅ **Mobile-Friendly Design** - Works on smartphones for field use  
✅ **Offline Capabilities** - Function without constant internet connectivity  

---

## 🎨 Features

### 🗺️ Interactive Mapping
- **Polygon Drawing**: Click-to-draw farm boundaries on satellite maps
- **Real-time Area Calculation**: Automatic hectare calculation using Haversine formula  
- **Layer Switching**: Toggle between current and 2020 baseline satellite imagery
- **Coordinate Precision**: GPS-accurate boundary definition
- **Edit Capabilities**: Modify existing farm boundaries with drag-and-drop

### 🛰️ Satellite Analysis
- **Deforestation Detection**: Compare 2020 baseline with current imagery
- **Forest Loss Quantification**: Measure exact area of any detected forest loss
- **Compliance Status**: Instant EU regulation compliance determination
- **Change Detection**: Highlight areas of concern with visual overlays
- **Historical Tracking**: Monitor changes over time

### 📊 Farm Management
- **Farm Registration**: Create new farm profiles with complete details
- **Owner Information**: Contact details, certification status, crop types
- **Multi-Farm Support**: Manage multiple plots under single ownership
- **Data Export**: CSV/JSON/GeoJSON export capabilities
- **Import Support**: Upload existing KML/Shapefile data

### 📄 Compliance Reporting
- **PDF Generation**: Professional EU-compliant verification reports
- **Digital Signatures**: Cryptographically signed documents
- **Batch Processing**: Generate reports for multiple farms
- **Template Customization**: Branded reports for cooperatives
- **Audit Trails**: Complete verification history tracking

### 🔐 Security & Privacy
- **Data Encryption**: End-to-end encryption for sensitive farm data
- **Access Control**: Role-based permissions for farmers/administrators
- **GDPR Compliant**: European data protection standards
- **Local Storage**: Keep sensitive data in Karnataka
- **Backup Systems**: Automated daily backups

---

## 🛠️ Technology Stack

### Frontend
- **[Streamlit](https://streamlit.io/)** - Interactive web application framework
- **[Folium](https://folium.readthedocs.io/)** - Interactive mapping and visualization
- **[Leaflet](https://leafletjs.com/)** - Mobile-friendly interactive maps

### Backend & Database  
- **[Python 3.11+](https://python.org/)** - Core application logic
- **[PostgreSQL](https://postgresql.org/)** with **[PostGIS](https://postgis.net/)** - Geospatial database
- **[Redis](https://redis.io/)** - High-performance caching

### Infrastructure
- **[Docker](https://docker.com/)** & **[Docker Compose](https://docs.docker.com/compose/)** - Containerization
- **[Nginx](https://nginx.org/)** - Reverse proxy and load balancer
- **SSL/HTTPS** - Secure communications

### Geospatial Processing
- **[GeoPandas](https://geopandas.org/)** - Geographic data manipulation
- **[Shapely](https://shapely.readthedocs.io/)** - Geometric operations
- **[PyProj](https://pyproj4.github.io/pyproj/)** - Coordinate system transformations

### Satellite Data Integration (Ready for Production)
- **[Google Earth Engine](https://earthengine.google.com/)** - Hansen Global Forest Change dataset
- **[Sentinel-2](https://sentinel.esa.int/web/sentinel/missions/sentinel-2)** - High-resolution satellite imagery
- **[Planet Labs](https://planet.com/)** - Daily satellite imagery

---

## 🚀 Quick Start

### Prerequisites
- **Docker** and **Docker Compose** installed
- At least **2GB** free disk space  
- **Internet connection** for satellite imagery

### One-Command Setup
```bash
# Clone the repository
git clone https://github.com/your-org/karnataka-farm-verification.git
cd karnataka-farm-verification

# Run automated setup
chmod +x scripts/setup.sh
./scripts/setup.sh
```

### Access the Application
- **🌐 Main Application**: http://localhost:8501
- **🔒 HTTPS Version**: https://localhost (with Nginx)
- **📊 Database**: localhost:5432 (postgres/farm_admin)

---

## 🛠️ Installation

### Development Environment

1. **Clone Repository**
   ```bash
   git clone https://github.com/your-org/karnataka-farm-verification.git
   cd karnataka-farm-verification
   ```

2. **Environment Setup**
   ```bash
   # Copy environment template
   cp .env.example .env
   
   # Edit configuration
   nano .env
   ```

3. **Build and Start Services**
   ```bash
   # Build Docker images
   docker-compose build
   
   # Start all services
   docker-compose up -d
   
   # Check service health
   docker-compose ps
   ```

### Production Deployment

1. **Server Requirements**
   - **Ubuntu 20.04+** or **CentOS 8+**
   - **4GB RAM minimum** (8GB recommended)
   - **50GB disk space** minimum
   - **Docker** and **Docker Compose** installed

2. **Production Configuration**
   ```bash
   # Update environment for production
   cp .env .env.production
   
   # Configure production values
   nano .env.production
   ```

3. **SSL Certificate Setup**
   ```bash
   # Replace self-signed certificates
   cp your-cert.pem nginx/ssl/cert.pem
   cp your-key.pem nginx/ssl/key.pem
   ```

4. **Deploy with Scaling**
   ```bash
   # Production deployment
   docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d --scale streamlit-app=3
   ```

---

## 📖 Usage Guide

### For Coffee Farmers

#### 1. **Register Your Farm**
- Click **"Create New Farm"** in the sidebar
- Enter your farm details (name, owner, region)
- System generates unique Farm ID

#### 2. **Define Farm Boundaries**
- Enable **"Drawing Mode"** checkbox
- Use the **polygon tool** (⬟) on the map
- Click around your farm boundary
- Double-click to complete the polygon
- Area automatically calculated in hectares

#### 3. **Verify EU Compliance**
- Click **"Start Verification"**
- System analyzes satellite imagery from Dec 2020 to present
- Receive instant compliance status:
  - ✅ **Compliant**: No forest loss detected
  - ⚠️ **Non-Compliant**: Forest loss found

#### 4. **Generate Documentation**
- Click **"Generate Report"**
- Download PDF with:
  - Farm boundary coordinates
  - Verification results
  - EU compliance certificate
  - Digitally signed documentation

### For Administrators

#### 1. **Monitor Regional Compliance**
- View dashboard with regional statistics
- Track verification trends
- Identify at-risk areas

#### 2. **Batch Processing**
- Process multiple farms simultaneously
- Generate cooperative-level reports
- Export data for government agencies

#### 3. **System Management**
- Monitor application performance
- Manage user access and permissions
- Generate system usage reports

---

## 🔧 Advanced Configuration

### Database Management

```bash
# Connect to database
docker-compose exec postgres psql -U farm_admin farm_verification

# Create backup
docker-compose exec postgres pg_dump -U farm_admin farm_verification > backup.sql

# Restore backup  
docker-compose exec -i postgres psql -U farm_admin farm_verification < backup.sql
```

### Scaling Configuration

```bash
# Horizontal scaling
docker-compose up -d --scale streamlit-app=5

# Load balancing
# Configure nginx upstream servers
```

### Monitoring

```bash
# View logs
docker-compose logs -f streamlit-app

# Performance monitoring
docker stats

# Health checks
curl http://localhost:8501/healthz
```

---

## 📊 API Documentation

### Farm Management Endpoints

```bash
# Get farm information
GET /api/farm/{farm_id}

# Update farm polygon
POST /api/farm/{farm_id}/polygon
Content-Type: application/json
{
  "polygon": [[lon1, lat1], [lon2, lat2], ...],
  "area": 3.5
}

# Run verification
POST /api/farm/{farm_id}/verify
```

### Reporting Endpoints

```bash
# Get verification report
GET /api/report/{report_id}

# Download PDF report
GET /api/report/{report_id}/pdf
```

### Administrative Endpoints

```bash
# Get regional statistics
GET /api/stats/regional

# Export farm data
GET /api/export/farms?format=csv&region=kodagu
```

---

## 🧪 Testing

### Sample Data
The system includes sample farms for testing:

- **FARM001**: Shankar Coffee Estate (Kodagu) - 3.5 hectares
- **KDG001**: Coorg Hills Coffee (Kodagu) - 2.8 hectares  
- **CKM001**: Baba Budan Hills Estate (Chikkamagaluru) - 4.2 hectares

### Test Scenarios

1. **Compliant Farm**: Load FARM001, run verification (should pass)
2. **Drawing Test**: Create new farm, draw boundaries, verify area calculation
3. **Report Generation**: Generate and download PDF reports
4. **Multi-farm Management**: Test with multiple farm polygons

---

## 🌐 Internationalization

### Language Support
- **English**: Default interface
- **ಕನ್ನಡ (Kannada)**: Regional language support
- **हिंदी (Hindi)**: Additional Indian language

### Regional Customization
- Karnataka-specific regions (Kodagu, Chikkamagaluru, Hassan)
- Indian administrative boundaries
- Local contact information and support

---

## 🔒 Security & Compliance

### Data Protection
- **Encryption**: AES-256 encryption for sensitive data
- **Access Control**: Multi-level authentication system
- **Audit Logging**: Complete activity tracking
- **GDPR Compliance**: European data protection standards

### Regulatory Compliance
- **EU Deforestation Regulation**: Full EUDR compliance
- **Indian Data Protection**: IT Act compliance
- **Export Documentation**: Meets EU import requirements

---

## 🤝 Contributing

We welcome contributions from developers, farmers, and organizations!

### Development Setup

1. **Fork the repository**
2. **Create feature branch**: `git checkout -b feature/amazing-feature`
3. **Install development dependencies**:
   ```bash
   pip install -r requirements-dev.txt
   pre-commit install
   ```
4. **Make your changes** with comprehensive tests
5. **Submit pull request**

### Contribution Guidelines

- **Code Style**: Follow PEP 8 and use Black formatter
- **Testing**: Maintain >90% code coverage
- **Documentation**: Update docs for new features
- **Security**: Follow secure coding practices

### Areas for Contribution

- 🛰️ **Satellite API Integration**: Google Earth Engine, Sentinel-2
- 🌐 **Multilingual Support**: Additional regional languages  
- 📱 **Mobile App**: React Native or Flutter mobile applications
- 🤖 **AI/ML**: Advanced deforestation detection algorithms
- 🔌 **Integrations**: Coffee cooperative management systems



