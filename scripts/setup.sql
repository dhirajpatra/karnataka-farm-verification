-- Farms table
CREATE TABLE farms (
    id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    owner_name VARCHAR(200) NOT NULL,
    region VARCHAR(50) NOT NULL,
    crop_type VARCHAR(50) DEFAULT 'Coffee',
    area_hectares DECIMAL(10, 2),
    polygon_geom GEOMETRY(POLYGON, 4326),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Verification results table
CREATE TABLE verification_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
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

-- Verification reports table
CREATE TABLE verification_reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    verification_id UUID REFERENCES verification_results(id),
    report_type VARCHAR(50) DEFAULT 'EU_COMPLIANCE',
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    pdf_path VARCHAR(500),
    status VARCHAR(20) DEFAULT 'GENERATED'
);

-- Create spatial index for faster geometry queries
CREATE INDEX idx_farms_polygon ON farms USING GIST (polygon_geom);
