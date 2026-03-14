'use client'

import { useAuthStore } from '@/store/auth'
import { Dashboard } from '@/components/dashboard/Dashboard'
import { LandingPage } from '@/components/layout/LandingPage'

export default function Home() {
  const { token } = useAuthStore()
  return token ? <Dashboard /> : <LandingPage />
}
