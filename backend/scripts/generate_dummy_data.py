#!/usr/bin/env python3
"""
Dummy data generator for Location Intelligence MVP

This script generates realistic dummy data for Surabaya city using:
- H3 hexagonal grid system at resolution 8 (~0.7km² per hex)
- Statistical distributions for demographic and business factors
- Fixed random seed for reproducible data generation

Usage:
    python scripts/generate_dummy_data.py [--city surabaya] [--seed 42]
"""

import sys
import random
import argparse
from pathlib import Path
from datetime import datetime, timezone
from typing import List, Tuple

# Add the app directory to Python path
sys.path.append(str(Path(__file__).parent.parent))

import h3
import numpy as np
from shapely.geometry import Polygon, Point
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.models.geo import GeoHexFeature, HexScore
from app.core.database import Base


# Surabaya city boundaries (approximate)
SURABAYA_BOUNDS = {
    'north': -7.160,
    'south': -7.350,
    'east': 112.850,
    'west': 112.650
}

# Business categories for scoring
BUSINESS_CATEGORIES = [
    'coffee_shop',
    'restaurant', 
    'laundry',
    'barbershop',
    'fried_chicken'
]

# Demographic distribution parameters for Surabaya
DEMOGRAPHIC_PARAMS = {
    'pop_density': {
        'mean': 8500,  # people per km²
        'std': 3000,
        'min': 1000,
        'max': 25000
    },
    'income_proxy': {
        'mean': 4500000,  # IDR per month
        'std': 2000000,
        'min': 2000000,
        'max': 15000000
    },
    'competitor_count': {
        'mean': 3,
        'std': 2,
        'min': 0,
        'max': 15
    },
    'accessibility_score': {
        'mean': 6.5,
        'std': 2.0,
        'min': 1.0,
        'max': 10.0
    },
    'risk_score': {
        'mean': 3.5,
        'std': 1.5,
        'min': 0.5,
        'max': 8.0
    }
}


def generate_hex_grid(bounds: dict, resolution: int = 8) -> List[str]:
    """Generate H3 hexagon grid covering the specified bounds"""
    print(f"Generating H3 hexagon grid at resolution {resolution}...")
    
    # Alternative approach: sample points in the area and convert to hexagons
    hexagons = set()
    
    # Create a grid of sample points
    lat_step = 0.01  # ~1km steps
    lon_step = 0.01
    
    lat = bounds['north']
    while lat >= bounds['south']:
        lon = bounds['west']
        while lon <= bounds['east']:
            # Convert point to H3 hexagon
            hex_id = h3.geo_to_h3(lat, lon, resolution)
            if hex_id:
                hexagons.add(hex_id)
            lon += lon_step
        lat -= lat_step
    
    hexagon_list = list(hexagons)
    print(f"Generated {len(hexagon_list)} hexagons covering the area")
    return hexagon_list


def hex_to_polygon(hex_id: str) -> Polygon:
    """Convert H3 hexagon to Shapely polygon"""
    # Get hexagon boundary
    boundary = h3.h3_to_geo_boundary(hex_id)
    
    # Convert to (lon, lat) format for Shapely
    coords = [(lon, lat) for lat, lon in boundary]
    coords.append(coords[0])  # Close the polygon
    
    return Polygon(coords)


def generate_demographic_data(hex_count: int, seed: int = 42) -> List[dict]:
    """Generate realistic demographic data for hexagons"""
    print(f"Generating demographic data for {hex_count} hexagons...")
    
    np.random.seed(seed)
    random.seed(seed)
    
    demographic_data = []
    
    for i in range(hex_count):
        # Generate correlated demographic factors
        
        # Population density with some spatial clustering
        pop_density = max(
            DEMOGRAPHIC_PARAMS['pop_density']['min'],
            min(
                DEMOGRAPHIC_PARAMS['pop_density']['max'],
                int(np.random.normal(
                    DEMOGRAPHIC_PARAMS['pop_density']['mean'],
                    DEMOGRAPHIC_PARAMS['pop_density']['std']
                ))
            )
        )
        
        # Income proxy - higher in areas with medium population density
        income_base = DEMOGRAPHIC_PARAMS['income_proxy']['mean']
        if 5000 <= pop_density <= 12000:  # Sweet spot for middle class
            income_base *= 1.3
        elif pop_density > 15000:  # Very dense areas might be lower income
            income_base *= 0.8
        
        income_proxy = max(
            DEMOGRAPHIC_PARAMS['income_proxy']['min'],
            min(
                DEMOGRAPHIC_PARAMS['income_proxy']['max'],
                int(np.random.normal(
                    income_base,
                    DEMOGRAPHIC_PARAMS['income_proxy']['std']
                ))
            )
        )
        
        # Competitor count - higher in high-income, high-density areas
        competitor_base = DEMOGRAPHIC_PARAMS['competitor_count']['mean']
        if pop_density > 10000 and income_proxy > 5000000:
            competitor_base *= 1.5
        elif pop_density < 3000:
            competitor_base *= 0.5
        
        competitor_count = max(
            DEMOGRAPHIC_PARAMS['competitor_count']['min'],
            min(
                DEMOGRAPHIC_PARAMS['competitor_count']['max'],
                int(np.random.normal(competitor_base, DEMOGRAPHIC_PARAMS['competitor_count']['std']))
            )
        )
        
        # Accessibility score - varies by location
        accessibility_score = max(
            DEMOGRAPHIC_PARAMS['accessibility_score']['min'],
            min(
                DEMOGRAPHIC_PARAMS['accessibility_score']['max'],
                np.random.normal(
                    DEMOGRAPHIC_PARAMS['accessibility_score']['mean'],
                    DEMOGRAPHIC_PARAMS['accessibility_score']['std']
                )
            )
        )
        
        # Risk score - generally lower in higher income areas
        risk_base = DEMOGRAPHIC_PARAMS['risk_score']['mean']
        if income_proxy > 6000000:
            risk_base *= 0.7
        elif income_proxy < 3000000:
            risk_base *= 1.3
        
        risk_score = max(
            DEMOGRAPHIC_PARAMS['risk_score']['min'],
            min(
                DEMOGRAPHIC_PARAMS['risk_score']['max'],
                np.random.normal(risk_base, DEMOGRAPHIC_PARAMS['risk_score']['std'])
            )
        )
        
        demographic_data.append({
            'pop_density': pop_density,
            'income_proxy': income_proxy,
            'competitor_count': competitor_count,
            'accessibility_score': round(accessibility_score, 2),
            'risk_score': round(risk_score, 2)
        })
    
    return demographic_data


def calculate_business_score(demographics: dict, category: str) -> Tuple[float, dict]:
    """Calculate business score for a specific category and location"""
    
    # Category-specific weights
    weights = {
        'coffee_shop': {
            'pop_density': 0.25,
            'income_proxy': 0.35,
            'competitor_count': -0.20,
            'accessibility_score': 0.15,
            'risk_score': -0.05
        },
        'restaurant': {
            'pop_density': 0.30,
            'income_proxy': 0.25,
            'competitor_count': -0.25,
            'accessibility_score': 0.15,
            'risk_score': -0.05
        },
        'laundry': {
            'pop_density': 0.40,
            'income_proxy': 0.15,
            'competitor_count': -0.30,
            'accessibility_score': 0.10,
            'risk_score': -0.05
        },
        'barbershop': {
            'pop_density': 0.35,
            'income_proxy': 0.20,
            'competitor_count': -0.25,
            'accessibility_score': 0.15,
            'risk_score': -0.05
        },
        'fried_chicken': {
            'pop_density': 0.35,
            'income_proxy': 0.20,
            'competitor_count': -0.30,
            'accessibility_score': 0.10,
            'risk_score': -0.05
        }
    }
    
    category_weights = weights.get(category, weights['restaurant'])
    
    # Normalize factors to 0-1 scale
    normalized_factors = {
        'pop_density': min(1.0, demographics['pop_density'] / 20000),
        'income_proxy': min(1.0, demographics['income_proxy'] / 10000000),
        'competitor_count': 1.0 - min(1.0, demographics['competitor_count'] / 10),
        'accessibility_score': demographics['accessibility_score'] / 10,
        'risk_score': 1.0 - (demographics['risk_score'] / 10)
    }
    
    # Calculate weighted score
    score = 0
    factor_details = {}
    
    for factor, value in normalized_factors.items():
        weight = category_weights[factor]
        contribution = value * weight * 100
        score += contribution
        
        # Determine impact
        if weight > 0:
            impact = "positive" if value > 0.5 else "neutral"
        else:
            impact = "negative" if value < 0.5 else "neutral"
        
        factor_details[factor] = {
            'value': round(value, 3),
            'weight': weight,
            'contribution': round(contribution, 2),
            'impact': impact
        }
    
    # Ensure score is between 0-100
    score = max(0, min(100, score))
    
    # Calculate confidence based on data quality
    confidence = 0.8 + (random.random() * 0.2)  # 0.8 to 1.0
    
    return round(score, 2), factor_details, round(confidence, 3)


def create_database_session():
    """Create database session"""
    engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal()


def main():
    """Main data generation function"""
    parser = argparse.ArgumentParser(description='Generate dummy data for Location Intelligence')
    parser.add_argument('--city', default='surabaya', help='City to generate data for')
    parser.add_argument('--seed', type=int, default=42, help='Random seed for reproducible data')
    parser.add_argument('--resolution', type=int, default=8, help='H3 resolution (default: 8)')
    
    args = parser.parse_args()
    
    print("=== Location Intelligence Dummy Data Generator ===")
    print(f"City: {args.city}")
    print(f"Random seed: {args.seed}")
    print(f"H3 resolution: {args.resolution}")
    print()
    
    # Generate hexagon grid
    if args.city.lower() == 'surabaya':
        bounds = SURABAYA_BOUNDS
    else:
        print(f"City '{args.city}' not supported yet. Using Surabaya bounds.")
        bounds = SURABAYA_BOUNDS
    
    hexagons = generate_hex_grid(bounds, args.resolution)
    
    # Generate demographic data
    demographic_data = generate_demographic_data(len(hexagons), args.seed)
    
    # Create database session
    db = create_database_session()
    
    try:
        print("Inserting hexagon features into database...")
        
        # Insert hexagon features
        for i, hex_id in enumerate(hexagons):
            polygon = hex_to_polygon(hex_id)
            demographics = demographic_data[i]
            
            hex_feature = GeoHexFeature(
                h3_id=hex_id,
                city=args.city.lower(),
                geom=f"SRID=4326;{polygon.wkt}",
                pop_density=demographics['pop_density'],
                income_proxy=demographics['income_proxy'],
                competitor_count=demographics['competitor_count'],
                accessibility_score=demographics['accessibility_score'],
                risk_score=demographics['risk_score'],
                updated_at=datetime.now(timezone.utc)
            )
            
            db.add(hex_feature)
            
            if (i + 1) % 100 == 0:
                print(f"Processed {i + 1}/{len(hexagons)} hexagons...")
        
        db.commit()
        print(f"Successfully inserted {len(hexagons)} hexagon features!")
        
        print("\nGenerating business scores for all categories...")
        
        # Generate scores for each business category
        total_scores = 0
        for category in BUSINESS_CATEGORIES:
            print(f"Calculating scores for {category}...")
            
            for i, hex_id in enumerate(hexagons):
                demographics = demographic_data[i]
                score, factors, confidence = calculate_business_score(demographics, category)
                
                hex_score = HexScore(
                    h3_id=hex_id,
                    category=category,
                    score=score,
                    factors=factors,
                    confidence=confidence,
                    created_at=datetime.now(timezone.utc)
                )
                
                db.add(hex_score)
                total_scores += 1
            
            db.commit()
            print(f"Generated {len(hexagons)} scores for {category}")
        
        print(f"\nSuccessfully generated {total_scores} business scores!")
        
        # Print summary statistics
        print("\n=== Data Generation Summary ===")
        print(f"Hexagons created: {len(hexagons)}")
        print(f"Business categories: {len(BUSINESS_CATEGORIES)}")
        print(f"Total scores generated: {total_scores}")
        print(f"Coverage area: ~{len(hexagons) * 0.7:.1f} km²")
        
        # Sample some statistics
        avg_pop = sum(d['pop_density'] for d in demographic_data) / len(demographic_data)
        avg_income = sum(d['income_proxy'] for d in demographic_data) / len(demographic_data)
        
        print(f"Average population density: {avg_pop:.0f} people/km²")
        print(f"Average income proxy: Rp {avg_income:,.0f}/month")
        
    except Exception as e:
        print(f"Error inserting data: {e}")
        db.rollback()
        raise
    finally:
        db.close()
    
    print("\n=== Dummy data generation completed successfully! ===")


if __name__ == "__main__":
    main()