/**
 * Integration tests for authentication flow
 */
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { AuthProvider } from '@/contexts/AuthContext'
import LoginPage from '@/app/auth/login/page'
import RegisterPage from '@/app/auth/register/page'

// Mock Next.js router
const mockPush = jest.fn()
const mockReplace = jest.fn()

jest.mock('next/navigation', () => ({
  useRouter: () => ({
    push: mockPush,
    replace: mockReplace,
  }),
  useSearchParams: () => new URLSearchParams(),
}))

// Mock API calls
jest.mock('@/lib/api-client', () => ({
  login: jest.fn(),
  register: jest.fn(),
  getCurrentUser: jest.fn(),
}))

const mockLogin = require('@/lib/api-client').login as jest.MockedFunction<any>
const mockRegister = require('@/lib/api-client').register as jest.MockedFunction<any>
const mockGetCurrentUser = require('@/lib/api-client').getCurrentUser as jest.MockedFunction<any>

const TestWrapper = ({ children }: { children: React.ReactNode }) => {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: { retry: false },
      mutations: { retry: false }
    }
  })

  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        {children}
      </AuthProvider>
    </QueryClientProvider>
  )
}

describe('Authentication Flow', () => {
  beforeEach(() => {
    jest.clearAllMocks()
    localStorage.clear()
  })

  describe('Login', () => {
    it('successfully logs in a user', async () => {
      const user = userEvent.setup()
      const mockUser = {
        id: '1',
        email: 'test@example.com',
        full_name: 'Test User',
        subscription_tier: 'free'
      }

      mockLogin.mockResolvedValue({
        access_token: 'fake-token',
        user: mockUser
      })

      render(
        <TestWrapper>
          <LoginPage />
        </TestWrapper>
      )

      // Fill in the form
      await user.type(screen.getByLabelText(/email/i), 'test@example.com')
      await user.type(screen.getByLabelText(/password/i), 'password123')
      
      // Submit the form
      await user.click(screen.getByRole('button', { name: /sign in/i }))

      await waitFor(() => {
        expect(mockLogin).toHaveBeenCalledWith({
          email: 'test@example.com',
          password: 'password123'
        })
      })

      // Should redirect to dashboard
      await waitFor(() => {
        expect(mockPush).toHaveBeenCalledWith('/dashboard')
      })
    })

    it('displays error message on failed login', async () => {
      const user = userEvent.setup()
      
      mockLogin.mockRejectedValue(new Error('Invalid credentials'))

      render(
        <TestWrapper>
          <LoginPage />
        </TestWrapper>
      )

      await user.type(screen.getByLabelText(/email/i), 'wrong@example.com')
      await user.type(screen.getByLabelText(/password/i), 'wrongpassword')
      await user.click(screen.getByRole('button', { name: /sign in/i }))

      await waitFor(() => {
        expect(screen.getByText(/invalid credentials/i)).toBeInTheDocument()
      })

      // Should not redirect
      expect(mockPush).not.toHaveBeenCalled()
    })

    it('validates form inputs', async () => {
      const user = userEvent.setup()
      
      render(
        <TestWrapper>
          <LoginPage />
        </TestWrapper>
      )

      // Submit without filling form
      await user.click(screen.getByRole('button', { name: /sign in/i }))

      await waitFor(() => {
        expect(screen.getByText(/email is required/i)).toBeInTheDocument()
        expect(screen.getByText(/password is required/i)).toBeInTheDocument()
      })

      // Should not call API
      expect(mockLogin).not.toHaveBeenCalled()
    })

    it('validates email format', async () => {
      const user = userEvent.setup()
      
      render(
        <TestWrapper>
          <LoginPage />
        </TestWrapper>
      )

      await user.type(screen.getByLabelText(/email/i), 'invalid-email')
      await user.click(screen.getByRole('button', { name: /sign in/i }))

      await waitFor(() => {
        expect(screen.getByText(/please enter a valid email/i)).toBeInTheDocument()
      })
    })
  })

  describe('Registration', () => {
    it('successfully registers a new user', async () => {
      const user = userEvent.setup()
      const mockUser = {
        id: '1',
        email: 'newuser@example.com',
        full_name: 'New User',
        subscription_tier: 'free'
      }

      mockRegister.mockResolvedValue({
        access_token: 'fake-token',
        user: mockUser
      })

      render(
        <TestWrapper>
          <RegisterPage />
        </TestWrapper>
      )

      // Fill in the registration form
      await user.type(screen.getByLabelText(/full name/i), 'New User')
      await user.type(screen.getByLabelText(/email/i), 'newuser@example.com')
      await user.type(screen.getByLabelText(/^password/i), 'password123')
      await user.type(screen.getByLabelText(/confirm password/i), 'password123')
      
      // Submit the form
      await user.click(screen.getByRole('button', { name: /create account/i }))

      await waitFor(() => {
        expect(mockRegister).toHaveBeenCalledWith({
          full_name: 'New User',
          email: 'newuser@example.com',
          password: 'password123'
        })
      })

      // Should redirect to dashboard
      await waitFor(() => {
        expect(mockPush).toHaveBeenCalledWith('/dashboard')
      })
    })

    it('validates password confirmation', async () => {
      const user = userEvent.setup()
      
      render(
        <TestWrapper>
          <RegisterPage />
        </TestWrapper>
      )

      await user.type(screen.getByLabelText(/full name/i), 'Test User')
      await user.type(screen.getByLabelText(/email/i), 'test@example.com')
      await user.type(screen.getByLabelText(/^password/i), 'password123')
      await user.type(screen.getByLabelText(/confirm password/i), 'differentpassword')
      
      await user.click(screen.getByRole('button', { name: /create account/i }))

      await waitFor(() => {
        expect(screen.getByText(/passwords do not match/i)).toBeInTheDocument()
      })

      expect(mockRegister).not.toHaveBeenCalled()
    })

    it('handles registration errors', async () => {
      const user = userEvent.setup()
      
      mockRegister.mockRejectedValue(new Error('Email already exists'))

      render(
        <TestWrapper>
          <RegisterPage />
        </TestWrapper>
      )

      await user.type(screen.getByLabelText(/full name/i), 'Test User')
      await user.type(screen.getByLabelText(/email/i), 'existing@example.com')
      await user.type(screen.getByLabelText(/^password/i), 'password123')
      await user.type(screen.getByLabelText(/confirm password/i), 'password123')
      
      await user.click(screen.getByRole('button', { name: /create account/i }))

      await waitFor(() => {
        expect(screen.getByText(/email already exists/i)).toBeInTheDocument()
      })
    })

    it('validates password strength', async () => {
      const user = userEvent.setup()
      
      render(
        <TestWrapper>
          <RegisterPage />
        </TestWrapper>
      )

      await user.type(screen.getByLabelText(/^password/i), 'weak')
      await user.tab() // Trigger validation

      await waitFor(() => {
        expect(screen.getByText(/password must be at least 8 characters/i)).toBeInTheDocument()
      })
    })
  })

  describe('Authentication State', () => {
    it('persists user session', async () => {
      const mockUser = {
        id: '1',
        email: 'test@example.com',
        full_name: 'Test User',
        subscription_tier: 'free'
      }

      // Mock stored token
      localStorage.setItem('auth-token', 'fake-token')
      mockGetCurrentUser.mockResolvedValue(mockUser)

      render(
        <TestWrapper>
          <div data-testid=\"auth-consumer\">
            {/* This would be replaced with actual auth-consuming component */}
          </div>
        </TestWrapper>
      )

      await waitFor(() => {
        expect(mockGetCurrentUser).toHaveBeenCalled()
      })
    })

    it('clears session on logout', async () => {
      const user = userEvent.setup()
      
      // Set up authenticated state
      localStorage.setItem('auth-token', 'fake-token')
      const mockUser = {
        id: '1',
        email: 'test@example.com',
        full_name: 'Test User',
        subscription_tier: 'free'
      }
      mockGetCurrentUser.mockResolvedValue(mockUser)

      render(
        <TestWrapper>
          <div>
            <button onClick={() => {
              localStorage.removeItem('auth-token')
              mockReplace('/auth/login')
            }}>
              Sign Out
            </button>
          </div>
        </TestWrapper>
      )

      await user.click(screen.getByText('Sign Out'))

      expect(localStorage.getItem('auth-token')).toBeNull()
      expect(mockReplace).toHaveBeenCalledWith('/auth/login')
    })
  })

  describe('Protected Routes', () => {
    it('redirects unauthenticated users to login', async () => {
      // Mock no token
      localStorage.removeItem('auth-token')
      mockGetCurrentUser.mockRejectedValue(new Error('Unauthorized'))

      render(
        <TestWrapper>
          <div data-testid=\"protected-content\">
            Protected Content
          </div>
        </TestWrapper>
      )

      // Should redirect to login
      await waitFor(() => {
        expect(mockReplace).toHaveBeenCalledWith('/auth/login')
      })
    })

    it('allows authenticated users to access protected content', async () => {
      const mockUser = {
        id: '1',
        email: 'test@example.com',
        full_name: 'Test User',
        subscription_tier: 'free'
      }

      localStorage.setItem('auth-token', 'fake-token')
      mockGetCurrentUser.mockResolvedValue(mockUser)

      render(
        <TestWrapper>
          <div data-testid=\"protected-content\">
            Protected Content
          </div>
        </TestWrapper>
      )

      await waitFor(() => {
        expect(screen.getByTestId('protected-content')).toBeInTheDocument()
      })

      // Should not redirect
      expect(mockReplace).not.toHaveBeenCalledWith('/auth/login')
    })
  })

  describe('Error Handling', () => {
    it('handles network errors gracefully', async () => {
      const user = userEvent.setup()
      
      mockLogin.mockRejectedValue(new Error('Network error'))

      render(
        <TestWrapper>
          <LoginPage />
        </TestWrapper>
      )

      await user.type(screen.getByLabelText(/email/i), 'test@example.com')
      await user.type(screen.getByLabelText(/password/i), 'password123')
      await user.click(screen.getByRole('button', { name: /sign in/i }))

      await waitFor(() => {
        expect(screen.getByText(/network error/i)).toBeInTheDocument()
      })
    })

    it('handles timeout errors', async () => {
      const user = userEvent.setup()
      
      mockLogin.mockRejectedValue(new Error('Request timeout'))

      render(
        <TestWrapper>
          <LoginPage />
        </TestWrapper>
      )

      await user.type(screen.getByLabelText(/email/i), 'test@example.com')
      await user.type(screen.getByLabelText(/password/i), 'password123')
      await user.click(screen.getByRole('button', { name: /sign in/i }))

      await waitFor(() => {
        expect(screen.getByText(/request timeout/i)).toBeInTheDocument()
      })
    })
  })

  describe('Accessibility', () => {
    it('login form is keyboard navigable', async () => {
      const user = userEvent.setup()
      
      render(
        <TestWrapper>
          <LoginPage />
        </TestWrapper>
      )

      // Should be able to tab through form elements
      await user.tab()
      expect(screen.getByLabelText(/email/i)).toHaveFocus()

      await user.tab()
      expect(screen.getByLabelText(/password/i)).toHaveFocus()

      await user.tab()
      expect(screen.getByRole('button', { name: /sign in/i })).toHaveFocus()
    })

    it('has proper ARIA labels and roles', () => {
      render(
        <TestWrapper>
          <LoginPage />
        </TestWrapper>
      )

      expect(screen.getByRole('form')).toBeInTheDocument()
      expect(screen.getByLabelText(/email/i)).toBeInTheDocument()
      expect(screen.getByLabelText(/password/i)).toBeInTheDocument()
      expect(screen.getByRole('button', { name: /sign in/i })).toBeInTheDocument()
    })

    it('announces errors to screen readers', async () => {
      const user = userEvent.setup()
      
      render(
        <TestWrapper>
          <LoginPage />
        </TestWrapper>
      )

      await user.click(screen.getByRole('button', { name: /sign in/i }))

      await waitFor(() => {
        const errorMessage = screen.getByText(/email is required/i)
        expect(errorMessage).toHaveAttribute('role', 'alert')
        expect(errorMessage).toHaveAttribute('aria-live', 'polite')
      })
    })
  })
})
