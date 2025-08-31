"use client"

import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { useLocationStore } from "@/stores/location-store"
import { useAuthStore } from "@/stores/auth-store"

export function TestComponent() {
  const { selectedCategory, setSelectedCategory } = useLocationStore()
  const { isAuthenticated } = useAuthStore()

  return (
    <Card className="w-full max-w-md">
      <CardHeader>
        <CardTitle>Component Test</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <p>Selected Category: {selectedCategory}</p>
        <p>Authenticated: {isAuthenticated ? 'Yes' : 'No'}</p>
        <Button onClick={() => setSelectedCategory('restaurant')}>
          Change Category
        </Button>
      </CardContent>
    </Card>
  )
}