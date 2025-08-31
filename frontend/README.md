# Location Intelligence Frontend

This is the frontend application for the Location Intelligence MVP, built with Next.js 15, TypeScript, and Tailwind CSS.

## Features Implemented

### ✅ Task 9: Set up Next.js frontend with map integration and UI components

- **Next.js 15 with App Router**: Latest React framework with file-based routing and improved performance
- **TypeScript**: Full type safety throughout the application
- **Tailwind CSS**: Utility-first CSS framework for responsive design
- **MapLibre GL JS**: Open-source mapping library for interactive maps
- **Shadcn/ui**: Consistent design system with accessible components
- **Zustand**: Lightweight state management for client-side state
- **TanStack Query**: Server state management with caching and error handling

## Project Structure

```
src/
├── app/                    # Next.js App Router pages
│   ├── analysis/          # Location analysis page
│   ├── heatmap/           # Heatmap visualization page
│   ├── layout.tsx         # Root layout with providers
│   └── page.tsx           # Home page
├── components/
│   ├── layout/            # Layout components (Header, Footer, MainLayout)
│   ├── maps/              # Map-related components (MapContainer, LocationPin)
│   ├── providers/         # React providers (Query, Toast)
│   └── ui/                # Shadcn/ui components (Button, Card, Input, etc.)
├── hooks/                 # Custom React hooks
│   └── use-location-score.ts  # Location analysis hooks
├── lib/                   # Utility libraries
│   ├── api.ts             # API client configuration
│   ├── query-client.ts    # TanStack Query configuration
│   └── utils.ts           # General utilities
├── stores/                # Zustand state stores
│   ├── auth-store.ts      # Authentication state
│   └── location-store.ts  # Location analysis state
└── types/                 # TypeScript type definitions
    └── index.ts           # Shared types
```

## Key Components

### Layout Components
- **MainLayout**: Responsive layout with header and footer
- **Header**: Navigation with mobile-first design
- **Footer**: Site footer with links and branding

### Map Components
- **MapContainer**: Interactive map with MapLibre GL JS
- **LocationPin**: Customizable location markers with scores

### UI Components (Shadcn/ui)
- **Button**: Accessible button with variants
- **Card**: Content containers with header/footer
- **Input**: Form input with validation styles
- **Select**: Dropdown selection component
- **Toast**: Notification system

### State Management
- **LocationStore**: Manages selected locations, scores, and analysis state
- **AuthStore**: Handles user authentication and session persistence

### API Integration
- **TanStack Query**: Server state management with caching
- **Axios**: HTTP client with interceptors for auth and error handling
- **Type-safe endpoints**: Fully typed API responses and requests

## Development Commands

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Type checking
npm run type-check

# Linting
npm run lint

# Run tests
npm test

# Run E2E tests
npm run test:e2e
```

## Environment Variables

Create a `.env.local` file with:

```bash
# API Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000

# Development settings
NODE_ENV=development
```

## Mobile-First Design

The application is built with mobile-first responsive design:

- **Breakpoints**: Tailwind CSS responsive breakpoints (sm, md, lg, xl)
- **Touch-friendly**: Large touch targets and gesture support
- **Adaptive layouts**: Grid layouts that adapt to screen size
- **Mobile navigation**: Collapsible menu for mobile devices

## Map Integration

MapLibre GL JS provides:

- **Interactive mapping**: Pan, zoom, and click interactions
- **Surabaya focus**: Bounded to Surabaya city area
- **Location selection**: Click-to-select functionality
- **Markers and popups**: Custom location pins with information
- **Geolocation**: GPS location services integration

## State Management Architecture

### Location Store
- Selected locations and current analysis
- Map mode (single, heatmap, compare, multi-branch)
- Analysis results and comparison data
- UI state (loading, selected category)

### Auth Store
- User authentication state
- JWT token management with persistence
- User profile and subscription information
- Automatic token refresh handling

## API Integration

### Query Keys
Structured query keys for efficient caching:
```typescript
locationKeys.score(lat, lon, category)
locationKeys.heatmap(city, category)
locationKeys.compare(locations, category)
```

### Error Handling
- Automatic retry logic for network errors
- User-friendly error messages
- Circuit breaker pattern for API failures
- Toast notifications for user feedback

## Type Safety

Full TypeScript coverage with:
- Strict type checking enabled
- API response types
- Component prop types
- Store state types
- Custom hook types

## Next Steps

This foundation supports the implementation of:
- Interactive location analysis (Task 10)
- Score display components (Task 11)
- Heatmap visualization (Task 12)
- Comparison interfaces (Task 13)
- Authentication flows (Task 14)
- Error handling systems (Task 15)

## Performance Optimizations

- **Code splitting**: Automatic route-based code splitting
- **Image optimization**: Next.js Image component
- **Bundle analysis**: Built-in bundle analyzer
- **Caching strategies**: TanStack Query with stale-while-revalidate
- **Lazy loading**: Dynamic imports for heavy components