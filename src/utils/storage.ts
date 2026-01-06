type StorageValue = unknown

export const getStorage = <T = StorageValue>(key: string, defaultValue?: T) => {
  try {
    const val = uni.getStorageSync(key)
    if (val === '' || val === undefined || val === null) return defaultValue as T
    return val as T
  }
  catch {
    return defaultValue as T
  }
}

export const setStorage = (key: string, value: StorageValue) => {
  try {
    uni.setStorageSync(key, value)
    return true
  }
  catch {
    return false
  }
}

export const removeStorage = (key: string) => {
  try {
    uni.removeStorageSync(key)
    return true
  }
  catch {
    return false
  }
}

export const STORAGE_KEYS = {
  localUser: 'local_user',
  discounts: 'discount_list',
  collects: 'collect_list',
  published: 'published_list',
}

