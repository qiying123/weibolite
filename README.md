# weibolite
逆向微博极速版app接口协议，实现点赞、评论等功能

本项目所提供的代码仅用于**安卓逆向技术学习、API协议分析**和**安全测试**。  **合规警告：** 使用者在使用本代码前，必须确保遵守所在国家/地区的所有法律法规，以及目标网站/应用的**服务条款**和**隐私政策**。  **责任免除：** 任何因滥用本项目代码而导致的法律后果、经济损失或数据泄露等问题，均由使用者本人承担全部责任，**项目作者不承担任何连带或法律责任**。  **严禁用于商业用途或恶意攻击。**

本脚本旨在演示对目标应用/API接口的**请求构造与加密/签名参数的逆向分析过程**。
功能限制：仅实现**单次请求**的模拟调用，不包含任何循环、多线程、分布式或自动化批量数据采集功能。

## 使用须知

使用前最好在同目录下新建一个config.json文件，按照config_sample.json里面的格式填写自己的设备信息，否则易被风控系统识别为高风险账号。

若未填写则自动使用默认的config_sample.json作为设备指纹发送

```json
{
  "meta": { // 请求元信息
    "appkey": "902784192", // App唯一标识
    "package": "com.sina.weibolite", // 应用包名
    "sdk_version": "2.5" // SDK版本
  },
  "data": { // 核心业务数据
    "mfp": { // 设备指纹
      "meta": { // 指纹元数据
        "version": "2", // 指纹版本
        "aid": "" // Android ID
      },
      "ninfo": { // Native层信息
        "nlif": [], // 网络接口列表
        "sysprop": { // 系统属性
          "ro.build.date.utc": "1688140800", // 固件编译时间戳
          "ro.boot.bootloader": "", // Bootloader版本
          "ro.product.name": "venus", // 产品开发代号
          "ro.kernel.qemu": "", // 模拟器标志
          "ro.boot.baseband": "", // 基带版本
          "ro.debuggable": "0", // Debug版本标志
          "ro.secure": "1", // 安全特性标志
          "ro.serialno": "", // 硬件序列号
          "ro.product.manufacturer": "Xiaomi", // 制造商
          "ro.product.board": "kona", // 平台代号
          "ro.boot.hardware": "qcom", // 硬件平台
          "ro.build.version.sdk": "31", // 系统API级别
          "ro.build.display.id": "SKQ1.211001.001.V13.0.5.0.SKBCNXM", // 系统版本号
          "ro.product.brand": "Xiaomi", // 品牌
          "ro.build.version.release": "12", // Android版本
          "ro.product.device": "venus" // 设备开发代号
        }
      },
      "ainfo": { // 应用层信息
        "os": "Android 12", // 操作系统
        "cpu": "arm64-v8a", // CPU架构
        "model": "M2011K2C", // 设备型号
        "sdcard": "256000000000", // 存储容量
        "resolution": "1440*3200", // 分辨率
        "deviceName": "Xiaomi", // 设备名
        "connecttype": "wifi", // 网络类型
        "ua": "Xiaomi-M2011K2C__weibo__2.0__android__android12", // User-Agent
        "batterymaxcapacity": "4600.0", // 电池最大容量
        "batterycurrentcapacity": 4180, // 电池当前容量
        "batterycurrentvoltage": 4321, // 电池当前电压
        "batterycurrenttemperature": 315, // 电池当前温度
        "ext_oaid": "0e739a2249b33fc982b1f4b6c2daa978" // 匿名设备标识符
      }
    },
    "oldwm": "", // 旧wm值
    "wm": "1000_0001", // 业务标识
    "from": "1478195010", // 渠道号
    "smid": "", // 未知
    "number": "0", // 未知
    "act": "visitor_login", // 操作类型
    "aid": "", // Action ID
    "sub": "", // 子渠道
    "uat": "0" // 用户行为类型
  }
}
```

## 如何获取帖子id

网上很多教程，这里随便给一个简单的:

![image-20251015161213501](./assets/image-20251015161213501.png)

ToDo：

> 随机设备指纹信息
>
> 模拟发帖、签到等
