"use client"

import React from 'react'
import { ScoreCard } from './score-card'
import { FactorsList } from './factors-list'
import { RecommendationPanel } from './recommendation-panel'
import { LocationScore } from '@/types'

// Test data
const testScore: LocationScore = {
  score: 85,
  h3_id: "test_hex",
  confidence: 0.9,
  recommendation: "Lokasi ini sangat cocok untuk membuka coffee shop dengan target pasar menengah ke atas.",
  factors: [
    {
      name: "Kepadatan Penduduk",
      value: "15,000 jiwa/km²",
      score: 9.0,
      description: "Area dengan kepadatan penduduk sangat tinggi, ideal untuk bisnis dengan target pasar luas",
      impact: "positive"
    },
    {
      name: "Tingkat Persaingan",
      value: "2 kompetitor",
      score: 7.5,
      description: "Kompetisi moderat, masih ada ruang untuk bisnis baru dengan diferensiasi yang tepat",
      impact: "negative"
    },
    {
      name: "Aksesibilitas",
      value: "Sangat Baik",
      score: 8.8,
      description: "Lokasi mudah diakses dengan transportasi umum dan jalan raya utama",
      impact: "positive"
    }
  ]
}

export function ComponentTest() {
  const [testState, setTestState] = React.useState<'loading' | 'success' | 'error' | 'empty'>('empty')

  const handleTest = (state: typeof testState) => {
    setTestState(state)
  }

  return (
    <div className="max-w-4xl mx-auto p-4 space-y-6">
      <div className="text-center space-y-4">
        <h2 className="text-xl font-bold">Component Test Suite</h2>
        <div className="flex flex-wrap justify-center gap-2">
          <button
            onClick={() => handleTest('empty')}
            className="px-3 py-1 text-sm bg-gray-200 hover:bg-gray-300 rounded"
          >
            Empty State
          </button>
          <button
            onClick={() => handleTest('loading')}
            className="px-3 py-1 text-sm bg-blue-200 hover:bg-blue-300 rounded"
          >
            Loading State
          </button>
          <button
            onClick={() => handleTest('success')}
            className="px-3 py-1 text-sm bg-green-200 hover:bg-green-300 rounded"
          >
            Success State
          </button>
          <button
            onClick={() => handleTest('error')}
            className="px-3 py-1 text-sm bg-red-200 hover:bg-red-300 rounded"
          >
            Error State
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ScoreCard
          score={testState === 'success' ? testScore : undefined}
          loading={testState === 'loading'}
          error={testState === 'error' ? 'Test error message' : null}
          onRetry={() => console.log('Retry clicked')}
          isOffline={testState === 'error'}
        />
        
        <FactorsList
          factors={testState === 'success' ? testScore.factors : []}
          loading={testState === 'loading'}
          error={testState === 'error' ? 'Test error message' : null}
          onRetry={() => console.log('Retry clicked')}
        />
      </div>

      <RecommendationPanel
        score={testState === 'success' ? testScore : undefined}
        loading={testState === 'loading'}
        error={testState === 'error' ? 'Test error message' : null}
        onRetry={() => console.log('Retry clicked')}
      />
    </div>
  )
}