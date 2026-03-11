# PGY API 字段参考

## API 端点一览

| 端点 | 用途 | 方法 |
|------|------|------|
| `/api/solar/kol/data_v3/notes_rate` | 笔记数据表现（合作/日常） | GET |
| `/api/solar/kol/data_v3/fans_profile` | 粉丝画像 | GET |
| `/api/solar/kol/data_v3/fans_summary` | 粉丝概要 | GET |
| `/api/solar/cooperator/user/blogger/{userId}` | 达人基本信息 | GET |

## 参数枚举

| 参数 | 值 | 含义 |
|------|-----|------|
| `business` | `0` | 日常笔记 |
| `business` | `1` | 合作笔记 |
| `noteType` | `1` | 图文 |
| `noteType` | `2` | 视频 |
| `noteType` | `3` | 图文+视频（全部） |
| `dateType` | `1` | 近30日 |
| `dateType` | `2` | 近90日 |
| `advertiseSwitch` | `0` | 仅自然流量 |
| `advertiseSwitch` | `1` | 全流量 |

## notes_rate 响应字段

路径: `response.data`

| 字段 | 类型 | 说明 | Excel 映射 |
|------|------|------|-----------|
| `readMedian` | int | 阅读中位数 | 中位数阅读 |
| `commentMedian` | int | 评论中位数 | 中位评论量 |
| `interactionRate` | string | 互动率（如 "3.5"，单位%） | 互动率（需÷100） |
| `videoFullViewRate` | string | 视频完播率（%） | 完播率（需÷100） |
| `picture3sViewRate` | string | 图文3s阅读率（%） | 3s阅读率（需÷100） |
| `likeMedian` | int | 点赞中位数 | - |
| `collectMedian` | int | 收藏中位数 | - |
| `shareMedian` | int | 分享中位数 | - |
| `exposureMedian` | int | 曝光中位数 | - |

## fans_profile 响应字段

路径: `response.data`

| 字段 | 类型 | 说明 |
|------|------|------|
| `ages` | array | 年龄分布 `[{group: "<18", percent: 0.05}, ...]` |
| `ages[].group` | string | 年龄段: `<18`, `18-24`, `25-34`, `35-44`, `45+` |
| `ages[].percent` | float | 占比（0~1） |
| `provinces` | array | 省份分布 `[{name: "广东", percent: 0.12}, ...]` |
| `genders` | array | 性别分布 `[{gender: "female", percent: 0.8}, ...]` |

## fans_summary 响应字段

路径: `response.data`

| 字段 | 类型 | 说明 |
|------|------|------|
| `fansCount` | int | 粉丝总数 |
| `fansIncrement` | int | 粉丝增量 |

## blogger_info 响应字段

路径: `response.data`

| 字段 | 类型 | 说明 |
|------|------|------|
| `name` | string | 达人昵称 |
| `fansCount` | int | 粉丝数 |
| `redId` | string | 小红书号 |
| `userId` | string | 用户ID |
| `tags` | array | 标签列表 |
| `avatar` | string | 头像URL |

## 合作报价（DOM 提取）

从页面 `document.body.innerText` 正则提取：

| 数据 | 正则 | 说明 |
|------|------|------|
| 图文报价 | `图文笔记一口价[\s\S]*?¥([\d,]+)` | imagePrice |
| 视频报价 | `视频笔记一口价[\s\S]*?¥([\d,]+)` | videoPrice |

## 计算字段公式

| 字段 | 公式 | 说明 |
|------|------|------|
| 粉丝量/w | `fansCount / 10000` | 取1位小数 |
| 互动率 | `interactionRate / 100` | API返回百分比数字 |
| 完播率/3s率 | `videoFullViewRate / 100` 或 `picture3sViewRate / 100` | 视频用完播率，图文用3s率 |
| CPC | `裸价 / 阅读中位数` | 取2位小数 |
| 服务费 | `裸价 × 0.10` | 10% |
| 总费用 | `裸价 + 服务费` | - |
| 粉丝<18占比 | `ages[group="<18"].percent` | 已是0~1小数 |
| 前三省份 | `provinces[:3].name` 用顿号连接 | 排除海外/港澳台 |
