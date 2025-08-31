# 🚀 Deployment Guide - Location Intelligence App

## 📋 Overview

Comprehensive deployment guide untuk Location Intelligence App dari development environment sampai production deployment dengan best practices untuk scalability dan reliability.

---

## 🎯 **Deployment Strategy**

### **Environment Tiers**
1. **Development**: Local development dengan Docker Compose
2. **Staging**: Cloud-based testing environment
3. **Production**: Scalable production deployment
4. **DR (Disaster Recovery)**: Backup production environment

### **Deployment Philosophy**
- **Infrastructure as Code**: All infrastructure defined dalam code
- **Immutable Deployments**: No in-place updates, always deploy new versions
- **Blue-Green Deployments**: Zero-downtime deployments
- **Automated Testing**: Comprehensive testing dalam CI/CD pipeline
- **Monitoring First**: Observability built into deployment process

---

## 🏗️ **Infrastructure Architecture**

### **Production Architecture Diagram**
```
┌─────────────────────────────────────────────────────────────┐
│                    Production Environment                    │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐     │
│  │   CDN       │    │ Load        │    │ Web         │     │
│  │ (CloudFlare)│───►│ Balancer    │───►│ Servers     │     │
│  │             │    │ (Nginx)     │    │ (Next.js)   │     │
│  └─────────────┘    └─────────────┘    └─────────────┘     │
│                              │                              │
│                              ▼                              │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐     │
│  │ API         │    │ Cache       │    │ Database    │     │
│  │ Servers     │◄──►│ (Redis)     │    │ (PostgreSQL │     │
│  │ (FastAPI)   │    │             │    │ + PostGIS)  │     │
│  └─────────────┘    └─────────────┘    └─────────────┘     │
│                              │                              │
│                              ▼                              │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐     │
│  │ Background  │    │ Message     │    │ File        │     │
│  │ Jobs        │◄──►│ Queue       │    │ Storage     │     │
│  │ (Celery)    │    │ (Redis)     │    │ (S3)        │     │
│  └─────────────┘    └─────────────┘    └─────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

---

## 🐳 **Docker Configuration**

### **Multi-Stage Dockerfile - Frontend**
```dockerfile
# Frontend Dockerfile
FROM node:18-alpine AS base
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production

FROM node:18-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:18-alpine AS runtime
WORKDIR /app
RUN addgroup --system --gid 1001 nodejs
RUN adduser --system --uid 1001 nextjs

COPY --from=build /app/public ./public
COPY --from=build --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=build --chown=nextjs:nodejs /app/.next/static ./.next/static

USER nextjs
EXPOSE 3000
ENV PORT 3000
ENV HOSTNAME "0.0.0.0"

CMD ["node", "server.js"]
```

### **Multi-Stage Dockerfile - Backend**
```dockerfile
# Backend Dockerfile
FROM python:3.11-slim AS base

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libpq-dev \
    gdal-bin \
    libgdal-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM base AS development
COPY requirements-dev.txt .
RUN pip install --no-cache-dir -r requirements-dev.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

FROM base AS production
COPY . .
RUN useradd --create-home --shell /bin/bash app
USER app
EXPOSE 8000
CMD ["gunicorn", "app.main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

### **Docker Compose - Development**
```yaml
# docker-compose.dev.yml
version: '3.8'

services:
  frontend:
    build:
      context: ./frontend
      target: development
    ports:
      - "3000:3000"
    volumes:
      - ./frontend:/app
      - /app/node_modules
    environment:
      - NEXT_PUBLIC_API_URL=http://localhost:8000
      - NODE_ENV=development
    depends_on:
      - backend

  backend:
    build:
      context: ./backend
      target: development
    ports:
      - "8000:8000"
    volumes:
      - ./backend:/app
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/locationdb
      - REDIS_URL=redis://redis:6379/0
      - ENVIRONMENT=development
    depends_on:
      - db
      - redis

  db:
    image: postgis/postgis:15-3.3
    environment:
      - POSTGRES_DB=locationdb
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./backend/scripts/init.sql:/docker-entrypoint-initdb.d/init.sql

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx/dev.conf:/etc/nginx/nginx.conf
    depends_on:
      - frontend
      - backend

volumes:
  postgres_data:
  redis_data:
```

---

## ☁️ **Cloud Deployment Options**

### **Option 1: Vercel + Railway (Recommended for MVP)**

#### **Frontend Deployment (Vercel)**
```bash
# Install Vercel CLI
npm i -g vercel

# Deploy to Vercel
cd frontend
vercel --prod

# Environment variables in Vercel dashboard:
# NEXT_PUBLIC_API_URL=https://your-api.railway.app
# NEXT_PUBLIC_MAPBOX_TOKEN=your_mapbox_token
```

#### **Backend Deployment (Railway)**
```yaml
# railway.toml
[build]
builder = "DOCKERFILE"
dockerfilePath = "Dockerfile"

[deploy]
healthcheckPath = "/health"
healthcheckTimeout = 300
restartPolicyType = "ON_FAILURE"

[[services]]
name = "api"
source = "."

[[services]]
name = "postgres"
source = "postgres:15"
```

**Railway Environment Variables:**
```bash
# Database
DATABASE_URL=postgresql://postgres:password@postgres.railway.internal:5432/locationdb

# Redis
REDIS_URL=redis://redis.railway.internal:6379/0

# Security
SECRET_KEY=your-secret-key-here
JWT_SECRET=your-jwt-secret-here

# External APIs
MAPBOX_ACCESS_TOKEN=your_mapbox_token
BPS_API_KEY=your_bps_api_key
```

### **Option 2: AWS Deployment (For Scale)**

#### **Infrastructure as Code (Terraform)**
```hcl
# main.tf
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# VPC Configuration
resource "aws_vpc" "main" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = {
    Name = "locationiq-vpc"
  }
}

# ECS Cluster
resource "aws_ecs_cluster" "main" {
  name = "locationiq-cluster"

  setting {
    name  = "containerInsights"
    value = "enabled"
  }
}

# RDS PostgreSQL
resource "aws_db_instance" "postgres" {
  identifier = "locationiq-db"
  
  engine         = "postgres"
  engine_version = "15.4"
  instance_class = "db.t3.micro"
  
  allocated_storage     = 20
  max_allocated_storage = 100
  storage_encrypted     = true
  
  db_name  = "locationdb"
  username = var.db_username
  password = var.db_password
  
  vpc_security_group_ids = [aws_security_group.rds.id]
  db_subnet_group_name   = aws_db_subnet_group.main.name
  
  backup_retention_period = 7
  backup_window          = "03:00-04:00"
  maintenance_window     = "sun:04:00-sun:05:00"
  
  skip_final_snapshot = false
  final_snapshot_identifier = "locationiq-db-final-snapshot"
  
  tags = {
    Name = "locationiq-database"
  }
}

# ElastiCache Redis
resource "aws_elasticache_subnet_group" "main" {
  name       = "locationiq-cache-subnet"
  subnet_ids = aws_subnet.private[*].id
}

resource "aws_elasticache_cluster" "redis" {
  cluster_id           = "locationiq-redis"
  engine               = "redis"
  node_type            = "cache.t3.micro"
  num_cache_nodes      = 1
  parameter_group_name = "default.redis7"
  port                 = 6379
  subnet_group_name    = aws_elasticache_subnet_group.main.name
  security_group_ids   = [aws_security_group.redis.id]
}
```

#### **ECS Task Definitions**
```json
{
  "family": "locationiq-backend",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "executionRoleArn": "arn:aws:iam::account:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::account:role/ecsTaskRole",
  "containerDefinitions": [
    {
      "name": "backend",
      "image": "your-account.dkr.ecr.region.amazonaws.com/locationiq-backend:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "DATABASE_URL",
          "value": "postgresql://username:password@rds-endpoint:5432/locationdb"
        },
        {
          "name": "REDIS_URL", 
          "value": "redis://elasticache-endpoint:6379/0"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/locationiq-backend",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      },
      "healthCheck": {
        "command": ["CMD-SHELL", "curl -f http://localhost:8000/health || exit 1"],
        "interval": 30,
        "timeout": 5,
        "retries": 3
      }
    }
  ]
}
```

---

## 🔄 **CI/CD Pipeline**

### **GitHub Actions Workflow**
```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

env:
  REGISTRY: ghcr.io
  IMAGE_NAME: ${{ github.repository }}

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgis/postgis:15-3.3
        env:
          POSTGRES_PASSWORD: postgres
          POSTGRES_DB: test_db
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 5432:5432
      
      redis:
        image: redis:7-alpine
        options: >-
          --health-cmd "redis-cli ping"
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 6379:6379

    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          cd backend
          pip install -r requirements.txt
          pip install -r requirements-test.txt
      
      - name: Run backend tests
        env:
          DATABASE_URL: postgresql://postgres:postgres@localhost:5432/test_db
          REDIS_URL: redis://localhost:6379/0
        run: |
          cd backend
          pytest --cov=app tests/
      
      - name: Set up Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '18'
          cache: 'npm'
          cache-dependency-path: frontend/package-lock.json
      
      - name: Install frontend dependencies
        run: |
          cd frontend
          npm ci
      
      - name: Run frontend tests
        run: |
          cd frontend
          npm test -- --coverage --watchAll=false
      
      - name: Build frontend
        run: |
          cd frontend
          npm run build

  build-and-push:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    
    permissions:
      contents: read
      packages: write

    steps:
      - uses: actions/checkout@v4
      
      - name: Log in to Container Registry
        uses: docker/login-action@v3
        with:
          registry: ${{ env.REGISTRY }}
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      
      - name: Extract metadata
        id: meta
        uses: docker/metadata-action@v5
        with:
          images: ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}
          tags: |
            type=ref,event=branch
            type=sha,prefix={{branch}}-
      
      - name: Build and push backend image
        uses: docker/build-push-action@v5
        with:
          context: ./backend
          push: true
          tags: ${{ steps.meta.outputs.tags }}-backend
          labels: ${{ steps.meta.outputs.labels }}
          target: production
      
      - name: Build and push frontend image
        uses: docker/build-push-action@v5
        with:
          context: ./frontend
          push: true
          tags: ${{ steps.meta.outputs.tags }}-frontend
          labels: ${{ steps.meta.outputs.labels }}

  deploy:
    needs: build-and-push
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    
    steps:
      - uses: actions/checkout@v4
      
      - name: Deploy to Railway
        env:
          RAILWAY_TOKEN: ${{ secrets.RAILWAY_TOKEN }}
        run: |
          npm install -g @railway/cli
          railway login --token $RAILWAY_TOKEN
          railway up --service backend
      
      - name: Deploy to Vercel
        env:
          VERCEL_TOKEN: ${{ secrets.VERCEL_TOKEN }}
          VERCEL_ORG_ID: ${{ secrets.VERCEL_ORG_ID }}
          VERCEL_PROJECT_ID: ${{ secrets.VERCEL_PROJECT_ID }}
        run: |
          cd frontend
          npm install -g vercel
          vercel --token $VERCEL_TOKEN --prod
```

---

## 📊 **Database Migration Strategy**

### **Alembic Configuration**
```python
# alembic/env.py
from alembic import context
from sqlalchemy import engine_from_config, pool
from app.database import Base
from app.models import *  # Import all models

config = context.config
target_metadata = Base.metadata

def run_migrations_online():
    """Run migrations in 'online' mode."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            compare_server_default=True
        )

        with context.begin_transaction():
            context.run_migrations()

run_migrations_online()
```

### **Migration Scripts**
```python
# migrations/versions/001_initial_schema.py
"""Initial schema

Revision ID: 001
Revises: 
Create Date: 2024-01-01 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import geoalchemy2

# revision identifiers
revision = '001'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    # Enable PostGIS extension
    op.execute('CREATE EXTENSION IF NOT EXISTS postgis')
    
    # Create geo_hex_features table
    op.create_table('geo_hex_features',
        sa.Column('h3_id', sa.String(), nullable=False),
        sa.Column('city', sa.String(), nullable=False),
        sa.Column('geom', geoalchemy2.Geometry('POLYGON', srid=4326), nullable=True),
        sa.Column('pop_density', sa.Integer(), nullable=True),
        sa.Column('income_proxy', sa.Integer(), nullable=True),
        sa.Column('competitor_count', sa.Integer(), nullable=True),
        sa.Column('accessibility_score', sa.Float(), nullable=True),
        sa.Column('risk_score', sa.Float(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('h3_id')
    )
    
    # Create spatial index
    op.execute('CREATE INDEX idx_geo_hex_geom ON geo_hex_features USING GIST(geom)')
    
    # Create hex_scores table
    op.create_table('hex_scores',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('h3_id', sa.String(), nullable=False),
        sa.Column('category', sa.String(), nullable=False),
        sa.Column('score', sa.Float(), nullable=False),
        sa.Column('factors', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['h3_id'], ['geo_hex_features.h3_id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('h3_id', 'category')
    )
    
    # Create indexes for performance
    op.create_index('idx_hex_scores_category', 'hex_scores', ['category'])
    op.create_index('idx_hex_scores_score', 'hex_scores', ['score'])

def downgrade():
    op.drop_table('hex_scores')
    op.drop_table('geo_hex_features')
    op.execute('DROP EXTENSION IF EXISTS postgis')
```

### **Deployment Migration Script**
```bash
#!/bin/bash
# scripts/deploy-migrations.sh

set -e

echo "Starting database migration..."

# Backup database before migration
pg_dump $DATABASE_URL > backup_$(date +%Y%m%d_%H%M%S).sql

# Run migrations
alembic upgrade head

# Verify migration success
python -c "
from app.database import engine
from sqlalchemy import text
with engine.connect() as conn:
    result = conn.execute(text('SELECT version_num FROM alembic_version'))
    print(f'Current migration version: {result.fetchone()[0]}')
"

echo "Migration completed successfully!"
```

---

## 🔍 **Monitoring & Observability**

### **Health Check Endpoints**
```python
# app/health.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
import redis
from app.database import get_db
from app.config import settings

router = APIRouter()

@router.get("/health")
async def health_check():
    """Basic health check"""
    return {"status": "healthy", "timestamp": datetime.utcnow()}

@router.get("/health/detailed")
async def detailed_health_check(db: Session = Depends(get_db)):
    """Detailed health check with dependencies"""
    health_status = {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "checks": {}
    }
    
    # Database check
    try:
        db.execute(text("SELECT 1"))
        health_status["checks"]["database"] = "healthy"
    except Exception as e:
        health_status["checks"]["database"] = f"unhealthy: {str(e)}"
        health_status["status"] = "unhealthy"
    
    # Redis check
    try:
        r = redis.from_url(settings.REDIS_URL)
        r.ping()
        health_status["checks"]["redis"] = "healthy"
    except Exception as e:
        health_status["checks"]["redis"] = f"unhealthy: {str(e)}"
        health_status["status"] = "unhealthy"
    
    # External API checks
    try:
        # Check critical external APIs
        health_status["checks"]["external_apis"] = "healthy"
    except Exception as e:
        health_status["checks"]["external_apis"] = f"unhealthy: {str(e)}"
        health_status["status"] = "unhealthy"
    
    if health_status["status"] == "unhealthy":
        raise HTTPException(status_code=503, detail=health_status)
    
    return health_status
```

### **Logging Configuration**
```python
# app/logging_config.py
import logging
import sys
from pythonjsonlogger import jsonlogger

def setup_logging():
    """Setup structured logging"""
    
    # Create logger
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    
    # Create console handler
    handler = logging.StreamHandler(sys.stdout)
    
    # Create JSON formatter
    formatter = jsonlogger.JsonFormatter(
        '%(asctime)s %(name)s %(levelname)s %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    
    return logger

# Usage in FastAPI app
from app.logging_config import setup_logging
import logging

logger = setup_logging()

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    
    response = await call_next(request)
    
    process_time = time.time() - start_time
    
    logger.info(
        "Request processed",
        extra={
            "method": request.method,
            "url": str(request.url),
            "status_code": response.status_code,
            "process_time": process_time,
            "user_agent": request.headers.get("user-agent"),
            "client_ip": request.client.host
        }
    )
    
    return response
```

### **Metrics Collection**
```python
# app/metrics.py
from prometheus_client import Counter, Histogram, Gauge, generate_latest
from fastapi import Response
import time

# Define metrics
REQUEST_COUNT = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status_code']
)

REQUEST_DURATION = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'endpoint']
)

ACTIVE_CONNECTIONS = Gauge(
    'active_connections',
    'Number of active connections'
)

DATABASE_CONNECTIONS = Gauge(
    'database_connections_active',
    'Number of active database connections'
)

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start_time = time.time()
    
    ACTIVE_CONNECTIONS.inc()
    
    try:
        response = await call_next(request)
        
        # Record metrics
        REQUEST_COUNT.labels(
            method=request.method,
            endpoint=request.url.path,
            status_code=response.status_code
        ).inc()
        
        REQUEST_DURATION.labels(
            method=request.method,
            endpoint=request.url.path
        ).observe(time.time() - start_time)
        
        return response
    
    finally:
        ACTIVE_CONNECTIONS.dec()

@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    return Response(
        generate_latest(),
        media_type="text/plain"
    )
```

---

## 🔒 **Security Configuration**

### **Environment Variables Management**
```bash
# .env.production
# Database
DATABASE_URL=postgresql://user:password@host:5432/dbname
REDIS_URL=redis://host:6379/0

# Security
SECRET_KEY=your-super-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-key-here
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# External APIs
MAPBOX_ACCESS_TOKEN=pk.your_mapbox_token
BPS_API_KEY=your_bps_api_key

# Monitoring
SENTRY_DSN=https://your-sentry-dsn
NEW_RELIC_LICENSE_KEY=your-newrelic-key

# Feature Flags
ENABLE_RATE_LIMITING=true
ENABLE_ANALYTICS=true
DEBUG=false
```

### **Security Headers Configuration**
```python
# app/security.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import secrets

def configure_security(app: FastAPI):
    """Configure security middleware"""
    
    # CORS configuration
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["https://yourdomain.com", "https://www.yourdomain.com"],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["*"],
    )
    
    # Trusted hosts
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["yourdomain.com", "www.yourdomain.com", "api.yourdomain.com"]
    )
    
    # Security headers middleware
    @app.middleware("http")
    async def add_security_headers(request, call_next):
        response = await call_next(request)
        
        # Security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        return response
```

---

## 📋 **Deployment Checklist**

### **Pre-Deployment Checklist**
- [ ] **Code Quality**: All tests passing, code review completed
- [ ] **Security**: Security scan completed, secrets properly configured
- [ ] **Performance**: Load testing completed, performance benchmarks met
- [ ] **Database**: Migration scripts tested, backup procedures verified
- [ ] **Monitoring**: Health checks configured, alerting rules set up
- [ ] **Documentation**: Deployment runbook updated, rollback procedures documented

### **Deployment Steps**
1. **Pre-deployment**:
   ```bash
   # Run final tests
   npm test && pytest
   
   # Build and tag images
   docker build -t locationiq-backend:v1.0.0 ./backend
   docker build -t locationiq-frontend:v1.0.0 ./frontend
   
   # Push to registry
   docker push locationiq-backend:v1.0.0
   docker push locationiq-frontend:v1.0.0
   ```

2. **Database Migration**:
   ```bash
   # Backup current database
   pg_dump $DATABASE_URL > backup_$(date +%Y%m%d_%H%M%S).sql
   
   # Run migrations
   alembic upgrade head
   ```

3. **Application Deployment**:
   ```bash
   # Deploy backend
   railway up --service backend
   
   # Deploy frontend
   vercel --prod
   ```

4. **Post-deployment Verification**:
   ```bash
   # Health check
   curl https://api.yourdomain.com/health
   
   # Smoke tests
   curl https://api.yourdomain.com/api/v1/locations/score?lat=-7.282&lon=112.797&category=coffee_shop
   ```

### **Rollback Procedures**
```bash
#!/bin/bash
# scripts/rollback.sh

PREVIOUS_VERSION=$1

if [ -z "$PREVIOUS_VERSION" ]; then
    echo "Usage: ./rollback.sh <previous_version>"
    exit 1
fi

echo "Rolling back to version: $PREVIOUS_VERSION"

# Rollback backend
railway rollback --service backend --version $PREVIOUS_VERSION

# Rollback frontend
vercel rollback --token $VERCEL_TOKEN $PREVIOUS_VERSION

# Rollback database if needed
# alembic downgrade $PREVIOUS_MIGRATION

echo "Rollback completed!"
```

---

## 📊 **Performance Optimization**

### **Database Optimization**
```sql
-- Performance indexes
CREATE INDEX CONCURRENTLY idx_hex_scores_category_score ON hex_scores(category, score DESC);
CREATE INDEX CONCURRENTLY idx_geo_hex_city ON geo_hex_features(city);
CREATE INDEX CONCURRENTLY idx_api_usage_user_date ON api_usage(user_id, created_at DESC);

-- Connection pooling configuration
-- postgresql.conf
max_connections = 100
shared_buffers = 256MB
effective_cache_size = 1GB
work_mem = 4MB
maintenance_work_mem = 64MB
```

### **Caching Strategy**
```python
# app/cache.py
import redis
import json
from functools import wraps
from app.config import settings

redis_client = redis.from_url(settings.REDIS_URL)

def cache_result(expiration=3600):
    """Cache decorator for expensive operations"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Create cache key
            cache_key = f"{func.__name__}:{hash(str(args) + str(kwargs))}"
            
            # Try to get from cache
            cached_result = redis_client.get(cache_key)
            if cached_result:
                return json.loads(cached_result)
            
            # Execute function and cache result
            result = await func(*args, **kwargs)
            redis_client.setex(
                cache_key,
                expiration,
                json.dumps(result, default=str)
            )
            
            return result
        return wrapper
    return decorator

# Usage
@cache_result(expiration=1800)  # 30 minutes
async def get_location_score(lat: float, lon: float, category: str):
    # Expensive scoring calculation
    return calculate_score(lat, lon, category)
```

---

## 🔄 **Backup & Disaster Recovery**

### **Automated Backup Script**
```bash
#!/bin/bash
# scripts/backup.sh

set -e

BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)
RETENTION_DAYS=30

# Database backup
echo "Starting database backup..."
pg_dump $DATABASE_URL | gzip > $BACKUP_DIR/db_backup_$DATE.sql.gz

# Upload to S3
aws s3 cp $BACKUP_DIR/db_backup_$DATE.sql.gz s3://your-backup-bucket/database/

# Clean old backups
find $BACKUP_DIR -name "db_backup_*.sql.gz" -mtime +$RETENTION_DAYS -delete

echo "Backup completed: db_backup_$DATE.sql.gz"
```

### **Disaster Recovery Plan**
1. **RTO (Recovery Time Objective)**: 4 hours
2. **RPO (Recovery Point Objective)**: 1 hour
3. **Recovery Steps**:
   ```bash
   # 1. Restore database from backup
   gunzip -c backup_file.sql.gz | psql $DATABASE_URL
   
   # 2. Deploy application to new infrastructure
   terraform apply -var="environment=dr"
   
   # 3. Update DNS to point to DR environment
   # 4. Verify application functionality
   # 5. Communicate status to stakeholders
   ```

**Success Metrics:**
- **Deployment Success Rate**: 99%+ successful deployments
- **Deployment Time**: <15 minutes for standard deployments
- **Zero Downtime**: Blue-green deployments with <1s switchover
- **Recovery Time**: <4 hours for disaster recovery scenarios
- **Monitoring Coverage**: 100% of critical services monitored