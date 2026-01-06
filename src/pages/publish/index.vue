<script lang="ts" setup>
import type { DiscountItem, LocalUserInfo } from '@/types/local'
import { useDiscountStore } from '@/store/discount'
import { nowDateTime } from '@/utils/date'
import { getStorage, STORAGE_KEYS } from '@/utils/storage'

definePage({
  style: {
    navigationBarTitleText: '发布优惠',
  },
})
const store = useDiscountStore()
const merchantName = ref('')
const discountContent = ref('')
const category = ref('餐饮')
const address = ref('')
const phone = ref('')
const startDate = ref('')
const endDate = ref('')
const image = ref<string | undefined>(undefined)

function chooseImage() {
  uni.chooseImage({
    count: 1,
    success: (res) => {
      image.value = res.tempFilePaths[0]
    },
  })
}

function submit() {
  if (!merchantName.value || !discountContent.value || !startDate.value || !endDate.value) {
    uni.showToast({ title: '必填项不能为空', icon: 'none' })
    return
  }
  const id = `${Date.now()}`
  const loc = store.userLocation
  const latitude = loc?.latitude ?? 39.9042
  const longitude = loc?.longitude ?? 116.4074
  const distance = loc ? store.filtered.length ? store.filtered[0].distance : '0m' : '0m'
  const item: DiscountItem = {
    id,
    merchantName: merchantName.value,
    discountContent: discountContent.value,
    category: category.value,
    address: address.value,
    phone: phone.value || undefined,
    validTime: { start: startDate.value, end: endDate.value },
    publishTime: nowDateTime(),
    latitude,
    longitude,
    distance,
    isCollected: false,
  }
  const u = getStorage<LocalUserInfo>(STORAGE_KEYS.localUser)
  item.publisher = u?.nickname
  store.createRemote(item).then(() => {
    store.addPublished(item)
    uni.showToast({ title: '发布成功，待审核', icon: 'success' })
    uni.navigateBack()
  }).catch(() => {
    store.addPublished(item)
    uni.showToast({ title: '发布成功，待审核', icon: 'success' })
    uni.navigateBack()
  })
}
</script>

<template>
  <view class="pub-wrap">
    <view class="pub-header">
      小程序
    </view>
    <view class="pub-form">
      <input v-model="merchantName" class="pub-input" placeholder="商家名称">
      <textarea v-model="discountContent" class="pub-input" placeholder="优惠内容" />
      <picker :range="store.categories" mode="selector" @change="(e) => category = store.categories[e.detail.value]">
        <view class="pub-input">
          分类：{{ category }}
        </view>
      </picker>
      <picker mode="date" @change="(e) => startDate = e.detail.value">
        <view class="pub-input">
          有效开始：{{ startDate || '请选择' }}
        </view>
      </picker>
      <picker mode="date" @change="(e) => endDate = e.detail.value">
        <view class="pub-input">
          有效结束：{{ endDate || '请选择' }}
        </view>
      </picker>
      <picker mode="region">
        <view class="pub-input">
          所在区域：请输入定位
        </view>
      </picker>
      <view class="img-row">
        <image v-if="image" :src="image" mode="aspectFill" class="img-thumb" />
        <image v-else src="/static/images/sample-food.jpg" mode="aspectFill" class="img-thumb" />
      </view>
      <button type="primary" class="pub-submit" @click="chooseImage">
        上传图片
      </button>
      <button type="primary" class="pub-submit" @click="submit">
        提交
      </button>
    </view>
  </view>
</template>

<style scoped>
.pub-wrap {
  background: linear-gradient(135deg, #ff8a00, #ff5f00);
  min-height: 100vh;
  padding: 16px;
}
.pub-header {
  color: #fff;
  font-size: 18px;
  font-weight: 600;
}
.pub-form {
  background: #fff;
  border-radius: 12px;
  padding: 12px;
  margin-top: 12px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.pub-input {
  background: #f7f7f7;
  border-radius: 8px;
  padding: 10px;
}
.img-row {
  display: flex;
  gap: 8px;
}
.img-thumb {
  width: 80px;
  height: 80px;
  border-radius: 8px;
}
.pub-submit {
  width: 100%;
  border-radius: 24px;
  margin-top: 6px;
}
</style>
