#!/usr/bin/env python3
"""
Data validation script for Location Intelligence MVP

This script validates the quality and consistency of generated dummy data:
- Checks data completeness and ranges
- Validates spatial data integrity
- Verifies business score calculations
- Ensures data consistency across tables

Usage:
    python scripts/validate_dummy_data.py [--city surabaya] [--verbose]
"""

import sys
import argparse
from pathlib import Path
from typing import Dict, List, Tuple, Any

# Add the app directory to Python path
sys.path.append(str(Path(__file__).parent.parent))

import h3
from sqlalchemy import create_engine, text, func
from sqlalchemy.orm import sessionmaker
from geoalchemy2.functions import ST_Area, ST_IsValid
from geoalchemy2.types import Geography

from app.core.config import settings
from app.models.geo import GeoHexFeature, HexScore


class DataValidator:
    """Data validation class for dummy data quality assurance"""
    
    def __init__(self, db_session, verbose: bool = False):
        self.db = db_session
        self.verbose = verbose
        self.validation_results = []
        
    def log(self, message: str, level: str = "INFO"):
        """Log validation messages"""
        if self.verbose or level in ["ERROR", "WARNING"]:
            print(f"[{level}] {message}")
        
        self.validation_results.append({
            'level': level,
            'message': message
        })
    
    def validate_hex_features_completeness(self, city: str = "surabaya") -> bool:
        """Validate that hex features data is complete and within expected ranges"""
        self.log("Validating hex features completeness...")
        
        try:
            # Count total hexagons
            total_count = self.db.query(GeoHexFeature).filter(
                GeoHexFeature.city == city
            ).count()
            
            if total_count == 0:
                self.log(f"No hex features found for city: {city}", "ERROR")
                return False
            
            self.log(f"Found {total_count} hex features for {city}")
            
            # Check for null values
            null_checks = [
                ('pop_density', GeoHexFeature.pop_density.is_(None)),
                ('income_proxy', GeoHexFeature.income_proxy.is_(None)),
                ('competitor_count', GeoHexFeature.competitor_count.is_(None)),
                ('accessibility_score', GeoHexFeature.accessibility_score.is_(None)),
                ('risk_score', GeoHexFeature.risk_score.is_(None)),
                ('geom', GeoHexFeature.geom.is_(None))
            ]
            
            for field_name, condition in null_checks:
                null_count = self.db.query(GeoHexFeature).filter(
                    GeoHexFeature.city == city,
                    condition
                ).count()
                
                if null_count > 0:
                    self.log(f"Found {null_count} null values in {field_name}", "ERROR")
                    return False
            
            self.log("All hex features have complete data")
            return True
            
        except Exception as e:
            self.log(f"Error validating hex features completeness: {e}", "ERROR")
            return False
    
    def validate_data_ranges(self, city: str = "surabaya") -> bool:
        """Validate that all data values are within expected ranges"""
        self.log("Validating data ranges...")
        
        try:
            # Define expected ranges
            ranges = {
                'pop_density': (1000, 25000),
                'income_proxy': (2000000, 15000000),
                'competitor_count': (0, 15),
                'accessibility_score': (1.0, 10.0),
                'risk_score': (0.5, 8.0)
            }
            
            all_valid = True
            
            for field_name, (min_val, max_val) in ranges.items():
                field = getattr(GeoHexFeature, field_name)
                
                # Check minimum values
                below_min = self.db.query(GeoHexFeature).filter(
                    GeoHexFeature.city == city,
                    field < min_val
                ).count()
                
                # Check maximum values
                above_max = self.db.query(GeoHexFeature).filter(
                    GeoHexFeature.city == city,
                    field > max_val
                ).count()
                
                if below_min > 0:
                    self.log(f"{below_min} records have {field_name} below minimum ({min_val})", "ERROR")
                    all_valid = False
                
                if above_max > 0:
                    self.log(f"{above_max} records have {field_name} above maximum ({max_val})", "ERROR")
                    all_valid = False
                
                if below_min == 0 and above_max == 0:
                    self.log(f"{field_name} values are within valid range [{min_val}, {max_val}]")
            
            return all_valid
            
        except Exception as e:
            self.log(f"Error validating data ranges: {e}", "ERROR")
            return False
    
    def validate_spatial_integrity(self, city: str = "surabaya") -> bool:
        """Validate spatial data integrity"""
        self.log("Validating spatial data integrity...")
        
        try:
            # Check for valid geometries
            invalid_geom_count = self.db.query(GeoHexFeature).filter(
                GeoHexFeature.city == city,
                ~ST_IsValid(GeoHexFeature.geom)
            ).count()
            
            if invalid_geom_count > 0:
                self.log(f"Found {invalid_geom_count} invalid geometries", "ERROR")
                return False
            
            self.log("All geometries are valid")
            
            # Check H3 ID format
            hex_features = self.db.query(GeoHexFeature).filter(
                GeoHexFeature.city == city
            ).all()
            
            invalid_h3_count = 0
            for feature in hex_features:
                try:
                    # Validate H3 ID format
                    if not h3.h3_is_valid(feature.h3_id):
                        invalid_h3_count += 1
                except:
                    invalid_h3_count += 1
            
            if invalid_h3_count > 0:
                self.log(f"Found {invalid_h3_count} invalid H3 IDs", "ERROR")
                return False
            
            self.log("All H3 IDs are valid")
            
            # Check approximate area consistency using H3 library
            sample_size = min(10, len(hex_features))
            if sample_size > 0:
                areas = []
                for i in range(sample_size):
                    try:
                        # Use H3 library to get area
                        area_m2 = h3.hex_area(h3.h3_get_resolution(hex_features[i].h3_id), unit='m^2')
                        areas.append(area_m2 / 1000000)  # Convert to km²
                    except Exception as e:
                        self.log(f"Could not calculate area for hex {hex_features[i].h3_id}: {e}", "WARNING")
                
                if areas:
                    avg_area = sum(areas) / len(areas)
                    resolution = h3.h3_get_resolution(hex_features[0].h3_id)
                    expected_area = h3.hex_area(resolution, unit='km^2')
                    
                    if abs(avg_area - expected_area) > (expected_area * 0.1):  # Allow 10% variance
                        self.log(f"Average hex area ({avg_area:.3f} km²) differs from expected ({expected_area:.3f} km²)", "WARNING")
                    else:
                        self.log(f"Average hex area ({avg_area:.3f} km²) matches expected ({expected_area:.3f} km²)")
            
            return True
            
        except Exception as e:
            self.log(f"Error validating spatial integrity: {e}", "ERROR")
            return False
    
    def validate_business_scores(self, city: str = "surabaya") -> bool:
        """Validate business score calculations and consistency"""
        self.log("Validating business scores...")
        
        try:
            # Expected business categories
            expected_categories = ['coffee_shop', 'restaurant', 'laundry', 'barbershop', 'fried_chicken']
            
            # Check if all categories have scores
            for category in expected_categories:
                score_count = self.db.query(HexScore).join(GeoHexFeature).filter(
                    GeoHexFeature.city == city,
                    HexScore.category == category
                ).count()
                
                hex_count = self.db.query(GeoHexFeature).filter(
                    GeoHexFeature.city == city
                ).count()
                
                if score_count != hex_count:
                    self.log(f"Category '{category}' has {score_count} scores but {hex_count} hexagons", "ERROR")
                    return False
                
                self.log(f"Category '{category}' has complete scores ({score_count} records)")
            
            # Validate score ranges (0-100)
            invalid_scores = self.db.query(HexScore).join(GeoHexFeature).filter(
                GeoHexFeature.city == city,
                (HexScore.score < 0) | (HexScore.score > 100)
            ).count()
            
            if invalid_scores > 0:
                self.log(f"Found {invalid_scores} scores outside valid range [0-100]", "ERROR")
                return False
            
            # Validate confidence ranges (0-1)
            invalid_confidence = self.db.query(HexScore).join(GeoHexFeature).filter(
                GeoHexFeature.city == city,
                (HexScore.confidence < 0) | (HexScore.confidence > 1)
            ).count()
            
            if invalid_confidence > 0:
                self.log(f"Found {invalid_confidence} confidence values outside valid range [0-1]", "ERROR")
                return False
            
            # Check factors JSON structure
            sample_scores = self.db.query(HexScore).join(GeoHexFeature).filter(
                GeoHexFeature.city == city
            ).limit(5).all()
            
            required_factors = ['pop_density', 'income_proxy', 'competitor_count', 'accessibility_score', 'risk_score']
            
            for score in sample_scores:
                if not isinstance(score.factors, dict):
                    self.log(f"Score ID {score.id} has invalid factors format", "ERROR")
                    return False
                
                for factor in required_factors:
                    if factor not in score.factors:
                        self.log(f"Score ID {score.id} missing factor: {factor}", "ERROR")
                        return False
                    
                    factor_data = score.factors[factor]
                    if not isinstance(factor_data, dict):
                        self.log(f"Score ID {score.id} has invalid factor data for {factor}", "ERROR")
                        return False
                    
                    required_keys = ['value', 'weight', 'contribution', 'impact']
                    for key in required_keys:
                        if key not in factor_data:
                            self.log(f"Score ID {score.id} factor {factor} missing key: {key}", "ERROR")
                            return False
            
            self.log("All business scores are valid")
            return True
            
        except Exception as e:
            self.log(f"Error validating business scores: {e}", "ERROR")
            return False
    
    def validate_statistical_distributions(self, city: str = "surabaya") -> bool:
        """Validate that data follows expected statistical distributions"""
        self.log("Validating statistical distributions...")
        
        try:
            # Get statistical summary
            stats = self.db.query(
                func.avg(GeoHexFeature.pop_density).label('avg_pop'),
                func.stddev(GeoHexFeature.pop_density).label('std_pop'),
                func.avg(GeoHexFeature.income_proxy).label('avg_income'),
                func.stddev(GeoHexFeature.income_proxy).label('std_income'),
                func.avg(GeoHexFeature.competitor_count).label('avg_competitors'),
                func.avg(GeoHexFeature.accessibility_score).label('avg_accessibility'),
                func.avg(GeoHexFeature.risk_score).label('avg_risk')
            ).filter(GeoHexFeature.city == city).first()
            
            # Expected ranges for Surabaya (from generation parameters)
            expected_ranges = {
                'avg_pop': (7000, 10000),
                'avg_income': (3500000, 5500000),
                'avg_competitors': (2, 4),
                'avg_accessibility': (5.5, 7.5),
                'avg_risk': (2.5, 4.5)
            }
            
            all_valid = True
            
            for field, (min_expected, max_expected) in expected_ranges.items():
                actual_value = getattr(stats, field)
                if actual_value is None:
                    self.log(f"Could not calculate {field}", "ERROR")
                    all_valid = False
                    continue
                
                if not (min_expected <= actual_value <= max_expected):
                    self.log(f"{field} ({actual_value:.0f}) outside expected range [{min_expected}, {max_expected}]", "WARNING")
                else:
                    self.log(f"{field}: {actual_value:.0f} (within expected range)")
            
            return all_valid
            
        except Exception as e:
            self.log(f"Error validating statistical distributions: {e}", "ERROR")
            return False
    
    def validate_data_consistency(self, city: str = "surabaya") -> bool:
        """Validate consistency between hex features and scores"""
        self.log("Validating data consistency...")
        
        try:
            # Check that all hex features have corresponding scores
            hex_ids_features = set(
                row[0] for row in self.db.query(GeoHexFeature.h3_id).filter(
                    GeoHexFeature.city == city
                ).all()
            )
            
            hex_ids_scores = set(
                row[0] for row in self.db.query(HexScore.h3_id).distinct().all()
            )
            
            missing_scores = hex_ids_features - hex_ids_scores
            orphaned_scores = hex_ids_scores - hex_ids_features
            
            if missing_scores:
                self.log(f"Found {len(missing_scores)} hex features without scores", "ERROR")
                return False
            
            if orphaned_scores:
                self.log(f"Found {len(orphaned_scores)} orphaned scores without hex features", "ERROR")
                return False
            
            self.log("Data consistency between hex features and scores is valid")
            return True
            
        except Exception as e:
            self.log(f"Error validating data consistency: {e}", "ERROR")
            return False
    
    def run_full_validation(self, city: str = "surabaya") -> Dict[str, Any]:
        """Run complete data validation suite"""
        self.log(f"Starting full validation for city: {city}")
        self.log("=" * 50)
        
        validations = [
            ("Hex Features Completeness", self.validate_hex_features_completeness),
            ("Data Ranges", self.validate_data_ranges),
            ("Spatial Integrity", self.validate_spatial_integrity),
            ("Business Scores", self.validate_business_scores),
            ("Statistical Distributions", self.validate_statistical_distributions),
            ("Data Consistency", self.validate_data_consistency)
        ]
        
        results = {}
        all_passed = True
        
        for validation_name, validation_func in validations:
            self.log(f"\n--- {validation_name} ---")
            try:
                passed = validation_func(city)
                results[validation_name] = passed
                if not passed:
                    all_passed = False
                    self.log(f"{validation_name}: FAILED", "ERROR")
                else:
                    self.log(f"{validation_name}: PASSED")
            except Exception as e:
                results[validation_name] = False
                all_passed = False
                self.log(f"{validation_name}: ERROR - {e}", "ERROR")
        
        self.log("\n" + "=" * 50)
        self.log(f"Overall validation result: {'PASSED' if all_passed else 'FAILED'}")
        
        # Summary statistics
        try:
            hex_count = self.db.query(GeoHexFeature).filter(GeoHexFeature.city == city).count()
            score_count = self.db.query(HexScore).join(GeoHexFeature).filter(
                GeoHexFeature.city == city
            ).count()
            
            self.log(f"\nData Summary:")
            self.log(f"- Hex features: {hex_count}")
            self.log(f"- Business scores: {score_count}")
            self.log(f"- Coverage area: ~{hex_count * 0.7:.1f} km²")
            
        except Exception as e:
            self.log(f"Error generating summary: {e}", "ERROR")
        
        return {
            'overall_passed': all_passed,
            'individual_results': results,
            'validation_log': self.validation_results
        }


def create_database_session():
    """Create database session"""
    engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal()


def main():
    """Main validation function"""
    parser = argparse.ArgumentParser(description='Validate dummy data for Location Intelligence')
    parser.add_argument('--city', default='surabaya', help='City to validate data for')
    parser.add_argument('--verbose', action='store_true', help='Enable verbose output')
    
    args = parser.parse_args()
    
    print("=== Location Intelligence Data Validation ===")
    print(f"City: {args.city}")
    print(f"Verbose: {args.verbose}")
    print()
    
    # Create database session
    db = create_database_session()
    
    try:
        # Initialize validator
        validator = DataValidator(db, verbose=args.verbose)
        
        # Run validation
        results = validator.run_full_validation(args.city)
        
        # Exit with appropriate code
        exit_code = 0 if results['overall_passed'] else 1
        sys.exit(exit_code)
        
    except Exception as e:
        print(f"Validation failed with error: {e}")
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    main()