"use client"

import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { BUSINESS_CATEGORIES, BusinessCategory } from "@/lib/api"
import { cn } from "@/lib/utils"

interface CategorySelectorProps {
  value: BusinessCategory
  onValueChange: (value: BusinessCategory) => void
  placeholder?: string
  className?: string
  disabled?: boolean
}

export function CategorySelector({
  value,
  onValueChange,
  placeholder = "Pilih kategori bisnis",
  className,
  disabled = false
}: CategorySelectorProps) {
  return (
    <Select 
      value={value} 
      onValueChange={onValueChange}
      disabled={disabled}
    >
      <SelectTrigger className={cn("w-full", className)}>
        <SelectValue placeholder={placeholder} />
      </SelectTrigger>
      <SelectContent>
        {BUSINESS_CATEGORIES.map((category) => (
          <SelectItem key={category.value} value={category.value}>
            <div className="flex items-center space-x-3">
              <span className="text-lg">{getCategoryIcon(category.value)}</span>
              <div className="flex flex-col">
                <span className="font-medium">{category.label}</span>
                <span className="text-xs text-muted-foreground">
                  {getCategoryDescription(category.value)}
                </span>
              </div>
            </div>
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
}

// Helper function to get category icons and descriptions
function getCategoryIcon(category: BusinessCategory): string {
  const icons: Record<BusinessCategory, string> = {
    coffee_shop: "☕",
    restaurant: "🍽️",
    laundry: "👕",
    barbershop: "✂️",
    fried_chicken: "🍗"
  }
  
  return icons[category] || "📍"
}

function getCategoryDescription(category: BusinessCategory): string {
  const descriptions: Record<BusinessCategory, string> = {
    coffee_shop: "Kedai kopi dan minuman",
    restaurant: "Restoran dan rumah makan",
    laundry: "Jasa laundry dan cuci kering",
    barbershop: "Barbershop dan salon pria",
    fried_chicken: "Ayam goreng dan fast food"
  }
  
  return descriptions[category] || "Kategori bisnis"
}