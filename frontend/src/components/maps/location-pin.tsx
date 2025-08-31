"use client"

import { MapPin } from "lucide-react"
import { cn } from "@/lib/utils"

interface LocationPinProps {
  score?: number
  isSelected?: boolean
  onClick?: () => void
  className?: string
  size?: 'sm' | 'md' | 'lg'
}

export function LocationPin({
  score,
  isSelected = false,
  onClick,
  className,
  size = 'md'
}: LocationPinProps) {
  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-green-500'
    if (score >= 60) return 'text-yellow-500'
    if (score >= 40) return 'text-orange-500'
    return 'text-red-500'
  }

  const sizeClasses = {
    sm: 'w-4 h-4',
    md: 'w-6 h-6',
    lg: 'w-8 h-8'
  }

  return (
    <div
      className={cn(
        "flex items-center justify-center cursor-pointer transition-all hover:scale-110",
        isSelected && "scale-125",
        className
      )}
      onClick={onClick}
    >
      <MapPin
        className={cn(
          sizeClasses[size],
          score !== undefined ? getScoreColor(score) : 'text-primary',
          isSelected && 'drop-shadow-lg'
        )}
        fill="currentColor"
      />
      {score !== undefined && (
        <span className="absolute text-xs font-bold text-white mt-0.5">
          {Math.round(score)}
        </span>
      )}
    </div>
  )
}