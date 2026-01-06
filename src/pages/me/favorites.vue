<script lang="ts" setup>
import type { LocalUserInfo } from '@/types/local'
import { useDiscountStore } from '@/store/discount'
import { getStorage, STORAGE_KEYS } from '@/utils/storage'

definePage({
  style: {
    navigationBarTitleText: '我的收藏',
  },
})
const store = useDiscountStore()
onShow(() => {
  const u = getStorage<LocalUserInfo>(STORAGE_KEYS.localUser)
  if (u?.openid)
    store.fetchCollects(u.openid)
})
function remove(id: string) {
  store.removeCollect(id)
}
function toDetail(id: string) {
  uni.navigateTo({ url: `/pages/discount/detail?id=${id}` })
}
</script>

<template>
  <view class="px-4 py-3">
    <view v-if="store.collects.length === 0" class="mt-10 text-center text-[#666]">
      暂无收藏的优惠，快去逛逛吧～
      <view class="mt-3 flex justify-center">
        <button type="primary" class="w-40" @click="uni.switchTab({ url: '/pages/index/index' })">
          去首页
        </button>
      </view>
    </view>
    <uni-swipe-action v-else>
      <uni-swipe-action-item
        v-for="item in store.collects" :key="item.id" :right-options="[{ text: '删除', style: { backgroundColor: '#ff4d4f', color: '#fff' } }]"
        @click="remove(item.id)"
      >
        <view class="mb-3 border border-[#f0f0f0] rounded p-3">
          <view class="flex justify-between">
            <view class="text-lg font-600">
              {{ item.merchantName }}
            </view>
            <view class="text-[#FF9500]">
              {{ item.category }}
            </view>
          </view>
          <view class="mt-1 text-[#333]">
            {{ item.discountContent }}
          </view>
          <view class="mt-1 text-[#666]">
            距离 {{ item.distance }}
          </view>
          <view class="mt-2 flex justify-between">
            <button size="mini" class="w-28" @click="toDetail(item.id)">
              查看详情
            </button>
            <button size="mini" class="w-28" type="warn" @click="remove(item.id)">
              删除
            </button>
          </view>
        </view>
      </uni-swipe-action-item>
    </uni-swipe-action>
  </view>
</template>
