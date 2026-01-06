import type { CollectList, DiscountItem, LocalLocation } from '@/types/local'
import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { apiCreateDiscount, apiGetDiscount, apiListCollects, apiListDiscounts, apiToggleCollect } from '@/api/discount'
import { nowDateTime } from '@/utils/date'
import { toDistanceText } from '@/utils/location'
import { STORAGE_KEYS } from '@/utils/storage'

export const useDiscountStore = defineStore('discount', () => {
  const discounts = ref<DiscountItem[]>([])
  const collects = ref<CollectList>([])
  const published = ref<DiscountItem[]>([])
  const categories = ref<string[]>(['餐饮', '生鲜', '便利店', '小吃', '其他'])

  const currentCategory = ref<string>('全部')
  const keyword = ref<string>('')
  const userLocation = ref<LocalLocation | undefined>(undefined)

  const filtered = computed(() => {
    let list = discounts.value.slice()
    if (currentCategory.value && currentCategory.value !== '全部') {
      list = list.filter(i => i.category === currentCategory.value)
    }
    if (keyword.value.trim()) {
      const k = keyword.value.trim()
      list = list.filter(i => i.merchantName.includes(k) || i.discountContent.includes(k))
    }
    return list.sort((a, b) => {
      const da = Number.parseFloat(a.distance)
      const db = Number.parseFloat(b.distance)
      return da - db
    })
  })

  const fetchList = async (lat: number, lng: number, openid?: string) => {
    try {
      const res = await apiListDiscounts({ lat, lng, category: currentCategory.value === '全部' ? undefined : currentCategory.value, q: keyword.value || undefined, openid })
      const list = res?.list || []
      discounts.value = list.map((d: any) => ({
        id: d.id,
        merchantName: d.merchantName,
        discountContent: d.discountContent,
        category: d.category,
        address: d.address,
        phone: d.phone,
        validTime: d.validTime,
        publishTime: d.publishTime,
        latitude: d.latitude,
        longitude: d.longitude,
        distance: d.distance,
        isCollected: d.isCollected,
        publisher: d.publisher,
      }))
    }
    catch {
      initDemoData()
    }
  }

  const setUserLocation = (loc?: LocalLocation) => {
    userLocation.value = loc
    if (!loc)
      return
    discounts.value = discounts.value.map(d => ({
      ...d,
      distance: toDistanceText(loc.latitude, loc.longitude, d.latitude, d.longitude),
    }))
  }

  const setCategory = (cat: string) => {
    currentCategory.value = cat
  }

  const setKeyword = (k: string) => {
    keyword.value = k
  }

  const initDemoData = () => {
    if (discounts.value.length)
      return
    const base: DiscountItem[] = [
      {
        id: `${Date.now()}-1`,
        merchantName: '街角奶茶店',
        discountContent: '第二杯半价',
        category: '餐饮',
        address: 'XX路12号',
        validTime: { start: '2026-01-01', end: '2026-01-31' },
        publishTime: nowDateTime(),
        latitude: 39.9042,
        longitude: 116.4074,
        distance: '0m',
        isCollected: false,
        phone: '010-88888888',
      },
      {
        id: `${Date.now()}-2`,
        merchantName: '社区生鲜店',
        discountContent: '蔬菜满20减5',
        category: '生鲜',
        address: 'XX街45号',
        validTime: { start: '2026-01-05', end: '2026-02-05' },
        publishTime: nowDateTime(),
        latitude: 39.90,
        longitude: 116.40,
        distance: '0m',
        isCollected: false,
      },
    ]
    discounts.value = base
    if (userLocation.value) {
      setUserLocation(userLocation.value)
    }
  }

  const addDiscount = (item: DiscountItem) => {
    discounts.value.unshift(item)
  }

  const fetchDetail = async (id: string, lat: number, lng: number, openid?: string) => {
    try {
      const res = await apiGetDiscount(id, { lat, lng, openid })
      const d = res?.item
      if (!d)
        return undefined
      return {
        id: d.id,
        merchantName: d.merchantName,
        discountContent: d.discountContent,
        category: d.category,
        address: d.address,
        phone: d.phone,
        validTime: d.validTime,
        publishTime: d.publishTime,
        latitude: d.latitude,
        longitude: d.longitude,
        distance: d.distance,
        isCollected: d.isCollected,
        publisher: d.publisher,
      } as DiscountItem
    }
    catch {
      return discounts.value.find(i => i.id === id)
    }
  }

  const toggleCollect = (id: string) => {
    const idx = discounts.value.findIndex(i => i.id === id)
    if (idx !== -1) {
      const item = discounts.value[idx]
      item.isCollected = !item.isCollected
      if (item.isCollected) {
        collects.value.unshift(item)
        uni.showToast({ title: '收藏成功', icon: 'success' })
      }
      else {
        const cIdx = collects.value.findIndex(i => i.id === id)
        if (cIdx !== -1)
          collects.value.splice(cIdx, 1)
        uni.showToast({ title: '已取消收藏', icon: 'none' })
      }
    }
  }

  const toggleCollectRemote = async (id: string, openid: string) => {
    try {
      const res = await apiToggleCollect(id, openid)
      const collected = res?.collected
      const dIdx = discounts.value.findIndex(i => i.id === id)
      if (dIdx !== -1)
        discounts.value[dIdx].isCollected = collected
      if (collected) {
        const item = discounts.value.find(i => i.id === id)
        if (item)
          collects.value.unshift(item)
        uni.showToast({ title: '收藏成功', icon: 'success' })
      }
      else {
        const cIdx = collects.value.findIndex(i => i.id === id)
        if (cIdx !== -1)
          collects.value.splice(cIdx, 1)
        uni.showToast({ title: '已取消收藏', icon: 'none' })
      }
    }
    catch {
      toggleCollect(id)
    }
  }

  const removeCollect = (id: string) => {
    const cIdx = collects.value.findIndex(i => i.id === id)
    if (cIdx !== -1) {
      collects.value.splice(cIdx, 1)
      const dIdx = discounts.value.findIndex(i => i.id === id)
      if (dIdx !== -1)
        discounts.value[dIdx].isCollected = false
      uni.showToast({ title: '已删除收藏', icon: 'none' })
    }
  }

  const addPublished = (item: DiscountItem) => {
    published.value.unshift(item)
    addDiscount(item)
  }

  const createRemote = async (item: DiscountItem) => {
    try {
      const res = await apiCreateDiscount({
        merchantName: item.merchantName,
        discountContent: item.discountContent,
        category: item.category,
        address: item.address,
        phone: item.phone,
        validTimeStart: item.validTime.start,
        validTimeEnd: item.validTime.end,
        latitude: item.latitude,
        longitude: item.longitude,
        publisher: item.publisher,
      })
      return res?.id
    }
    catch {
      return undefined
    }
  }

  const fetchCollects = async (openid: string) => {
    try {
      const res = await apiListCollects(openid)
      const list = res?.list || []
      collects.value = list.map((d: any) => ({
        id: d.id,
        merchantName: d.merchantName,
        discountContent: d.discountContent,
        category: d.category,
        address: d.address,
        phone: d.phone,
        validTime: d.validTime,
        publishTime: d.publishTime,
        latitude: d.latitude,
        longitude: d.longitude,
        distance: '0m',
        isCollected: true,
        publisher: d.publisher,
      }))
    }
    catch {}
  }

  return {
    discounts,
    collects,
    published,
    categories,
    currentCategory,
    keyword,
    filtered,
    userLocation,
    fetchList,
    setUserLocation,
    setCategory,
    setKeyword,
    initDemoData,
    addDiscount,
    fetchDetail,
    toggleCollect,
    toggleCollectRemote,
    removeCollect,
    addPublished,
    createRemote,
    fetchCollects,
  }
}, {
  persist: {
    key: 'discount_store',
    storage: {
      getItem: uni.getStorageSync,
      setItem: uni.setStorageSync,
    },
    paths: ['discounts', 'collects', 'published'],
  },
})
