<script lang="ts" setup>
import type { LocalUserInfo } from '@/types/local'
import { useDiscountStore } from '@/store/discount'
import { getStorage, STORAGE_KEYS } from '@/utils/storage'

const query = defineProps<{ id?: string }>()
definePage({
  style: {
    navigationBarTitleText: '优惠详情',
  },
})
const store = useDiscountStore()
const item = ref<any>()
onLoad(async (opts: any) => {
  const id = opts?.id || query.id
  const u = getStorage<LocalUserInfo>(STORAGE_KEYS.localUser)
  const lat = store.userLocation?.latitude ?? 39.9042
  const lng = store.userLocation?.longitude ?? 116.4074
  const res = await store.fetchDetail(id, lat, lng, u?.openid)
  item.value = res
})
function toggle() {
  if (!item.value)
    return
  const u = getStorage<LocalUserInfo>(STORAGE_KEYS.localUser)
  if (u?.openid)
    store.toggleCollectRemote(item.value.id, u.openid)
  else store.toggleCollect(item.value.id)
}
function feedback() {
  uni.showToast({ title: '已提交纠错', icon: 'none' })
}
</script>

<template>
  <view v-if="item" class="detail-wrap">
    <view class="banner">
      <view class="banner-title">
        优惠内惠
      </view>
      <view class="banner-sub">
        话效期：5000m
      </view>
      <image src="/static/images/sample-shop.jpg" mode="aspectFill" class="banner-img" />
      <view class="banner-desc">
        {{ item.discountContent }}
      </view>
      <view class="meta">
        <view>有效期 {{ item.validTime.start }} 至 {{ item.validTime.end }}</view>
        <view>距离 {{ item.distance }}</view>
        <view>发布时间 {{ item.publishTime }}</view>
      </view>
      <view class="action-row">
        <button :type="item.isCollected ? 'warn' : 'primary'" class="act-btn" @click="toggle">
          {{ item.isCollected ? '已收藏' : '收藏' }}
        </button>
        <button class="act-btn" @click="uni.navigateBack()">
          返回列表
        </button>
        <button class="act-btn" @click="feedback">
          我要纠错
        </button>
      </view>
    </view>
    <view class="block">
      <view class="block-title">
        商家地址
      </view>
      <view class="block-content">
        {{ item.address || '暂无地址' }}
      </view>
      <view v-if="item.phone" class="block-content">
        联系电话 {{ item.phone }}
      </view>
    </view>
  </view>
  <view v-else class="detail-wrap">
    未找到优惠信息
  </view>
</template>

<style scoped>
.detail-wrap {
  padding: 16px;
  background: #fff;
}
.banner {
  background: linear-gradient(135deg, #ff8a00, #ff5f00);
  border-radius: 12px;
  padding: 12px;
  color: #fff;
}
.banner-title {
  font-size: 18px;
  font-weight: 600;
}
.banner-sub {
  margin-top: 2px;
  font-size: 12px;
}
.banner-img {
  width: 100%;
  height: 140px;
  border-radius: 8px;
  margin-top: 8px;
}
.banner-desc {
  background: #fff;
  color: #333;
  border-radius: 8px;
  padding: 8px;
  margin-top: 8px;
}
.meta {
  display: flex;
  justify-content: space-between;
  margin-top: 8px;
  font-size: 12px;
}
.action-row {
  display: flex;
  gap: 8px;
  margin-top: 10px;
}
.act-btn {
  flex: 1;
}
.block {
  background: #fff;
  border: 1px solid #f0f0f0;
  border-radius: 12px;
  padding: 12px;
  margin-top: 12px;
}
.block-title {
  font-weight: 600;
  margin-bottom: 6px;
}
.block-content {
  color: #333;
  margin-top: 4px;
}
</style>
