// Core types for the Location Intelligence App

export interface Location {
  lat: number;
  lon: number;
  address?: string;
}

export interface ScoreFactor {
  name: string;
  value: string;
  score: number;
  description: string;
  impact: 'positive' | 'negative' | 'neutral';
}

export interface LocationScore {
  score: number;
  h3_id: string;
  factors: ScoreFactor[];
  recommendation: string;
  confidence: number;
}

export type BusinessCategory = 
  | 'coffee_shop'
  | 'restaurant'
  | 'laundry'
  | 'barbershop'
  | 'fried_chicken';

export interface HeatmapData {
  h3_id: string;
  score: number;
  category: BusinessCategory;
  geom: any; // GeoJSON geometry
}