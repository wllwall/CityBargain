import { httpGet, httpPost } from '@/http/http'

const BASE = import.meta.env.VITE_SERVER_BASEURL || 'http://127.0.0.1:8000'

export function apiListDiscounts(params: { lat: number, lng: number, category?: string, q?: string, openid?: string }) {
  debugger
  return httpGet<{ list: any[] }>(`${BASE}/v1/discounts`, params)
}

export function apiGetDiscount(id: string, params: { lat: number, lng: number, openid?: string }) {
  return httpGet<{ item: any }>(`${BASE}/v1/discounts/${id}`, params)
}

export function apiCreateDiscount(data: {
  merchantName: string
  discountContent: string
  category: string
  address: string
  phone?: string
  validTimeStart: string
  validTimeEnd: string
  latitude: number
  longitude: number
  publisher?: string
}) {
  return httpPost<{ id: string }>(`${BASE}/v1/discounts`, data)
}

export function apiListCollects(openid: string) {
  return httpGet<{ list: any[] }>(`${BASE}/v1/collects`, { openid })
}

export function apiToggleCollect(id: string, openid: string) {
  return httpPost<{ collected: boolean }>(`${BASE}/v1/collects/${id}/toggle`, { openid })
}
