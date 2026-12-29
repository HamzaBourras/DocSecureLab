import { render } from '@testing-library/react'

import App from '../App'
import { TOKEN_STORAGE_KEY } from '../api/client'
import { installFetchMock, type MockRoute } from './mockApi'

export function renderApp(
  initialPath: string,
  options: { token?: string; routes?: MockRoute[] } = {},
): void {
  if (options.routes) {
    installFetchMock(options.routes)
  }
  if (options.token) {
    window.localStorage.setItem(TOKEN_STORAGE_KEY, options.token)
  }
  window.history.pushState({}, '', initialPath)
  render(<App />)
}
