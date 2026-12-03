import { describe, expect, it } from 'vitest'
import { PROVIDER_BASE_URLS, isAllowedModelBaseUrl, isSafeProviderBaseUrl } from '@wyckoff/shared'

describe('provider constants', () => {
  it('uses the 1Route API gateway as the default base URL', () => {
    expect(PROVIDER_BASE_URLS['1route']).toBe('https://api.1route.dev/v1')
  })

  it('rejects unsafe server-side provider targets', () => {
    expect(isSafeProviderBaseUrl('https://api.openai.com/v1')).toBe(true)
    expect(isSafeProviderBaseUrl('http://api.openai.com/v1')).toBe(false)
    expect(isSafeProviderBaseUrl('https://127.0.0.1/v1')).toBe(false)
    expect(isSafeProviderBaseUrl('https://169.254.169.254/latest')).toBe(false)
    expect(isSafeProviderBaseUrl('https://user:pass@example.com/v1')).toBe(false)
    expect(isSafeProviderBaseUrl('https://example.com:8443/v1')).toBe(false)
  })

  it('allows the configured taoktao OpenAI-compatible gateway', () => {
    expect(isAllowedModelBaseUrl('https://api.taoktao.com/v1')).toBe(true)
  })

  it('allows any valid HTTPS URL as model base URL', () => {
    expect(isAllowedModelBaseUrl('https://any-custom-gateway.example.com/v1')).toBe(true)
    expect(isAllowedModelBaseUrl('https://ark.cn-beijing.volces.com/api/other')).toBe(true)
  })

  it('rejects invalid URLs', () => {
    expect(isAllowedModelBaseUrl('not-a-url')).toBe(false)
    expect(isAllowedModelBaseUrl('')).toBe(false)
  })
})
