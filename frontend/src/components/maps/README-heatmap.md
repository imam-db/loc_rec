# Heatmap Components

This directory contains the heatmap visualization components for the Location Intelligence MVP.

## Components

### HeatmapLayer
- **File**: `heatmap-layer.tsx`
- **Purpose**: Renders heatmap visualization on MapLibre GL JS map
- **Features**:
  - Color-coded heatmap overlay based on location scores
  - Smooth transitions between heatmap and circle layers based on zoom level
  - Interactive hover tooltips showing area details
  - Dynamic opacity control
  - Category-specific color schemes

### TopAreasList
- **File**: `top-areas-list.tsx`
- **Purpose**: Displays ranked list of top-scoring areas
- **Features**:
  - Ranked list with scores and descriptions
  - Color-coded score badges
  - Click-to-navigate functionality
  - Loading and empty states
  - Mobile-responsive design

### HeatmapControls
- **File**: `heatmap-controls.tsx`
- **Purpose**: Control panel for heatmap settings and statistics
- **Features**:
  - Business category selection
  - Visibility toggle
  - Opacity slider control
  - Statistics display (total areas, average score)
  - Color-coded legend
  - Refresh functionality

## Hooks

### useHeatmap
- **File**: `../hooks/use-heatmap.ts`
- **Purpose**: Manages heatmap data fetching and state
- **Features**:
  - React Query integration for data fetching
  - Automatic caching and background updates
  - Error handling and retry logic
  - Opacity and visibility state management

## Usage

```tsx
import { useHeatmap } from "@/hooks/use-heatmap"
import { HeatmapControls } from "@/components/maps/heatmap-controls"
import { TopAreasList } from "@/components/maps/top-areas-list"
import { MapContainer } from "@/components/maps/map-container"

function HeatmapPage() {
  const [selectedCategory, setSelectedCategory] = useState('coffee_shop')
  
  const {
    data: heatmapData,
    topAreas,
    metadata,
    isLoading,
    opacity,
    setOpacity,
    isVisible,
    setIsVisible,
  } = useHeatmap({
    city: 'surabaya',
    category: selectedCategory,
  })

  return (
    <div className="grid grid-cols-4 gap-4">
      <div className="col-span-3">
        <MapContainer
          mode="heatmap"
          heatmapData={heatmapData}
          heatmapCategory={selectedCategory}
          heatmapOpacity={opacity}
          heatmapVisible={isVisible}
        />
      </div>
      <div className="space-y-4">
        <HeatmapControls
          selectedCategory={selectedCategory}
          onCategoryChange={setSelectedCategory}
          opacity={opacity}
          onOpacityChange={setOpacity}
          isVisible={isVisible}
          onToggleVisibility={setIsVisible}
          isLoading={isLoading}
          totalHexes={metadata?.totalHexes}
          avgScore={metadata?.avgScore}
        />
        <TopAreasList
          areas={topAreas}
          isLoading={isLoading}
        />
      </div>
    </div>
  )
}
```

## API Integration

The components integrate with the backend heatmap API:
- **Endpoint**: `GET /api/v1/locations/heatmap`
- **Parameters**: `city`, `category`
- **Response**: `HeatmapResponse` with hex scores, top areas, and metadata

## Performance Considerations

- Uses React Query for efficient data caching
- Implements proper loading states to prevent UI blocking
- MapLibre GL JS handles efficient rendering of large datasets
- Zoom-based layer switching for optimal performance

## Accessibility

- Proper ARIA labels and roles
- Keyboard navigation support
- Screen reader compatible
- High contrast color schemes for score visualization