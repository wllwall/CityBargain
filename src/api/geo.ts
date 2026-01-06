import { httpGet } from '@/http/http'

const BASE = import.meta.env.VITE_SERVER_BASEURL || 'http://127.0.0.1:8000'

export function apiReverseGeocode(params: { lat: number, lng: number }) {
  return httpGet<{ city?: string, district?: string, province?: string }>(`${BASE}/v1/geocode/reverse`, params)
}
export function apiForwardGeocode(address: string) {
  return httpGet<{ lng?: number, lat?: number }>(`${BASE}/v1/geocode/forward`, { address })
}
