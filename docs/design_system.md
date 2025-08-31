# 🎨 Design System - Location Intelligence App

## 📋 Overview

Comprehensive design system untuk Location Intelligence App yang memastikan consistent, accessible, dan user-friendly experience across all touchpoints.

---

## 🎯 **Design Principles**

### **1. Simplicity First**
- **Minimize cognitive load** untuk UMKM users yang tidak tech-savvy
- **Progressive disclosure** - show essential info first, details on demand
- **Clear visual hierarchy** dengan typography dan spacing yang consistent

### **2. Mobile-First Approach**
- **Touch-friendly interfaces** dengan minimum 44px tap targets
- **Responsive design** yang seamless dari mobile ke desktop
- **Offline-ready indicators** untuk field usage scenarios

### **3. Data Transparency**
- **Clear methodology explanation** untuk scoring algorithms
- **Visual confidence indicators** untuk data quality
- **Honest uncertainty communication** when data is limited

### **4. Indonesian Context**
- **Local language support** dengan proper Bahasa Indonesia
- **Cultural sensitivity** dalam color choices dan imagery
- **Local business examples** dalam illustrations dan copy

### **5. Accessibility by Default**
- **WCAG 2.1 AA compliance** untuk inclusive design
- **High contrast ratios** untuk outdoor mobile usage
- **Screen reader compatibility** untuk visually impaired users

---

## 🎨 **Visual Identity**

### **Brand Personality**
- **Trustworthy**: Reliable data untuk important business decisions
- **Approachable**: Not intimidating untuk first-time entrepreneurs
- **Professional**: Credible enough untuk franchise owners
- **Local**: Authentically Indonesian, not generic global

### **Logo Concept**
```
┌─────────────────────────────────────┐
│  📍 LocationIQ                      │
│     Smart Location Intelligence     │
│                                     │
│  Icon: Stylized pin dengan hexagon  │
│  (representing H3 spatial indexing) │
└─────────────────────────────────────┘
```

---

## 🌈 **Color Palette**

### **Primary Colors**
```css
/* Primary Brand Colors */
--primary-blue: #2563EB;      /* Trust, reliability */
--primary-blue-light: #3B82F6;
--primary-blue-dark: #1D4ED8;

/* Secondary Colors */
--success-green: #10B981;     /* High scores, positive factors */
--warning-orange: #F59E0B;    /* Medium scores, caution */
--danger-red: #EF4444;        /* Low scores, risk factors */
--info-cyan: #06B6D4;         /* Information, tips */
```

### **Neutral Colors**
```css
/* Grayscale */
--gray-50: #F9FAFB;
--gray-100: #F3F4F6;
--gray-200: #E5E7EB;
--gray-300: #D1D5DB;
--gray-400: #9CA3AF;
--gray-500: #6B7280;
--gray-600: #4B5563;
--gray-700: #374151;
--gray-800: #1F2937;
--gray-900: #111827;
```

### **Semantic Colors**
```css
/* Score-based Colors */
--score-excellent: #10B981;   /* 80-100 */
--score-good: #84CC16;        /* 60-79 */
--score-fair: #F59E0B;        /* 40-59 */
--score-poor: #EF4444;        /* 0-39 */

/* Map Colors */
--map-high-density: #DC2626;  /* High competition/population */
--map-medium-density: #F59E0B;
--map-low-density: #10B981;
--map-no-data: #E5E7EB;
```

### **Color Usage Guidelines**

#### **Score Visualization**
```typescript
const getScoreColor = (score: number): string => {
  if (score >= 80) return 'var(--score-excellent)';
  if (score >= 60) return 'var(--score-good)';
  if (score >= 40) return 'var(--score-fair)';
  return 'var(--score-poor)';
};

const getScoreLabel = (score: number): string => {
  if (score >= 80) return 'Sangat Prospek';
  if (score >= 60) return 'Prospek Baik';
  if (score >= 40) return 'Cukup Prospek';
  return 'Kurang Prospek';
};
```

---

## 📝 **Typography**

### **Font Stack**
```css
/* Primary Font - Inter (Clean, readable) */
--font-primary: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;

/* Monospace Font - For data/coordinates */
--font-mono: 'JetBrains Mono', 'Fira Code', Consolas, monospace;

/* Local Font Fallback */
--font-fallback: system-ui, -apple-system, sans-serif;
```

### **Type Scale**
```css
/* Heading Styles */
--text-xs: 0.75rem;     /* 12px - Small labels */
--text-sm: 0.875rem;    /* 14px - Body small */
--text-base: 1rem;      /* 16px - Body text */
--text-lg: 1.125rem;    /* 18px - Large body */
--text-xl: 1.25rem;     /* 20px - Small headings */
--text-2xl: 1.5rem;     /* 24px - Section headings */
--text-3xl: 1.875rem;   /* 30px - Page headings */
--text-4xl: 2.25rem;    /* 36px - Hero headings */

/* Line Heights */
--leading-tight: 1.25;
--leading-normal: 1.5;
--leading-relaxed: 1.625;

/* Font Weights */
--font-normal: 400;
--font-medium: 500;
--font-semibold: 600;
--font-bold: 700;
```

### **Typography Components**
```tsx
// Heading Component
const Heading = ({ level, children, className }: HeadingProps) => {
  const baseClasses = "font-semibold text-gray-900 leading-tight";
  
  const sizeClasses = {
    h1: "text-3xl md:text-4xl",
    h2: "text-2xl md:text-3xl",
    h3: "text-xl md:text-2xl",
    h4: "text-lg md:text-xl"
  };
  
  const Tag = level;
  
  return (
    <Tag className={`${baseClasses} ${sizeClasses[level]} ${className}`}>
      {children}
    </Tag>
  );
};

// Body Text Component
const Text = ({ size = 'base', weight = 'normal', children }: TextProps) => {
  return (
    <p className={`text-${size} font-${weight} text-gray-700 leading-normal`}>
      {children}
    </p>
  );
};
```

---

## 📐 **Spacing & Layout**

### **Spacing Scale**
```css
/* Spacing Scale (based on 4px grid) */
--space-0: 0;
--space-1: 0.25rem;   /* 4px */
--space-2: 0.5rem;    /* 8px */
--space-3: 0.75rem;   /* 12px */
--space-4: 1rem;      /* 16px */
--space-5: 1.25rem;   /* 20px */
--space-6: 1.5rem;    /* 24px */
--space-8: 2rem;      /* 32px */
--space-10: 2.5rem;   /* 40px */
--space-12: 3rem;     /* 48px */
--space-16: 4rem;     /* 64px */
--space-20: 5rem;     /* 80px */
```

### **Grid System**
```css
/* Container Sizes */
--container-sm: 640px;
--container-md: 768px;
--container-lg: 1024px;
--container-xl: 1280px;

/* Grid Layout */
.container {
  max-width: var(--container-xl);
  margin: 0 auto;
  padding: 0 var(--space-4);
}

@media (min-width: 640px) {
  .container { padding: 0 var(--space-6); }
}

@media (min-width: 1024px) {
  .container { padding: 0 var(--space-8); }
}
```

### **Layout Components**
```tsx
// Card Layout
const Card = ({ children, padding = 'default' }: CardProps) => {
  const paddingClasses = {
    sm: 'p-4',
    default: 'p-6',
    lg: 'p-8'
  };
  
  return (
    <div className={`
      bg-white rounded-lg border border-gray-200 shadow-sm
      ${paddingClasses[padding]}
    `}>
      {children}
    </div>
  );
};

// Stack Layout (Vertical spacing)
const Stack = ({ space = 4, children }: StackProps) => {
  return (
    <div className={`space-y-${space}`}>
      {children}
    </div>
  );
};
```

---

## 🧩 **Component Library**

### **Button Components**

```tsx
// Primary Button
const Button = ({ 
  variant = 'primary', 
  size = 'md', 
  children, 
  disabled,
  onClick 
}: ButtonProps) => {
  const baseClasses = "inline-flex items-center justify-center font-medium rounded-lg transition-colors focus:outline-none focus:ring-2 focus:ring-offset-2";
  
  const variantClasses = {
    primary: "bg-primary-blue text-white hover:bg-primary-blue-dark focus:ring-primary-blue",
    secondary: "bg-gray-100 text-gray-900 hover:bg-gray-200 focus:ring-gray-500",
    success: "bg-success-green text-white hover:bg-green-600 focus:ring-success-green",
    danger: "bg-danger-red text-white hover:bg-red-600 focus:ring-danger-red"
  };
  
  const sizeClasses = {
    sm: "px-3 py-2 text-sm",
    md: "px-4 py-2 text-base",
    lg: "px-6 py-3 text-lg"
  };
  
  return (
    <button
      className={`
        ${baseClasses}
        ${variantClasses[variant]}
        ${sizeClasses[size]}
        ${disabled ? 'opacity-50 cursor-not-allowed' : ''}
      `}
      disabled={disabled}
      onClick={onClick}
    >
      {children}
    </button>
  );
};
```

### **Score Display Components**

```tsx
// Score Badge
const ScoreBadge = ({ score }: { score: number }) => {
  const getScoreConfig = (score: number) => {
    if (score >= 80) return { color: 'success-green', label: 'Sangat Prospek', icon: '🟢' };
    if (score >= 60) return { color: 'score-good', label: 'Prospek Baik', icon: '🟡' };
    if (score >= 40) return { color: 'warning-orange', label: 'Cukup Prospek', icon: '🟠' };
    return { color: 'danger-red', label: 'Kurang Prospek', icon: '🔴' };
  };
  
  const config = getScoreConfig(score);
  
  return (
    <div className={`
      inline-flex items-center px-3 py-1 rounded-full text-sm font-medium
      bg-${config.color}/10 text-${config.color}
    `}>
      <span className="mr-1">{config.icon}</span>
      <span className="font-bold">{score}</span>
      <span className="ml-1">/ 100</span>
    </div>
  );
};

// Score Progress Bar
const ScoreProgress = ({ score, label }: ScoreProgressProps) => {
  return (
    <div className="w-full">
      <div className="flex justify-between items-center mb-2">
        <span className="text-sm font-medium text-gray-700">{label}</span>
        <span className="text-sm font-bold text-gray-900">{score}</span>
      </div>
      <div className="w-full bg-gray-200 rounded-full h-2">
        <div 
          className={`h-2 rounded-full transition-all duration-300`}
          style={{ 
            width: `${score}%`,
            backgroundColor: getScoreColor(score)
          }}
        />
      </div>
    </div>
  );
};
```

### **Map Components**

```tsx
// Location Pin Component
const LocationPin = ({ 
  score, 
  isSelected = false, 
  onClick 
}: LocationPinProps) => {
  const pinColor = getScoreColor(score);
  
  return (
    <div 
      className={`
        relative cursor-pointer transform transition-transform
        ${isSelected ? 'scale-125 z-10' : 'hover:scale-110'}
      `}
      onClick={onClick}
    >
      {/* Pin Icon */}
      <div 
        className="w-8 h-8 rounded-full border-2 border-white shadow-lg flex items-center justify-center"
        style={{ backgroundColor: pinColor }}
      >
        <span className="text-white text-xs font-bold">
          {Math.round(score)}
        </span>
      </div>
      
      {/* Pin Tail */}
      <div 
        className="absolute top-6 left-1/2 transform -translate-x-1/2 w-0 h-0"
        style={{
          borderLeft: '4px solid transparent',
          borderRight: '4px solid transparent',
          borderTop: `8px solid ${pinColor}`
        }}
      />
    </div>
  );
};

// Heatmap Legend
const HeatmapLegend = () => {
  return (
    <div className="bg-white p-4 rounded-lg shadow-lg">
      <h4 className="text-sm font-semibold text-gray-900 mb-3">
        Tingkat Prospek
      </h4>
      <div className="space-y-2">
        {[
          { color: 'var(--score-excellent)', label: 'Sangat Tinggi (80-100)' },
          { color: 'var(--score-good)', label: 'Tinggi (60-79)' },
          { color: 'var(--score-fair)', label: 'Sedang (40-59)' },
          { color: 'var(--score-poor)', label: 'Rendah (0-39)' }
        ].map((item, index) => (
          <div key={index} className="flex items-center">
            <div 
              className="w-4 h-4 rounded mr-2"
              style={{ backgroundColor: item.color }}
            />
            <span className="text-xs text-gray-600">{item.label}</span>
          </div>
        ))}
      </div>
    </div>
  );
};
```

### **Form Components**

```tsx
// Input Field
const Input = ({ 
  label, 
  error, 
  helper, 
  required,
  ...props 
}: InputProps) => {
  return (
    <div className="space-y-1">
      {label && (
        <label className="block text-sm font-medium text-gray-700">
          {label}
          {required && <span className="text-danger-red ml-1">*</span>}
        </label>
      )}
      
      <input
        className={`
          block w-full px-3 py-2 border rounded-md shadow-sm
          focus:outline-none focus:ring-2 focus:ring-primary-blue focus:border-primary-blue
          ${error ? 'border-danger-red' : 'border-gray-300'}
        `}
        {...props}
      />
      
      {helper && !error && (
        <p className="text-xs text-gray-500">{helper}</p>
      )}
      
      {error && (
        <p className="text-xs text-danger-red">{error}</p>
      )}
    </div>
  );
};

// Select Dropdown
const Select = ({ 
  label, 
  options, 
  placeholder = "Pilih opsi...",
  ...props 
}: SelectProps) => {
  return (
    <div className="space-y-1">
      {label && (
        <label className="block text-sm font-medium text-gray-700">
          {label}
        </label>
      )}
      
      <select
        className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-primary-blue focus:border-primary-blue"
        {...props}
      >
        <option value="">{placeholder}</option>
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
    </div>
  );
};
```

---

## 📱 **Responsive Design**

### **Breakpoint System**
```css
/* Mobile First Breakpoints */
--breakpoint-sm: 640px;   /* Small tablets */
--breakpoint-md: 768px;   /* Tablets */
--breakpoint-lg: 1024px;  /* Small laptops */
--breakpoint-xl: 1280px;  /* Desktops */
--breakpoint-2xl: 1536px; /* Large desktops */
```

### **Mobile-First Components**
```tsx
// Responsive Navigation
const Navigation = () => {
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  
  return (
    <nav className="bg-white border-b border-gray-200">
      <div className="container">
        <div className="flex justify-between items-center h-16">
          {/* Logo */}
          <div className="flex-shrink-0">
            <Logo />
          </div>
          
          {/* Desktop Menu */}
          <div className="hidden md:flex space-x-8">
            <NavLink href="/dashboard">Dashboard</NavLink>
            <NavLink href="/analyze">Analisis Lokasi</NavLink>
            <NavLink href="/pricing">Harga</NavLink>
          </div>
          
          {/* Mobile Menu Button */}
          <div className="md:hidden">
            <button
              onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
              className="p-2 rounded-md text-gray-400 hover:text-gray-500"
            >
              <MenuIcon className="h-6 w-6" />
            </button>
          </div>
        </div>
        
        {/* Mobile Menu */}
        {isMobileMenuOpen && (
          <div className="md:hidden border-t border-gray-200 py-4">
            <div className="space-y-2">
              <MobileNavLink href="/dashboard">Dashboard</MobileNavLink>
              <MobileNavLink href="/analyze">Analisis Lokasi</MobileNavLink>
              <MobileNavLink href="/pricing">Harga</MobileNavLink>
            </div>
          </div>
        )}
      </div>
    </nav>
  );
};
```

### **Responsive Map Layout**
```tsx
const MapLayout = ({ children }: MapLayoutProps) => {
  return (
    <div className="h-screen flex flex-col lg:flex-row">
      {/* Sidebar - Full width on mobile, sidebar on desktop */}
      <div className="w-full lg:w-96 bg-white border-b lg:border-r lg:border-b-0 border-gray-200 overflow-y-auto">
        <div className="p-4">
          {children.sidebar}
        </div>
      </div>
      
      {/* Map - Remaining space */}
      <div className="flex-1 relative">
        {children.map}
        
        {/* Floating Controls - Positioned for mobile */}
        <div className="absolute top-4 right-4 space-y-2">
          {children.controls}
        </div>
      </div>
    </div>
  );
};
```

---

## ♿ **Accessibility Guidelines**

### **Color Contrast**
```css
/* Ensure WCAG AA compliance (4.5:1 ratio) */
.text-primary { color: #1D4ED8; } /* 4.52:1 on white */
.text-secondary { color: #374151; } /* 9.21:1 on white */
.text-muted { color: #6B7280; } /* 4.69:1 on white */

/* High contrast mode support */
@media (prefers-contrast: high) {
  .text-primary { color: #000080; }
  .border-gray-200 { border-color: #000000; }
}
```

### **Focus Management**
```css
/* Visible focus indicators */
.focus-visible {
  outline: 2px solid var(--primary-blue);
  outline-offset: 2px;
}

/* Skip to content link */
.skip-link {
  position: absolute;
  top: -40px;
  left: 6px;
  background: var(--primary-blue);
  color: white;
  padding: 8px;
  text-decoration: none;
  border-radius: 4px;
  z-index: 1000;
}

.skip-link:focus {
  top: 6px;
}
```

### **Screen Reader Support**
```tsx
// Accessible Score Component
const AccessibleScore = ({ score, factors }: AccessibleScoreProps) => {
  const scoreLabel = getScoreLabel(score);
  
  return (
    <div role="region" aria-labelledby="score-heading">
      <h3 id="score-heading" className="sr-only">
        Hasil Analisis Lokasi
      </h3>
      
      <div 
        aria-label={`Skor lokasi ${score} dari 100, ${scoreLabel}`}
        role="img"
      >
        <ScoreBadge score={score} />
      </div>
      
      <div role="list" aria-label="Faktor-faktor yang mempengaruhi skor">
        {factors.map((factor, index) => (
          <div key={index} role="listitem">
            <span className="sr-only">
              {factor.type === 'positive' ? 'Faktor positif:' : 'Faktor negatif:'}
            </span>
            {factor.description}
          </div>
        ))}
      </div>
    </div>
  );
};
```

---

## 🌍 **Internationalization (i18n)**

### **Language Support**
```typescript
// Language configuration
const languages = {
  id: {
    name: 'Bahasa Indonesia',
    code: 'id-ID',
    direction: 'ltr'
  },
  en: {
    name: 'English',
    code: 'en-US', 
    direction: 'ltr'
  }
};

// Translation keys
const translations = {
  id: {
    'score.excellent': 'Sangat Prospek',
    'score.good': 'Prospek Baik',
    'score.fair': 'Cukup Prospek',
    'score.poor': 'Kurang Prospek',
    'factors.population': 'Kepadatan Penduduk',
    'factors.income': 'Daya Beli',
    'factors.competition': 'Tingkat Persaingan'
  },
  en: {
    'score.excellent': 'Excellent Prospect',
    'score.good': 'Good Prospect', 
    'score.fair': 'Fair Prospect',
    'score.poor': 'Poor Prospect',
    'factors.population': 'Population Density',
    'factors.income': 'Purchasing Power',
    'factors.competition': 'Competition Level'
  }
};
```

### **RTL Support (Future)**
```css
/* RTL support for future Arabic/Hebrew markets */
[dir="rtl"] .text-left { text-align: right; }
[dir="rtl"] .text-right { text-align: left; }
[dir="rtl"] .ml-2 { margin-left: 0; margin-right: 0.5rem; }
[dir="rtl"] .mr-2 { margin-right: 0; margin-left: 0.5rem; }
```

---

## 📊 **Design Tokens**

### **Token Structure**
```json
{
  "color": {
    "primary": {
      "50": "#eff6ff",
      "100": "#dbeafe", 
      "500": "#3b82f6",
      "600": "#2563eb",
      "900": "#1e3a8a"
    }
  },
  "spacing": {
    "xs": "4px",
    "sm": "8px",
    "md": "16px",
    "lg": "24px",
    "xl": "32px"
  },
  "typography": {
    "fontFamily": {
      "primary": ["Inter", "sans-serif"],
      "mono": ["JetBrains Mono", "monospace"]
    },
    "fontSize": {
      "xs": "12px",
      "sm": "14px", 
      "base": "16px",
      "lg": "18px",
      "xl": "20px"
    }
  }
}
```

---

## 🎭 **Animation & Interactions**

### **Micro-interactions**
```css
/* Smooth transitions */
.transition-smooth {
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}

/* Loading animations */
@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.animate-pulse {
  animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}

/* Score counting animation */
@keyframes countUp {
  from { transform: translateY(20px); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}

.animate-count-up {
  animation: countUp 0.6s ease-out;
}
```

### **Interactive States**
```tsx
// Hover and focus states
const InteractiveCard = ({ children, onClick }: InteractiveCardProps) => {
  return (
    <div 
      className="
        bg-white border border-gray-200 rounded-lg p-6 cursor-pointer
        transition-all duration-200 ease-in-out
        hover:border-primary-blue hover:shadow-md
        focus:outline-none focus:ring-2 focus:ring-primary-blue focus:ring-offset-2
        active:scale-98
      "
      onClick={onClick}
      tabIndex={0}
      role="button"
    >
      {children}
    </div>
  );
};
```

---

## 📋 **Design Checklist**

### **Component Checklist**
- [ ] **Responsive**: Works on mobile, tablet, desktop
- [ ] **Accessible**: WCAG AA compliant, keyboard navigable
- [ ] **Consistent**: Uses design tokens dan follows patterns
- [ ] **Performant**: Optimized for fast loading
- [ ] **Tested**: Cross-browser compatibility verified

### **Page Checklist**
- [ ] **Loading States**: Skeleton screens untuk async content
- [ ] **Error States**: Helpful error messages dengan recovery options
- [ ] **Empty States**: Guidance when no data available
- [ ] **Success States**: Clear confirmation untuk user actions
- [ ] **Mobile UX**: Touch-friendly, readable on small screens

### **Accessibility Checklist**
- [ ] **Color Contrast**: 4.5:1 ratio untuk normal text, 3:1 untuk large text
- [ ] **Focus Indicators**: Visible focus states untuk keyboard navigation
- [ ] **Alt Text**: Descriptive alt text untuk images
- [ ] **Headings**: Proper heading hierarchy (h1, h2, h3...)
- [ ] **Labels**: Form inputs have associated labels
- [ ] **ARIA**: Appropriate ARIA attributes untuk complex components

---

## 🔄 **Design System Maintenance**

### **Version Control**
- **Semantic Versioning**: Major.Minor.Patch (e.g., 1.2.3)
- **Breaking Changes**: Major version updates
- **New Components**: Minor version updates  
- **Bug Fixes**: Patch version updates

### **Documentation**
- **Component Library**: Storybook untuk component documentation
- **Design Guidelines**: Figma file dengan usage examples
- **Code Examples**: Copy-paste ready component code
- **Migration Guides**: Help developers update to new versions

### **Quality Assurance**
- **Design Reviews**: Weekly design system review meetings
- **Usage Audits**: Monthly audit of component usage across app
- **Performance Monitoring**: Track component bundle sizes
- **Accessibility Testing**: Automated dan manual accessibility testing

**Success Metrics:**
- **Consistency Score**: 95%+ components follow design system
- **Development Speed**: 30% faster component development
- **Accessibility Compliance**: 100% WCAG AA compliance
- **User Satisfaction**: 4.5+ rating untuk UI/UX
- **Maintenance Efficiency**: <10% time spent on design inconsistencies