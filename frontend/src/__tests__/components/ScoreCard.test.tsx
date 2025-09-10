/**
 * Tests for ScoreCard component
 */
import { render, screen } from '@testing-library/react'
import { ScoreCard } from '@/components/ScoreCard'
import { LocationScore } from '@/types'

const mockLocationScore: LocationScore = {
  score: 85,
  h3_id: '882a100855fffff',
  factors: [
    {
      name: 'Population Density',
      value: '12,000 people/km²',
      score: 80,
      description: 'Good population density for business',
      impact: 'positive'
    },
    {
      name: 'Competition Level',
      value: '3 competitors nearby',
      score: 70,
      description: 'Moderate competition in the area',
      impact: 'neutral'
    },
    {
      name: 'Risk Level',
      value: '3.2/10',
      score: 68,
      description: 'Low to moderate risk factors',
      impact: 'negative'
    }
  ],
  recommendation: 'This location shows strong potential for your coffee shop business.',
  confidence: 0.85
}

describe('ScoreCard', () => {
  it('renders the score correctly', () => {
    render(<ScoreCard score={mockLocationScore} loading={false} />)
    
    expect(screen.getByText('85')).toBeInTheDocument()
    expect(screen.getByText('/100')).toBeInTheDocument()
  })

  it('displays the recommendation', () => {
    render(<ScoreCard score={mockLocationScore} loading={false} />)
    
    expect(screen.getByText(mockLocationScore.recommendation)).toBeInTheDocument()
  })

  it('shows confidence level', () => {
    render(<ScoreCard score={mockLocationScore} loading={false} />)
    
    expect(screen.getByText('85%')).toBeInTheDocument()
    expect(screen.getByText('confidence')).toBeInTheDocument()
  })

  it('renders all factors', () => {
    render(<ScoreCard score={mockLocationScore} loading={false} />)
    
    mockLocationScore.factors.forEach(factor => {
      expect(screen.getByText(factor.name)).toBeInTheDocument()
      expect(screen.getByText(factor.value)).toBeInTheDocument()
      expect(screen.getByText(factor.description)).toBeInTheDocument()
    })
  })

  it('applies correct color scheme based on score', () => {
    // High score (green)
    const { rerender } = render(
      <ScoreCard score={{ ...mockLocationScore, score: 85 }} loading={false} />
    )
    expect(screen.getByTestId('score-indicator')).toHaveClass('bg-green-500')

    // Medium score (yellow)
    rerender(
      <ScoreCard score={{ ...mockLocationScore, score: 65 }} loading={false} />
    )
    expect(screen.getByTestId('score-indicator')).toHaveClass('bg-yellow-500')

    // Low score (red)
    rerender(
      <ScoreCard score={{ ...mockLocationScore, score: 45 }} loading={false} />
    )
    expect(screen.getByTestId('score-indicator')).toHaveClass('bg-red-500')
  })

  it('shows loading state', () => {
    render(<ScoreCard score={null} loading={true} />)
    
    expect(screen.getByTestId('score-card-skeleton')).toBeInTheDocument()
    expect(screen.getByText('Analyzing location...')).toBeInTheDocument()
  })

  it('handles missing score data', () => {
    render(<ScoreCard score={null} loading={false} />)
    
    expect(screen.getByText('No data available')).toBeInTheDocument()
  })

  it('renders factor impact icons correctly', () => {
    render(<ScoreCard score={mockLocationScore} loading={false} />)
    
    // Check for positive impact icon
    expect(screen.getByTestId('impact-positive')).toBeInTheDocument()
    // Check for neutral impact icon  
    expect(screen.getByTestId('impact-neutral')).toBeInTheDocument()
    // Check for negative impact icon
    expect(screen.getByTestId('impact-negative')).toBeInTheDocument()
  })

  it('is accessible', async () => {
    const { container } = render(<ScoreCard score={mockLocationScore} loading={false} />)
    
    // Check for proper heading structure
    expect(screen.getByRole('heading', { level: 2 })).toBeInTheDocument()
    
    // Check for proper list structure for factors
    expect(screen.getByRole('list')).toBeInTheDocument()
    
    // Check aria labels
    expect(screen.getByLabelText('Location Score')).toBeInTheDocument()
    expect(screen.getByLabelText('Confidence Level')).toBeInTheDocument()
  })

  it('handles extremely high scores', () => {
    const highScoreData = { ...mockLocationScore, score: 100 }
    render(<ScoreCard score={highScoreData} loading={false} />)
    
    expect(screen.getByText('100')).toBeInTheDocument()
    expect(screen.getByTestId('score-indicator')).toHaveClass('bg-green-500')
  })

  it('handles extremely low scores', () => {
    const lowScoreData = { ...mockLocationScore, score: 0 }
    render(<ScoreCard score={lowScoreData} loading={false} />)
    
    expect(screen.getByText('0')).toBeInTheDocument()
    expect(screen.getByTestId('score-indicator')).toHaveClass('bg-red-500')
  })
})
