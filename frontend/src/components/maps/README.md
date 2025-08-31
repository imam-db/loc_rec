# Map Components Documentation

This directory contains all the interactive map components for the Location Intelligence MVP application. These components work together to provide a comprehensive location selection and analysis interface.

## Components Overview

### 1. MapContainer (`map-container.tsx`)

The main map component that provides the interactive map interface using MapLibre GL JS.

**Features:**
- ✅ Click-to-select location functionality
- ✅ Mobile-optimized touch interactions
- ✅ GPS/geolocation integration
- ✅ Multiple map modes (single, heatmap, compare, multi-branch)
- ✅ Responsive design with mobile-first approach
- ✅ Automatic location selection when GPS is available
- ✅ Surabaya-focused with proper bounds restriction

**Props:**
```typescript
interface MapContainerProps {
  onLocationSelect?: (lat: number, lon: number, address?: string) => void
  selectedLocations?: Array<{ lat: number; lon: number; id: string; address?: string }>
  heatmapData?: unknown[]
  mode?: 'single' | 'heatmap' | 'compare' | 'multi-branch'
  className?: string
  showSearch?: boolean
  showControls?: boolean
}
```

**Requirements Satisfied:**
- ✅ Requirement 1.1: Captures latitude and longitude coordinates on map click
- ✅ Requirement 6.1: Mobile-responsive interface with touch optimization
- ✅ Requirement 6.5: GPS capability integration for current location

### 2. LocationPin (`location-pin.tsx`)

Customizable pin component for displaying locations with different visual styles and score indicators.

**Features:**
- ✅ Multiple variants (default, numbered, scored)
- ✅ Color-coded score visualization (green/yellow/orange/red)
- ✅ Score labels (Sangat Baik, Baik, Cukup, Kurang)
- ✅ Mobile-friendly touch targets
- ✅ Hover and selection states

**Variants:**
- `default`: Standard map pin icon
- `numbered`: Numbered pins for multi-location scenarios
- `scored`: Score-based pins with color coding and labels

**Score Color Coding:**
- 80-100: Green (Sangat Baik)
- 60-79: Yellow (Baik)
- 40-59: Orange (Cukup)
- 0-39: Red (Kurang)

### 3. CategorySelector (`category-selector.tsx`)

Dropdown component for selecting business categories with enhanced UI.

**Features:**
- ✅ All supported business categories (coffee_shop, restaurant, laundry, barbershop, fried_chicken)
- ✅ Category icons and descriptions
- ✅ Accessible dropdown interface
- ✅ Mobile-optimized selection

**Requirements Satisfied:**
- ✅ Requirement 1.2: Accepts all specified business categories

### 4. LocationSearch (`location-search.tsx`)

Address search component with geocoding capabilities.

**Features:**
- ✅ Real-time address search using Nominatim API
- ✅ Surabaya-focused search results
- ✅ Debounced search (500ms delay)
- ✅ Loading states and error handling
- ✅ Mobile-optimized results display
- ✅ Geographic bounds filtering

**Search Strategy:**
1. Primary: "{query}, Surabaya, Jawa Timur, Indonesia"
2. Fallback: "{query}, Surabaya"
3. Final: "{query}"

### 5. MapControls (`map-controls.tsx`)

Comprehensive map control interface with zoom, navigation, and layer controls.

**Features:**
- ✅ Zoom in/out controls
- ✅ User location navigation
- ✅ Map reset functionality
- ✅ Layer controls for heatmap
- ✅ Advanced settings panel
- ✅ Mobile-friendly button sizes

## Integration Example

```typescript
import { MapContainer } from '@/components/maps/map-container'
import { CategorySelector } from '@/components/maps/category-selector'
import { LocationPin } from '@/components/maps/location-pin'

function LocationAnalysis() {
  const [selectedLocation, setSelectedLocation] = useState(null)
  const [category, setCategory] = useState('coffee_shop')

  const handleLocationSelect = (lat, lon, address) => {
    setSelectedLocation({ lat, lon, address })
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
      <div className="lg:col-span-2">
        <MapContainer
          onLocationSelect={handleLocationSelect}
          selectedLocations={selectedLocation ? [selectedLocation] : []}
          mode="single"
        />
      </div>
      <div>
        <CategorySelector
          value={category}
          onValueChange={setCategory}
        />
      </div>
    </div>
  )
}
```

## Mobile Optimization

All components are optimized for mobile devices with:

- **Touch-friendly interactions**: Larger touch targets, proper touch-action CSS
- **Responsive design**: Mobile-first approach with appropriate breakpoints
- **Performance**: Debounced search, efficient re-renders
- **Accessibility**: Proper ARIA labels and keyboard navigation
- **Gesture support**: Pan, zoom, and tap gestures on map

## Testing

A comprehensive integration demo is available at `/demo` which showcases:
- All component variants
- Interactive location selection
- Category switching
- Mode changes (single vs compare)
- Pin visualization examples

## Dependencies

- **MapLibre GL JS**: Open-source mapping library
- **Nominatim API**: Free geocoding service
- **Radix UI**: Accessible component primitives
- **Tailwind CSS**: Utility-first styling
- **Lucide React**: Icon library

## Browser Support

- Modern browsers with ES2020+ support
- Mobile browsers (iOS Safari, Chrome Mobile)
- Touch and mouse input support
- Geolocation API support (optional)

## Performance Considerations

- **Map rendering**: Efficient tile loading and caching
- **Search debouncing**: 500ms delay to prevent excessive API calls
- **Component memoization**: Proper React optimization
- **Image optimization**: Efficient icon and tile loading
- **Memory management**: Proper cleanup of map instances and event listeners