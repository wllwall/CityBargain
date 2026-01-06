<script lang="ts" setup>
import { useDiscountStore } from '@/store/discount'
definePage({
  style: {
    navigationBarTitleText: '我发布的优惠',
  },
})
const store = useDiscountStore()
const toDetail = (id: string) => {
  uni.navigateTo({ url: `/pages/discount/detail?id=${id}` })
}
</script>

<template>
  <view class="px-4 py-3">
    <view v-if="store.published.length === 0" class="mt-10 text-center text-[#666]">
      暂无发布记录
    </view>
    <view v-else>
      <view v-for="item in store.published" :key="item.id" class="mb-3 rounded border border-[#f0f0f0] p-3">
        <view class="flex justify-between">
          <view class="text-lg font-600">{{ item.merchantName }}</view>
          <view class="text-[#FF9500]">{{ item.category }}</view>
        </view>
        <view class="mt-1 text-[#333]">{{ item.discountContent }}</view>
        <view class="mt-1 text-[#666]">发布时间 {{ item.publishTime }}</view>
        <view class="mt-2 flex justify-between">
          <button size="mini" class="w-28" @click="toDetail(item.id)">查看详情</button>
        </view>
      </view>
    </view>
  </view>
</template>
