<script lang="ts" setup>
import type { LocalLocation, LocalUserInfo } from '@/types/local'
import { apiForwardGeocode, apiReverseGeocode } from '@/api/geo'
import chinaRegions from '@/data/china-regions.json'
import staticRegionsData from '@/static/json.json'

import { useDiscountStore } from '@/store/discount'
import { getStorage, setStorage, STORAGE_KEYS } from '@/utils/storage'
import { safeAreaInsets } from '@/utils/systemInfo'

defineOptions({ name: 'Home' })
definePage({
  type: 'home',
  style: {
    navigationStyle: 'custom',
    navigationBarTitleText: '首页',
  },
})

const store = useDiscountStore()
const loading = ref(true)
const showLocationBanner = ref(false)
const region = ref<string>('')
const search = ref('')
const categories = computed(() => ['全部', ...store.categories])
const openid = computed(() => {
  const info = getStorage<LocalUserInfo>(STORAGE_KEYS.localUser)
  return info?.openid
})
const pageNum = ref(1)
const pageSize = ref(10)
const refreshing = ref(false)
const loadingMore = ref(false)
const hasMore = computed(() => pageNum.value * pageSize.value < store.filtered.length)
const paged = computed(() => store.filtered.slice(0, pageNum.value * pageSize.value))
const currentLoc = computed(() => {
  const loc = store.userLocation
  if (!loc)
    return '未定位'
  const c = loc.city || '未知城市'
  const d = loc.district || ''
  const lat = loc.latitude?.toFixed(4)
  const lng = loc.longitude?.toFixed(4)
  return `${c}${d ? ` ${d}` : ''} (${lat}, ${lng})`
})
const regionTree = ref<any[]>(chinaRegions as any)
const selectedCity = ref<string>('')
const selectedDistrict = ref<string>('')
const selectedArea = ref<string>('')
const staticRegions = ref<Array<{ province: string, citys: Array<{ city: string, areas?: Array<{ area: string }> }> }>>([])
const cityList = computed(() => {
  const regs = staticRegions.value
  if (regs && regs.length)
    return regs.map(p => p.province)
  return (regionTree.value || []).map((p: any) => p.text)
})
const districtList = computed(() => {
  const regs = staticRegions.value
  if (regs && regs.length) {
    const prov = regs.find(p => p.province === selectedCity.value)
    return (prov?.citys || []).map(c => c.city)
  }
  const idx = (regionTree.value || []).findIndex((p: any) => p.text === selectedCity.value)
  const children = idx >= 0 ? (regionTree.value[idx]?.children || []) : []
  return children.map((c: any) => c.text)
})
const areaList = computed(() => {
  const regs = staticRegions.value
  if (regs && regs.length) {
    const prov = regs.find(p => p.province === selectedCity.value)
    const city = (prov?.citys || []).find(c => c.city === selectedDistrict.value)
    return (city?.areas || []).map(a => a.area)
  }
  return []
})

async function tryLogin() {
  const info = getStorage<LocalUserInfo>(STORAGE_KEYS.localUser)
  if (!info) {
    uni.showModal({
      title: '登录提示',
      content: '需要授权昵称与头像以区分用户',
      success: (res) => {
        if (res.confirm) {
          const mock: LocalUserInfo = {
            openid: `${Date.now()}`,
            nickname: '游客',
            avatar: '/static/images/default-avatar.png',
          }
          setStorage(STORAGE_KEYS.localUser, mock)
          uni.showToast({ title: '授权成功', icon: 'success' })
          requestLocation()
        }
        else {
          showLocationBanner.value = true
          const hz: LocalLocation = {
            city: '杭州市',
            district: '',
            latitude: 30.2741,
            longitude: 120.1551,
          }
          store.setUserLocation(hz)
          store.fetchList(hz.latitude, hz.longitude, openid.value)
          setStorage(STORAGE_KEYS.localUser, { openid: `${Date.now()}`, nickname: '游客', avatar: '/static/images/default-avatar.png', location: hz } as any)
        }
      },
    })
  }
  else {
    requestLocation()
  }
}

function requestLocation() {
  uni.getLocation({
    type: 'gcj02',
    success: (res) => {
      const loc: LocalLocation = {
        city: '',
        district: '',
        latitude: res.latitude,
        longitude: res.longitude,
      }
      store.setUserLocation(loc)
      store.fetchList(loc.latitude, loc.longitude, openid.value)
      apiReverseGeocode({ lat: loc.latitude, lng: loc.longitude }).then((r) => {
        const city = r?.city || ''
        const district = r?.district || ''
        const nextLoc: LocalLocation = { ...loc, city, district }
        store.setUserLocation(nextLoc)
        const u2 = getStorage<LocalUserInfo>(STORAGE_KEYS.localUser)
        if (u2)
          setStorage(STORAGE_KEYS.localUser, { ...u2, location: nextLoc })
      }).catch(() => {})
      const u = getStorage<LocalUserInfo>(STORAGE_KEYS.localUser)
      if (u) {
        const next = { ...u, location: loc }
        setStorage(STORAGE_KEYS.localUser, next)
      }
      showLocationBanner.value = false
    },
    fail: () => {
      const tryBrowser = typeof navigator !== 'undefined' && navigator.geolocation
      if (tryBrowser) {
        navigator.geolocation.getCurrentPosition((pos) => {
          const loc: LocalLocation = {
            city: '',
            district: '',
            latitude: pos.coords.latitude,
            longitude: pos.coords.longitude,
          }
          store.setUserLocation(loc)
          store.fetchList(loc.latitude, loc.longitude, openid.value)
          apiReverseGeocode({ lat: loc.latitude, lng: loc.longitude }).then((r) => {
            const city = r?.city || ''
            const district = r?.district || ''
            const nextLoc: LocalLocation = { ...loc, city, district }
            store.setUserLocation(nextLoc)
            const u2 = getStorage<LocalUserInfo>(STORAGE_KEYS.localUser)
            if (u2)
              setStorage(STORAGE_KEYS.localUser, { ...u2, location: nextLoc })
          }).catch(() => {})
          const u = getStorage<LocalUserInfo>(STORAGE_KEYS.localUser)
          if (u)
            setStorage(STORAGE_KEYS.localUser, { ...u, location: loc })
          showLocationBanner.value = false
        }, () => {
          showLocationBanner.value = true
          const hz: LocalLocation = {
            city: '杭州市',
            district: '',
            latitude: 30.2741,
            longitude: 120.1551,
          }
          store.setUserLocation(hz)
          store.fetchList(hz.latitude, hz.longitude, openid.value)
          const u = getStorage<LocalUserInfo>(STORAGE_KEYS.localUser)
          if (u)
            setStorage(STORAGE_KEYS.localUser, { ...u, location: hz })
        }, { enableHighAccuracy: true, timeout: 8000 })
      }
      else {
        showLocationBanner.value = true
        const hz: LocalLocation = {
          city: '杭州市',
          district: '',
          latitude: 30.2741,
          longitude: 120.1551,
        }
        store.setUserLocation(hz)
        store.fetchList(hz.latitude, hz.longitude, openid.value)
        const u = getStorage<LocalUserInfo>(STORAGE_KEYS.localUser)
        if (u)
          setStorage(STORAGE_KEYS.localUser, { ...u, location: hz })
      }
    },
  })
}

function onRegionChange(e: any) {
  const names: string[] = e.detail.value
  region.value = names.join(' ')
  const loc: LocalLocation = {
    city: names[0] || '',
    district: names[1] || '',
    latitude: 39.9042,
    longitude: 116.4074,
  }
  store.setUserLocation(loc)
  store.fetchList(loc.latitude, loc.longitude, openid.value)
  const u = getStorage<LocalUserInfo>(STORAGE_KEYS.localUser)
  if (u)
    setStorage(STORAGE_KEYS.localUser, { ...u, location: loc })
}

function onTreeChange(e: any) {
  const arr = e.detail.value || []
  const p = arr[0]
  const c = arr[1]
  const d = arr[2]
  selectedCity.value = p?.text || ''
  selectedDistrict.value = d?.text || c?.text || ''
  region.value = `${selectedCity.value} ${selectedDistrict.value}`
  const loc: LocalLocation = {
    city: selectedCity.value,
    district: selectedDistrict.value,
    latitude: d?.lat ?? c?.lat ?? 39.9042,
    longitude: d?.lng ?? c?.lng ?? 116.4074,
  }
  store.setUserLocation(loc)
  store.fetchList(loc.latitude, loc.longitude, openid.value)
  const u = getStorage<LocalUserInfo>(STORAGE_KEYS.localUser)
  if (u)
    setStorage(STORAGE_KEYS.localUser, { ...u, location: loc })
  apiReverseGeocode({ lat: loc.latitude, lng: loc.longitude }).then((r) => {
    const nextLoc: LocalLocation = { ...loc, city: r?.city || loc.city, district: r?.district || loc.district }
    store.setUserLocation(nextLoc)
    const u2 = getStorage<LocalUserInfo>(STORAGE_KEYS.localUser)
    if (u2)
      setStorage(STORAGE_KEYS.localUser, { ...u2, location: nextLoc })
  }).catch(() => {})
}

function onCitySelect(e: any) {
  const idx = Number(e.detail.value)
  selectedCity.value = cityList.value[idx]
  selectedDistrict.value = ''
  selectedArea.value = ''
}
function onDistrictSelect(e: any) {
  const didx = Number(e.detail.value)
  const regs = staticRegions.value
  const prov = regs && regs.length ? regs.find(p => p.province === selectedCity.value) : null
  const name = prov?.citys?.[didx]?.city
  selectedDistrict.value = name || ''
  region.value = `${selectedCity.value} ${selectedDistrict.value}`
  selectedArea.value = ''
  apiForwardGeocode(`${selectedCity.value}${selectedDistrict.value}`).then((r) => {
    const lat = r?.lat ?? 30.2741
    const lng = r?.lng ?? 120.1551
    const loc: LocalLocation = {
      city: selectedCity.value,
      district: selectedDistrict.value,
      latitude: lat,
      longitude: lng,
    }
    store.setUserLocation(loc)
    store.fetchList(loc.latitude, loc.longitude, openid.value)
    const u = getStorage<LocalUserInfo>(STORAGE_KEYS.localUser)
    if (u)
      setStorage(STORAGE_KEYS.localUser, { ...u, location: loc })
    apiReverseGeocode({ lat: loc.latitude, lng: loc.longitude }).then((rr) => {
      const nextLoc: LocalLocation = { ...loc, city: rr?.city || loc.city, district: rr?.district || loc.district }
      store.setUserLocation(nextLoc)
      const u2 = getStorage<LocalUserInfo>(STORAGE_KEYS.localUser)
      if (u2)
        setStorage(STORAGE_KEYS.localUser, { ...u2, location: nextLoc })
    }).catch(() => {})
  }).catch(() => {
    const loc: LocalLocation = {
      city: selectedCity.value,
      district: selectedDistrict.value,
      latitude: 30.2741,
      longitude: 120.1551,
    }
    store.setUserLocation(loc)
    store.fetchList(loc.latitude, loc.longitude, openid.value)
  })
}
function onAreaSelect(e: any) {
  const aidx = Number(e.detail.value)
  selectedArea.value = areaList.value[aidx] || ''
  const address = `${selectedCity.value}${selectedDistrict.value}${selectedArea.value}`
  apiForwardGeocode(address).then((r) => {
    const lat = r?.lat ?? 30.2741
    const lng = r?.lng ?? 120.1551
    const loc: LocalLocation = {
      city: selectedCity.value,
      district: selectedDistrict.value,
      latitude: lat,
      longitude: lng,
    }
    store.setUserLocation(loc)
    store.fetchList(loc.latitude, loc.longitude, openid.value)
    const u = getStorage<LocalUserInfo>(STORAGE_KEYS.localUser)
    if (u)
      setStorage(STORAGE_KEYS.localUser, { ...u, location: loc })
    apiReverseGeocode({ lat: loc.latitude, lng: loc.longitude }).then((rr) => {
      const nextLoc: LocalLocation = { ...loc, city: rr?.city || loc.city, district: rr?.district || loc.district }
      store.setUserLocation(nextLoc)
      const u2 = getStorage<LocalUserInfo>(STORAGE_KEYS.localUser)
      if (u2)
        setStorage(STORAGE_KEYS.localUser, { ...u2, location: nextLoc })
    }).catch(() => {})
  }).catch(() => {
    const loc: LocalLocation = {
      city: selectedCity.value,
      district: selectedDistrict.value,
      latitude: 30.2741,
      longitude: 120.1551,
    }
    store.setUserLocation(loc)
    store.fetchList(loc.latitude, loc.longitude, openid.value)
  })
}

function onSearch(v: string) {
  store.setKeyword(v)
}

function onCategory(c: string) {
  store.setCategory(c)
  pageNum.value = 1
}

function toDetail(id: string) {
  uni.navigateTo({ url: `/pages/discount/detail?id=${id}` })
}

function toPublish() {
  uni.navigateTo({ url: '/pages/publish/index' })
}
function onRefresh() {
  refreshing.value = true
  setTimeout(() => {
    pageNum.value = 1
    refreshing.value = false
  }, 600)
}
function loadMore() {
  if (loadingMore.value || !hasMore.value)
    return
  loadingMore.value = true
  setTimeout(() => {
    pageNum.value += 1
    loadingMore.value = false
  }, 400)
}

onLoad(() => {
  store.initDemoData()
  tryLogin()
  try {
    if (Array.isArray(staticRegionsData)) {
      staticRegions.value = staticRegionsData as any
      if (!selectedCity.value && staticRegions.value.length > 0)
        selectedCity.value = staticRegions.value[0].province
    }
  }
  catch {}
  fetch('/static/json.json').then(r => r.json()).then((obj) => {
    if (Array.isArray(obj)) {
      staticRegions.value = obj as any
      if (!selectedCity.value && staticRegions.value.length > 0)
        selectedCity.value = staticRegions.value[0].province
    }
  }).catch(() => {})
  setTimeout(() => { loading.value = false }, 500)
})
</script>

<template>
  <view class="home-wrap" :style="{ marginTop: `${safeAreaInsets?.top}px` }">
    <view class="header">
      <view class="title">
        本地生活轻聚合 | 小搜序
      </view>
      <view class="search-row">
        <uni-icons type="search" size="20" color="#999" />
        <input v-model="search" class="search-input" placeholder="搜索商家/优惠" @input="onSearch(search)">
        <view class="home-tag">
          小程序首页
        </view>
      </view>
      <view class="loc-row">
        当前位置：{{ currentLoc }}
      </view>
    </view>

    <view v-if="showLocationBanner" class="mb-3 mt-2 rounded bg-[#fff3cd] px-3 py-2 text-[#856404]">
      未获取位置，已默认使用杭州；可点击手动选择
      <!-- #ifdef MP-WEIXIN -->
      <picker mode="region" @change="onRegionChange">
        <view class="mt-2 rounded bg-[#ffe8a1] px-2 py-1">
          选择城市/区域
        </view>
      </picker>
      <!-- #endif -->
      <!-- #ifdef H5 -->
      <view class="mt-2 flex items-center gap-2">
        <picker mode="selector" :range="cityList" @change="onCitySelect">
          <view class="rounded bg-[#ffe8a1] px-2 py-1">
            {{ selectedCity || '选择城市' }}
          </view>
        </picker>
        <picker mode="selector" :range="districtList" @change="onDistrictSelect">
          <view class="rounded bg-[#ffe8a1] px-2 py-1">
            {{ selectedDistrict || '选择区域' }}
          </view>
        </picker>
        <picker mode="selector" :range="areaList" @change="onAreaSelect">
          <view class="rounded bg-[#ffe8a1] px-2 py-1">
            {{ selectedArea || '选择区县' }}
          </view>
        </picker>
      </view>
      <!-- #endif -->
    </view>

    <view class="picker-card">
      <view class="picker-title">
        手动选择位置
      </view>
      <!-- #ifdef MP-WEIXIN -->
      <picker mode="region" @change="onRegionChange">
        <view class="rounded bg-[#eaeaea] px-2 py-1">
          选择城市/区域
        </view>
      </picker>
      <!-- #endif -->
      <!-- #ifdef H5 -->
      <view class="mt-2 flex items-center gap-2">
        <picker mode="selector" :range="cityList" @change="onCitySelect">
          <view class="rounded bg-[#eaeaea] px-2 py-1">
            {{ selectedCity || '选择城市' }}
          </view>
        </picker>
        <picker mode="selector" :range="districtList" @change="onDistrictSelect">
          <view class="rounded bg-[#eaeaea] px-2 py-1">
            {{ selectedDistrict || '选择区域' }}
          </view>
        </picker>
        <picker mode="selector" :range="areaList" @change="onAreaSelect">
          <view class="rounded bg-[#eaeaea] px-2 py-1">
            {{ selectedArea || '选择区县' }}
          </view>
        </picker>
      </view>
      <!-- #endif -->
    </view>

    <view class="chip-row">
      <view
        v-for="c in categories"
        :key="c"
        class="chip"
        :class="store.currentCategory === c ? 'chip-active' : ''"
        @click="onCategory(c)"
      >
        {{ c }}
      </view>
    </view>

    <view v-if="loading">
      <view class="mb-3 rounded bg-[#f5f5f5] p-3">
        <view class="h-5 w-40 rounded bg-[#e0e0e0]" />
        <view class="mt-2 h-4 w-60 rounded bg-[#e8e8e8]" />
      </view>
      <view class="mb-3 rounded bg-[#f5f5f5] p-3">
        <view class="h-5 w-40 rounded bg-[#e0e0e0]" />
        <view class="mt-2 h-4 w-60 rounded bg-[#e8e8e8]" />
      </view>
    </view>

    <scroll-view v-else scroll-y class="list-scroll" :refresher-enabled="true" :refresher-triggered="refreshing" @refresherrefresh="onRefresh" @scrolltolower="loadMore">
      <view v-if="store.filtered.length === 0" class="mt-10 text-center text-[#666]">
        暂无相关优惠，快去发布第一个优惠吧～
        <view class="mt-3 flex justify-center">
          <button type="primary" class="w-40" @click="toPublish">
            发布优惠
          </button>
        </view>
      </view>
      <view v-else class="card-list">
        <view v-for="item in paged" :key="item.id" class="card">
          <view class="card-left">
            <image :src="item.image || '/static/images/sample-food.jpg'" mode="aspectFill" class="thumb" />
          </view>
          <view class="card-right">
            <view class="card-title">
              {{ item.merchantName }}
            </view>
            <view class="card-sub">
              优惠内容
            </view>
            <view class="card-desc">
              {{ item.discountContent }}
            </view>
            <view class="meta-row">
              <view class="meta">
                距离：{{ item.distance }}
              </view>
              <view class="meta-btn">
                {{ item.category }}
              </view>
            </view>
          </view>
        </view>
        <view v-if="hasMore" class="load-more">
          <view class="spinner" />
          <view class="load-text">
            加载更多...
          </view>
        </view>
        <view v-else class="no-more">
          没有更多了
        </view>
      </view>
    </scroll-view>

    <view class="fab">
      <button type="primary" class="fab-btn" @click="toPublish">
        发布优惠
      </button>
    </view>
    <view class="h-6" />
  </view>
</template>

<style scoped>
.home-wrap {
  background: #fff;
  padding: 0 16px;
}
.header {
  background: linear-gradient(135deg, #ff8a00, #ff5f00);
  border-radius: 12px;
  padding: 12px;
  color: #fff;
  margin-top: 8px;
}
.title {
  font-size: 16px;
  font-weight: 600;
}
.search-row {
  display: flex;
  align-items: center;
  background: #fff;
  border-radius: 24px;
  padding: 6px 10px;
  margin-top: 10px;
}
.search-input {
  flex: 1;
  margin-left: 8px;
}
.home-tag {
  background: #ffe6d0;
  color: #ff7a00;
  border-radius: 16px;
  padding: 4px 8px;
  margin-left: 8px;
  font-size: 12px;
}
.loc-row {
  margin-top: 8px;
  font-size: 12px;
}
.picker-card {
  background: #f7f7f7;
  border-radius: 10px;
  padding: 10px;
  margin-top: 12px;
}
.picker-title {
  font-size: 14px;
  color: #333;
  margin-bottom: 6px;
}
.chip-row {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin: 12px 0;
}
.chip {
  background: #f5f5f5;
  color: #333;
  border-radius: 20px;
  padding: 6px 12px;
}
.chip-active {
  background: linear-gradient(135deg, #ff8a00, #ff5f00);
  color: #fff;
}
.card-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.card {
  display: flex;
  background: #fff;
  border: 1px solid #f0f0f0;
  border-radius: 12px;
  overflow: hidden;
}
.card-left {
  width: 100px;
  height: 100px;
}
.thumb {
  width: 100%;
  height: 100%;
}
.card-right {
  flex: 1;
  padding: 10px;
}
.card-title {
  font-size: 16px;
  font-weight: 600;
}
.card-sub {
  color: #ff7a00;
  margin-top: 2px;
}
.card-desc {
  color: #333;
  margin-top: 4px;
}
.meta-row {
  display: flex;
  justify-content: space-between;
  margin-top: 6px;
}
.meta {
  color: #666;
  font-size: 12px;
}
.meta-btn {
  background: #f5f5f5;
  border-radius: 12px;
  padding: 2px 8px;
  color: #333;
  font-size: 12px;
}
.fab {
  position: fixed;
  right: 16px;
  bottom: 24px;
}
.fab-btn {
  width: 72px;
  height: 72px;
  border-radius: 36px;
}
.list-scroll {
  max-height: calc(100vh - 220px);
}
.load-more {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 10px;
  color: #666;
}
.no-more {
  text-align: center;
  color: #999;
  padding: 8px;
}
.spinner {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  border: 2px solid #ccc;
  border-top-color: #ff7a00;
  animation: spin 0.8s linear infinite;
}
@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
</style>
