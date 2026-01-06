<script lang="ts" setup>
import type { IUploadSuccessInfo } from '@/api/types/login'
import { storeToRefs } from 'pinia'
import { LOGIN_PAGE } from '@/router/config'
import { useUserStore } from '@/store'
import { useDiscountStore } from '@/store/discount'
import { useTokenStore } from '@/store/token'
import { removeStorage, STORAGE_KEYS } from '@/utils/storage'
import { useUpload } from '@/utils/uploadFile'

definePage({
  style: {
    navigationBarTitleText: '我的',
  },
})

const userStore = useUserStore()
const tokenStore = useTokenStore()
// 使用storeToRefs解构userInfo
const { userInfo } = storeToRefs(userStore)

// #ifndef MP-WEIXIN
// 上传头像
const { run: uploadAvatar } = useUpload<IUploadSuccessInfo>(
  import.meta.env.VITE_UPLOAD_BASEURL,
  {},
  {
    onSuccess: (res) => {
      console.log('h5头像上传成功', res)
      useUserStore().setUserAvatar(res.url)
    },
  },
)
// #endif

// 微信小程序下登录
async function handleLogin() {
  // #ifdef MP-WEIXIN

  // 微信登录
  await tokenStore.wxLogin()
  // #endif
  // #ifndef MP-WEIXIN
  uni.navigateTo({ url: LOGIN_PAGE })
  // #endif
}

// #ifdef MP-WEIXIN

// 微信小程序下选择头像事件
function onChooseAvatar(e: any) {
  console.log('选择头像', e.detail)
  const { avatarUrl } = e.detail
  const { run } = useUpload<IUploadSuccessInfo>(
    import.meta.env.VITE_UPLOAD_BASEURL,
    {},
    {
      onSuccess: (res) => {
        console.log('wx头像上传成功', res)
        useUserStore().setUserAvatar(res.url)
      },
    },
    avatarUrl,
  )
  run()
}
// #endif
// #ifdef MP-WEIXIN
// 微信小程序下设置用户名
function getUserInfo(e: any) {
  console.log(e.detail)
}
// #endif

// 退出登录
function handleLogout() {
  uni.showModal({
    title: '提示',
    content: '确定要退出登录吗？',
    success: (res) => {
      if (res.confirm) {
        // 清空用户信息
        useTokenStore().logout()
        // 执行退出登录逻辑
        uni.showToast({
          title: '退出登录成功',
          icon: 'success',
        })
        // #ifdef MP-WEIXIN
        // 微信小程序，去首页
        // uni.reLaunch({ url: '/pages/index/index' })
        // #endif
        // #ifndef MP-WEIXIN
        // 非微信小程序，去登录页
        uni.navigateTo({ url: LOGIN_PAGE })
        // #endif
      }
    },
  })
}

function toFavorites() {
  uni.navigateTo({ url: '/pages/me/favorites' })
}
function toPublished() {
  uni.navigateTo({ url: '/pages/me/published' })
}
function clearCache() {
  removeStorage(STORAGE_KEYS.discounts)
  removeStorage(STORAGE_KEYS.collects)
  removeStorage(STORAGE_KEYS.published)
  const d = useDiscountStore()
  d.discounts = []
  d.collects = []
  d.published = []
  uni.showToast({ title: '已清除缓存', icon: 'none' })
}
</script>

<template>
  <view class="me-wrap">
    <view class="me-header">
      <view class="me-title">
        本地生活
      </view>
      <view class="me-sub">
        所在城市
      </view>
      <view class="me-profile">
        <view class="avatar-wrapper" @click="uploadAvatar">
          <image :src="userInfo.avatar" mode="scaleToFill" class="h-full w-full" />
        </view>
        <view class="me-user">
          <view class="username">
            {{ userInfo.username }}
          </view>
          <view class="user-id">
            ID: {{ userInfo.id }}
          </view>
        </view>
      </view>
    </view>
    <view class="me-card">
      <view class="me-card-title">
        我的收藏
      </view>
      <view class="me-grid">
        <button class="grid-btn" type="primary" @click="toFavorites">
          我的收藏
        </button>
        <button class="grid-btn" @click="toPublished">
          我发布的优惠
        </button>
        <button class="grid-btn" @click="uni.navigateTo({ url: '/pages/about/about' })">
          关于我们
        </button>
        <button class="grid-btn" type="warn" @click="clearCache">
          清除缓存
        </button>
      </view>
    </view>
    <view class="me-actions">
      <button v-if="tokenStore.hasLogin" type="warn" class="w-full" @click="handleLogout">
        退出登录
      </button>
      <button v-else type="primary" class="w-full" @click="handleLogin">
        登录
      </button>
    </view>
  </view>
</template>

<style lang="scss" scoped>
/* 基础样式 */
.me-wrap {
  background: #fff;
  min-height: 100vh;
}
.me-header {
  background: linear-gradient(135deg, #ff8a00, #ff5f00);
  border-bottom-left-radius: 16px;
  border-bottom-right-radius: 16px;
  padding: 16px;
  color: #fff;
}
.me-title {
  font-size: 18px;
  font-weight: 600;
}
.me-sub {
  font-size: 12px;
  margin-top: 4px;
}
.me-profile {
  display: flex;
  align-items: center;
  margin-top: 12px;
}
.avatar-wrapper {
  width: 160rpx;
  height: 160rpx;
  margin-right: 40rpx;
  overflow: hidden;
  border: 4rpx solid #f5f5f5;
  border-radius: 50%;
  box-shadow: 0 4rpx 12rpx rgba(0, 0, 0, 0.08);
}
.me-user {
  flex: 1;
}
.username {
  margin-bottom: 12rpx;
  font-size: 38rpx;
  font-weight: 600;
  color: #333;
  letter-spacing: 0.5rpx;
}
.user-id {
  font-size: 28rpx;
  color: #666;
}
.me-card {
  background: #fff;
  border-radius: 12px;
  margin: 16px;
  padding: 12px;
  border: 1px solid #f0f0f0;
}
.me-card-title {
  font-weight: 600;
  margin-bottom: 8px;
}
.me-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}
.me-actions {
  padding: 16px;
}
</style>
