import type { CustomRequestOptions, IResponse } from "@/http/types";
import { ResultEnum } from "./tools/enum";

export function http<T>(
  options: CustomRequestOptions & { __refreshedOnce?: boolean },
) {
  // 1. 返回 Promise 對象
  return new Promise<T>((resolve, reject) => {
    uni.request({
      ...options,
      dataType: "json",
      // #ifndef MP-WEIXIN
      responseType: "json",
      // #endif
      // 響應成功
      success: async (res) => {
        const responseData = res.data as IResponse<T>;
        const { code } = responseData;
        // 檢查是否是401錯誤（包括HTTP狀態碼401或業務碼401）
        const isTokenExpired = res.statusCode === 401 || code === 401;

        if (isTokenExpired) {
          nextTick(() => {
            // 關閉其他彈窗
            uni.hideToast();
            uni.showToast({
              title: "登錄已過期，請重新登錄",
              icon: "none",
            });
          });
          // 401 未授權：優先嘗試刷新 token 並重試請求
          // #ifdef APP-PLUS
          plus.runtime.launchApplication(
            {
              pname: "com.showutech.aistudent",
              extra: {},
            },
            (e) => {
              console.error(`返回失敗: ${e.message}`);
            },
          );
          // #endif
        }

        // 處理其他成功狀態（HTTP狀態碼200-299）
        if (res.statusCode >= 200 && res.statusCode < 300) {
          // 處理業務邏輯錯誤
          if (code !== ResultEnum.Success0 && code !== ResultEnum.Success200) {
            uni.showToast({
              icon: "none",
              title: responseData.msg || responseData.message || "請求錯誤",
            });
          }
          // TODO: check 如果不滿足業務要求，也可以改為 reject(responseData as T)
          return resolve(responseData as T);
        }

        // 處理其他錯誤
        !options.hideErrorToast &&
          uni.showToast({
            icon: "none",
            title: (res.data as any).msg || "請求錯誤",
          });
        reject(res);
      },
      // 響應失敗
      fail(err) {
        uni.showToast({
          icon: "none",
          title: "網絡錯誤，換個網絡試試",
        });
        reject(err);
      },
    });
  });
}

/**
 * GET 請求
 * @param url 後臺地址
 * @param query 請求query參數
 * @param header 請求頭，默認為json格式
 * @returns
 */
export function httpGet<T>(
  url: string,
  query?: Record<string, any>,
  header?: Record<string, any>,
  options?: Partial<CustomRequestOptions>,
) {
  return http<T>({
    url,
    query,
    method: "GET",
    header,
    ...options,
  });
}

/**
 * POST 請求
 * @param url 後臺地址
 * @param data 請求body參數
 * @param query 請求query參數，post請求也支持query，很多微信接口都需要
 * @param header 請求頭，默認為json格式
 * @returns
 */
export function httpPost<T>(
  url: string,
  data?: Record<string, any>,
  query?: Record<string, any>,
  header?: Record<string, any>,
  options?: Partial<CustomRequestOptions>,
) {
  return http<T>({
    url,
    query,
    data,
    method: "POST",
    header,
    ...options,
  });
}
/**
 * PUT 請求
 */
export function httpPut<T>(
  url: string,
  data?: Record<string, any>,
  query?: Record<string, any>,
  header?: Record<string, any>,
  options?: Partial<CustomRequestOptions>,
) {
  return http<T>({
    url,
    data,
    query,
    method: "PUT",
    header,
    ...options,
  });
}

/**
 * DELETE 請求（無請求體，僅 query）
 */
export function httpDelete<T>(
  url: string,
  query?: Record<string, any>,
  header?: Record<string, any>,
  options?: Partial<CustomRequestOptions>,
) {
  return http<T>({
    url,
    query,
    method: "DELETE",
    header,
    ...options,
  });
}

// 支持與 axios 類似的API調用
http.get = httpGet;
http.post = httpPost;
http.put = httpPut;
http.delete = httpDelete;

// 支持與 alovaJS 類似的API調用
http.Get = httpGet;
http.Post = httpPost;
http.Put = httpPut;
http.Delete = httpDelete;
