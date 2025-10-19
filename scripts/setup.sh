#!/bin/bash
# setup.sh - Project setup script

set -e  # Exit on any error

echo "🌿 Karnataka Farm Verification System Setup"
echo "==========================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is installed
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    print_status "Docker and Docker Compose are installed ✓"
}

# Create project directory structure
create_structure() {
    print_status "Creating project directory structure..."
    
    # Create main directories
    mkdir -p {config,src/{models,services,utils,database},data/{sample,uploads,exports,cache}}
    mkdir -p {reports/{pdf,csv,templates},static/{css,js,images/maps,fonts},templates}
    mkdir -p {database/{init,migrations},nginx/{ssl,logs},scripts,tests/fixtures}
    mkdir -p {docs/images,logs/archive}
    
    # Create __init__.py files
    touch src/__init__.py
    touch src/{models,services,utils,database}/__init__.py
    touch tests/__init__.py
    touch config/__init__.py
    
    print_status "Directory structure created ✓"
}

# Create configuration files
create_configs() {
    print_status "Creating configuration files..."
    
    # Create .env file if it doesn't exist
    if [ ! -f .env ]; then
        cat > .env << EOF
# Database Configuration
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=farm_verification
POSTGRES_USER=farm_admin
POSTGRES_PASSWORD=secure_password_2024

# Redis Configuration
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=cache_password_2024

# Application Settings
APP_ENV=development
DEBUG=true
SECRET_KEY=dev-secret-key-change-in-production

# File Upload Settings
MAX_UPLOAD_SIZE=50MB
ALLOWED_EXTENSIONS=json,geojson,kml,csv

# External API Keys (for production)
GOOGLE_EARTH_ENGINE_KEY=
SENTINEL_API_KEY=
MAPBOX_ACCESS_TOKEN=
EOF
        print_status "Created .env file"
    else
        print_warning ".env file already exists, skipping..."
    fi
    
    # Create sample data files
    if [ ! -f data/sample/regions.json ]; then
        cat > data/sample/regions.json << EOF
{
    "kodagu": {
        "name": "Kodagu",
        "center": [12.3375, 75.8069],
        "bounds": [[11.8, 75.2], [12.8, 76.4]]
    },
    "chikkamagaluru": {
        "name": "Chikkamagaluru", 
        "center": [13.3161, 75.7720],
        "bounds": [[13.0, 75.4], [13.6, 76.1]]
    },
    "hassan": {
        "name": "Hassan",
        "center": [13.0033, 76.0999],
        "bounds": [[12.7, 75.8], [13.3, 76.4]]
    }
}
EOF
        print_status "Created regions sample data"
    fi
    
    # Create database initialization script
    if [ ! -f database/init/01_create_tables.sql ]; then
        cat > database/init/01_create_tables.sql << EOF
-- Create extensions
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create farms table
CREATE TABLE farms (
    id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    owner_name VARCHAR(200) NOT NULL,
    region VARCHAR(50) NOT NULL,
    crop_type VARCHAR(50) DEFAULT 'Coffee',
    area_hectares DECIMAL(10, 2),
    polygon_geom GEOMETRY(POLYGON, 4326),
    contact VARCHAR(20),
    certification VARCHAR(50) DEFAULT 'None',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create verification results table
CREATE TABLE verification_results (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    farm_id VARCHAR(50) REFERENCES farms(id),
    verification_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    baseline_date DATE DEFAULT '2020-12-01',
    forest_loss_detected BOOLEAN NOT NULL,
    forest_loss_area_hectares DECIMAL(10, 4) DEFAULT 0,
    compliance_status VARCHAR(20) NOT NULL,
    analysis_method VARCHAR(100) DEFAULT 'Satellite imagery',
    confidence_score DECIMAL(3, 2),
    report_generated BOOLEAN DEFAULT FALSE
);

-- Create verification reports table
CREATE TABLE verification_reports (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    verification_id UUID REFERENCES verification_results(id),
    report_type VARCHAR(50) DEFAULT 'EU_COMPLIANCE',
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    pdf_path VARCHAR(500),
    status VARCHAR(20) DEFAULT 'GENERATED'
);

-- Create spatial index for faster geometry queries
CREATE INDEX idx_farms_polygon ON farms USING GIST (polygon_geom);
CREATE INDEX idx_farms_region ON farms(region);
CREATE INDEX idx_verification_results_farm_id ON verification_results(farm_id);
CREATE INDEX idx_verification_results_date ON verification_results(verification_date);
EOF
        print_status "Created database initialization script"
    fi
    
    # Create Streamlit config
    if [ ! -f config/streamlit_config.toml ]; then
        cat > config/streamlit_config.toml << EOF
[server]
port = 8501
address = "0.0.0.0"
enableCORS = true
enableXsrfProtection = false
maxUploadSize = 200

[browser]
gatherUsageStats = false

[theme]
primaryColor = "#28a745"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
font = "sans serif"

[client]
showErrorDetails = false
EOF
        print_status "Created Streamlit configuration"
    fi
}

# Generate SSL certificates for development
generate_ssl_certs() {
    print_status "Generating SSL certificates for development..."
    
    if [ ! -f nginx/ssl/cert.pem ]; then
        mkdir -p nginx/ssl
        
        # Generate self-signed certificate for development
        openssl req -x509 -newkey rsa:4096 -keyout nginx/ssl/key.pem -out nginx/ssl/cert.pem \
                    -days 365 -nodes -subj "/C=IN/ST=Karnataka/L=Bengaluru/O=KarnatakaCoffee/OU=IT/CN=localhost"
        
        print_status "SSL certificates generated ✓"
        print_warning "Using self-signed certificates for development. Replace with proper certificates for production."
    else
        print_status "SSL certificates already exist"
    fi
}

# Create sample farm data
create_sample_data() {
    print_status "Creating sample farm data..."
    
    if [ ! -f data/sample/sample_farms.json ]; then
        cat > data/sample/sample_farms.json << EOF
{
    "FARM001": {
        "id": "FARM001",
        "name": "Shankar Coffee Estate",
        "owner": "Rajesh Kumar",
        "region": "kodagu",
        "area": 3.5,
        "crop": "Arabica Coffee",
        "polygon": [
            [75.7720, 13.3161],
            [75.7750, 13.3161],
            [75.7750, 13.3191],
            [75.7720, 13.3191],
            [75.7720, 13.3161]
        ],
        "contact": "+91 9876543210",
        "certification": "Organic"
    },
    "KDG001": {
        "id": "KDG001",
        "name": "Coorg Hills Coffee",
        "owner": "Priya Nayak",
        "region": "kodagu",
        "area": 2.8,
        "crop": "Robusta Coffee",
        "polygon": [
            [75.8000, 12.3300],
            [75.8030, 12.3300],
            [75.8030, 12.3330],
            [75.8000, 12.3330],
            [75.8000, 12.3300]
        ],
        "contact": "+91 9876543211",
        "certification": "Fair Trade"
    },
    "CKM001": {
        "id": "CKM001",
        "name": "Baba Budan Hills Estate",
        "owner": "Mohammed Ali",
        "region": "chikkamagaluru",
        "area": 4.2,
        "crop": "Arabica Coffee",
        "polygon": [
            [75.7650, 13.3100],
            [75.7680, 13.3100],
            [75.7680, 13.3130],
            [75.7650, 13.3130],
            [75.7650, 13.3100]
        ],
        "contact": "+91 9876543212",
        "certification": "Rainforest Alliance"
    }
}
EOF
        print_status "Created sample farm data"
    fi
}

# Build Docker images
build_images() {
    print_status "Building Docker images..."
    
    if docker-compose build; then
        print_status "Docker images built successfully ✓"
    else
        print_error "Failed to build Docker images"
        exit 1
    fi
}

# Start services
start_services() {
    print_status "Starting services..."
    
    # Start core services first
    if docker-compose up -d postgres redis; then
        print_status "Database and cache services started ✓"
        sleep 5  # Wait for services to initialize
        
        # Start main application
        if docker-compose up -d streamlit-app; then
            print_status "Streamlit application started ✓"
            
            # Optionally start nginx
            read -p "Do you want to start Nginx reverse proxy? (y/n): " -n 1 -r
            echo
            if [[ $REPLY =~ ^[Yy]$ ]]; then
                docker-compose up -d nginx
                print_status "Nginx proxy started ✓"
                echo
                print_status "🎉 Application is ready!"
                echo "   📱 Streamlit App: http://localhost:8501"
                echo "   🌐 Nginx Proxy:   http://localhost:80"
                echo "   🔒 HTTPS:         https://localhost:443"
            else
                echo
                print_status "🎉 Application is ready!"
                echo "   📱 Streamlit App: http://localhost:8501"
            fi
        else
            print_error "Failed to start Streamlit application"
            exit 1
        fi
    else
        print_error "Failed to start database services"
        exit 1
    fi
}

# Health check
health_check() {
    print_status "Performing health check..."
    sleep 10  # Wait for services to be ready
    
    # Check Streamlit app
    if curl -f http://localhost:8501/healthz > /dev/null 2>&1; then
        print_status "Streamlit app is healthy ✓"
    else
        print_warning "Streamlit app health check failed"
    fi
    
    # Check database
    if docker-compose exec -T postgres pg_isready -U farm_admin > /dev/null 2>&1; then
        print_status "PostgreSQL database is healthy ✓"
    else
        print_warning "PostgreSQL database health check failed"
    fi
    
    # Check Redis
    if docker-compose exec -T redis redis-cli ping > /dev/null 2>&1; then
        print_status "Redis cache is healthy ✓"
    else
        print_warning "Redis cache health check failed"
    fi
}

# Show logs
show_logs() {
    print_status "Showing application logs (Ctrl+C to exit)..."
    docker-compose logs -f streamlit-app
}

# Cleanup function
cleanup() {
    print_status "Cleaning up..."
    docker-compose down --volumes --remove-orphans
    print_status "Cleanup completed ✓"
}

# Main setup function
main() {
    echo "🚀 Starting setup process..."
    
    check_docker
    create_structure
    create_configs
    generate_ssl_certs
    create_sample_data
    build_images
    start_services
    health_check
    
    echo
    echo "======================================"
    print_status "✅ Setup completed successfully!"
    echo "======================================"
    echo
    echo "📚 Next Steps:"
    echo "   1. Visit http://localhost:8501 to access the application"
    echo "   2. Try sample farms: FARM001, KDG001, CKM001"
    echo "   3. Enable drawing mode to create new farm boundaries"
    echo "   4. Check logs: docker-compose logs -f"
    echo "   5. Stop services: docker-compose down"
    echo
    echo "📖 Documentation: docs/USER_GUIDE.md"
    echo "🐛 Issues: Check logs with 'docker-compose logs'"
    echo
    
    read -p "Do you want to view the application logs now? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        show_logs
    fi
}

# Handle command line arguments
case "${1:-}" in
    "setup"|"")
        main
        ;;
    "start")
        print_status "Starting services..."
        docker-compose up -d
        health_check
        ;;
    "stop")
        print_status "Stopping services..."
        docker-compose down
        ;;
    "restart")
        print_status "Restarting services..."
        docker-compose restart
        health_check
        ;;
    "logs")
        show_logs
        ;;
    "health")
        health_check
        ;;
    "clean")
        cleanup
        ;;
    "rebuild")
        print_status "Rebuilding and restarting services..."
        docker-compose down
        docker-compose build --no-cache
        docker-compose up -d
        health_check
        ;;
    "backup")
        print_status "Creating database backup..."
        mkdir -p backups
        docker-compose exec postgres pg_dump -U farm_admin farm_verification > "backups/backup_$(date +%Y%m%d_%H%M%S).sql"
        print_status "Backup created in backups/ directory ✓"
        ;;
    "help"|"-h"|"--help")
        echo "Karnataka Farm Verification System - Setup Script"
        echo
        echo "Usage: $0 [COMMAND]"
        echo
        echo "Commands:"
        echo "  setup, (default)  Complete setup and start services"
        echo "  start             Start all services"
        echo "  stop              Stop all services"
        echo "  restart           Restart all services"
        echo "  logs              Show application logs"
        echo "  health            Perform health check"
        echo "  clean             Stop and remove all containers and volumes"
        echo "  rebuild           Rebuild and restart all services"
        echo "  backup            Create database backup"
        echo "  help              Show this help message"
        echo
        ;;
    *)
        print_error "Unknown command: $1"
        echo "Use '$0 help' for available commands"
        exit 1
        ;;
esac
    