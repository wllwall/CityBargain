export interface RegionInfo {
  city: string
  district: string
  latitude: number
  longitude: number
}

export const cities = ['北京市', '上海市', '广州市']

export const districtsMap: Record<string, { name: string; lat: number; lng: number }[]> = {
  北京市: [
    { name: '朝阳区', lat: 39.92, lng: 116.46 },
    { name: '海淀区', lat: 39.96, lng: 116.31 },
    { name: '东城区', lat: 39.93, lng: 116.41 },
  ],
  上海市: [
    { name: '浦东新区', lat: 31.23, lng: 121.55 },
    { name: '徐汇区', lat: 31.18, lng: 121.43 },
    { name: '黄浦区', lat: 31.23, lng: 121.48 },
  ],
  广州市: [
    { name: '天河区', lat: 23.14, lng: 113.35 },
    { name: '海珠区', lat: 23.10, lng: 113.30 },
    { name: '越秀区', lat: 23.13, lng: 113.27 },
  ],
}

