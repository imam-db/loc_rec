"use client"

import { MapPin, Star } from "lucide-react"
import { cn } from "@/lib/utils"

interface LocationPinProps {
  score?: number
  isSelected?: boolean
  onClick?: () => void
  className?: string
  size?: 'sm' | 'md' | 'lg'
  showScore?: boolean
  label?: string
  variant?: 'default' | 'numbered' | 'scored'
}

export function LocationPin({
  score,
  isSelected = false,
  onClick,
  className,
  size = 'md',
  showScore = true,
  label,
  variant = 'default'
}: LocationPinProps) {
  const getScoreColor = (score: number) => {
    if (score >= 80) return 'bg-green-500 border-green-600 shadow-green-200'
    if (score >= 60) return 'bg-yellow-500 border-yellow-600 shadow-yellow-200'
    if (score >= 40) return 'bg-orange-500 border-orange-600 shadow-orange-200'
    return 'bg-red-500 border-red-600 shadow-red-200'
  }

  const getScoreTextColor = (score: number) => {
    if (score >= 80) return 'text-green-600'
    if (score >= 60) return 'text-yellow-600'
    if (score >= 40) return 'text-orange-600'
    return 'text-red-600'
  }

  const getScoreLabel = (score: number) => {
    if (score >= 80) return 'Sangat Baik'
    if (score >= 60) return 'Baik'
    if (score >= 40) return 'Cukup'
    return 'Kurang'
  }

  const sizeClasses = {
    sm: 'w-6 h-6 text-xs',
    md: 'w-8 h-8 text-sm',
    lg: 'w-10 h-10 text-base'
  }

  if (variant === 'numbered') {
    return (
      <div
        className={cn(
          "flex items-center justify-center cursor-pointer transition-all hover:scale-110 rounded-full border-2 border-white shadow-lg bg-primary text-white font-bold",
          sizeClasses[size],
          isSelected && "scale-125 ring-2 ring-primary ring-offset-2",
          className
        )}
        onClick={onClick}
      >
        {label}
      </div>
    )
  }

  if (variant === 'scored' && score !== undefined) {
    return (
      <div
        className={cn(
          "flex flex-col items-center cursor-pointer transition-all hover:scale-110",
          isSelected && "scale-125",
          className
        )}
        onClick={onClick}
      >
        <div
          className={cn(
            "flex items-center justify-center rounded-full border-2 border-white shadow-lg text-white font-bold",
            sizeClasses[size],
            getScoreColor(score),
            isSelected && "ring-2 ring-offset-2 ring-primary"
          )}
        >
          {Math.round(score)}
        </div>
        {showScore && (
          <div className="mt-1 px-2 py-0.5 bg-white rounded-full shadow-sm border">
            <div className="flex items-center space-x-1">
              <Star className="h-3 w-3 fill-current text-yellow-400" />
              <span className={cn("text-xs font-medium", getScoreTextColor(score))}>
                {Math.round(score)}
              </span>
              <span className="text-xs text-muted-foreground">
                ({getScoreLabel(score)})
              </span>
            </div>
          </div>
        )}
      </div>
    )
  }

  // Default variant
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
          size === 'sm' ? 'w-5 h-5' : size === 'md' ? 'w-6 h-6' : 'w-8 h-8',
          score !== undefined ? getScoreTextColor(score) : 'text-primary',
          isSelected && 'drop-shadow-lg'
        )}
        fill="currentColor"
      />
      {score !== undefined && showScore && (
        <span className="absolute text-xs font-bold text-white mt-0.5">
          {Math.round(score)}
        </span>
      )}
    </div>
  )
}